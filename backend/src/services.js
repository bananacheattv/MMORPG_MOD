'use strict';
// Appels sortants : Stripe (API REST, sans SDK), passerelle crédits du serveur Minecraft, serveur de session Mojang,
// connexion Microsoft (OpenID Connect, code d'autorisation + PKCE).
const crypto = require('node:crypto');
const { hmacHex, safeEqualHex } = require('./security');

class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

// ---------- Stripe ----------
function formEncode(value, prefix = '', out = new URLSearchParams()) {
  if (value === undefined || value === null) return out;
  if (typeof value === 'object') {
    for (const [key, inner] of Object.entries(value)) formEncode(inner, prefix ? `${prefix}[${key}]` : key, out);
  } else {
    out.append(prefix, String(value));
  }
  return out;
}

async function createCheckoutSession(stripe, fetchImpl, params, idempotencyKey) {
  const res = await fetchImpl(`${stripe.apiBase}/v1/checkout/sessions`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${stripe.secretKey}`,
      'Content-Type': 'application/x-www-form-urlencoded',
      'Idempotency-Key': idempotencyKey,
      'Stripe-Version': '2024-06-20',
    },
    body: formEncode(params).toString(),
    signal: AbortSignal.timeout(15000),
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok || !json.id || !json.url) {
    throw new HttpError(502, `Paiement indisponible (${json.error?.message || 'Stripe HTTP ' + res.status}).`);
  }
  return json;
}

// En-tête Stripe-Signature : « t=…,v1=… » ; HMAC-SHA256 de « t.corps » avec le secret whsec_.
function verifyStripeSignature(rawBody, header, secret, nowSeconds = Math.floor(Date.now() / 1000), tolerance = 300) {
  const parts = String(header || '').split(',').map((p) => p.split('='));
  const timestamp = Number(parts.find(([k]) => k === 't')?.[1]);
  const signatures = parts.filter(([k]) => k === 'v1').map(([, v]) => v);
  if (!Number.isInteger(timestamp) || !signatures.length) throw new HttpError(400, 'Signature Stripe absente.');
  if (Math.abs(nowSeconds - timestamp) > tolerance) throw new HttpError(400, 'Signature Stripe expirée.');
  const expected = hmacHex(secret, `${timestamp}.${rawBody.toString('utf8')}`);
  if (!signatures.some((s) => safeEqualHex(s, expected))) throw new HttpError(400, 'Signature Stripe invalide.');
  return JSON.parse(rawBody.toString('utf8'));
}

// ---------- passerelle crédits (CreditBridge du mod, en boucle locale) ----------
async function bridgeCall(bridge, fetchImpl, route, payload) {
  const body = JSON.stringify({ ...payload, timestamp: Math.floor(Date.now() / 1000) });
  let res;
  try {
    res = await fetchImpl(`${bridge.url}${route}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Aeloria-Signature': hmacHex(bridge.secret, body) },
      body,
      signal: AbortSignal.timeout(12000),
    });
  } catch (error) {
    return { ok: false, retry: true, message: `Serveur Minecraft injoignable (${error.cause?.code || error.name}).` };
  }
  const json = await res.json().catch(() => ({}));
  if (res.ok && json.ok) return { ok: true, ...json };
  // 4xx : requête refusée définitivement (pack inconnu, référence en conflit…) ; 5xx : on réessaie plus tard.
  return { ok: false, retry: res.status >= 500 || res.status === 401, message: json.message || `HTTP ${res.status}` };
}

// ---------- Minecraft : preuve de possession par le protocole de session (comme un vrai serveur) ----------
// Le launcher appelle /session/minecraft/join avec son jeton ; le back-end ne voit jamais ce jeton,
// il vérifie seulement auprès de Mojang que ce joueur a bien rejoint « serverId ».
async function hasJoined(sessionUrl, fetchImpl, username, serverId) {
  const url = `${sessionUrl}/session/minecraft/hasJoined?username=${encodeURIComponent(username)}&serverId=${encodeURIComponent(serverId)}`;
  let res;
  try {
    res = await fetchImpl(url, { signal: AbortSignal.timeout(10000) });
  } catch {
    throw new HttpError(502, 'Vérification Minecraft indisponible, réessaie dans un instant.');
  }
  if (res.status === 204) return null;
  if (!res.ok) throw new HttpError(502, 'Vérification Minecraft indisponible, réessaie dans un instant.');
  const json = await res.json().catch(() => null);
  if (!json || !/^[0-9a-f]{32}$/i.test(json.id || '') || !/^[A-Za-z0-9_]{1,16}$/.test(json.name || '')) return null;
  const id = json.id.toLowerCase();
  return { uuid: `${id.slice(0, 8)}-${id.slice(8, 12)}-${id.slice(12, 16)}-${id.slice(16, 20)}-${id.slice(20)}`, name: json.name };
}

// ---------- Microsoft : OpenID Connect ----------
// Locataire des comptes Microsoft personnels (ceux de Minecraft).
const CONSUMERS_TENANT = '9188040d-6c67-4c5b-b112-36a304b66dad';

function microsoftAuthorizeUrl(ms, { state, nonce, verifier }) {
  const url = new URL(`${ms.authority}/${ms.tenant}/oauth2/v2.0/authorize`);
  url.search = new URLSearchParams({
    client_id: ms.clientId,
    response_type: 'code',
    response_mode: 'query',
    redirect_uri: ms.redirectUri,
    scope: 'openid profile email',
    state,
    nonce,
    code_challenge: crypto.createHash('sha256').update(verifier).digest('base64url'),
    code_challenge_method: 'S256',
    prompt: 'select_account',
  }).toString();
  return url.toString();
}

async function microsoftRedeem(ms, fetchImpl, code, verifier) {
  let res;
  try {
    res = await fetchImpl(`${ms.authority}/${ms.tenant}/oauth2/v2.0/token`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({
        client_id: ms.clientId,
        client_secret: ms.clientSecret,
        grant_type: 'authorization_code',
        code,
        redirect_uri: ms.redirectUri,
        code_verifier: verifier,
        scope: 'openid profile email',
      }).toString(),
      signal: AbortSignal.timeout(15000),
    });
  } catch {
    throw new HttpError(502, 'Microsoft injoignable.');
  }
  const json = await res.json().catch(() => ({}));
  if (!res.ok || typeof json.id_token !== 'string') throw new HttpError(502, `Microsoft a refusé la connexion (${json.error || res.status}).`);
  return json.id_token;
}

// Clés publiques de signature Microsoft, gardées une heure (rechargées si une clé inconnue apparaît, 1 fois / 30 s au plus).
async function microsoftKey(ms, fetchImpl, kid, nowMs, cache) {
  let entry = cache.get('keys');
  for (let attempt = 0; attempt < 2; attempt += 1) {
    const jwk = entry && entry.expires > nowMs ? entry.keys.find((k) => k.kid === kid) : null;
    if (jwk) return jwk;
    if (entry && entry.fetchedAt > nowMs - 30000 && entry.expires > nowMs) break;
    let res;
    try {
      res = await fetchImpl(`${ms.authority}/${ms.tenant}/discovery/v2.0/keys`, { signal: AbortSignal.timeout(10000) });
    } catch {
      throw new HttpError(502, 'Microsoft injoignable.');
    }
    const json = await res.json().catch(() => ({}));
    if (!res.ok || !Array.isArray(json.keys)) throw new HttpError(502, 'Clés Microsoft indisponibles.');
    entry = { keys: json.keys, fetchedAt: nowMs, expires: nowMs + 3600000 };
    cache.set('keys', entry);
  }
  return null;
}

const decodePart = (part) => JSON.parse(Buffer.from(part, 'base64url').toString('utf8'));

/** Vérifie le jeton d'identité (signature RS256, émetteur, audience, nonce, dates) et rend l'identité Microsoft. */
async function verifyMicrosoftIdToken(ms, fetchImpl, idToken, nonce, nowMs, cache) {
  const parts = String(idToken).split('.');
  if (parts.length !== 3) throw new HttpError(401, 'Jeton Microsoft invalide.');
  let header;
  let claims;
  try {
    header = decodePart(parts[0]);
    claims = decodePart(parts[1]);
  } catch {
    throw new HttpError(401, 'Jeton Microsoft invalide.');
  }
  if (header.alg !== 'RS256' || typeof header.kid !== 'string') throw new HttpError(401, 'Jeton Microsoft invalide.');
  const jwk = await microsoftKey(ms, fetchImpl, header.kid, nowMs, cache);
  if (!jwk || jwk.kty !== 'RSA') throw new HttpError(401, 'Signature Microsoft inconnue.');
  const valid = crypto.verify('RSA-SHA256', Buffer.from(`${parts[0]}.${parts[1]}`), crypto.createPublicKey({ key: jwk, format: 'jwk' }), Buffer.from(parts[2], 'base64url'));
  if (!valid) throw new HttpError(401, 'Signature Microsoft invalide.');

  const now = Math.floor(nowMs / 1000);
  const tid = String(claims.tid || '');
  const expectedTenant = ms.tenant === 'consumers' ? CONSUMERS_TENANT : /^[0-9a-f-]{36}$/.test(ms.tenant) ? ms.tenant : null;
  if (!/^[0-9a-f-]{36}$/.test(tid) || (expectedTenant && tid !== expectedTenant) || (ms.tenant === 'organizations' && tid === CONSUMERS_TENANT)) {
    throw new HttpError(401, 'Type de compte Microsoft non accepté.');
  }
  if (claims.iss !== `${ms.authority}/${tid}/v2.0`) throw new HttpError(401, 'Émetteur Microsoft inattendu.');
  if (claims.aud !== ms.clientId) throw new HttpError(401, 'Jeton Microsoft destiné à une autre application.');
  if (typeof claims.exp !== 'number' || claims.exp < now - 60 || (typeof claims.nbf === 'number' && claims.nbf > now + 300)) {
    throw new HttpError(401, 'Jeton Microsoft expiré.');
  }
  if (typeof claims.nonce !== 'string' || !safeEqualHex(Buffer.from(claims.nonce).toString('hex'), Buffer.from(nonce).toString('hex'))) {
    throw new HttpError(401, 'Jeton Microsoft rejoué.');
  }
  if (typeof claims.sub !== 'string' || !claims.sub || claims.sub.length > 200) throw new HttpError(401, 'Jeton Microsoft invalide.');
  const email = typeof claims.email === 'string' ? claims.email.trim().toLowerCase().slice(0, 254) : '';
  return { subject: `${tid}:${claims.sub}`, email };
}

module.exports = {
  HttpError, formEncode, createCheckoutSession, verifyStripeSignature, bridgeCall, hasJoined,
  microsoftAuthorizeUrl, microsoftRedeem, verifyMicrosoftIdToken, CONSUMERS_TENANT,
};
