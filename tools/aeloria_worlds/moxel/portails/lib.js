// Portails de donjon : petite bibliotheque partagee (Moxel run_script ou node build.cjs). Seule primitive : set(x, y, z, bloc).
// Repere local : x = largeur (symetrique), y = 0 sol de l'arche (premiere case d'air au-dessus du terrain), z = profondeur (0 = plan du voile).
// Ouverture : x -2..2, y 1..7, z 0 ; le seuil (y 0, z 0) est plein, une marche (escalier) devant et derriere (z -1 et 1).
// 'VOILE' = le voile lumineux du donjon (bloc mmorpg:voile_donjon, couleur et sens poses par le mod).
const OPPX = { east: 'west', west: 'east' }, OPPZ = { north: 'south', south: 'north' };
function hash(x, y, z, s) { let h = (x * 374761393 + y * 668265263 + z * 2147483647 + (s || 0) * 144665) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
// melange pondere « a 70%, b 30% » (hasard hache par position : deterministe)
function R(spec, x, y, z) {
  if (spec.indexOf('%') < 0) return spec;
  const parts = spec.split(/,\s*(?![^\[]*\])/).map(s => { const m = s.trim().match(/^(.*?)\s+(\d+)%$/); return m ? [m[1], +m[2]] : [s.trim(), 1]; });
  let t = hash(x, y, z, 7) * parts.reduce((a, p) => a + p[1], 0);
  for (const [b, w] of parts) { if ((t -= w) < 0) return b; }
  return parts[parts.length - 1][0];
}
const flipX = b => b.replace(/facing=(east|west)/, (m, f) => 'facing=' + OPPX[f]).replace(/\b(east|west)=(\w+)/g, (m, f, v) => OPPX[f] + '=' + v).replace(/rotation=(\d+)/, (m, r) => 'rotation=' + ((16 - +r) % 16));
const flipZ = b => b.replace(/facing=(north|south)/, (m, f) => 'facing=' + OPPZ[f]).replace(/rotation=(\d+)/, (m, r) => 'rotation=' + ((24 - +r) % 16));
function P(x, y, z, b) { set(x, y, z, R(b, x, y, z)); }
/** Symetrique en x (le cote -x recoit l'etat miroir). */
function M(x, y, z, b) { P(x, y, z, b); if (x !== 0) P(-x, y, z, flipX(b)); }
/** Symetrique en x et en z (arche vue pareille des deux cotes). */
function MM(x, y, z, b) { M(x, y, z, b); if (z !== 0) M(x, y, -z, flipZ(b)); }
function box(x1, y1, z1, x2, y2, z2, b) { for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++) for (let y = Math.min(y1, y2); y <= Math.max(y1, y2); y++) for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) P(x, y, z, b); }
function mbox(x1, y1, z1, x2, y2, z2, b) { box(x1, y1, z1, x2, y2, z2, b); box(-x1, y1, z1, -x2, y2, z2, flipX(b)); }
const st = (m, f, half) => `${m}_stairs[facing=${f},half=${half || 'bottom'}]`;
const sl = (m, t) => `${m}_slab[type=${t || 'bottom'}]`;
const log = (m, axis) => `${m}[axis=${axis || 'y'}]`;
const lantern = (hang, soul) => `${soul ? 'soul_' : ''}lantern[hanging=${hang ? 'true' : 'false'}]`;
/** Seuil : bloc plein sous le voile, marches devant/derriere. */
function threshold(floor, stair, w) { w = w || 2; for (let x = -w; x <= w; x++) { P(x, 0, 0, floor); P(x, 0, -1, st(stair, 'south')); P(x, 0, 1, st(stair, 'north')); } }
/** Voile dans l'ouverture ; inside(x, y) choisit sa forme (arc). */
function voile(inside, rest) { for (let x = -2; x <= 2; x++) for (let y = 1; y <= 7; y++) { if (!inside || inside(x, y)) set(x, y, 0, 'VOILE'); else if (rest) P(x, y, 0, rest); } }
/** Arc brise (gothique) : vrai hors de l'ouverture en ogive. */
const ogive = (x, y) => y <= 5 || (y === 6 && Math.abs(x) <= 1) || (y === 7 && x === 0);
const plein = (x, y) => y <= 6 || Math.abs(x) <= 1;
/** Pilier vertical sur une colonne de cases (z de z1 a z2). */
function pillar(x, y1, y2, z1, z2, b) { for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) M(x, y, z, b); }
/** Cadre plein autour de l'ouverture (cotes x = +-3, linteau y = 8), en profondeur z1..z2 ; inside = forme du voile. */
function frame(b, z1, z2, inside, top) {
  top = top || 8;
  for (let z = z1; z <= z2; z++) {
    for (let y = 1; y <= top; y++) M(3, y, z, b);
    for (let x = -2; x <= 2; x++) { P(x, top, z, b); for (let y = 1; y < top; y++) if (inside && !inside(x, y)) P(x, y, z, b); }
  }
}
/** Segment de blocs de a a b (symetrique en x si sym). */
function line(x1, y1, z1, x2, y2, z2, b, sym) { const n = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1)) || 1; for (let i = 0; i <= n; i++) { const x = Math.round(x1 + (x2 - x1) * i / n), y = Math.round(y1 + (y2 - y1) * i / n), z = Math.round(z1 + (z2 - z1) * i / n); sym ? M(x, y, z, b) : P(x, y, z, b); } }
/** Pique de cristal oblique (corps puis pointe). */
function spike(x, y, z, dx, dy, dz, len, body, tip, sym) { for (let i = 0; i < len; i++) { const b = i === len - 1 ? tip : body; const px = Math.round(x + dx * i), py = Math.round(y + dy * i), pz = Math.round(z + dz * i); sym ? M(px, py, pz, b) : P(px, py, pz, b); } }
/** Arc en demi-cercle de rayon r centre (0, cy) dans le plan z, epaisseur t : appelle fn(x, y) sur chaque case de l'anneau. */
function ring(cy, r, t, fn, ymin) { const R0 = Math.ceil(r) + 1; for (let x = -R0; x <= R0; x++) for (let y = cy - R0; y <= cy + R0; y++) { if (y < (ymin === undefined ? cy : ymin)) continue; const d = Math.hypot(x, (y - cy)); if (d <= r + .5 && d > r - t + .5) fn(x, y); } }
/** Monticule organique (eboulis, dune, neige) sur x >= x0, symetrique. */
function mound(x0, x1, z1, z2, h0, slope, m, seed) { for (let x = x0; x <= x1; x++) for (let z = z1; z <= z2; z++) { const h = Math.round(h0 - (x - x0) * slope - Math.abs(z) * 1.1 + hash(x, seed || 0, z, 3) * 1.6); for (let y = 0; y <= h; y++) M(x, y, z, m); } }
