'use strict';
// Aeloria Panel — interface web seule : connexion admin et pages ici, serveurs pilotés
// sur une autre machine par « server.js » en mode agent.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { createAuth } = require('./auth');
const { httpError, readBody, send, securityHeaders, serveStatic, sendError } = require('./http-util');

const ROOT = __dirname;
const DATA = path.join(ROOT, 'data');
const PUBLIC = path.join(ROOT, 'public');
fs.mkdirSync(DATA, { recursive: true });

let config;
try { config = JSON.parse(fs.readFileSync(path.join(ROOT, 'web.json'), 'utf8')); }
catch (e) { console.error('[web] web.json illisible (copie web.example.json) :', e.message); process.exit(1); }

const host = config.host || '127.0.0.1';
const port = config.port || 8090;
const token = process.env.AELORIA_AGENT_TOKEN || config.agentToken || '';
const agent = new URL(config.agentUrl || 'http://127.0.0.1:8090');
if (token.length < 32) { console.error('[web] agentToken manquant ou trop court (32 caractères minimum).'); process.exit(1); }

const auth = createAuth(DATA, { httpError, send, readBody });

// Réponse de secours quand l'agent ne répond pas, pour que l'interface reste utilisable.
const offline = () => ({
  operation: null, mod: { available: false }, schedule: { enabled: false, time: '05:00', next: null },
  system: { cpu: 0, memTotal: 1, memFree: 1, uptime: 0, host: 'serveurs injoignables' }, services: [],
});

function unreachable(req, res, pathname, message) {
  if (res.headersSent) return res.end();
  if (pathname === '/api/stream') { // le navigateur réessaie tout seul
    res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store' });
    return res.end(`retry: 5000\nevent: status\ndata: ${JSON.stringify(offline())}\n\n`);
  }
  if (pathname === '/api/status') return send(res, 200, offline());
  send(res, 502, { error: message });
}

function forward(req, res, url) {
  const headers = { authorization: 'Bearer ' + token };
  for (const h of ['content-type', 'content-length', 'transfer-encoding']) if (req.headers[h]) headers[h] = req.headers[h];
  const up = http.request({ host: agent.hostname, port: agent.port || 80, method: req.method, path: url.pathname + url.search, headers }, (r) => {
    // Un 401 de l'agent ne doit pas ressembler à une session expirée côté navigateur.
    if (r.statusCode === 401) { r.resume(); return unreachable(req, res, url.pathname, 'Jeton refusé par l\'agent : vérifie agentToken des deux côtés'); }
    res.writeHead(r.statusCode, { 'Content-Type': r.headers['content-type'] || 'application/json', 'Cache-Control': 'no-store' });
    res.flushHeaders();
    r.pipe(res);
    r.on('error', () => res.end());
  });
  if (url.pathname !== '/api/stream') up.setTimeout(120000, () => up.destroy(new Error('délai dépassé')));
  up.on('error', (e) => unreachable(req, res, url.pathname, 'Machine des serveurs injoignable : ' + e.message));
  res.on('close', () => up.destroy());
  req.pipe(up);
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  securityHeaders(res);
  try {
    if (!url.pathname.startsWith('/api/')) return serveStatic(PUBLIC, url, res);
    if (!(await auth.handle(req, res, url.pathname))) forward(req, res, url);
  } catch (e) { sendError(res, e); }
});

server.on('error', (e) => { console.error('[web] Erreur serveur HTTP :', e.message); process.exit(1); });
server.listen(port, host, () => console.log(`Aeloria Panel (interface) → http://${host}:${port}  |  agent : ${agent.origin}`));
