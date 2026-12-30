'use strict';
// Mot de passe admin, sessions et protection contre les essais répétés (partagé par server.js et web.js).
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const SESSION_TTL = 7 * 24 * 3600 * 1000;

function readJson(file, fallback) {
  try { return JSON.parse(fs.readFileSync(file, 'utf8')); } catch { return fallback; }
}
function writeJson(file, obj) {
  const tmp = file + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 2));
  fs.renameSync(tmp, file);
}

function createAuth(dataDir, { httpError, send, readBody }) {
  const AUTH_FILE = path.join(dataDir, 'auth.json');
  const SESSIONS_FILE = path.join(dataDir, 'sessions.json');
  const hashPw = (pw, salt) => crypto.scryptSync(pw, salt, 64).toString('hex');
  let auth = readJson(AUTH_FILE, null);
  let sessions = readJson(SESSIONS_FILE, {});
  const saveSessions = () => writeJson(SESSIONS_FILE, sessions);
  const failures = new Map(); // ip -> {n, until}

  function cookieOf(req) {
    const m = /(?:^|;\s*)ap_session=([a-f0-9]{64})/.exec(req.headers.cookie || '');
    return m ? m[1] : null;
  }
  function isAuthed(req) {
    const tok = cookieOf(req); const s = tok && sessions[tok];
    if (!s) return false;
    if (Date.now() > s.exp) { delete sessions[tok]; saveSessions(); return false; }
    return true;
  }
  function newSession(res) {
    const tok = crypto.randomBytes(32).toString('hex');
    sessions[tok] = { exp: Date.now() + SESSION_TTL }; saveSessions();
    res.setHeader('Set-Cookie', `ap_session=${tok}; HttpOnly; SameSite=Strict; Path=/; Max-Age=${SESSION_TTL / 1000}`);
  }
  function checkPassword(pw) {
    if (!auth) return false;
    const a = Buffer.from(hashPw(String(pw), auth.salt)); const b = Buffer.from(auth.hash);
    return a.length === b.length && crypto.timingSafeEqual(a, b);
  }
  function setPassword(pw) {
    if (typeof pw !== 'string' || pw.length < 8) throw httpError(400, 'Mot de passe : 8 caractères minimum');
    const salt = crypto.randomBytes(16).toString('hex');
    auth = { salt, hash: hashPw(pw, salt) }; writeJson(AUTH_FILE, auth);
  }

  // Traite les routes d'authentification. Renvoie true si la requête est terminée,
  // false si elle est authentifiée et doit continuer ; lève 401 sinon.
  async function handle(req, res, p) {
    const m = req.method;
    const ip = req.socket.remoteAddress;
    const done = (code, obj) => { send(res, code, obj); return true; };

    if (p === '/api/state' && m === 'GET') return done(200, { setup: !auth, authed: isAuthed(req) });
    if (p === '/api/setup' && m === 'POST') {
      if (auth) throw httpError(403, 'Déjà configuré');
      const b = await readBody(req); setPassword(b.password); newSession(res); return done(200, { ok: true });
    }
    if (p === '/api/login' && m === 'POST') {
      const f = failures.get(ip);
      if (f && f.until > Date.now()) throw httpError(429, 'Trop d\'essais, réessaie dans quelques secondes');
      const b = await readBody(req);
      if (!checkPassword(b.password)) {
        const n = (f ? f.n : 0) + 1; failures.set(ip, { n, until: Date.now() + Math.min(60000, 1000 * 2 ** n) });
        throw httpError(401, 'Mot de passe incorrect');
      }
      failures.delete(ip); newSession(res); return done(200, { ok: true });
    }
    if (!isAuthed(req)) throw httpError(401, 'Non connecté');
    if (m !== 'GET' && !/^application\/json/.test(req.headers['content-type'] || '')) throw httpError(415, 'JSON requis');

    if (p === '/api/logout' && m === 'POST') {
      const t = cookieOf(req); delete sessions[t]; saveSessions();
      res.setHeader('Set-Cookie', 'ap_session=; Max-Age=0; Path=/'); return done(200, { ok: true });
    }
    if (p === '/api/password' && m === 'POST') {
      const b = await readBody(req);
      if (!checkPassword(b.current)) throw httpError(403, 'Mot de passe actuel incorrect');
      setPassword(b.next); sessions = {}; newSession(res); return done(200, { ok: true });
    }
    return false;
  }

  return { handle };
}

module.exports = { createAuth };
