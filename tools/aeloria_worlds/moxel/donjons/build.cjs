// Construit les donjons hors de Moxel (memes scripts) : controle le plan puis ecrit la ressource du mod.
// node build.cjs [id ...]            -> src/main/resources/data/mmorpg/donjons/<id>.dj
// node build.cjs id --rendu DOSSIER  -> aussi les fichiers du rendu local (rendu/bake.py)
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), zlib = require('zlib');
const ROOT = path.join(__dirname, '../../../..'), OUT = path.join(ROOT, 'src/main/resources/data/mmorpg/donjons');
const args = process.argv.slice(2), ri = args.indexOf('--rendu'), rendu = ri >= 0 ? args.splice(ri, 2)[1] : null;
const src = (f) => fs.readFileSync(path.join(__dirname, f), 'utf8');
const LIB = src('../lib.js') + '\n' + src('kit.js') + '\n' + src('props.js') + '\n';
const ids = args.length ? args : fs.readdirSync(path.join(__dirname, 'styles')).filter(f => f.endsWith('.js')).map(f => f.slice(0, -3)).sort();

// ---------------------------------------------------------------- nature des blocs (deplacement du joueur)
const THIN = /^(air|light|.*torch|.*carpet|.*vines?(_plant)?|.*banner|.*button|.*pressure_plate|.*rail|.*candle|glow_lichen|cobweb|.*sign|.*sapling|.*fungus|.*roots|short_grass|tall_grass|fern|large_fern|.*tulip|poppy|dandelion|.*orchid|allium|azure_bluet|oxeye_daisy|cornflower|lily_of_the_valley|torchflower|.*_mushroom|sculk_vein|ladder|redstone_wire|tripwire.*|lever|seagrass|kelp.*|dead_bush|bush|firefly_bush|leaf_litter|wildflowers|pink_petals|closed_eyeblossom|open_eyeblossom|spore_blossom|hanging_roots|nether_sprouts|weeping_vines.*|twisting_vines.*|sugar_cane|.*_coral|.*_coral_fan|.*bud|amethyst_cluster|soul_fire|fire|pale_hanging_moss|resin_clump|small_dripleaf|big_dripleaf_stem|water|bubble_column|lava|peony|rose_bush|lilac|sunflower|.*skull|.*_head|flower_pot|potted_.*|end_rod|.*chain|(?!sea_lantern|jack_o_lantern).*lantern|lily_pad|pointed_dripstone|.*trapdoor|.*campfire|cocoa|moss_carpet|mmorpg:(guirlande|glycine|lierre).*)$/;
const TALL = /(_wall$|_fence$|_fence_gate$|iron_bars|copper_bars|_pane$)/;
const nm = (b) => b.split('[')[0];
function kinds(pal) { return pal.map((b) => { const n = nm(b); if (n === 'void') return 2; if (n === 'water') return 4; if (n === 'lava') return 5; if (THIN.test(n)) return 0; if (TALL.test(n)) return 3; return 1; }); }     // 0 libre 1 plein 2 vide 3 haut (barriere) 4 eau 5 lave

function known() {
  const f = path.join(require('os').tmpdir(), 'aeloria_blocs.json');
  if (!fs.existsSync(f)) require('child_process').execFileSync('python3', ['-c', `import sys,json;sys.path.insert(0,${JSON.stringify(path.join(__dirname, '../../gen'))});import states;json.dump(sorted(states.known_blocks()),open(${JSON.stringify(f)},'w'))`]);
  return new Set(JSON.parse(fs.readFileSync(f, 'utf8')));
}
const KNOWN = known();

function run(id) {
  const ctx = { Math, JSON, console, set() { }, get() { return null; }, Uint16Array, Uint8Array };
  vm.createContext(ctx);
  vm.runInContext(LIB + src('styles/' + id + '.js') + '\n;__out = { GA, GF, GR, PAL, GX0, GY0, GZ0, GW, GH, GD, META, GATES, REG };', ctx, { filename: id + '.js' });
  return ctx.__out;
}
const has = (b, x, y, z) => x >= b[0] && x <= b[3] && y >= b[1] && y <= b[4] && z >= b[2] && z <= b[5];

function check(id, o) {
  const err = [], warn = [], { GA, GF, PAL, META, GX0, GY0, GZ0, GW, GH, GD } = o, K = kinds(PAL);
  const I = (x, y, z) => x < GX0 || y < GY0 || z < GZ0 || x >= GX0 + GW || y >= GY0 + GH || z >= GZ0 + GD ? -1 : ((y - GY0) * GD + z - GZ0) * GW + x - GX0;
  for (const b of PAL.slice(2)) { const n = nm(b); if (!KNOWN.has(n.includes(':') ? n : 'minecraft:' + n)) err.push('bloc inconnu ' + n); if (/undefined|NaN/.test(b)) err.push('etat casse ' + b); }
  // etancheite : aucune case libre voisine du vide exterieur
  let leak = 0, lk = null;
  for (let i = 0; i < GA.length; i++) if (GA[i] === 1) { const y = Math.floor(i / (GD * GW)) + GY0, z = Math.floor((i % (GD * GW)) / GW) + GZ0, x = i % GW + GX0; for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { const j = I(x + a, y + b, z + c); if (b === 1 && GF[i] & 8 || GF[i] & 4) continue; if (j < 0 || GA[j] === 0) { leak++; lk = [x, y, z]; } } }
  if (leak) err.push(`fuite : ${leak} cases ouvertes sur le vide (ex. ${lk})`);
  const gates = META.trials.filter(t => t.g).map(t => t.g), boss = META.boss && META.boss.g;
  // pas d'autel : le boss surgit au centre de la salle, qui doit rester degage (7 x 7 sur 10 de haut)
  if (META.altar) { const [ax, ay, az] = META.altar; const busy = []; for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) for (let y = 0; y < 10; y++) if (K[GA[I(ax + x, ay + y, az + z)]] !== 0) busy.push(nm(PAL[GA[I(ax + x, ay + y, az + z)]]) + '@' + [x, y, z]); if (busy.length) err.push(`centre de la salle du boss encombre (${busy.length}) : ${busy.slice(0, 4)}`); }
  // chaque herse remplit bien son passage (un passage oublie resterait un mur plein une fois l'epreuve reussie)
  for (const [g, gb, t] of META.trials.filter(q => q.g).map(q => [q.g, q.gb, q.t]).concat(boss ? [[boss, META.boss.gb, 'grande porte']] : [])) {
    let holes = 0;
    for (let x = g[0]; x <= g[3]; x++) for (let z = g[2]; z <= g[5]; z++) for (let y = g[1]; y < g[4]; y++) if (nm(PAL[GA[I(x, y, z)]]) !== nm(gb)) holes++;
    if (holes) err.push(`herse incomplete (${holes} cases) : ${t} ${g}`);
  }
  const kind = (x, y, z, open) => { const i = I(x, y, z); if (i < 0) return 2; for (const g of open) if (has(g, x, y, z)) return 0; return K[GA[i]]; };
  // deplacement a pied : marche, monte d'un bloc, descend de trois ; dans un parcours : sauts jusqu'a 4 cases
  const crs = META.trials.filter(t => t.k === 'course');
  const water = !!META.swim;
  function flood(starts, open, back) {
    const seen = new Map(), q = [], climb = (x, y, z) => { const i = I(x, y, z); return i >= 0 && (K[GA[i]] === 4 || /^(ladder|vine|scaffolding|cave_vines|weeping_vines|twisting_vines)/.test(PAL[GA[i]])); };
    const kd = (x, y, z) => kind(x, y, z, open), fr = (x, y, z) => { const k = kd(x, y, z); return k === 0 || k === 4; };
    const stand = (x, y, z) => fr(x, y, z) && fr(x, y + 1, z) && (kd(x, y - 1, z) === 1 || climb(x, y, z) || climb(x, y - 1, z));
    const push = (x, y, z, f) => { const k = x + ',' + y + ',' + z; if (back && f) { let l = back.get(k); if (!l) back.set(k, l = []); l.push(f); } if (!seen.has(k)) { seen.set(k, f); q.push([x, y, z]); } };
    for (const s of starts) { let [x, y, z] = s; for (let d = 0; d < 6 && !stand(x, y, z); d++) y--; if (stand(x, y, z)) push(x, y, z, null); }
    while (q.length) {
      const [x, y, z] = q.pop(), me = x + ',' + y + ',' + z;
      if (climb(x, y - 1, z) && stand(x, y - 1, z)) push(x, y - 1, z, me);
      if (climb(x, y, z)) { if (stand(x, y + 1, z)) push(x, y + 1, z, me); if (stand(x, y - 1, z)) push(x, y - 1, z, me); }
      for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        if (stand(x + a, y, z + b)) push(x + a, y, z + b, me);
        else if (stand(x + a, y + 1, z + b) && fr(x, y + 2, z)) push(x + a, y + 1, z + b, me);
        else if (fr(x + a, y, z + b) && fr(x + a, y + 1, z + b)) for (let d = 1; d <= 24; d++) { if (stand(x + a, y - d, z + b)) { push(x + a, y - d, z + b, me); break; } if (!fr(x + a, y - d, z + b)) break; }
      }
      const c = crs.find(t => has(t.b, x, y, z));
      if (c) for (let a = -5; a <= 5; a++) for (let b = -5; b <= 5; b++) {
        const d = Math.hypot(Math.max(0, Math.abs(a) - 1), Math.max(0, Math.abs(b) - 1)); if ((!a && !b) || d > 3.7) continue;          // vide entre les bords
        for (let e = -4; e <= 1; e++) { if (e > 0 && d > 2.9) continue; if (!stand(x + a, y + e, z + b)) continue; let ok = true; for (let h = y + e + 2; h <= y + 1 && ok; h++) if (!fr(x + a, h, z + b)) ok = false; const n = Math.max(Math.abs(a), Math.abs(b)); for (let s = 0; s <= n && ok; s++) { const px = Math.round(x + a * s / n), pz = Math.round(z + b * s / n), by = s === n ? y + e : y; for (let h = Math.max(0, e > 0 ? 1 : 0); h <= 2 && ok; h++) if (!(s === n && h > 1) && !fr(px, by + h, pz) && !(s === n && h === 2)) ok = false; } if (ok) push(x + a, y + e, z + b, me); }
      }
    }
    return seen;
  }
  if (!META.spawn) { err.push('pas de point d\'arrivee'); return { err, warn }; }
  const req = META.trials.filter(t => !t.o);
  const near = (seen, p, r, dy) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) for (let e = -(dy || 4); e <= 3; e++) if (seen.has((p[0] + a) + ',' + (p[1] + e) + ',' + (p[2] + b))) return true; return false; };
  const open = [], done = new Set(), starts = [META.spawn.slice(0, 3)]; let order = [], seen;
  for (let pass = 0; pass < 40; pass++) {
    seen = flood(starts, open); let adv = false;
    for (const t of META.trials) { if (done.has(t)) continue; let ok = near(seen, t.p, 3); if (ok && t.k === 'course') { const e = t.x.end; ok = false; for (let x = e[0]; x <= e[3] && !ok; x++) for (let y = e[1]; y <= e[4] && !ok; y++) for (let z = e[2]; z <= e[5] && !ok; z++) ok = seen.has(x + ',' + y + ',' + z); if (!ok && pass > 30) err.push('parcours infranchissable : ' + t.t); }
      if (t.k === 'portails') {          // on entre a pied dans la premiere chambre ; les suivantes s'ouvrent par teleportation
        let base = 0; ok = true; t.x.per.forEach((n, i) => { const from = i ? flood([t.x.at[i].slice(0, 3)], open) : seen; for (let k = 0; k < n && ok; k++) if (!near(from, t.pads[base + k], 0, 1)) { ok = false; if (process.env.NR) console.log('arche hors d\'atteinte', t.pads[base + k], from.size); } base += n; });
        if (ok) { t.x.at.slice(1).forEach(a => starts.push(a.slice(0, 3))); starts.push(t.x.goal.slice(0, 3)); }
      }
      if (ok && t.pads && !/dalles|sentier|lumieres|portails/.test(t.k)) for (let i = 0; i < t.pads.length; i++) if (!near(seen, t.pads[i], 4, 7)) { ok = false; break; }
      if (ok) { done.add(t); order.push(t.t); if (t.g) open.push(t.g); adv = true; } }
    if (!adv) break;
  }
  for (const t of META.trials) if (!done.has(t)) err.push(`inaccessible : ${t.k} « ${t.t} » en ${t.p}`);
  if (boss) { const before = flood(starts, gates.filter((g, i) => i >= 0)); if (near(before, META.altar, 1)) err.push('l\'antre du boss est accessible sans ouvrir la grande porte'); open.push(boss); }
  else err.push('pas de grande porte');
  seen = flood(starts, open);
  if (!META.altar || !near(seen, META.altar, 2)) err.push('centre de la salle du boss inaccessible');
  for (const c of META.chests) if (!near(seen, c, 2)) err.push('coffre inaccessible ' + c);
  // rien a aller chercher au fond d'un vide : le jeu en ramene aussitot
  for (const [x1, z1, x2, z2, f, b] of META.pits) for (const c of META.chests) if (c[0] >= x1 && c[0] <= x2 && c[2] >= z1 && c[2] <= z2 && c[1] >= b && c[1] < f - 0.5) err.push('coffre au fond d\'un vide ' + c);
  for (const t of META.trials) for (const p of (t.x.spawn || [])) if (!near(seen, p, 0, 1)) err.push(`apparition hors sol : ${t.t} ${p}`);
  // aucune epreuve contournable : herse i fermee, toutes les autres ouvertes -> la suite doit rester fermee ou mener a une autre epreuve
  const arches = req.length; if (META.seals.length !== arches) warn.push(`${META.seals.length} lampes pour ${arches} epreuves`);
  if (arches < 7) err.push(`seulement ${arches} epreuves obligatoires`);
  // cul-de-sac mortel : on doit pouvoir revenir au depart depuis n'importe ou (hors parcours et sentiers, qui ramenent le joueur)
  const back = new Map(); flood(starts, open, back);
  { const ok = new Set(), q = [...seen.keys()].slice(0, 1); q.forEach(k => ok.add(k)); while (q.length) for (const f of back.get(q.pop()) || []) if (!ok.has(f)) { ok.add(f); q.push(f); }
    const safe = META.trials.filter(t => t.k === 'course' || t.k === 'sentier' || t.k === 'portails'); let n = 0, ex = null; for (const k of seen.keys()) if (!ok.has(k)) { const [x, y, z] = k.split(',').map(Number); if (safe.some(t => x >= t.b[0] && x <= t.b[3] && z >= t.b[2] && z <= t.b[5] && (t.k === 'portails' ? !META.rooms.some(m => m.k !== 'portails' && has(m.b, x, y, z)) : t.k === 'course' || y < t.x.fall + 3))) continue; n++; ex = ex || k; }
    if (process.env.NR) { const L = [...seen.keys()].filter(k => !ok.has(k)).map(k => k.split(',').map(Number)); const g = {}; for (const [x, y, z] of L) { const u = `${Math.floor(x / 10) * 10},${y},${Math.floor(z / 10) * 10}`; g[u] = (g[u] || 0) + 1; } console.log(g); }
    if (n > 3) err.push(`sans retour : ${n} cases (ex. ${ex})`); }
  err.push(...puzzles(META));
  // rien au-dessous de l'antre (le terrain du boss creuse), limites de l'exemplaire
  if (META.arena) { const [ax, ay, az, ar] = META.arena; let n = 0; for (let x = ax - ar; x <= ax + ar; x++) for (let z = az - ar; z <= az + ar; z++) if (Math.hypot(x - ax, z - az) <= ar) for (let y = GY0; y < ay - 1; y++) { const i = I(x, y, z); if (i >= 0 && GA[i] === 1) n++; } if (n) err.push(`salle sous l'antre : ${n} cases`); }
  for (const m of META.rooms) if (m.b[0] < -108 || m.b[3] > 108 || m.b[2] < -28 || m.b[5] > 274) err.push('salle hors limites : ' + m.n);
  if (META.rooms.length > 31) err.push('plus de 31 salles');
  if (!META.trials.some(t => t.k === 'course')) err.push('pas de parcours');
  if (!META.mood) err.push('pas d\'ambiance (mood)');
  runes(o, seen, err);
  return { err, warn, order, walk: seen.size };
}

// Trois dalles runiques cachees dans des murs que l'on peut toucher, dans trois salles differentes.
function runes(o, seen, err) {
  const { GA, PAL, META, GX0, GY0, GZ0, GW, GD } = o, K = kinds(PAL), I = (x, y, z) => ((y - GY0) * GD + z - GZ0) * GW + x - GX0, cnt = new Uint32Array(PAL.length);
  for (let i = 0; i < GA.length; i++) cnt[GA[i]]++;
  const used = new Set(), mech = new Set(); META.trials.forEach(t => (t.s || []).forEach(b => mech.add(b))); if (META.boss) { mech.add(META.boss.off); mech.add(META.boss.gb); }
  const h = (x, y, z) => { let v = Math.imul(x + 911, 374761393) ^ Math.imul(y + 71, 668265263) ^ Math.imul(z + 37, 1274126177); v = Math.imul(v ^ v >>> 13, 1103515245); return ((v ^ v >>> 16) >>> 0) / 4294967296; };
  const byRoom = new Map();
  for (const k of seen.keys()) {
    const [x, y, z] = k.split(',').map(Number); const m = META.rooms.find(m => m.k !== 'boss' && m.k !== 'entree' && has(m.b, x, y, z)); if (!m) continue;
    if (META.trials.some(t => (t.k === 'course' || t.k === 'sentier') && has(t.b, x, y, z))) continue;
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const i = I(x + a, y + 1, z + b), v = GA[i]; if (v < 2 || K[v] !== 1 || cnt[v] < 150 || mech.has(PAL[v]) || /slab|stairs|leaves|glass|light/.test(PAL[v]) || GA[I(x + 2 * a, y + 1, z + 2 * b)] === 1) continue;
      // au fond d'une niche ou d'un angle : plus c'est encaisse, mieux c'est cache
      let nook = 0; for (const [c, d] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (K[GA[I(x + c, y + 1, z + d)]] === 1) nook++;
      const s = nook * 0.35 + h(x + a, y, z + b); const best = byRoom.get(m); if (!best || s > best[0]) byRoom.set(m, [s, [x + a, y + 1, z + b], i]);
    }
  }
  const l = [...byRoom.entries()].sort((p, q) => (p[0].b[2] + p[0].b[5]) - (q[0].b[2] + q[0].b[5])); if (l.length < 3) { err.push('pas assez de cachettes pour les runes'); return; }
  let id = PAL.indexOf('mmorpg:dalle_runique'); if (id < 0) { id = PAL.length; PAL.push('mmorpg:dalle_runique'); }
  META.runes = [0, 1, 2].map(k => { const part = l.slice(Math.floor(k * l.length / 3), Math.floor((k + 1) * l.length / 3)); const e = part.sort((p, q) => q[1][0] - p[1][0])[0][1]; GA[e[2]] = id; return e[1]; });
}

// ---------------------------------------------------------------- resolution des enigmes a plan fixe
function puzzles(META) {
  const err = [];
  for (const t of META.trials) {
    if (t.k === 'caisses') {
      const n = solveCrates(t.x.map, t.x.slide); if (!n) err.push('caisses insolubles : ' + t.t); else { t.x.sol = n; if (n.length < 5) err.push(`caisses trop faciles (${n.length} coups) : ` + t.t); }
    } else if (t.k === 'dalles') {
      const n = hamilton(t.x.grid, t.x.start); if (!n) err.push('dalles insolubles : ' + t.t); else t.x.sol = n;
    } else if (t.k === 'rayons') {
      const n = solveRays(t.x); if (!n) err.push('rayons insolubles : ' + t.t); else t.x.sol = n;
    } else if (t.k === 'leviers' && (t.pads.length < 4 || t.x.lamps.length < 4)) err.push('leviers : 4 commandes et 4 lampes au moins');
    if (t.k === 'paires' && t.pads.length % 2) err.push('paires : nombre impair');
  }
  return err;
}
function solveCrates(map, slide) {
  const W = Math.max(...map.map(r => r.length)), H = map.length, wall = (x, y) => x < 0 || y < 0 || x >= W || y >= H || (map[y][x] || '#') === '#';
  const goals = new Set(), c0 = []; let open = 0; const P0 = [];
  map.forEach((r, y) => [...r].forEach((c, x) => { if ('o*'.includes(c)) goals.add(y * W + x); if ('$*'.includes(c)) c0.push(y * W + x); if (c !== '#') { open++; if ((x === 0 || y === 0 || x === W - 1 || y === H - 1) && !'$*'.includes(c)) P0.push(y * W + x); } }));
  if (c0.length < goals.size) return null; const start = P0.length ? P0[0] : map.findIndex(r => r.includes('.')) * W + map.find(r => r.includes('.')).indexOf('.');
  const D = [1, -1, W, -W], norm = (cs, p) => { const cset = new Set(cs), seen = new Set([p]), q = [p]; while (q.length) { const k = q.pop(), x = k % W, y = (k / W) | 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = (y + b) * W + x + a; if (wall(x + a, y + b) || cset.has(n) || seen.has(n)) continue; seen.add(n); q.push(n); } } return seen; };
  let front = [[c0.slice().sort((a, b) => a - b), start, null]]; const vis = new Set();
  while (front.length && vis.size < 400000) {
    const nx = []; for (const [cs, p, d] of front) {
      if ([...goals].every(g => cs.includes(g))) { const out = []; for (let e = d; e; e = e[0]) out.unshift(e[1]); return out; } const reach = norm(cs, p), key = cs.join() + '|' + Math.min(...reach); if (vis.has(key)) continue; vis.add(key);
      for (let i = 0; i < cs.length; i++) for (let k = 0; k < 4; k++) { const c = cs[i], from = c - D[k]; if (!reach.has(from)) continue; let to = c; for (; ;) { const n = to + D[k], x = n % W, y = (n / W) | 0; if (wall(x, y) || cs.includes(n) && n !== c) break; to = n; if (!slide) break; } if (to === c) continue; const ns = cs.slice(); ns[i] = to; ns.sort((a, b) => a - b); nx.push([ns, slide ? to - D[k] : c, [d, [c % W, (c / W) | 0, k === 0 ? 1 : k === 1 ? -1 : 0, k === 2 ? 1 : k === 3 ? -1 : 0]]]); }
    } front = nx;
  }
  return null;
}
function hamilton(g, s) {
  const id = {}; g.forEach(([x, y], i) => id[x + ',' + y] = i); const adj = g.map(([x, y]) => [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => id[(x + a) + ',' + (y + b)]).filter(v => v !== undefined)); let n = 0; const used = new Set([s]), way = [s];
  const go = (v) => { if (used.size === g.length) return true; if (++n > 3e6) return false; for (const u of adj[v].filter(u => !used.has(u)).sort((a, b) => adj[a].filter(k => !used.has(k)).length - adj[b].filter(k => !used.has(k)).length)) { used.add(u); way.push(u); if (go(u)) return true; used.delete(u); way.pop(); } return false; }; return go(s) ? way : null;
}
function solveRays(x) {     // orientation de chaque statue : le rayon doit toucher tous les cristaux (il les traverse)
  const st = {}, gl = {}; let k = 0, m = 0; x.map.forEach((r, j) => [...r].forEach((c, i) => { if (c === 'O') st[i + ',' + j] = k++; if (c === '*') gl[i + ',' + j] = m++; })); const V = [[0, -1], [1, 0], [0, 1], [-1, 0]], blk = (i, j) => j < 0 || j >= x.map.length || i < 0 || i >= x.map[j].length || x.map[j][i] === '#'; let best = null;
  const go = (i, j, d, used, hit, ori) => { if (best) return; for (; ;) { i += V[d][0]; j += V[d][1]; if (blk(i, j)) return; const q = gl[i + ',' + j]; if (q !== undefined) { hit = hit | (1 << q); if (hit === (1 << m) - 1) { best = ori; return; } } const s = st[i + ',' + j]; if (s !== undefined) { if (used[s] !== undefined) return; for (let e = 0; e < 4; e++) if (e !== (d + 2) % 4 && e !== d) go(i, j, e, { ...used, [s]: e }, hit, { ...ori, [s]: e }); return; } } };
  go(x.src[0], x.src[1], x.dir, {}, 0, {}); if (!best) return null; const out = []; for (let i = 0; i < k; i++) out.push(best[i] === undefined ? -1 : best[i]); return out;
}

// ---------------------------------------------------------------- ecriture
// lumiere des blocs (diffusion), et blocs de lumiere invisibles la ou il ferait trop sombre
const LUM = [[/^(glowstone|sea_lantern|shroomlight|lava|.*froglight|beacon|conduit|jack_o_lantern|copper_lantern|waxed_copper_lantern|lantern|fire|mmorpg:lanterne.*)$/, 15], [/^(torch|wall_torch|end_rod|copper_torch|copper_wall_torch)$/, 14], [/^(soul_lantern|soul_torch|soul_wall_torch|soul_campfire|crying_obsidian|soul_fire)$/, 10], [/^campfire$/, 15], [/^mmorpg:cristal/, 12], [/^magma_block$/, 3], [/^(amethyst_cluster|sculk_catalyst|enchanting_table|glow_lichen)$/, 6]];
function lum(b) { const n = nm(b); if (n === 'light') return +(/level=(\d+)/.exec(b) || [0, 15])[1]; if (/lit=false/.test(b)) return 0; if (/candle/.test(n)) return /lit=true/.test(b) ? 3 * +(/candles=(\d)/.exec(b) || [0, 1])[1] : 0; if (/copper_bulb/.test(n)) return /lit=true/.test(b) ? 15 : 0; if (/cave_vines/.test(n)) return /berries=true/.test(b) ? 14 : 0; for (const [r, v] of LUM) if (r.test(n)) return v; return 0; }
function lightUp(o) {
  const { GA, PAL, GW, GH, GD, META } = o, cfg = META.light || { min: 6, level: 9 }, off = [1, -1, GW, -GW, GW * GD, -GW * GD]; let K = kinds(PAL), Lm = PAL.map(lum); const lv = new Uint8Array(GA.length);
  const spread = (b) => { for (let l = 15; l > 1; l--) for (let q = 0; q < b[l].length; q++) { const i = b[l][q]; if (lv[i] !== l) continue; for (const d of off) { const j = i + d; if (j < 0 || j >= GA.length || K[GA[j]] === 1 && !/slab|stairs|glass|leaves/.test(PAL[GA[j]]) || GA[j] === 0 || lv[j] >= l - 1) continue; lv[j] = l - 1; b[l - 1].push(j); } } };
  const bk = () => Array.from({ length: 16 }, () => []); let b = bk(); for (let i = 0; i < GA.length; i++) { const l = Lm[GA[i]]; if (l) { lv[i] = l; b[l].push(i); } } spread(b);
  let v = PAL.indexOf(`light[level=${cfg.level}]`); if (v < 0) { v = PAL.length; PAL.push(`light[level=${cfg.level}]`); K = kinds(PAL); } let n = 0; const up = GW * GD;
  for (const pas of [5, 3, 1]) for (let i = 0; i < GA.length; i++) { if (GA[i] !== 1 || lv[i] >= cfg.min) continue; const y = Math.floor(i / up), z = Math.floor((i % up) / GW), x = i % GW; if (x % pas || z % pas) continue; let g = i - up, k = 0; while (k < 3 && GA[g] === 1) { g -= up; k++; } if (K[GA[g]] !== 1 || (k !== 2 && pas > 1) || k > 2) continue; if (GA[i + up] !== 1 && pas > 1) continue; GA[i] = v; lv[i] = cfg.level; b = bk(); b[cfg.level].push(i); spread(b); n++; }
  return n;
}

// biome du donjon : lumiere, brouillard, particules et boucle sonore propres a chaque style
function biome(id, m) {
  const at = {
    'minecraft:audio/background_music': {}, 'minecraft:gameplay/natural_mob_spawns': { argument: { spawn_costs: {}, spawns_by_category: Object.fromEntries(['ambient', 'axolotls', 'creature', 'misc', 'monster', 'underground_water_creature', 'water_ambient', 'water_creature'].map(k => [k, []])) }, modifier: 'overlay' },
    'minecraft:visual/ambient_light_color': m.ambient, 'minecraft:visual/block_light_tint': m.tint, 'minecraft:visual/fog_color': m.fog, 'minecraft:visual/fog_start_distance': m.start, 'minecraft:visual/fog_end_distance': m.end, 'minecraft:visual/sky_color': m.sky, 'minecraft:visual/water_fog_color': m.fog,
  };
  if (m.particle) at['minecraft:visual/ambient_particles'] = { argument: [{ particle: { type: 'minecraft:' + m.particle[0] }, probability: m.particle[1] }], modifier: 'append' };
  if (m.sound) at['minecraft:audio/ambient_sounds'] = m.sound === 'cave' ? { mood: { block_search_extent: 8, offset: 2.0, sound: 'minecraft:ambient.cave', tick_delay: 6000 } } : { loop: `minecraft:ambient.${m.sound}.loop`, additions: { sound: `minecraft:ambient.${m.sound}.additions`, tick_chance: 0.008 } };
  // ciel : l'heure est figee dans cette dimension, chaque donjon choisit son soleil (0 : zenith), ses etoiles et ses nuages
  const c = Object.assign({ sun: 180, moon: 180, stars: 0, clouds: '#00ffffff', light: '#ffffff', factor: 1 }, m.ciel || {}), V = 'minecraft:visual/';
  Object.assign(at, { [V + 'sun_angle']: c.sun, [V + 'moon_angle']: c.moon, [V + 'star_brightness']: c.stars, [V + 'cloud_color']: c.clouds, [V + 'sky_light_color']: c.light, [V + 'sky_light_factor']: c.factor });
  const dir = path.join(OUT, '../worldgen/biome'); fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, `donjon_${id}.json`), JSON.stringify({ attributes: at, carvers: [], downfall: 0.5, effects: { water_color: m.water }, features: [], has_precipitation: false, temperature: 0.5 }, null, 2) + '\n');
}
function write(id, o) {
  const { GA, PAL, GW, GH, GD, GX0, GY0, GZ0, META } = o;
  biome(id, META.mood);
  // rognage
  let b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9];
  for (let i = 0; i < GA.length; i++) if (GA[i]) { const y = Math.floor(i / (GD * GW)), z = Math.floor((i % (GD * GW)) / GW), x = i % GW; b = [Math.min(b[0], x), Math.min(b[1], y), Math.min(b[2], z), Math.max(b[3], x), Math.max(b[4], y), Math.max(b[5], z)]; }
  const w = b[3] - b[0] + 1, h = b[4] - b[1] + 1, d = b[5] - b[2] + 1, used = new Map([[0, 0], [1, 1]]), pal = ['void', 'air'], ids = new Uint16Array(w * h * d); let n = 0, solid = 0;
  for (let x = 0; x < w; x++) for (let z = 0; z < d; z++) for (let y = 0; y < h; y++) { const v = GA[((y + b[1]) * GD + z + b[2]) * GW + x + b[0]]; if (!used.has(v)) { used.set(v, pal.length); pal.push(PAL[v]); } ids[n++] = used.get(v); if (v > 1) solid++; }
  const rle = []; const vi = (v) => { while (v > 127) { rle.push(v & 127 | 128); v >>>= 7; } rle.push(v); };
  for (let i = 0; i < ids.length;) { let j = i; while (j < ids.length && ids[j] === ids[i]) j++; vi(ids[i]); vi(j - i); i = j; }
  const head = Buffer.from(JSON.stringify({ v: 1, id, min: [b[0] + GX0, b[1] + GY0, b[2] + GZ0], size: [w, h, d], palette: pal, meta: META })), len = Buffer.alloc(4); len.writeInt32BE(head.length);
  fs.mkdirSync(OUT, { recursive: true }); const gz = zlib.gzipSync(Buffer.concat([len, head, Buffer.from(rle)]), { level: 9 }); fs.writeFileSync(path.join(OUT, id + '.dj'), gz);
  return `${w}x${h}x${d}, ${solid} blocs, ${pal.length} etats, ${(gz.length / 1024).toFixed(0)} Ko`;
}
// raccords approches (murets, barrieres, vitres) pour le rendu local ; en jeu, Minecraft les calcule
function connect(o) {
  const { GA, PAL, GW, GD } = o, out = PAL.slice(), idx = new Map(), K = kinds(PAL), G2 = Uint16Array.from(GA), D = [['north', -GW], ['east', 1], ['south', GW], ['west', -1]];
  for (let i = 0; i < GA.length; i++) { const v = GA[i]; if (v < 2 || K[v] !== 3) continue; const n = nm(PAL[v]), wall = n.endsWith('_wall'); let s = [], c = 0, ns = 0, ew = 0; for (const [d, off] of D) { const u = GA[i + off]; const on = u > 1 && (K[u] === 3 ? (nm(PAL[u]).endsWith('_wall') === wall || n.includes('bars') || n.includes('pane') || nm(PAL[u]).includes('bars')) : K[u] === 1 && !/slab|stairs|leaves/.test(PAL[u])); if (on) { c++; (off === 1 || off === -1) ? ew++ : ns++; s.push(`${d}=${wall ? 'low' : 'true'}`); } } if (wall) s.push(`up=${!((ns === 2 && !ew) || (ew === 2 && !ns))}`); if (n.includes('gate')) continue; const k = s.length ? `${n}[${s.join()}]` : n; if (!idx.has(k)) { idx.set(k, out.length); out.push(k); } G2[i] = idx.get(k); }
  return [G2, out];
}
let bad = 0;
for (const id of ids) {
  const t0 = Date.now(), o = run(id), nl = lightUp(o), r = check(id, o); bad += r.err.length ? 1 : 0;
  console.log(`${id} : ${o.META.trials.length} epreuves (${o.META.trials.map(t => t.k).join(' ')}) ; ${r.err.length ? 'ERREURS' : write(id, o)} ; ${nl} lumieres ; ${Date.now() - t0} ms`);
  [...new Set(r.err)].slice(0, 14).forEach(e => console.log('   ✗ ' + e)); r.warn.forEach(e => console.log('   ! ' + e));
  if (rendu) { fs.mkdirSync(rendu, { recursive: true }); const [g, pal] = connect(o); fs.writeFileSync(path.join(rendu, id + '.ids'), Buffer.from(g.buffer)); fs.writeFileSync(path.join(rendu, id + '.json'), JSON.stringify({ dim: [o.GX0, o.GY0, o.GZ0, o.GW, o.GH, o.GD], ids: path.join(rendu, id + '.ids'), palette: pal })); fs.writeFileSync(path.join(rendu, id + '.meta.json'), JSON.stringify(o.META)); }
}
process.exit(bad ? 1 : 0);
