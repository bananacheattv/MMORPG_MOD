'use strict';
// API HTTP : comptes (site + launcher), liaison Minecraft, boutique de crédits, webhook Stripe, livraison au serveur.
const { openStore } = require('./db');
const security = require('./security');
const {
  HttpError, createCheckoutSession, verifyStripeSignature, bridgeCall, hasJoined,
  microsoftAuthorizeUrl, microsoftRedeem, verifyMicrosoftIdToken,
} = require('./services');

const DAY = 86400000;
const SESSION_TTL = { web: 30 * DAY, launcher: 180 * DAY };
const CHALLENGE_TTL = 120000;
const MS_STATE_TTL = 600000;   // aller-retour chez Microsoft
const MS_TICKET_TTL = { session: 120000, signup: 900000 };
const MS_POLL_TTL = 600000;    // le launcher attend la fin de la connexion dans le navigateur
const USERNAME = /^[A-Za-z0-9_]{3,16}$/;
const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,24}$/;

function createApp(cfg, { fetchImpl = fetch, now = Date.now, log = console } = {}) {
  const store = openStore(cfg.databaseFile);
  const { st } = store;
  const limits = new Map();
  const microsoftKeys = new Map();

  // ---------- utilitaires ----------
  function rateLimit(req, bucket, max, windowMs, subject) {
    const forwarded = cfg.trustProxy ? String(req.headers['x-forwarded-for'] || '').split(',').pop().trim() : '';
    const key = `${bucket}:${subject ?? (forwarded || req.socket.remoteAddress)}`;
    const t = now();
    if (limits.size > 5000) for (const [k, v] of limits) if (v.reset <= t) limits.delete(k);
    const entry = limits.get(key);
    if (!entry || entry.reset <= t) {
      limits.set(key, { count: 1, reset: t + windowMs });
      return;
    }
    if (++entry.count > max) throw new HttpError(429, 'Trop de tentatives. Patiente quelques minutes.');
  }

  function readBody(req, limit) {
    return new Promise((resolve, reject) => {
      const chunks = [];
      let size = 0;
      req.on('data', (chunk) => {
        size += chunk.length;
        if (size > limit) {
          reject(new HttpError(413, 'Requête trop grande.'));
          req.destroy();
        } else chunks.push(chunk);
      });
      req.on('end', () => resolve(Buffer.concat(chunks)));
      req.on('error', reject);
    });
  }

  async function readJson(req) {
    if (!String(req.headers['content-type'] || '').startsWith('application/json')) throw new HttpError(415, 'JSON attendu.');
    try {
      const value = JSON.parse((await readBody(req, 16384)).toString('utf8'));
      if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error();
      return value;
    } catch (error) {
      if (error instanceof HttpError) throw error;
      throw new HttpError(400, 'JSON invalide.');
    }
  }

  const text = (value, max) => (typeof value === 'string' ? value.trim().slice(0, max) : '');

  function checkPassword(password) {
    if (typeof password !== 'string' || password.length < 10 || password.length > 128) {
      throw new HttpError(400, 'Le mot de passe doit faire entre 10 et 128 caractères.');
    }
  }

  function authenticate(req) {
    const match = /^Bearer ([A-Za-z0-9_-]{20,100})$/.exec(String(req.headers.authorization || ''));
    const account = match && st.sessionAccount.get(security.sha256(match[1]), now());
    if (!account) throw new HttpError(401, 'Session expirée : reconnecte-toi.');
    return { account, tokenHash: security.sha256(match[1]) };
  }

  function openSession(account, client) {
    const kind = client === 'launcher' ? 'launcher' : 'web';
    const token = security.randomId('', 32);
    const t = now();
    st.insertSession.run(security.sha256(token), account.id, kind, t, t + SESSION_TTL[kind]);
    return token;
  }

  function publicOrder(o) {
    return {
      id: o.id, pack: o.pack, credits: o.credits, amount: o.amount, currency: o.currency, status: o.status,
      test: !o.live, createdAt: new Date(o.created_at).toISOString(),
      deliveredAt: o.delivered_at ? new Date(o.delivered_at).toISOString() : null,
    };
  }

  function publicAccount(a) {
    return {
      username: a.username,
      email: a.email,
      createdAt: new Date(a.created_at).toISOString(),
      minecraft: a.mc_uuid ? { uuid: a.mc_uuid, name: a.mc_name } : null,
      microsoft: Boolean(a.ms_sub),
      hasPassword: Boolean(a.password),
    };
  }

  async function balanceOf(account) {
    if (!cfg.bridge || !account.mc_uuid) return null;
    const result = await bridgeCall(cfg.bridge, fetchImpl, '/balance', { player: account.mc_uuid });
    return result.ok && Number.isFinite(result.credits) ? result.credits : null;
  }

  function newChallenge(accountId, purpose) {
    const t = now();
    st.purgeChallenges.run(t);
    const serverId = security.randomId('', 15).replace(/[^A-Za-z0-9]/g, 'a');
    st.insertChallenge.run(serverId, accountId, purpose, t + CHALLENGE_TTL);
    return { serverId, expiresIn: CHALLENGE_TTL / 1000 };
  }

  async function provePlayer(body, purpose, accountId) {
    const serverId = text(body.serverId, 64);
    const name = text(body.minecraftName, 16);
    if (!serverId || !/^[A-Za-z0-9_]{1,16}$/.test(name)) throw new HttpError(400, 'Preuve Minecraft incomplète.');
    const challenge = st.takeChallenge.get(serverId, purpose, now());
    if (!challenge || (accountId !== undefined && challenge.account_id !== accountId)) {
      throw new HttpError(400, 'Défi Minecraft expiré : recommence.');
    }
    const profile = await hasJoined(cfg.mojangSessionUrl, fetchImpl, name, serverId);
    if (!profile) throw new HttpError(403, 'Mojang n’a pas confirmé ce compte Minecraft.');
    return profile;
  }

  // ---------- connexion Microsoft ----------
  // Site : bouton → /start → Microsoft → /callback → retour sur compte.html avec un ticket à usage unique dans le #fragment
  // (jamais le jeton de session dans une adresse). Le ticket ne s'échange qu'avec la clé gardée par l'onglet qui a
  // commencé la connexion (pas de connexion forcée à un autre compte par un lien piégé). Launcher : même parcours dans
  // le navigateur, puis le launcher récupère sa session avec /poll et le secret reçu au départ.
  function requireMicrosoft() {
    if (!cfg.microsoft) throw new HttpError(503, 'La connexion Microsoft n’est pas encore activée.');
    return cfg.microsoft;
  }

  function purgeMicrosoft() {
    const t = now();
    st.purgeMsStates.run(t);
    st.purgeMsTickets.run(t);
    st.purgeMsPolls.run(t);
  }

  const siteReturn = (fragment, next) => `${cfg.siteUrl}/compte.html${next === 'boutique' ? '?suite=boutique' : ''}#${fragment}`;

  function newTicket(kind, fields) {
    const ticket = security.randomId('', 24);
    st.insertMsTicket.run(security.sha256(ticket), kind, fields.accountId ?? null, fields.subject ?? null, fields.email ?? null,
      fields.pollHash ?? null, fields.keyHash ?? null, fields.next ?? null, now() + MS_TICKET_TTL[kind]);
    return ticket;
  }

  /** Ticket valide et présenté par l'onglet qui a commencé la connexion. */
  function readTicket(body) {
    const hash = security.sha256(text(body.ticket, 100));
    const ticket = st.msTicket.get(hash, now());
    if (!ticket) throw new HttpError(410, 'Connexion Microsoft expirée : recommence.');
    if (ticket.key_hash && !security.safeEqualHex(security.sha256(text(body.key, 100)), ticket.key_hash)) {
      throw new HttpError(403, 'Connexion Microsoft commencée dans un autre navigateur : recommence ici.');
    }
    return { hash, ticket };
  }

  async function microsoftCallback(req, url) {
    const ms = requireMicrosoft();
    const fail = (code, next) => ({ redirect: siteReturn(`microsoft-erreur=${code}`, next) });
    const stateParam = url.searchParams.get('state') || '';
    const state = /^[A-Za-z0-9_-]{20,100}$/.test(stateParam) ? st.takeMsState.get(security.sha256(stateParam), now()) : null;
    if (!state) return fail('expire');
    const next = state.next;
    const error = url.searchParams.get('error');
    if (error) return fail(error === 'access_denied' ? 'annule' : 'refuse', next);
    const code = url.searchParams.get('code') || '';
    if (!code || code.length > 4096) return fail('refuse', next);
    let identity;
    try {
      identity = await verifyMicrosoftIdToken(ms, fetchImpl, await microsoftRedeem(ms, fetchImpl, code, state.verifier), state.nonce, now(), microsoftKeys);
    } catch (err) {
      log.warn(`[microsoft] connexion refusée : ${err.message}`);
      return fail(err.status === 502 ? 'indisponible' : 'refuse', next);
    }

    if (state.intent === 'link') {
      const account = st.accountById.get(state.account_id);
      if (!account) return fail('expire', next);
      const owner = st.accountByMs.get(identity.subject);
      if (owner && owner.id !== account.id) return fail('autre-compte', next);
      if (account.ms_sub && account.ms_sub !== identity.subject) return fail('deja-lie', next);
      if (!account.ms_sub && !st.linkMicrosoft.run(identity.subject, account.id).changes) return fail('deja-lie', next);
      return { redirect: siteReturn('microsoft-ok=lie', next) };
    }

    const account = st.accountByMs.get(identity.subject);
    if (account && state.poll_hash) {
      st.readyMsPoll.run(account.id, state.poll_hash, now());
      return { redirect: siteReturn('microsoft-ok=launcher', next) };
    }
    if (account) return { redirect: siteReturn(`microsoft=${newTicket('session', { accountId: account.id, keyHash: state.key_hash, next })}`, next) };
    // Premier passage : le joueur choisit son pseudo sur le site (l'adresse Microsoft est seulement proposée).
    const ticket = newTicket('signup', { subject: identity.subject, email: identity.email, pollHash: state.poll_hash, keyHash: state.key_hash, next });
    return { redirect: siteReturn(`microsoft=${ticket}`, next) };
  }

  // ---------- livraison des crédits ----------
  async function deliver(order) {
    if (!cfg.bridge) return;
    const result = await bridgeCall(cfg.bridge, fetchImpl, '/credits', { player: order.mc_uuid, pack: order.pack, payment: order.id });
    if (result.ok) {
      st.markDelivered.run(now(), order.id);
      log.info(`[boutique] ${order.id} livrée : ${order.credits} crédits pour ${order.mc_uuid}`);
    } else if (result.retry) {
      const delay = Math.min(3600000, 30000 * 2 ** Math.min(order.attempts, 7));
      st.markRetry.run(now() + delay, result.message, order.id);
      log.warn(`[boutique] ${order.id} en attente (${result.message}), nouvel essai dans ${Math.round(delay / 1000)} s`);
    } else {
      st.markStatus.run('failed', result.message, order.id, 'paid');
      log.error(`[boutique] ${order.id} refusée par le serveur : ${result.message} (à traiter à la main)`);
    }
  }

  let delivering = false;
  async function deliverDue() {
    if (delivering) return;
    delivering = true;
    try {
      for (const order of st.dueOrders.all(now())) await deliver(order);
    } catch (error) {
      log.error('[boutique] livraison :', error);
    } finally {
      delivering = false;
    }
  }

  // ---------- webhook Stripe ----------
  async function stripeWebhook(req) {
    if (!cfg.stripe) throw new HttpError(404, 'Boutique fermée.');
    const raw = await readBody(req, 262144);
    const event = verifyStripeSignature(raw, req.headers['stripe-signature'], cfg.stripe.webhookSecret, Math.floor(now() / 1000));
    if (event.livemode && !cfg.stripe.live) throw new HttpError(400, 'Événement LIVE refusé en mode test.');
    if (typeof event.id !== 'string' || typeof event.type !== 'string') throw new HttpError(400, 'Événement Stripe invalide.');
    // L'événement n'est marqué comme traité que si son traitement réussit : sinon Stripe le renvoie et la commande
    // payée n'est pas perdue (avant : une erreur après l'enregistrement de l'id faisait ignorer tous les renvois).
    store.db.exec('BEGIN IMMEDIATE');
    let result;
    try {
      result = processStripeEvent(event);
      store.db.exec('COMMIT');
    } catch (error) {
      store.db.exec('ROLLBACK');
      throw error;
    }
    if (result.deliver) setImmediate(() => deliverDue());
    return result.reply;
  }

  function processStripeEvent(event) {
    if (!st.insertEvent.run(event.id, now()).changes) return { reply: { received: true, duplicate: true } };
    const object = event.data?.object || {};
    if (event.type.startsWith('checkout.session.')) {
      const order = st.orderById.get(String(object.client_reference_id || object.metadata?.order || ''));
      if (!order || order.stripe_session !== object.id) {
        log.warn(`[boutique] session Stripe inconnue ignorée : ${object.id}`);
        return { reply: { received: true } };
      }
      const paid = event.type === 'checkout.session.async_payment_succeeded'
        || (event.type === 'checkout.session.completed' && object.payment_status === 'paid');
      if (paid) {
        if (object.amount_total !== order.amount || String(object.currency).toLowerCase() !== order.currency) {
          st.markStatus.run('failed', 'Montant payé différent du pack', order.id, 'pending');
          log.error(`[boutique] ${order.id} : montant incohérent (${object.amount_total} ${object.currency})`);
          return { reply: { received: true } };
        }
        st.markPaid.run(now(), object.payment_intent ? String(object.payment_intent) : null, now(), order.id);
        return { reply: { received: true }, deliver: true };
      } else if (event.type === 'checkout.session.expired') {
        st.markStatus.run('expired', null, order.id, 'pending');
      } else if (event.type === 'checkout.session.async_payment_failed') {
        st.markStatus.run('failed', 'Paiement refusé', order.id, 'pending');
      }
    } else if (event.type === 'charge.refunded' && object.payment_intent) {
      // Les crédits déjà livrés ne sont pas retirés automatiquement : l'admin décide en jeu.
      if (st.markRefunded.run(String(object.payment_intent)).changes) log.warn(`[boutique] remboursement Stripe : ${object.payment_intent}`);
    }
    return { reply: { received: true } };
  }

  // ---------- routes ----------
  const routes = {
    'GET /api/health': async () => ({
      ok: true,
      shop: cfg.stripe ? (cfg.stripe.live ? 'live' : 'test') : 'fermee',
      delivery: Boolean(cfg.bridge),
      microsoft: Boolean(cfg.microsoft),
    }),

    // ----- connexion / inscription avec Microsoft -----
    'POST /api/auth/microsoft/start': async (req) => {
      const ms = requireMicrosoft();
      rateLimit(req, 'ms-start', 30, 900000);
      const body = await readJson(req);
      const intent = body.intent === 'link' ? 'link' : 'login';
      const launcher = body.client === 'launcher' && intent === 'login';
      const account = intent === 'link' ? authenticate(req).account : null;
      if (account?.ms_sub) throw new HttpError(409, 'Ton compte est déjà lié à un compte Microsoft.');
      purgeMicrosoft();
      const state = security.randomId('', 24);
      const verifier = security.randomId('', 48);
      const nonce = security.randomId('', 18);
      let poll = null;
      let key = null;
      if (launcher) {
        poll = security.randomId('', 32);
        st.insertMsPoll.run(security.sha256(poll), now() + MS_POLL_TTL);
      } else {
        key = security.randomId('', 24);
      }
      st.insertMsState.run(security.sha256(state), verifier, nonce, intent, account?.id ?? null, poll && security.sha256(poll),
        key && security.sha256(key), body.next === 'boutique' ? 'boutique' : null, now() + MS_STATE_TTL);
      const url = microsoftAuthorizeUrl(ms, { state, nonce, verifier });
      return launcher ? { url, poll, expiresIn: MS_POLL_TTL / 1000 } : { url, key };
    },

    'GET /api/auth/microsoft/callback': microsoftCallback,

    'POST /api/auth/microsoft/ticket': async (req) => {
      requireMicrosoft();
      rateLimit(req, 'ms-ticket', 30, 900000);
      const { hash, ticket } = readTicket(await readJson(req));
      if (ticket.kind === 'signup') {
        return { signup: { email: ticket.email || '', launcher: Boolean(ticket.poll_hash) }, next: ticket.next };
      }
      st.deleteMsTicket.run(hash);
      const account = st.accountById.get(ticket.account_id);
      if (!account) throw new HttpError(410, 'Connexion Microsoft expirée : recommence.');
      return { token: openSession(account, 'web'), account: publicAccount(account), next: ticket.next };
    },

    'POST /api/auth/microsoft/register': async (req) => {
      requireMicrosoft();
      rateLimit(req, 'register', 5, 3600000);
      const body = await readJson(req);
      const { hash, ticket } = readTicket(body);
      if (ticket.kind !== 'signup') throw new HttpError(410, 'Connexion Microsoft expirée : recommence.');
      const username = text(body.username, 32);
      const email = text(body.email, 254).toLowerCase();
      if (!USERNAME.test(username)) throw new HttpError(400, 'Pseudo : 3 à 16 caractères (lettres, chiffres, _).');
      if (!EMAIL.test(email)) throw new HttpError(400, 'Adresse e-mail invalide.');
      if (body.acceptRules !== true) throw new HttpError(400, 'Accepte le règlement pour créer un compte.');
      if (st.accountByMs.get(ticket.ms_sub)) throw new HttpError(409, 'Ce compte Microsoft a déjà un compte Aéloria : connecte-toi avec Microsoft.');
      if (st.usernameTaken.get(username)) throw new HttpError(409, 'Ce pseudo est déjà pris.');
      if (st.emailTaken.get(email)) {
        throw new HttpError(409, 'Un compte existe déjà avec cette adresse e-mail : connecte-toi avec ton mot de passe, puis lie Microsoft depuis ton espace.');
      }
      let id;
      try {
        id = st.insertMsAccount.run(username, email, now(), ticket.ms_sub).lastInsertRowid;
      } catch {
        throw new HttpError(409, 'Ce pseudo ou cette adresse e-mail est déjà utilisé.');
      }
      st.deleteMsTicket.run(hash);
      if (ticket.poll_hash) st.readyMsPoll.run(id, ticket.poll_hash, now());
      const account = st.accountById.get(id);
      return {
        status: 201,
        body: { token: openSession(account, 'web'), account: publicAccount(account), launcher: Boolean(ticket.poll_hash), next: ticket.next },
      };
    },

    // Launcher : attend que la connexion Microsoft ouverte dans le navigateur aboutisse.
    'POST /api/auth/microsoft/poll': async (req) => {
      requireMicrosoft();
      rateLimit(req, 'ms-poll', 400, 900000);
      const body = await readJson(req);
      const hash = security.sha256(text(body.poll, 100));
      const poll = st.msPoll.get(hash, now());
      if (!poll) throw new HttpError(410, 'Connexion Microsoft expirée : recommence.');
      if (!poll.account_id) return { pending: true };
      st.deleteMsPoll.run(hash);
      const account = st.accountById.get(poll.account_id);
      if (!account) throw new HttpError(410, 'Connexion Microsoft expirée : recommence.');
      return { token: openSession(account, 'launcher'), account: publicAccount(account) };
    },

    'POST /api/auth/register': async (req) => {
      rateLimit(req, 'register', 5, 3600000);
      const body = await readJson(req);
      const username = text(body.username, 32);
      const email = text(body.email, 254).toLowerCase();
      if (!USERNAME.test(username)) throw new HttpError(400, 'Pseudo : 3 à 16 caractères (lettres, chiffres, _).');
      if (!EMAIL.test(email)) throw new HttpError(400, 'Adresse e-mail invalide.');
      checkPassword(body.password);
      if (body.acceptRules !== true) throw new HttpError(400, 'Accepte le règlement pour créer un compte.');
      if (st.usernameTaken.get(username)) throw new HttpError(409, 'Ce pseudo est déjà pris.');
      if (st.emailTaken.get(email)) throw new HttpError(409, 'Un compte existe déjà avec cette adresse e-mail.');
      const hash = await security.hashPassword(body.password);
      let id;
      try {
        id = st.insertAccount.run(username, email, hash, now()).lastInsertRowid;
      } catch {
        throw new HttpError(409, 'Ce pseudo ou cette adresse e-mail est déjà utilisé.');
      }
      const account = st.accountById.get(id);
      return { status: 201, body: { token: openSession(account, body.client), account: publicAccount(account) } };
    },

    'POST /api/auth/login': async (req) => {
      rateLimit(req, 'login', 10, 900000);
      const body = await readJson(req);
      const login = text(body.login, 254);
      // Limite aussi par identifiant visé : un essai de mots de passe réparti sur plusieurs adresses IP reste freiné.
      if (login) rateLimit(req, 'login-account', 20, 900000, login.toLowerCase());
      const password = typeof body.password === 'string' ? body.password.slice(0, 128) : '';
      const account = login && st.accountByLogin.get(login, login.toLowerCase());
      const valid = account?.password ? await security.verifyPassword(password, account.password) : await security.burnPasswordCheck(password);
      if (!valid) throw new HttpError(401, 'Identifiant ou mot de passe incorrect.');
      st.purgeSessions.run(now());
      return { token: openSession(account, body.client), account: publicAccount(account) };
    },

    'POST /api/auth/logout': async (req) => {
      const { tokenHash } = authenticate(req);
      st.deleteSession.run(tokenHash);
      return { ok: true };
    },

    'GET /api/account': async (req) => {
      const { account } = authenticate(req);
      return {
        account: publicAccount(account),
        credits: await balanceOf(account),
        orders: st.ordersOf.all(account.id, 10).map(publicOrder),
      };
    },

    'POST /api/account/password': async (req) => {
      rateLimit(req, 'password', 10, 900000);
      const { account } = authenticate(req);
      const body = await readJson(req);
      if (account.password && !(await security.verifyPassword(String(body.currentPassword || '').slice(0, 128), account.password))) {
        throw new HttpError(401, 'Mot de passe actuel incorrect.');
      }
      checkPassword(body.newPassword);
      st.setPassword.run(await security.hashPassword(body.newPassword), account.id);
      st.deleteSessions.run(account.id);
      return { token: openSession(account, account.session_client), ok: true };
    },

    // Liaison du compte Minecraft : faite par le launcher après la connexion Microsoft.
    'POST /api/account/minecraft/challenge': async (req) => {
      rateLimit(req, 'challenge', 20, 900000);
      const { account } = authenticate(req);
      return newChallenge(account.id, 'link');
    },

    'POST /api/account/minecraft': async (req) => {
      rateLimit(req, 'link', 10, 900000);
      const { account } = authenticate(req);
      const profile = await provePlayer(await readJson(req), 'link', account.id);
      if (account.mc_uuid && account.mc_uuid !== profile.uuid) {
        throw new HttpError(409, `Ce compte Aéloria est déjà lié au joueur ${account.mc_name}.`);
      }
      const owner = st.accountByUuid.get(profile.uuid);
      if (owner && owner.id !== account.id) throw new HttpError(409, 'Ce compte Minecraft est déjà lié à un autre compte Aéloria.');
      try {
        if (!st.linkMinecraft.run(profile.uuid, profile.name, account.linked_at || now(), account.id, profile.uuid).changes) throw new Error();
      } catch {
        throw new HttpError(409, 'Ce compte Minecraft est déjà lié à un autre compte Aéloria.');
      }
      return { account: publicAccount(st.accountById.get(account.id)) };
    },

    // Mot de passe oublié : prouver la possession du compte Minecraft lié (via le launcher), sans e-mail.
    'POST /api/auth/minecraft-challenge': async (req) => {
      rateLimit(req, 'challenge', 20, 900000);
      return newChallenge(null, 'reset');
    },

    'POST /api/auth/reset-with-minecraft': async (req) => {
      rateLimit(req, 'reset', 5, 900000);
      const body = await readJson(req);
      checkPassword(body.newPassword);
      const profile = await provePlayer(body, 'reset');
      const account = st.accountByUuid.get(profile.uuid);
      if (!account) throw new HttpError(404, `Aucun compte Aéloria n’est lié au joueur ${profile.name}.`);
      st.setPassword.run(await security.hashPassword(body.newPassword), account.id);
      st.deleteSessions.run(account.id);
      return { token: openSession(account, body.client), account: publicAccount(account) };
    },

    'GET /api/shop/packs': async () => ({
      open: Boolean(cfg.stripe && cfg.bridge),
      test: cfg.stripe ? !cfg.stripe.live : true,
      currency: cfg.shop.currency,
      packs: cfg.shop.packs,
    }),

    'POST /api/shop/checkout': async (req) => {
      rateLimit(req, 'checkout', 10, 600000);
      const { account } = authenticate(req);
      if (!cfg.stripe || !cfg.bridge) throw new HttpError(503, 'La boutique n’est pas encore ouverte.');
      const body = await readJson(req);
      const pack = cfg.shop.packs.find((p) => p.id === body.pack);
      if (!pack) throw new HttpError(400, 'Pack inconnu.');
      if (!account.mc_uuid) throw new HttpError(409, 'Lie d’abord ton compte Minecraft : connecte-toi une fois dans le launcher.');
      if (body.waiver !== true) throw new HttpError(400, 'Confirme la livraison immédiate des crédits pour continuer.');
      if (st.recentOrders.get(account.id, now() - 3600000).n >= 10) throw new HttpError(429, 'Trop de commandes en une heure.');
      const orderId = security.randomId('cmd_', 15);
      st.insertOrder.run(orderId, account.id, account.mc_uuid, pack.id, pack.credits, pack.price, cfg.shop.currency, cfg.stripe.live ? 1 : 0, now());
      let session;
      try {
        session = await createCheckoutSession(cfg.stripe, fetchImpl, {
          mode: 'payment',
          locale: 'fr',
          client_reference_id: orderId,
          customer_email: account.email,
          success_url: `${cfg.siteUrl}/boutique.html?commande=${orderId}`,
          cancel_url: `${cfg.siteUrl}/boutique.html?annule=1`,
          metadata: { order: orderId, player: account.mc_uuid },
          payment_intent_data: { metadata: { order: orderId } },
          line_items: [{
            quantity: 1,
            price_data: {
              currency: cfg.shop.currency,
              unit_amount: pack.price,
              product_data: { name: `${pack.name} : ${pack.credits} crédits Aéloria`, description: `Pour ${account.mc_name}` },
            },
          }],
      }, orderId);
      } catch (error) {
        st.markStatus.run('failed', 'Stripe indisponible', orderId, 'pending');
        throw error;
      }
      st.setOrderSession.run(session.id, orderId);
      return { url: session.url, order: orderId };
    },

    'GET /api/shop/orders': async (req) => {
      const { account } = authenticate(req);
      return { orders: st.ordersOf.all(account.id, 20).map(publicOrder) };
    },

    'POST /api/stripe/webhook': stripeWebhook,
  };

  async function handle(req, res) {
    const origin = req.headers.origin;
    const headers = {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'no-referrer',
      Vary: 'Origin',
    };
    if (origin && cfg.origins.has(origin)) {
      headers['Access-Control-Allow-Origin'] = origin;
      headers['Access-Control-Allow-Headers'] = 'Authorization, Content-Type';
      headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS';
      headers['Access-Control-Max-Age'] = '600';
    }
    let status = 200;
    let body;
    try {
      const url = new URL(req.url, 'http://api.local');
      if (req.method === 'OPTIONS') {
        res.writeHead(origin && cfg.origins.has(origin) ? 204 : 403, headers).end();
        return;
      }
      const route = routes[`${req.method} ${url.pathname.replace(/\/+$/, '')}`];
      if (!route) throw new HttpError(404, 'Route inconnue.');
      const result = await route(req, url);
      if (result && result.redirect) {
        // Retour de Microsoft : navigation du navigateur vers le site (jamais ailleurs que PUBLIC_SITE_URL).
        res.writeHead(302, { Location: result.redirect, 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' }).end();
        return;
      }
      if (result && result.status && result.body) ({ status, body } = result);
      else body = result;
    } catch (error) {
      status = error instanceof HttpError ? error.status : 500;
      if (status === 500) log.error('[api]', error);
      body = { error: status === 500 ? 'Erreur interne, réessaie plus tard.' : error.message };
    }
    res.writeHead(status, headers).end(JSON.stringify(body));
  }

  return { handle, deliverDue, store, close: () => store.close() };
}

module.exports = { createApp };
