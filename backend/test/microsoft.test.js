'use strict';
// Connexion / inscription avec Microsoft (OpenID Connect) contre un faux Microsoft qui signe de vrais jetons RS256.
const test = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const crypto = require('node:crypto');
const { loadConfig } = require('../src/config');
const { createApp } = require('../src/app');
const { CONSUMERS_TENANT } = require('../src/services');

const AUTHORITY = 'https://login.mock';
const CLIENT_ID = '11111111-2222-3333-4444-555555555555';
const CLIENT_SECRET = 'secret-client-azure-de-test';
const ENV = {
  PUBLIC_SITE_URL: 'https://aeloria.example',
  PUBLIC_API_URL: 'https://api.aeloria.example',
  DATABASE_FILE: ':memory:',
  MICROSOFT_CLIENT_ID: CLIENT_ID,
  MICROSOFT_CLIENT_SECRET: CLIENT_SECRET,
  MICROSOFT_AUTHORITY: AUTHORITY,
};

function fakeMicrosoft() {
  const { privateKey, publicKey } = crypto.generateKeyPairSync('rsa', { modulusLength: 2048 });
  const kid = crypto.randomBytes(6).toString('hex');
  const jwk = { ...publicKey.export({ format: 'jwk' }), kid, use: 'sig' };
  const ms = { codes: new Map(), keyFetches: 0, tamper: null };
  const sign = (claims, key = privateKey) => {
    const head = Buffer.from(JSON.stringify({ alg: 'RS256', typ: 'JWT', kid })).toString('base64url');
    const body = Buffer.from(JSON.stringify(claims)).toString('base64url');
    return `${head}.${body}.${crypto.sign('RSA-SHA256', Buffer.from(`${head}.${body}`), key).toString('base64url')}`;
  };
  // L'utilisateur « accepte » chez Microsoft : renvoie l'adresse de retour que Microsoft ouvrirait.
  ms.consent = (authorizeUrl, user) => {
    const url = new URL(authorizeUrl);
    assert.equal(url.origin + url.pathname, `${AUTHORITY}/consumers/oauth2/v2.0/authorize`);
    assert.equal(url.searchParams.get('client_id'), CLIENT_ID);
    assert.equal(url.searchParams.get('code_challenge_method'), 'S256');
    const code = crypto.randomBytes(12).toString('hex');
    ms.codes.set(code, { user, nonce: url.searchParams.get('nonce'), challenge: url.searchParams.get('code_challenge') });
    const back = new URL(url.searchParams.get('redirect_uri'));
    back.searchParams.set('code', code);
    back.searchParams.set('state', url.searchParams.get('state'));
    return back;
  };
  ms.fetch = async (input, init = {}) => {
    const url = new URL(input);
    if (url.href === `${AUTHORITY}/consumers/discovery/v2.0/keys`) {
      ms.keyFetches += 1;
      return Response.json({ keys: [jwk] });
    }
    if (url.href === `${AUTHORITY}/consumers/oauth2/v2.0/token`) {
      const form = new URLSearchParams(init.body);
      const grant = ms.codes.get(form.get('code'));
      ms.codes.delete(form.get('code'));
      if (!grant || form.get('client_secret') !== CLIENT_SECRET || form.get('redirect_uri') !== 'https://api.aeloria.example/api/auth/microsoft/callback'
        || crypto.createHash('sha256').update(form.get('code_verifier') || '').digest('base64url') !== grant.challenge) {
        return Response.json({ error: 'invalid_grant' }, { status: 400 });
      }
      const t = Math.floor(Date.now() / 1000);
      let claims = {
        iss: `${AUTHORITY}/${CONSUMERS_TENANT}/v2.0`, aud: CLIENT_ID, tid: CONSUMERS_TENANT, sub: grant.user.sub,
        email: grant.user.email, nonce: grant.nonce, iat: t, nbf: t, exp: t + 3600,
      };
      let token;
      if (ms.tamper === 'forged') {
        token = sign(claims, crypto.generateKeyPairSync('rsa', { modulusLength: 2048 }).privateKey);
      } else {
        if (ms.tamper === 'audience') claims = { ...claims, aud: '99999999-2222-3333-4444-555555555555' };
        if (ms.tamper === 'nonce') claims = { ...claims, nonce: 'autre' };
        if (ms.tamper === 'tenant') claims = { ...claims, tid: '72f988bf-86f1-41af-91ab-2d7cd011db47', iss: `${AUTHORITY}/72f988bf-86f1-41af-91ab-2d7cd011db47/v2.0` };
        token = sign(claims);
      }
      return Response.json({ token_type: 'Bearer', id_token: token, access_token: 'inutile' });
    }
    throw new Error(`URL inattendue ${url}`);
  };
  return ms;
}

async function start(env = ENV) {
  const ms = fakeMicrosoft();
  const quiet = { info() {}, warn() {}, error() {} };
  const app = createApp(loadConfig(env), { fetchImpl: ms.fetch, log: quiet });
  const server = http.createServer((req, res) => app.handle(req, res));
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const base = `http://127.0.0.1:${server.address().port}`;
  const call = async (method, path, { body, token } = {}) => {
    const res = await fetch(base + path, {
      method,
      redirect: 'manual',
      headers: { ...(body ? { 'Content-Type': 'application/json' } : {}), ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    return { status: res.status, location: res.headers.get('location'), json: await res.json().catch(() => null) };
  };
  // Microsoft renvoie le navigateur sur /callback, qui le redirige vers le site : rend le fragment obtenu.
  const callback = async (back) => {
    const res = await call('GET', back.pathname + back.search);
    assert.equal(res.status, 302);
    const location = new URL(res.location);
    assert.equal(location.origin, 'https://aeloria.example');
    assert.equal(location.pathname, '/compte.html');
    return { search: location.search, ...Object.fromEntries(new URLSearchParams(location.hash.slice(1))) };
  };
  const stop = () => new Promise((resolve) => server.close(() => { app.close(); resolve(); }));
  return { ms, call, callback, stop };
}

const ALICE = { sub: 'sub-alice', email: 'Alice@Outlook.example' };

test('inscription puis connexion avec Microsoft sur le site', async () => {
  const { ms, call, callback, stop } = await start();
  try {
    assert.equal((await call('GET', '/api/health')).json.microsoft, true);
    const begin = await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login' } });
    assert.equal(begin.status, 200);
    assert.ok(begin.json.key && !begin.json.poll);
    const first = await callback(ms.consent(begin.json.url, ALICE));
    assert.ok(first.microsoft);

    // Ticket d'inscription : l'adresse Microsoft est proposée, le pseudo reste à choisir.
    const info = await call('POST', '/api/auth/microsoft/ticket', { body: { ticket: first.microsoft, key: begin.json.key } });
    assert.deepEqual(info.json.signup, { email: 'alice@outlook.example', launcher: false });
    // Sans la clé de l'onglet qui a commencé : refusé (lien piégé).
    assert.equal((await call('POST', '/api/auth/microsoft/register', { body: { ticket: first.microsoft, username: 'Alice', email: 'alice@outlook.example', acceptRules: true } })).status, 403);
    assert.equal((await call('POST', '/api/auth/microsoft/register', { body: { ticket: first.microsoft, key: begin.json.key, username: 'Alice', email: 'alice@outlook.example' } })).status, 400);
    const created = await call('POST', '/api/auth/microsoft/register', { body: { ticket: first.microsoft, key: begin.json.key, username: 'Alice', email: 'alice@outlook.example', acceptRules: true } });
    assert.equal(created.status, 201);
    assert.equal(created.json.account.microsoft, true);
    assert.equal(created.json.account.hasPassword, false);
    // Ticket à usage unique.
    assert.equal((await call('POST', '/api/auth/microsoft/register', { body: { ticket: first.microsoft, key: begin.json.key, username: 'Alice2', email: 'a2@x.example', acceptRules: true } })).status, 410);

    // Pas de mot de passe : la connexion classique échoue, Microsoft fonctionne.
    assert.equal((await call('POST', '/api/auth/login', { body: { login: 'Alice', password: '' } })).status, 401);
    const again = await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login', next: 'boutique' } });
    const second = await callback(ms.consent(again.json.url, ALICE));
    assert.equal(second.search, '?suite=boutique');
    const session = await call('POST', '/api/auth/microsoft/ticket', { body: { ticket: second.microsoft, key: again.json.key } });
    assert.equal(session.json.account.username, 'Alice');
    assert.equal(session.json.next, 'boutique');
    assert.equal((await call('POST', '/api/auth/microsoft/ticket', { body: { ticket: second.microsoft, key: again.json.key } })).status, 410);

    // Définir un mot de passe sans « mot de passe actuel », puis connexion classique possible.
    const set = await call('POST', '/api/account/password', { token: session.json.token, body: { newPassword: 'phrase-de-passe-alice' } });
    assert.equal(set.status, 200);
    assert.equal((await call('POST', '/api/auth/login', { body: { login: 'alice@outlook.example', password: 'phrase-de-passe-alice' } })).status, 200);
    const me = await call('GET', '/api/account', { token: set.json.token });
    assert.equal(me.json.account.hasPassword, true);
  } finally {
    await stop();
  }
});

test('lier Microsoft à un compte existant, jamais à deux comptes', async () => {
  const { ms, call, callback, stop } = await start();
  try {
    const bob = await call('POST', '/api/auth/register', { body: { username: 'Bob', email: 'bob@x.example', password: 'phrase-de-passe-bob', acceptRules: true } });
    assert.equal((await call('POST', '/api/auth/microsoft/start', { body: { intent: 'link' } })).status, 401);
    const link = await call('POST', '/api/auth/microsoft/start', { token: bob.json.token, body: { intent: 'link' } });
    const linked = await callback(ms.consent(link.json.url, { sub: 'sub-bob', email: 'bob@x.example' }));
    assert.equal(linked['microsoft-ok'], 'lie', JSON.stringify(linked));
    assert.equal((await call('GET', '/api/account', { token: bob.json.token })).json.account.microsoft, true);
    assert.equal((await call('POST', '/api/auth/microsoft/start', { token: bob.json.token, body: { intent: 'link' } })).status, 409);

    // Connexion Microsoft → compte de Bob.
    const login = await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login' } });
    const back = await callback(ms.consent(login.json.url, { sub: 'sub-bob' }));
    assert.equal((await call('POST', '/api/auth/microsoft/ticket', { body: { ticket: back.microsoft, key: login.json.key } })).json.account.username, 'Bob');

    // Le même compte Microsoft ne peut pas être lié à un second compte.
    const carl = await call('POST', '/api/auth/register', { body: { username: 'Carl', email: 'carl@x.example', password: 'phrase-de-passe-carl', acceptRules: true } });
    const steal = await call('POST', '/api/auth/microsoft/start', { token: carl.json.token, body: { intent: 'link' } });
    assert.equal((await callback(ms.consent(steal.json.url, { sub: 'sub-bob' })))['microsoft-erreur'], 'autre-compte');
    assert.equal((await call('GET', '/api/account', { token: carl.json.token })).json.account.microsoft, false);

    // Inscription Microsoft avec l'adresse d'un compte existant : refusée (pas de fusion automatique).
    const other = await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login' } });
    const signup = await callback(ms.consent(other.json.url, { sub: 'sub-inconnu', email: 'carl@x.example' }));
    const clash = await call('POST', '/api/auth/microsoft/register', { body: { ticket: signup.microsoft, key: other.json.key, username: 'Carl2', email: 'carl@x.example', acceptRules: true } });
    assert.equal(clash.status, 409);
    assert.match(clash.json.error, /lie Microsoft/);
  } finally {
    await stop();
  }
});

test('launcher : connexion Microsoft dans le navigateur, session récupérée par le launcher', async () => {
  const { ms, call, callback, stop } = await start();
  try {
    const begin = await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login', client: 'launcher' } });
    assert.ok(begin.json.poll && !begin.json.key);
    assert.deepEqual((await call('POST', '/api/auth/microsoft/poll', { body: { poll: begin.json.poll } })).json, { pending: true });
    // Premier passage : inscription terminée sur le site, puis le launcher reçoit sa session.
    const back = await callback(ms.consent(begin.json.url, { sub: 'sub-dana', email: 'dana@x.example' }));
    assert.equal((await call('POST', '/api/auth/microsoft/ticket', { body: { ticket: back.microsoft } })).json.signup.launcher, true);
    const created = await call('POST', '/api/auth/microsoft/register', { body: { ticket: back.microsoft, username: 'Dana', email: 'dana@x.example', acceptRules: true } });
    assert.equal(created.json.launcher, true);
    const done = await call('POST', '/api/auth/microsoft/poll', { body: { poll: begin.json.poll } });
    assert.equal(done.json.account.username, 'Dana');
    assert.equal((await call('GET', '/api/account', { token: done.json.token })).status, 200);
    assert.equal((await call('POST', '/api/auth/microsoft/poll', { body: { poll: begin.json.poll } })).status, 410);

    // Fois suivantes : compte trouvé directement, le site affiche « retourne dans le launcher ».
    const next = await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login', client: 'launcher' } });
    assert.equal((await callback(ms.consent(next.json.url, { sub: 'sub-dana' })))['microsoft-ok'], 'launcher');
    assert.equal((await call('POST', '/api/auth/microsoft/poll', { body: { poll: next.json.poll } })).json.account.username, 'Dana');
  } finally {
    await stop();
  }
});

test('jetons Microsoft falsifiés, rejoués ou d’un autre locataire : refusés', async () => {
  const { ms, call, callback, stop } = await start();
  try {
    for (const tamper of ['forged', 'audience', 'nonce', 'tenant']) {
      ms.tamper = tamper;
      const begin = await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login' } });
      assert.equal((await callback(ms.consent(begin.json.url, ALICE)))['microsoft-erreur'], 'refuse', tamper);
    }
    ms.tamper = null;
    // Annulation chez Microsoft, état inconnu ou rejoué.
    const begin = await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login' } });
    const back = ms.consent(begin.json.url, ALICE);
    const cancelled = new URL(back);
    cancelled.searchParams.delete('code');
    cancelled.searchParams.set('error', 'access_denied');
    assert.equal((await callback(cancelled))['microsoft-erreur'], 'annule');
    assert.equal((await callback(back))['microsoft-erreur'], 'expire');
    assert.equal((await callback(new URL('https://api.aeloria.example/api/auth/microsoft/callback?code=x&state=inconnu-inconnu-inconnu')))['microsoft-erreur'], 'expire');
    assert.ok(ms.keyFetches <= 2);
  } finally {
    await stop();
  }
});

test('Microsoft désactivé sans identifiant d’application, configuration vérifiée', async () => {
  const env = { ...ENV, MICROSOFT_CLIENT_ID: '' };
  const { call, stop } = await start(env);
  try {
    assert.equal((await call('GET', '/api/health')).json.microsoft, false);
    assert.equal((await call('POST', '/api/auth/microsoft/start', { body: { intent: 'login' } })).status, 503);
  } finally {
    await stop();
  }
  assert.throws(() => loadConfig({ ...ENV, MICROSOFT_CLIENT_SECRET: '' }), /MICROSOFT_CLIENT_SECRET/);
  assert.throws(() => loadConfig({ ...ENV, MICROSOFT_CLIENT_ID: 'pas-un-guid' }), /MICROSOFT_CLIENT_ID/);
  assert.equal(loadConfig({ ...ENV, PUBLIC_API_URL: '' }).microsoft.redirectUri, 'https://aeloria.example/api/auth/microsoft/callback');
});
