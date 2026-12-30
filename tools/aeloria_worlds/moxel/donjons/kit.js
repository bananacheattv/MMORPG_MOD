// Atelier de donjons Aeloria (a charger apres lib.js). Meme code dans Moxel (run_script) et en local (build.cjs) : aucun hasard de l'hote.
// Un donjon se dessine en trois temps : creuser les volumes (room / stairs / tube), habiller la coque (shell), poser decor et mecanismes.
// Repere : l'entree est vers z = 0, on avance vers +Z ; y = 0 est le sol du niveau principal, les pieds du joueur sont en y = 1.

// ------------------------------------------------------------------ grille de travail
const VOID = 0, AIR = 1;
let GX0, GY0, GZ0, GW, GH, GD, GA, GR, GF;          // bornes, blocs, region, drapeaux
let PAL = [], PIDX = {};
const REG = [null];                                  // region (salle) de chaque cellule creusee
const META = { rooms: [], trials: [], chests: [], seals: [], pits: [] };
let STYLE = { main: 'stone_bricks', stair: 'stone_brick' };       // palette courante (remplacee par chaque donjon)
const FL_RECESS = 1, FL_KEEP = 2, FL_OPEN = 4;
function pid(b) { let i = PIDX[b]; if (i === undefined) { i = PAL.length; PAL.push(b); PIDX[b] = i; } return i; }
pid('void'); pid('air');
function grid(x0, y0, z0, x1, y1, z1) {
  GX0 = x0; GY0 = y0; GZ0 = z0; GW = x1 - x0 + 1; GH = y1 - y0 + 1; GD = z1 - z0 + 1;
  GA = new Uint16Array(GW * GH * GD); GR = new Uint8Array(GW * GH * GD); GF = new Uint8Array(GW * GH * GD);
}
function gi(x, y, z) { return x < GX0 || y < GY0 || z < GZ0 || x >= GX0 + GW || y >= GY0 + GH || z >= GZ0 + GD ? -1 : ((y - GY0) * GD + (z - GZ0)) * GW + (x - GX0); }
function at(x, y, z) { const i = gi(x, y, z); return i < 0 ? VOID : GA[i]; }
function raw(x, y, z, b) { const i = gi(x, y, z); if (i >= 0) GA[i] = pid(b); }
// lib.js dessine par S/Gt : on les branche sur la grille (le repere tourne frame() continue de marcher).
function S(x, y, z, b) { const [a, c] = rxz(x, z); raw(a + RX + OX, y + OY, c + RZ + OZ, rotState(b)); }
function Gt(x, y, z) { const [a, c] = rxz(x, z); const v = at(a + RX + OX, y + OY, c + RZ + OZ); return v === VOID ? null : PAL[v]; }
function isAir(x, y, z) { return Gt(x, y, z) === 'air'; }
function free(x, y, z) { return at(x, y, z) === AIR; }
function solid(x, y, z) { return at(x, y, z) > AIR; }
const DIR4 = [[0, -1, 'north'], [1, 0, 'east'], [0, 1, 'south'], [-1, 0, 'west']];
function facing(dx, dz) { return Math.abs(dx) > Math.abs(dz) ? (dx > 0 ? 'east' : 'west') : (dz > 0 ? 'south' : 'north'); }
const VEC = { north: [0, -1], east: [1, 0], south: [0, 1], west: [-1, 0] };
const LEFT = { north: 'west', west: 'south', south: 'east', east: 'north' };

// ------------------------------------------------------------------ volumes
function dig(x, y, z, reg, fl) { const i = gi(x, y, z); if (i < 0) return; if (GA[i] === VOID) { GA[i] = AIR; GR[i] = reg; } if (fl) GF[i] |= fl; }
function footprint(r, dx, dz) {
  const e = 0.35;
  switch (r.shape) {
    case 'cyl': return dx * dx + dz * dz <= (r.r + e) * (r.r + e);
    case 'ell': return (dx * dx) / ((r.hx + e) * (r.hx + e)) + (dz * dz) / ((r.hz + e) * (r.hz + e)) <= 1;
    case 'oct': return Math.max(Math.abs(dx), Math.abs(dz)) <= r.r && Math.abs(dx) + Math.abs(dz) <= r.r * 1.42;
    case 'hex': return Math.abs(dz) <= r.r * 0.88 && Math.abs(dx) + Math.abs(dz) * 0.577 <= r.r;
    case 'cross': return (Math.abs(dx) <= r.arm && Math.abs(dz) <= r.hz) || (Math.abs(dz) <= r.arm && Math.abs(dx) <= r.hx);
    case 'cave': {
      const a = Math.atan2(dz, dx), n = 0.82 + 0.3 * vnoise(Math.cos(a) * 9 + r.x, Math.sin(a) * 9 + r.z, 4.5, 17);
      return (dx * dx) / (r.hx * r.hx * n * n) + (dz * dz) / (r.hz * r.hz * n * n) <= 1;
    }
    default: return Math.abs(dx) <= r.hx && Math.abs(dz) <= r.hz;
  }
}
// Hauteur libre (nombre de blocs d'air) au-dessus du sol en (dx, dz).
function clearH(r, dx, dz) {
  const hx = r.hx + 0.5, hz = r.hz + 0.5, R = r.rise || 0;
  const arc = (t) => Math.sqrt(Math.max(0, 1 - t * t));
  switch (r.roof) {
    case 'dome': return r.h + Math.round(R * arc(Math.min(1, Math.hypot(dx / hx, dz / hz))));
    case 'barrelz': return r.h + Math.round(R * arc(dx / hx));
    case 'barrelx': return r.h + Math.round(R * arc(dz / hz));
    case 'point': { const t = r.axis === 'x' ? Math.abs(dz) / hz : Math.abs(dx) / hx; return r.h + Math.round(R * (1 - Math.pow(t, 1.6))); }
    case 'groin': return r.h + Math.round(R * Math.max(arc(dx / hx), arc(dz / hz)));
    case 'gable': { const t = r.axis === 'x' ? Math.abs(dz) / hz : Math.abs(dx) / hx; return r.h + Math.round(R * (1 - t)); }
    case 'nave': { const t = Math.abs(r.axis === 'x' ? dz : dx), w = r.nave; return t <= w ? r.h + Math.round(R * (0.35 + 0.65 * (1 - Math.pow(t / (w + 0.5), 1.7)))) : r.h - 3; }
    case 'step': { const t = Math.max(Math.abs(dx) / hx, Math.abs(dz) / hz); return r.h + Math.floor(R * (1 - t) * 0.999); }
    case 'cave': { const d = Math.hypot(dx / hx, dz / hz); return Math.max(3, r.h + Math.round(R * (1 - d * d)) + Math.round(3.4 * (vnoise(dx + r.x, dz + r.z, 4, 23) - 0.5) + 2.2 * (vnoise(dx, dz, 2, 29) - 0.5))); }
    default: return r.h;
  }
}
/**
 * room({ id, name, x, y, z, shape, hx, hz | r, h, roof, rise, style, kind })
* open : ilot sans murs ni plafond ; sky : murs sans plafond (jardin, cour).
 * kind : entree, nef (carrefour), salle, couloir, boss, tresor, secret (sert a la carte du donjon). Renvoie la salle.
 */
function room(o) {
  if (o.sky) o.open = true;
  const r = Object.assign({ y: 0, shape: 'box', h: 8, roof: 'flat', rise: 0, kind: 'salle', style: STYLE }, o);
  if (r.r) { r.hx = r.hx || r.r; r.hz = r.hz || r.r; }
  r.style = Object.assign({}, STYLE, o.style || {});
  r.n = REG.length; REG.push(r);
  for (let dx = -Math.ceil(r.hx * 1.2) - 1; dx <= Math.ceil(r.hx * 1.2) + 1; dx++) for (let dz = -Math.ceil(r.hz * 1.2) - 1; dz <= Math.ceil(r.hz * 1.2) + 1; dz++) {
    if (!footprint(r, dx, dz)) continue;
    const top = clearH(r, dx, dz);
    for (let y = 1; y <= top; y++) dig(r.x + dx, r.y + y, r.z + dz, r.n, r.sky ? 8 : r.open ? FL_OPEN : 0);
  }
  if (o.name) META.rooms.push({ n: o.name, k: r.kind, b: [r.x - r.hx, r.y, r.z - r.hz, r.x + r.hx, r.y + r.h + r.rise, r.z + r.hz] });
  return r;
}
/** Couloir droit de (x1, z1) a (x2, z2), meme altitude : une petite salle voutee, habillee comme les autres. */
function hall(x1, z1, x2, z2, y, o) {
  o = o || {};
  const along = x1 === x2 ? 'z' : 'x', hw = o.hw === undefined ? 2 : o.hw;
  const cx = (x1 + x2) / 2, cz = (z1 + z2) / 2, L = Math.abs(along === 'z' ? z2 - z1 : x2 - x1) / 2;
  // centre entier : on allonge d'une demi-case si besoin (deborde dans la salle voisine, sans effet)
  const c = Math.floor(along === 'z' ? cz : cx), half = Math.ceil(L) + 1;
  const base = along === 'z' ? { x: x1, z: c, hx: hw, hz: half, roof: 'barrelz' } : { x: c, z: z1, hz: hw, hx: half, roof: 'barrelx' };
  return room(Object.assign({ y: y || 0, h: 4, rise: 2, kind: 'couloir', hallway: along }, base, o));
}
/** Escalier droit : part de (x, y, z) dans la direction d, monte (n > 0) ou descend (n < 0) de |n| marches. */
function stairs(x, y, z, d, n, o) {
  o = Object.assign({ hw: 2, h: 6, style: STYLE }, o || {});
  const [vx, vz] = VEC[d], up = n > 0, cnt = Math.abs(n), sx = vz !== 0 ? 1 : 0, sz = vx !== 0 ? 1 : 0;
  const r = { n: REG.length, x, y, z, hx: 3, hz: 3, h: o.h, shape: 'stairs', style: Object.assign({}, STYLE, o.style || {}), kind: 'couloir', noDress: true, roof: 'flat' };
  REG.push(r);
  const steps = [];
  for (let k = 0; k < cnt; k++) {
    const fy = up ? y + k + 1 : y - k, px = x + vx * k, pz = z + vz * k;        // fy : altitude du bloc-marche
    for (let w = -o.hw; w <= o.hw; w++) for (let q = 1; q <= o.h + (Math.abs(w) === o.hw ? -1 : 0); q++) dig(px + sx * w, fy + q, pz + sz * w, r.n);
    steps.push([px, fy, pz]);
  }
  r.after = () => {
    for (const [px, fy, pz] of steps) for (let w = -o.hw; w <= o.hw; w++) {
      const m = Math.abs(w) === o.hw ? null : (o.stair || r.style.stair);
      if (m) S(px + sx * w, fy, pz + sz * w, st(m, up ? d : OPP[d])); else P(px + sx * w, fy, pz + sz * w, r.style.base || r.style.main);
      P(px + sx * w, fy - 1, pz + sz * w, r.style.main);
    }
  };
  return { x: x + vx * cnt, y: y + n, z: z + vz * cnt };
}
/** Fosse creusee sous le sol : rectangle [x1..x2] x [z1..z2], fond a y = bottom, rempli de `fill` sur `deep` blocs. */
function pit(x1, z1, x2, z2, floorY, bottom, fill, deep, o) {
  const r = { n: REG.length, x: (x1 + x2) >> 1, y: bottom, z: (z1 + z2) >> 1, hx: 1, hz: 1, h: 4, shape: 'pit', style: Object.assign({}, STYLE, (o && o.style) || {}), kind: 'fosse', noDress: true, roof: 'flat' };
  REG.push(r);
  for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++) for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) {
    if (o && o.where && !o.where(x, z)) continue;
    for (let y = bottom + 1; y <= floorY; y++) { dig(x, y, z, r.n); }
  }
  // emprise du vide (bandes en z, une par colonne x si le contour est libre) : en jeu, qui y tombe est ramene au bord
  if (!(o && o.where)) META.pits.push([Math.min(x1, x2), Math.min(z1, z2), Math.max(x1, x2), Math.max(z1, z2), floorY, bottom]);
  else for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++) for (let z = Math.min(z1, z2), a = null; z <= Math.max(z1, z2) + 1; z++) {
    const in_ = z <= Math.max(z1, z2) && o.where(x, z);
    if (in_ && a === null) a = z;
    if (!in_ && a !== null) { META.pits.push([x, a, x, z - 1, floorY, bottom]); a = null; }
  }
  r.after = () => {
    for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++) for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) {
      if (o && o.where && !o.where(x, z)) continue;
      for (let y = bottom + 1; y <= bottom + (deep || 1); y++) if (fill && free(x, y, z)) P(x, y, z, fill);
    }
  };
  return r;
}
function digBox(x1, y1, z1, x2, y2, z2, r) { for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++) for (let y = Math.min(y1, y2); y <= Math.max(y1, y2); y++) for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) dig(x, y, z, r ? r.n : 1); }

/** Galerie naturelle le long d'une ligne brisee [[x, y, z], ...] : largeur et voute irregulieres, pentes marchables (une marche a la fois). */
function tunnel(pts, w, h, o) {
  const r = Object.assign({ n: REG.length, x: pts[0][0], y: pts[0][1], z: pts[0][2], hx: 3, hz: 3, h: h || 5, shape: 'tunnel', kind: 'couloir', noDress: true, roof: 'flat' }, o || {});
  r.style = Object.assign({}, STYLE, (o && o.style) || {}); REG.push(r);
  for (let i = 0; i + 1 < pts.length; i++) {
    const [a, b] = [pts[i], pts[i + 1]], L = Math.max(1, Math.hypot(b[0] - a[0], b[2] - a[2])), n = Math.ceil(L * 2);
    for (let k = 0; k <= n; k++) {
      const t = k / n, x = a[0] + (b[0] - a[0]) * t, z = a[2] + (b[2] - a[2]) * t, y = Math.round(a[1] + (b[1] - a[1]) * t), W2 = w * (0.85 + 0.4 * vnoise(x, z, 5, 31)), H2 = (h || 5) * (0.85 + 0.45 * vnoise(x, z, 4, 32));
      for (let dx = -Math.ceil(W2); dx <= W2; dx++) for (let dz = -Math.ceil(W2); dz <= W2; dz++) { const d = Math.hypot(dx, dz) / (W2 + 0.3); if (d > 1) continue; const top = Math.max(3, Math.round(H2 * Math.sqrt(1 - d * d * 0.75))); for (let q = 1; q <= top; q++) dig(Math.round(x) + dx, y + q, Math.round(z) + dz, r.n); }
    }
  }
  return r;
}

// ------------------------------------------------------------------ pourtour d'une salle : cellules d'air au pied d'un mur
function perimeter(r) {
  const out = [], y = r.y + 1;
  for (let dx = -r.hx - 1; dx <= r.hx + 1; dx++) for (let dz = -r.hz - 1; dz <= r.hz + 1; dz++) {
    if (!footprint(r, dx, dz)) continue;
    const x = r.x + dx, z = r.z + dz;
    for (const [vx, vz, f] of DIR4) {
      if (footprint(r, dx + vx, dz + vz)) continue;
      // bouts ouverts d'un couloir : la cellule voisine est creusee
      const open = at(x + vx, y, z + vz) !== VOID && at(x + vx, y + 1, z + vz) !== VOID;
      const round = r.shape === 'cyl' || r.shape === 'ell' || r.shape === 'oct' || r.shape === 'hex';
      const u = round ? Math.atan2(dz, dx) : (vx !== 0 ? dz : dx);
      out.push({ x, z, vx, vz, f, u, round, open });
    }
  }
  return out;
}
function pilaster(r, p) {
  const s = r.style;
  if (p.round) {
    const n = r.pilasters || Math.max(6, Math.round(2 * Math.PI * Math.min(r.hx, r.hz) / (s.step || 5))), k = 2 * Math.PI / n, ph = r.phase === undefined ? k / 2 : r.phase;
    let q = ((p.u - ph) % k + k) % k; if (q > k / 2) q -= k;
    return Math.abs(q) * Math.min(r.hx, r.hz) < 0.75;
  }
  const step = r.step || s.step || 5, half = p.vx !== 0 ? r.hz : r.hx;
  if (Math.abs(p.u) === half) return true;
  return Math.abs(p.u) % step === (r.phase === undefined ? Math.floor(step / 2) + (step % 2) : r.phase);
}
// Creuse les niches entre pilastres (avant la coque).
function recess(r) {
  const s = r.style;
  if (r.noDress || s.recess === false || r.shape === 'cave' || r.open) return;
  const per = perimeter(r), key = {};
  for (const p of per) { p.pil = p.open || pilaster(r, p); key[p.x + ',' + p.z + p.f] = p; }
  // jambages : pas de niche contre une ouverture
  for (const p of per) if (p.open) for (const q of per) if (Math.abs(q.x - p.x) + Math.abs(q.z - p.z) <= 1) q.pil = true;
  r.per = per;
  const lo = s.sill === undefined ? 1 : s.sill, hi = Math.min(r.h - 1, s.recessTop || r.h - 1);
  for (const p of per) {
    if (p.pil) continue;
    const side = per.some(q => q.pil && q.f === p.f && Math.abs(q.x - p.x) + Math.abs(q.z - p.z) === 1);
    p.side = side; p.top = r.y + hi - (side ? 1 : 0); p.low = r.y + 1 + lo;
    const wx = p.x + p.vx, wz = p.z + p.vz;
    // la cellule derriere la niche doit etre pleine
    if (at(wx + p.vx, r.y + 2, wz + p.vz) !== VOID) { p.pil = true; continue; }
    for (let y = p.low; y <= p.top; y++) dig(wx, y, wz, r.n, FL_RECESS);
  }
}

// ------------------------------------------------------------------ coque
function shell() {
  for (const r of REG) if (r) recess(r);
  const N = GA.length, todo = [];
  const sy = GD * GW, sz = GW;
  for (let i = 0; i < N; i++) {
    if (GA[i] !== AIR) continue;
    const y = Math.floor(i / sy) + GY0, z = Math.floor((i % sy) / sz) + GZ0, x = (i % sz) + GX0;
    const open = GF[i] & FL_OPEN;
    for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) {
      if (open && dy >= 0 || dy === 1 && GF[i] & 8) continue;
      const j = gi(x + dx, y + dy, z + dz);
      if (j < 0 || GA[j] !== VOID) continue;
      const kind = dx === 0 && dz === 0 ? (dy < 0 ? 3 : 1) : dy === 0 && (dx === 0 || dz === 0) ? 2 : 0;       // 3 sol, 2 mur, 1 plafond, 0 arete
      const cur = GF[j] >> 4;
      if (cur === 0) todo.push(j);
      if (cur < kind + 1) { GF[j] = (GF[j] & 15) | ((kind + 1) << 4); GR[j] = GR[i]; }
      if (kind === 2 && (GF[i] & FL_RECESS)) GF[j] |= FL_RECESS;
    }
  }
  for (const j of todo) {
    const y = Math.floor(j / sy) + GY0, z = Math.floor((j % sy) / sz) + GZ0, x = (j % sz) + GX0;
    const r = REG[GR[j]], s = r.style, k = (GF[j] >> 4) - 1, v = y - r.y;
    let m;
    if (k === 3) m = v > 0 && s.sillMat ? s.sillMat : floorMat(r, x, y, z);
    else if (k === 1) m = s.ceil || s.main;
    else if (k === 2) m = GF[j] & FL_RECESS ? (s.panel || s.main) : v === 1 ? (s.base || s.main) : v === (s.bandY || -1) || v === r.h ? (s.band || s.main) : s.main;
    else m = s.main;
    raw(x, y, z, R(typeof m === 'function' ? m(x, y, z, r, v) : m, x, y, z));
  }
  for (const r of REG) if (r && r.after) r.after();
  for (const r of REG) if (r) dress(r);
}
function floorMat(r, x, y, z) {
  const s = r.style, f = r.floor || s.floor;
  return typeof f === 'function' ? f(x - r.x, z - r.z, r, x, z) : f || s.main;
}
/** Epaissit le sol d'une salle (arene : le terrain des boss creuse sur quatre blocs). */
function thicken(r, n, m) {
  for (let dx = -r.hx; dx <= r.hx; dx++) for (let dz = -r.hz; dz <= r.hz; dz++) if (footprint(r, dx, dz)) for (let y = 1; y <= n; y++) if (at(r.x + dx, r.y - y, r.z + dz) === VOID) P(r.x + dx, r.y - y, r.z + dz, m || r.style.main);
}
// Soubassements, chapiteaux, corniches, arcs des niches, nervures.
function dress(r) {
  const s = r.style;
  if (r.noDress || r.open) return;
  if (r.shape === 'cave') { if (s.cave) s.cave(r); return; }
  const per = r.per || perimeter(r), sb = s.stair, topY = r.y + r.h;
  for (const p of per) {
    if (p.open) continue;
    const pil = p.pil === undefined ? pilaster(r, p) : p.pil, { x, z, f } = p;
    if (sb && s.cornice !== false && free(x, topY, z) && !free(x + p.vx, topY, z + p.vz)) S(x, topY, z, st(s.corniceStair || sb, f, 'top'));
    if (pil && sb) {
      const sm = s.pilStair || sb;
      if (s.plinth !== false && free(x, r.y + 1, z)) S(x, r.y + 1, z, st(sm, f));
      if (s.capital !== false && free(x, topY - 1, z)) S(x, topY - 1, z, st(sm, f, 'top'));
      if (s.pil) for (let y = r.y + 2; y < topY; y++) if (solid(x + p.vx, y, z + p.vz)) P(x + p.vx, y, z + p.vz, s.pil);
      if (s.sconce && r.h >= 5 && !p.nosc) s.sconce(x, r.y + Math.min(4, r.h - 2), z, f, p, r);
    } else if (p.low !== undefined) {
      const wx = x + p.vx, wz = z + p.vz;
      if (sb && p.side && free(wx, p.top + 1, wz) === false) {
        // demi-arc : escalier retourne dans l'angle, adosse au pilastre
        const q = per.find(k => k.pil && k.f === f && Math.abs(k.x - x) + Math.abs(k.z - z) === 1);
        if (q) S(wx, p.top, wz, st(s.archStair || sb, facing(q.x - x, q.z - z), 'top'));
      }
      if (s.niche && !p.side) s.niche(wx, p.low, wz, f, p, r);
    }
  }
  if (s.rib && r.roof !== 'flat' && r.roof !== 'cave') {
    const step = r.step || s.step || 5, ph = r.phase === undefined ? Math.floor(step / 2) + (step % 2) : r.phase;
    for (let dx = -r.hx; dx <= r.hx; dx++) for (let dz = -r.hz; dz <= r.hz; dz++) {
      if (!footprint(r, dx, dz)) continue;
      let on;
      if (r.shape !== 'box') { const p = { round: true, u: Math.atan2(dz, dx) }; on = Math.hypot(dx, dz) > 1.6 && pilaster(r, p) && Math.hypot(dx, dz) <= Math.min(r.hx, r.hz); if (!on && Math.hypot(dx, dz) > 3) { const n = r.pilasters || Math.max(6, Math.round(2 * Math.PI * Math.min(r.hx, r.hz) / step)), k = 2 * Math.PI / n; let q = ((p.u - (r.phase === undefined ? k / 2 : r.phase)) % k + k) % k; if (q > k / 2) q -= k; on = Math.abs(q) * Math.hypot(dx, dz) < 0.6; } }
      else on = (r.roof === 'barrelx' || (r.axis === 'x' && r.roof !== 'groin')) ? Math.abs(dx) % step === ph : r.roof === 'groin' ? Math.abs(Math.abs(dx) / r.hx - Math.abs(dz) / r.hz) < 0.6 / Math.min(r.hx, r.hz) : Math.abs(dz) % step === ph;
      if (!on) continue;
      let y = r.y + clearH(r, dx, dz);
      if (y <= topY) continue;
      if (free(r.x + dx, y, r.z + dz) && solid(r.x + dx, y + 1, r.z + dz)) P(r.x + dx, y, r.z + dz, s.rib);
      // montee raide : on comble les marches de l'arc
      for (let q = y - 1; q > topY && q > y - 5; q--) if (free(r.x + dx, q, r.z + dz) && DIR4.some(([a, b]) => at(r.x + dx + a, q, r.z + dz + b) > AIR && !footprint(r, dx + a, dz + b))) P(r.x + dx, q, r.z + dz, s.rib); else break;
    }
  }
  if (s.beam && r.roof === 'flat') {
    const step = r.step || s.step || 5, ax = r.hx >= r.hz ? 'x' : 'z';
    for (let dx = -r.hx; dx <= r.hx; dx++) for (let dz = -r.hz; dz <= r.hz; dz++) if (footprint(r, dx, dz) && Math.abs(ax === 'x' ? dx : dz) % step === 0 && free(r.x + dx, topY, r.z + dz)) S(r.x + dx, topY, r.z + dz, typeof s.beam === 'function' ? s.beam(ax === 'x' ? 'z' : 'x') : s.beam);
  }
}

// ------------------------------------------------------------------ sols (fonctions (dx, dz, salle, x, z) -> materiau)
function edgeDist(r, dx, dz) { let k = 0; while (k < 8) { k++; if (!footprint(r, dx + k, dz) || !footprint(r, dx - k, dz) || !footprint(r, dx, dz + k) || !footprint(r, dx, dz - k)) return k; } return 9; }
function flTiles(a, b, edge, n) { n = n || 1; return (dx, dz, r) => edge && edgeDist(r, dx, dz) === 2 ? edge : ((Math.floor((dx + 600) / n) + Math.floor((dz + 600) / n)) % 2 ? a : b); }
function flRings(list, edge, w) { w = w || 3; return (dx, dz, r) => { const d = Math.hypot(dx, dz); if (edge && edgeDist(r, dx, dz) <= 1) return edge; return list[Math.floor(d / w) % list.length]; }; }
function flRunner(run, trim, rest, hw) { hw = hw === undefined ? 1 : hw; return (dx, dz, r) => { const t = Math.abs(r.hallway === 'x' || r.axis === 'x' ? dz : dx); return t <= hw ? run : t === hw + 1 ? trim : typeof rest === 'function' ? rest(dx, dz, r) : rest; }; }
function flStar(a, b, c, n, rad) { return (dx, dz, r) => { const d = Math.hypot(dx, dz), t = Math.atan2(dz, dx); if (d > rad + 1.5) return typeof c === 'function' ? c(dx, dz, r) : c; if (d > rad) return b; const k = Math.PI * 2 / n; let q = Math.abs(((t % k) + k) % k - k / 2) / (k / 2); return d < rad * (0.38 + 0.62 * q * q) ? a : b; }; }

// ------------------------------------------------------------------ mecanismes : herses et epreuves
const abs6 = (b) => b;
/**
 * Cloison avec arche fermee par une herse. (x, y, z) = centre du sol du passage ; axis = axe du mur ('x' : on passe selon z).
 * Renvoie la boite de la herse [x0,y0,z0,x1,y1,z1], a donner a l'epreuve qui l'ouvre.
 */
function gate(x, y, z, axis, o) {
  o = Object.assign({ w: 3, h: 4, block: STYLE.gate || 'iron_bars', frame: STYLE.frame || STYLE.base || STYLE.main, reach: 12 }, o || {});
  const ax = axis === 'x', hw = (o.w - 1) / 2, sb = o.stair || STYLE.stair;
  const cell = (u, v) => ax ? [x + u, y + v, z] : [x, y + v, z + u];
  // tout ce qui est libre dans le plan du passage devient cloison (parcours de proche en proche)
  const seen = {}, q = [[0, 1]], all = [];
  while (q.length) {
    const [u, v] = q.pop(), k = u + ',' + v;
    if (seen[k] || Math.abs(u) > o.reach || v < 1 || v > 24) continue; seen[k] = 1;
    const c = cell(u, v); if (!free(...c)) continue;
    all.push([u, v]); q.push([u + 1, v], [u - 1, v], [u, v + 1], [u, v - 1]);
  }
  for (const [u, v] of all) {
    const arch = o.h - (Math.abs(u) === hw && o.w > 1 ? 1 : 0);
    if (Math.abs(u) <= hw && v <= arch) S(...cell(u, v), o.block);
    else P(...cell(u, v), o.frame);
  }
  // encadrement en relief des deux cotes
  if (o.trim !== false && sb) for (const side of [-1, 1]) for (const [u, v] of all) {
    const a = Math.abs(u), arch = o.h - (a === hw && o.w > 1 ? 1 : 0), c = cell(u, v);
    const [px, py, pz] = ax ? [c[0], c[1], z + side] : [x + side, c[1], c[2]];
    if (!free(px, py, pz)) continue;
    const inw = ax ? (u > 0 ? 'west' : 'east') : (u > 0 ? 'north' : 'south');
    if (a === hw + 1 && v <= o.h - 1) { if (v === 1) S(px, py, pz, st(sb, ax ? (side > 0 ? 'north' : 'south') : (side > 0 ? 'west' : 'east'))); else P(px, py, pz, o.pillar || STYLE.pil || o.frame); }
    else if (a === hw + 1 && v === o.h) S(px, py, pz, st(sb, inw, 'top'));
    else if (a <= hw + 1 && v === o.h + 1) S(px, py, pz, u === 0 && o.key ? o.key : st(sb, ax ? (side > 0 ? 'north' : 'south') : (side > 0 ? 'west' : 'east'), 'top'));
  }
  const p0 = cell(-hw, 1), p1 = cell(hw, o.h);
  const box = [Math.min(p0[0], p1[0]), y + 1, Math.min(p0[2], p1[2]), Math.max(p0[0], p1[0]), y + o.h, Math.max(p0[2], p1[2])];
  GATES.push({ box, block: o.block });
  return { box, block: o.block };
}
const GATES = [];
/** Enregistre une epreuve : kind, titre, consigne, boite de la salle, herse, centre, dalles, etats, reglages propres (x). */
function trial(k, o) {
  const t = { k, t: o.title || '', h: o.hint || '', d: o.diff || 0, b: o.box, p: o.at, x: o.x || {} };
  if (o.gate) { t.g = o.gate.box; t.gb = o.gate.block; }
  if (o.pads) t.pads = o.pads; if (o.states) t.s = o.states; if (o.size) t.sz = o.size; if (o.optional) t.o = 1;
  META.trials.push(t);
  return t;
}
function boxOf(r, up) { return [r.x - r.hx, r.y - 1, r.z - r.hz, r.x + r.hx, r.y + (up || r.h + 4), r.z + r.hz]; }
function chest(x, y, z, face, tier) { META.chests.push([x, y, z, face || 'south', tier || 0]); S(x, y, z, 'mmorpg:coffre_donjon'); }
/** Lampes de la grande porte : une par epreuve obligatoire. */
function seal(x, y, z) { META.seals.push([x, y, z]); }
function floorPads(x, y, z, nx, nz, pitch, size) {      // coin bas de chaque dalle, rangees en z puis x
  const out = []; for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) out.push([x + i * pitch, y, z + j * pitch]); return out;
}
function fillPad(p, sz, m) { for (let a = 0; a < sz[0]; a++) for (let b = 0; b < sz[1]; b++) for (let c = 0; c < sz[2]; c++) S(p[0] + a, p[1] + b, p[2] + c, m); }

// -- Reflexion
/** Dalles inversees : toucher une dalle la retourne avec ses voisines ; tout allumer. Grille n x n de dalles 2x2 au sol, centree. */
function eLumieres(r, g, o) {
  o = Object.assign({ n: 3, off: 'gray_concrete', on: 'sea_lantern', rim: 'polished_blackstone', dx: 0, dz: 0 }, o || {});
  const w = o.n * 3 - 1, x0 = r.x + o.dx - (w >> 1), z0 = r.z + o.dz - (w >> 1), pads = floorPads(x0, r.y, z0, o.n, o.n, 3);
  F(x0 - 1, r.y, z0 - 1, x0 + w, r.y, z0 + w, o.rim);
  for (const p of pads) fillPad(p, [2, 1, 2], o.off);
  return trial('lumieres', { title: o.title || 'DALLES INVERSÉES', hint: 'Toucher une dalle la retourne avec ses voisines : allumez-les toutes', diff: o.diff, box: boxOf(r), gate: g, at: [r.x + o.dx, r.y + 1, r.z + o.dz], pads, size: [2, 1, 2], states: [o.off, o.on], x: { n: o.n, presses: 2 + o.n + (o.diff || 0) } });
}
/** Vitrail : le modele est affiche sur un mur, on reproduit ses couleurs sur l'autre. a / b = coins bas-gauche {x,y,z}, along 'x' ou 'z'. */
function eVitrail(r, g, a, b, o) {
  o = Object.assign({ w: 3, h: 3, cell: 2, colors: ['red', 'blue', 'yellow'].map(c => c + '_concrete'), rim: 'polished_blackstone' }, o || {});
  const pads = [], model = [], frameIt = (c) => { const L = o.w * o.cell, H = o.h * o.cell; for (let i = -1; i <= L; i++) for (let j = -1; j <= H; j++) if (i < 0 || j < 0 || i === L || j === H) P(c.along === 'x' ? c.x + i : c.x, c.y + j, c.along === 'x' ? c.z : c.z + i, o.rim); };
  const sz = (c) => c.along === 'x' ? [o.cell, o.cell, 1] : [1, o.cell, o.cell];
  frameIt(a); frameIt(b);
  for (let j = 0; j < o.h; j++) for (let i = 0; i < o.w; i++) {
    const q = (c) => c.along === 'x' ? [c.x + i * o.cell, c.y + j * o.cell, c.z] : [c.x, c.y + j * o.cell, c.z + i * o.cell];
    pads.push(q(b)); model.push(q(a)); fillPad(q(b), sz(b), o.colors[0]); fillPad(q(a), sz(a), o.colors[0]);
  }
  return trial('vitrail', { title: o.title || 'LE VITRAIL PERDU', hint: 'Reproduisez les couleurs du modèle : touchez un carreau pour changer sa teinte', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads, size: sz(b), states: o.colors, x: { model, msz: sz(a) } });
}
/**
 * Rayons : un faisceau part de l'emetteur ; chaque statue le renvoie dans la direction de son regard (toucher = quart de tour).
 * map : lignes de texte vues du dessus (z croissant). '.' libre, '#' bloc, 'E>' ... : E + sens, 'O' statue, '*' cristal.
 */
function eRayons(r, g, x0, y, z0, map, o) {
  o = Object.assign({ cell: 2, statue: 'observer', stand: 'chiseled_stone_bricks', wall: 'stone_bricks', off: 'gray_stained_glass', on: 'sea_lantern', emit: 'beacon', color: 0xFFE9A0 }, o || {});
  const pads = [], goals = [], walls = []; let src = null, dir = 1; const D = { '^': 0, '>': 1, 'v': 2, '<': 3 };
  map.forEach((line, j) => [...line].forEach((c, i) => {
    const x = x0 + i * o.cell, z = z0 + j * o.cell;
    if (c === 'O') { pads.push([x, y + 1, z]); P(x, y, z, o.stand); S(x, y + 1, z, o.statue + '[facing=north]'); }
    else if (c === '*') { goals.push([x, y + 1, z]); P(x, y, z, o.stand); S(x, y + 1, z, o.off); }
    else if (c === '#') { walls.push([i, j]); P(x, y, z, o.wall); P(x, y + 1, z, o.wall); if (free(x, y + 2, z)) S(x, y + 2, z, sl(o.wallSlab || STYLE.stair)); }
    else if (c in D) { src = [i, j]; dir = D[c]; P(x, y, z, o.stand); S(x, y + 1, z, o.emit); }
  }));
  return trial('rayons', { title: o.title || 'LE CHEMIN DE LUMIÈRE', hint: 'Tournez les statues pour guider le rayon jusqu\'à chaque cristal', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads, states: [o.off, o.on], x: { map, cell: o.cell, ox: x0, oy: y + 1, oz: z0, src, dir, goals, statue: o.statue, color: o.color } });
}
/**
 * Caisses : on pousse les blocs sur les dalles. map : '#' mur, '.' sol, '$' caisse, 'o' but, '*' caisse deja sur un but. slide = la caisse glisse.
 */
function eCaisses(r, g, x0, y, z0, map, o) {
  o = Object.assign({ crate: 'chiseled_stone_bricks', goal: 'gold_block', wall: 'stone_bricks', slab: 'smooth_stone', slide: 0 }, o || {});
  const crates = [], goals = [];
  map.forEach((line, j) => [...line].forEach((c, i) => {
    const x = x0 + i, z = z0 + j;
    if (c === '#') { P(x, y + 1, z, o.wall); if (free(x, y + 2, z) && o.cap !== false) S(x, y + 2, z, sl(o.wallSlab || STYLE.stair)); }
    else P(x, y, z, o.slab);
    if (c === 'o' || c === '*') { goals.push([i, j]); S(x, y, z, o.goal); }
    if (c === '$' || c === '*') { crates.push([i, j]); S(x, y + 1, z, o.crate); }
  }));
  const rs = o.reset; S(rs[0], rs[1], rs[2], o.resetBlock || 'redstone_block');
  return trial('caisses', { title: o.title || (o.slide ? 'LES STATUES DE GLACE' : 'LES BLOCS SACRÉS'), hint: (o.slide ? 'Poussez les blocs : ils glissent jusqu\'au premier obstacle' : 'Frappez un bloc pour le pousser devant vous') + '. Bloc rouge : recommencer', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: [rs], states: [o.crate, o.goal], x: { map, ox: x0, oy: y + 1, oz: z0, crates, goals, slide: o.slide } });
}
/** Dalles a fouler une seule fois (chemin hamiltonien). map : 'S' depart, '.' dalle, ' ' ou '#' trou / bloc. cell = largeur d'une dalle. */
function eDalles(r, g, x0, y, z0, map, o) {
  o = Object.assign({ off: 'light_gray_concrete', on: 'lime_concrete', rim: 'polished_blackstone', cell: 2 }, o || {});
  const pads = [], grid_ = []; let start = 0;
  map.forEach((line, j) => [...line].forEach((c, i) => {
    const p = [x0 + i * o.cell, y, z0 + j * o.cell];
    if (c === '.' || c === 'S') { if (c === 'S') start = pads.length; pads.push(p); grid_.push([i, j]); fillPad(p, [o.cell, 1, o.cell], c === 'S' ? o.startBlock || o.on : o.off); }
    else if (o.hole) fillPad(p, [o.cell, 1, o.cell], o.hole);
    else for (let a = 0; a < o.cell; a++) for (let b = 0; b < o.cell; b++) { P(p[0] + a, y, p[2] + b, o.rim); P(p[0] + a, y + 1, p[2] + b, o.block || o.rim); }
  }));
  return trial('dalles', { title: o.title || 'LE PAS UNIQUE', hint: 'Partez de la dalle allumée et foulez chaque dalle une seule fois', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads, size: [o.cell, 1, o.cell], states: [o.off, o.on], x: { grid: grid_, start } });
}
/** Sentier invisible : grille de dalles au-dessus du vide ; le lutrin montre le chemin quelques secondes. Traversee selon +z. */
function eSentier(r, g, x0, y, z0, nx, nz, lectern, start, o) {
  o = Object.assign({ tile: 'smooth_stone', lit: 'sea_lantern', cell: 2 }, o || {});
  const pads = floorPads(x0, y, z0, nx, nz, o.cell);
  for (const p of pads) fillPad(p, [o.cell, 1, o.cell], o.tile);
  S(lectern[0], lectern[1], lectern[2], `lectern[facing=${o.face || 'north'}]`);
  return trial('sentier', { title: o.title || 'LE SENTIER OUBLIÉ', hint: 'Touchez le lutrin : le chemin sûr s\'éclaire un instant, le reste s\'effondre', diff: o.diff, box: boxOf(r), gate: g, at: start, pads, size: [o.cell, 1, o.cell], states: [o.tile, o.lit], x: { nx, nz, lectern, fall: y - 3, back: o.back ? 1 : 0 } });
}
/** Paires : retrouver les symboles identiques. cells = positions des carreaux (nombre pair). */
function ePaires(r, g, cells, o) {
  o = Object.assign({ hidden: 'black_glazed_terracotta', symbols: ['gold_block', 'emerald_block', 'lapis_block', 'redstone_block', 'diamond_block', 'amethyst_block', 'copper_block', 'quartz_block'], size: [1, 1, 1] }, o || {});
  for (const p of cells) fillPad(p, o.size, o.hidden);
  return trial('paires', { title: o.title || 'LES PIERRES JUMELLES', hint: 'Retournez les pierres deux par deux et retrouvez chaque paire', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: cells, size: o.size, states: [o.hidden].concat(o.symbols.slice(0, cells.length / 2)) });
}
/** Trois statues parlent, une regle de verite, une seule niche est la bonne. talk / pick : trois positions. */
function eMenteurs(r, g, talk, pick, o) {
  o = Object.assign({ eye: 'lapis_block', hatch: 'chiseled_deepslate', ok: 'gold_block', spawn: [] }, o || {});
  talk.forEach(p => S(...p, o.eye)); pick.forEach(p => S(...p, o.hatch));
  return trial('menteurs', { title: o.title || 'LES TROIS GARDIENS', hint: 'Écoutez les trois statues (touchez leur cœur), puis touchez le sceau de celle qui garde le passage', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: talk.concat(pick), states: [o.hatch, o.ok], x: { spawn: o.spawn } });
}
/** Sphinx : trois devinettes, quatre dalles de reponse. speak = bloc a toucher pour entendre la question. */
function eSphinx(r, g, speak, answers, o) {
  o = Object.assign({ colors: ['red_concrete', 'blue_concrete', 'lime_concrete', 'yellow_concrete'], heart: 'gold_block', spawn: [], size: [1, 1, 1] }, o || {});
  S(...speak, o.heart); answers.forEach((p, i) => fillPad(p, o.size, o.colors[i]));
  return trial('sphinx', { title: o.title || 'LES DEVINETTES DU SPHINX', hint: 'Touchez le cœur doré pour entendre la question, puis la dalle de votre réponse', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: answers, size: o.size, states: o.colors, x: { speak, count: 3, spawn: o.spawn } });
}
/** Cadrans : un code de n symboles, grave ailleurs dans le donjon (clues : positions des indices, dans l'ordre). */
function eCadrans(r, g, dials, clues, o) {
  o = Object.assign({ symbols: ['gold_block', 'lapis_block', 'redstone_block', 'emerald_block', 'quartz_block'], hint: 'Chaque cadran a son symbole gravé quelque part dans le donjon : approchez-vous, son rang s\'affiche' }, o || {});
  dials.forEach(p => S(...p, o.symbols[0])); clues.forEach(p => S(...p, o.symbols[0]));
  return trial('cadrans', { title: o.title || 'LE VERROU AUX SYMBOLES', hint: o.hint, diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: dials, states: o.symbols, x: { clues } });
}
/** Leviers : chaque commande inverse plusieurs lampes. */
function eLeviers(r, g, knobs, lamps, o) {
  o = Object.assign({ knob: 'chiseled_copper', off: 'waxed_copper_bulb[lit=false]', on: 'waxed_copper_bulb[lit=true]' }, o || {});
  knobs.forEach(p => S(...p, o.knob)); lamps.forEach(p => S(...p, o.off));
  return trial('leviers', { title: o.title || 'LA SALLE DES COMMANDES', hint: 'Chaque commande inverse plusieurs lampes : allumez-les toutes', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: knobs, states: [o.off, o.on], x: { lamps } });
}
/** Course aux flammes : allumer tous les braseros avant la fin du temps. */
function eFlammes(r, g, bowls, o) {
  o = Object.assign({ off: 'campfire[lit=false]', on: 'campfire[lit=true]', time: 14 }, o || {});
  bowls.forEach(p => S(...p, o.off));
  return trial('flammes', { title: o.title || 'LA COURSE AUX FLAMMES', hint: 'Allumez tous les foyers avant que le premier ne s\'éteigne', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: bowls, states: [o.off, o.on], x: { time: o.time } });
}
/** Dedale de portails : chaque chambre a ses arches, une seule mene plus loin ; les autres ramenent au debut. rooms : [{pads:[[x,y,z]..], at:[x,y,z,yaw]}] */
function ePortails(r, g, chambers, goal, o) {
  o = Object.assign({}, o || {});
  return trial('portails', { title: o.title || 'LE DÉDALE DES MIROIRS', hint: 'Une seule arche par chambre mène plus loin : retenez votre chemin', diff: o.diff, box: o.box || boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: [].concat(...chambers.map(c => c.pads)), size: o.size || [1, 1, 1], x: { at: chambers.map(c => c.at), per: chambers.map(c => c.pads.length), goal } });
}
/** Melodie : le lutrin joue une suite, on la rejoue sur les dalles. */
function eMelodie(r, g, lectern, pads, o) {
  o = Object.assign({ off: ['red_concrete', 'blue_concrete', 'lime_concrete', 'yellow_concrete', 'purple_concrete'], on: ['redstone_block', 'lapis_block', 'emerald_block', 'gold_block', 'amethyst_block'], face: 'north' }, o || {});
  S(...lectern, `lectern[facing=${o.face}]`);
  pads.forEach((p, i) => S(...p, o.off[i]));
  return trial('simon', { title: o.title || 'LE CHANT DES PIERRES', hint: 'Touchez le lutrin, écoutez, puis rejouez la mélodie', diff: o.diff, box: boxOf(r), gate: g, at: lectern, pads, states: [].concat(...pads.map((p, i) => [o.off[i], o.on[i]])) });
}
/** Ordre des dalles : l'ordre est peint ailleurs (clues : positions, dans l'ordre de lecture). */
function eOrdre(r, g, pads, clues, o) {
  o = Object.assign({ off: ['red_concrete', 'blue_concrete', 'lime_concrete', 'yellow_concrete'], on: ['redstone_block', 'lapis_block', 'emerald_block', 'gold_block'] }, o || {});
  pads.forEach((p, i) => S(...p, o.off[i])); clues.forEach((p, i) => S(...p, o.off[i]));
  return trial('ordre', { title: o.title || 'L\'ORDRE DES SCEAUX', hint: o.hint || 'La fresque du chemin donne l\'ordre des couleurs', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads, states: [].concat(...pads.map((p, i) => [o.off[i], o.on[i]])), x: { clues } });
}
function eCibles(r, g, pads, o) {
  o = Object.assign({ off: 'target', on: 'sea_lantern' }, o || {});
  pads.forEach(p => S(...p, o.off));
  return trial('targets', { title: o.title || 'LES YEUX DE PIERRE', hint: 'Touchez chaque cible, d\'un coup, d\'une flèche ou d\'un sort', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads, states: [].concat(...pads.map(() => [o.off, o.on])) });
}

// -- Combat
function cVagues(r, g, spawns, o) { o = o || {}; return trial('waves', { title: o.title || 'L\'ASSAUT', hint: 'Survivez à toutes les vagues : la herse s\'ouvrira', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], x: { spawn: spawns } }); }
function cElite(r, g, spawns, o) { o = o || {}; return trial('elite', { title: o.title || 'LE GARDIEN', hint: 'Terrassez le gardien et son escorte', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], x: { spawn: spawns } }); }
/** Totems d'invocation : des monstres sortent tant que les totems tiennent. */
function cTotems(r, g, totems, o) {
  o = Object.assign({ block: 'crying_obsidian', size: [1, 2, 1] }, o || {}); totems.forEach(p => fillPad(p, o.size, o.block));
  return trial('totems', { title: o.title || 'LES TOTEMS D\'APPEL', hint: 'Brisez les totems : ils appellent des renforts sans fin', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: totems, size: o.size, states: [o.block] });
}
/** Defense : proteger le cristal pendant `time` secondes. */
function cDefense(r, g, crystal, spawns, o) {
  o = Object.assign({ block: 'mmorpg:cristal_azur', time: 60 }, o || {}); S(...crystal, o.block);
  return trial('defense', { title: o.title || 'LE CŒUR À DÉFENDRE', hint: 'Protégez le cristal jusqu\'à la fin du rituel', diff: o.diff, box: boxOf(r), gate: g, at: crystal, states: [o.block], x: { spawn: spawns, time: o.time } });
}
/** Cercles : tenir chaque cercle le temps de le charger. */
function cCercles(r, g, circles, spawns, o) {
  o = Object.assign({ time: 9, r: 3 }, o || {});
  return trial('cercles', { title: o.title || 'LES CERCLES DE POUVOIR', hint: 'Restez dans chaque cercle pour le charger, sous l\'assaut des monstres', diff: o.diff, box: boxOf(r), gate: g, at: [r.x, r.y + 1, r.z], pads: circles, x: { spawn: spawns, time: o.time, r: o.r } });
}
function cEmbuscade(box, spawns, o) { o = o || {}; return trial('embuscade', { title: o.title || 'EMBUSCADE', diff: o.diff, box, at: spawns[0], optional: true, x: { spawn: spawns } }); }

// -- Parcours
/**
 * course({ title, box, start:[x,y,z,yaw], fall, points:[[x0,y0,z0,x1,y1,z1]...], end:box, blink, crumble, jets, rise, gate })
 * blink : [{a:[pads], b:[pads]}] plateformes qui alternent ; crumble : dalles qui cedent ; jets : {from, dir, len, every, on, off} ;
 * rise : {fluid, y0, y1, every, box} liquide qui monte.
 */
function pCourse(o) {
  const t = trial('course', { title: o.title || 'LE PARCOURS', hint: o.hint || 'Traversez sans tomber : une chute vous ramène au dernier palier', diff: o.diff, box: o.box, gate: o.gate, at: o.start.slice(0, 3), size: o.size, x: { yaw: o.start[3] || 0, fall: o.fall, points: o.points || [], end: o.end, blink: o.blink, crumble: o.crumble, jets: o.jets, rise: o.rise, path: o.path } });
  return t;
}
/** Plateforme : dalle epaisse decoree, w x d, coin (x, z), dessus a y. */
function plat(x, y, z, w, d, top, under, o) {
  for (let a = 0; a < w; a++) for (let b = 0; b < d; b++) { P(x + a, y, z + b, top); if (under && (w < 3 || (a > 0 && a < w - 1)) && (d < 3 || (b > 0 && b < d - 1))) P(x + a, y - 1, z + b, under); }
  if (o && o.lamp) S(x + (w >> 1), y - (under ? 2 : 1), z + (d >> 1), lantern(true, o.soul));
  return [x, y + 1, z, x + w - 1, y + 3, z + d - 1];
}
function pads(x, y, z, w, d) { const out = []; for (let a = 0; a < w; a++) for (let b = 0; b < d; b++) out.push([x + a, y, z + b]); return out; }

// ------------------------------------------------------------------ fin : antre du boss, tresor, entree
function arena(r, o) { META.arena = [r.x, r.y, r.z, r.r || Math.min(r.hx, r.hz)]; META.altar = [r.x, r.y + 1, r.z]; thicken(r, 6, (o && o.deep) || r.style.main); }
/** Grande porte de l'antre avec ses lampes : a poser dans un couloir ; done() place les lampes (une par epreuve obligatoire). */
let DOOR = null;
function bossDoor(x, y, z, axis, o) {
  o = Object.assign({ w: 5, h: 7, reach: 8, off: 'polished_blackstone', on: 'sea_lantern', pitch: 1 }, o || {});
  DOOR = Object.assign({ x, y, z, axis }, o, { g: gate(x, y, z, axis, o) });
  return DOOR.g;
}
function done() {
  const d = DOOR, n = META.trials.filter(t => !t.o).length, us = [];
  if (n % 2) us.push(0); for (let k = 1; k <= n >> 1; k++) us.push(k * d.pitch, -k * d.pitch);
  us.sort((a, b) => a - b).forEach(u => { const v = d.y + d.h + 2 + (Math.abs(u) <= n * d.pitch / 6 ? 1 : 0); d.axis === 'x' ? seal(d.x + u, v, d.z) : seal(d.x, v, d.z + u); });
  sealedDoor(d.g, d.off, d.on);
}
/** Cartes de reflexion verifiees par le solveur (entree en bas ; flipZ : entree en haut). */
const flipZ = (m) => m.slice().reverse().map(l => l.replace(/[v^]/g, c => c === 'v' ? '^' : 'v'));
const flipX = (m) => m.map(l => [...l].reverse().join('').replace(/[<>]/g, c => c === '<' ? '>' : '<'));
const MAPS = {
  caisses: [
    ['#########', '#.......#', '#...$...#', '#.......#', '#.....$.#', '#.#o.#.##', '#o.....##', '####.####'], ['#########', '#.....#.#', '#...o$..#', '#o......#', '#....#..#', '#.##$##.#', '#..#...##', '####.####'],
    ['#########', '##..#..##', '#.#..$..#', '#.......#', '#.......#', '#..#o#..#', '#.o...$.#', '####.####'], ['#########', '#....#.##', '#.#..o$.#', '#.#.$...#', '###...#.#', '#......##', '##.#...o#', '####.####'],
    ['#########', '#.o$....#', '#.$$#..o#', '#.....#.#', '#..#..#.#', '#.......#', '#.#.....#', '#.#o....#', '####.####'], ['#########', '#o.o..$.#', '#.......#', '#.......#', '#......##', '#$..$..##', '#.......#', '##o.....#', '####.####'],
    ['#########', '#..#....#', '#.#..$..#', '#.......#', '##o.....#', '#..o.$..#', '#.......#', '#.$....o#', '####.####'], ['#########', '#..##..##', '#...$...#', '#...o.$.#', '#..$....#', '#.o...#.#', '#..#....#', '#..#..o.#', '####.####'],
  ],
  glisse: [
    ['##########', '#..#.....#', '#........#', '#...#..#.#', '#....$...#', '##.$...o.#', '#..$.#...#', '#......oo#', '#####.####'], ['#########', '#.......#', '##......#', '#....#..#', '#.$....##', '#.......#', '#....$o.#', '#o......#', '####.####'],
    ['##########', '#.o..o...#', '#.$......#', '#.$....#.#', '#........#', '#........#', '#..$....o#', '#.....#..#', '#####.####'],
  ],
  rayons: [
    ['.O..O..', '....*..', '#......', 'O...O..', '.*.....', '^#.#..O'], ['.O.....', '......*', '.#.....', '.O.O...', '...*##.', '.O.^..O'], ['.O.#.*.', 'O..O...', '....#..', '.......', '.#.....', 'O..^*O.'],
    ['*..O#...', '#.......', '....O*.O', '...OO.O.', '........', '......#*', '.......^'], ['..#.....', '.O*....O', 'O....*.O', '.O...*..', '....#...', '.....#.O', '^.......'], ['........', '#..**..O', 'O.*....O', 'O.O#....', '........', '...#....', 'O.^.....'], ['.......', '#.O...O', '...#O.O', '.......', '..*.*O.', '..#.^..'],
  ],
  dalles: [['#....', '#..#.', '.....', '....#', '..S..'], ['..#..', '.....', '.....', '#....', '#..S#'], ['....##', '.....#', '.....#', '......', '.#S...'], ['......', '..#...', '....#.', '...#..', '#S...#'], ['......', '.#..#.', '...##.', '......', '......', '..S#..'], ['.....#', '.....#', '.##..#', '......', '#.....', '.....S']],
};
/** Concretions et plantes d'une salle troglodyte : a mettre dans STYLE.cave. */
function caveDress(o) { return (r) => { dripstones(r, o.dens === undefined ? 0.03 : o.dens, o.stal || STYLE.main, { tip: o.tip }); if (o.drape) drapes(r, o.drapeDens || 0.03, o.drape, o.drapeLen || 5); if (o.plants) sprinkle(r, o.plants, o.keep); }; }
/** Lumiere d'appoint invisible : aucune case ou l'on marche sous `min` (posee par build.cjs, sans effet dans Moxel). */
function ambiance(min, level) { META.light = { min, level: level || min + 3 }; }
/**
 * Ambiance du donjon (biome dedie, ecrit par build.cjs) : ambient = lumiere minimale partout, tint = teinte des lampes, fog = brouillard,
 * start / end = distances du brouillard, sky = ciel (salles a ciel ouvert), water = eau, particle = [id, probabilite], sound = boucle sonore.
 */
function mood(o) { META.mood = Object.assign({ ambient: '#2a2a30', tint: '#ffe0b0', fog: '#101018', start: 16, end: 150, sky: '#101018', water: '#3f76e4' }, o); }
function spawnAt(x, y, z, yaw) { META.spawn = [x, y, z, yaw || 0]; }
/** Grande porte de l'antre : ne s'ouvre que lorsque toutes les epreuves obligatoires sont reussies ; une lampe par epreuve. */
function sealedDoor(g, off, on) { META.boss = { g: g.box, gb: g.block, off, on }; META.seals.forEach(p => S(...p, off)); }

// Rejoue la grille dans l'hote (Moxel) : fin d'un script de donjon.
const MODDED = [[/^mmorpg:coffre_donjon/, 'chest[facing=north]'], [/^mmorpg:cristal_azur/, 'diamond_block'], [/^mmorpg:cristal_arcane/, 'amethyst_block'], [/^mmorpg:cristal_ambre/, 'shroomlight'], [/^mmorpg:marbre_dore/, 'gold_block'], [/^mmorpg:marbre/, 'calcite'], [/^mmorpg:colonne_marbre/, 'quartz_pillar'], [/^mmorpg:or_ouvrage/, 'gold_block'], [/^mmorpg:fer_noirci/, 'netherite_block'], [/^mmorpg:dalle_runique/, 'chiseled_deepslate'], [/^mmorpg:autel/, 'enchanting_table'], [/^mmorpg:/, 'polished_andesite']];
function flush(x0, x1, z0, z1) {
  let n = 0;
  for (let i = 0; i < GA.length; i++) {
    if (GA[i] <= AIR) continue;
    const y = Math.floor(i / (GD * GW)) + GY0, z = Math.floor((i % (GD * GW)) / GW) + GZ0, x = (i % GW) + GX0;
    if (x0 !== undefined && (x < x0 || x > x1 || z < z0 || z > z1)) continue;
    let b = PAL[GA[i]];
    if (b.startsWith('mmorpg:')) for (const [re, v] of MODDED) if (re.test(b)) { b = v; break; }
    set(x, y, z, b); n++;
  }
  return n;
}
