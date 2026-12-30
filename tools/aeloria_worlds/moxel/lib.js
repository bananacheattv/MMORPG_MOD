// Bibliotheque de construction Aeloria, identique dans Moxel (run_script) et en local (run.cjs).
// N'utilise que S(x,y,z,etat) et Gt(x,y,z) : aucun aleatoire de l'hote, tout est hache par position,
// donc le meme script donne exactement les memes blocs dans Moxel et dans notre generateur de monde.
// Repere : y = 0 est le premier bloc au-dessus du sol (le sol est en y = -1), facade au sud (+Z).

// Origine : tout passe par S/Gt, decales de (OX, OY, OZ) ; origin() change le repere (une zone du spawn).
let OX = 0, OY = 0, OZ = 0;
function origin(x, y, z) { OX = x; OY = y; OZ = z; }
// Repere tourne (quarts de tour horaires vus du dessus) : frame(cx, cz, rot, fn) dessine fn() autour de (cx, cz).
let ROT = 0, RX = 0, RZ = 0;
const FAC = ['north', 'east', 'south', 'west'];
function rotState(b) {
  const i = b.indexOf('[');
  if (i < 0 || !ROT) return b;
  const props = b.slice(i + 1, -1).split(',').map(kv => {
    let [k, v] = kv.split('=');
    if (k === 'facing' && FAC.indexOf(v) >= 0) v = FAC[(FAC.indexOf(v) + ROT) % 4];
    else if (k === 'axis' && ROT % 2 && (v === 'x' || v === 'z')) v = v === 'x' ? 'z' : 'x';
    else if (k === 'rotation') v = String((+v + 4 * ROT) % 16);
    else if (FAC.indexOf(k) >= 0) k = FAC[(FAC.indexOf(k) + ROT) % 4];
    return k + '=' + v;
  });
  return b.slice(0, i) + '[' + props.join(',') + ']';
}
function rxz(x, z) { return ROT === 0 ? [x, z] : ROT === 1 ? [-z, x] : ROT === 2 ? [-x, -z] : [z, -x]; }
function frame(cx, cz, rot, fn) {
  const s = [ROT, RX, RZ]; ROT = ((rot % 4) + 4) % 4; RX = cx; RZ = cz;
  try { fn(); } finally { [ROT, RX, RZ] = s; }
}
function S(x, y, z, b) { const [a, c] = rxz(x, z); set(a + RX + OX, y + OY, c + RZ + OZ, rotState(b)); }
function Gt(x, y, z) { const [a, c] = rxz(x, z); return get(a + RX + OX, y + OY, c + RZ + OZ); }

// ------------------------------------------------------------------ hasard deterministe
function hash(x, y, z, s) {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(z | 0, 1103515245) ^ Math.imul((s | 0) + 1, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h = Math.imul(h ^ (h >>> 16), 2246822519);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
}
function vnoise(x, z, sc, s) {
  const fx = x / sc, fz = z / sc, ix = Math.floor(fx), iz = Math.floor(fz);
  const tx = fx - ix, tz = fz - iz, u = tx * tx * (3 - 2 * tx), v = tz * tz * (3 - 2 * tz);
  const a = hash(ix, 0, iz, s), b = hash(ix + 1, 0, iz, s), c = hash(ix, 0, iz + 1, s), d = hash(ix + 1, 0, iz + 1, s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm2(x, z, sc, s) { return 0.55 * vnoise(x, z, sc, s) + 0.3 * vnoise(x, z, sc / 2, s + 7) + 0.15 * vnoise(x, z, sc / 4, s + 13); }

// ------------------------------------------------------------------ materiaux
// "a 70%, b 30%" -> melange pondere hache par position ; {noise:[..], scale} -> plaques organiques ;
// {grad:[bas..haut], y0, y1} -> degrade vertical tramé ; fonction (x,y,z) -> etat.
const _mat = {};
let SEED = 1;
function parseMix(s) {
  if (_mat[s]) return _mat[s];
  const parts = s.split(/,(?![^\[]*\])/).map(p => p.trim()).filter(Boolean).map(p => {
    const m = p.match(/^(.*?)\s+(\d+(?:\.\d+)?)%$/);
    return m ? [m[1].trim(), +m[2]] : [p, 1];
  });
  const tot = parts.reduce((a, p) => a + p[1], 0);
  let acc = 0;
  const r = parts.map(p => { acc += p[1] / tot; return [p[0], acc]; });
  return (_mat[s] = r);
}
function R(m, x, y, z) {
  if (typeof m === 'function') return R(m(x, y, z), x, y, z);
  if (typeof m === 'string') {
    if (m.indexOf('%') < 0) return m;
    const t = parseMix(m), h = hash(x, y, z, SEED);
    for (const [b, c] of t) if (h < c) return b;
    return t[t.length - 1][0];
  }
  if (m.noise) {
    const n = vnoise(x + y * 31, z - y * 17, m.scale || 5, SEED + 3);
    return R(m.noise[Math.min(m.noise.length - 1, Math.floor(n * m.noise.length))], x, y, z);
  }
  if (m.grad) {
    const t = (y - m.y0) / Math.max(1, m.y1 - m.y0) + (hash(x, y, z, SEED + 5) - 0.5) * 0.35;
    return R(m.grad[Math.max(0, Math.min(m.grad.length - 1, Math.floor(t * m.grad.length)))], x, y, z);
  }
  return 'stone';
}

// ------------------------------------------------------------------ primitives
function P(x, y, z, m) { S(x, y, z, R(m, x, y, z)); }
function isAir(x, y, z) { const g = Gt(x, y, z); return g === null || g === undefined || g === 'air' || g === 'minecraft:air'; }
function Pa(x, y, z, m) { if (isAir(x, y, z)) P(x, y, z, m); }
function F(x1, y1, z1, x2, y2, z2, m) {
  const xa = Math.min(x1, x2), xb = Math.max(x1, x2), ya = Math.min(y1, y2), yb = Math.max(y1, y2), za = Math.min(z1, z2), zb = Math.max(z1, z2);
  for (let x = xa; x <= xb; x++) for (let y = ya; y <= yb; y++) for (let z = za; z <= zb; z++) P(x, y, z, m);
}
function W(x1, y1, z1, x2, y2, z2, m) {          // murs creux (4 faces)
  F(x1, y1, z1, x2, y2, z1, m); F(x1, y1, z2, x2, y2, z2, m); F(x1, y1, z1, x1, y2, z2, m); F(x2, y1, z1, x2, y2, z2, m);
}
function C(x1, y1, z1, x2, y2, z2) { F(x1, y1, z1, x2, y2, z2, 'air'); }
function disk(cx, y, cz, r, m, r0) {            // disque (ou anneau si r0)
  const R2 = (r + 0.5) * (r + 0.5), Q2 = r0 === undefined ? -1 : (r0 + 0.5) * (r0 + 0.5);
  for (let dx = -Math.ceil(r); dx <= Math.ceil(r); dx++) for (let dz = -Math.ceil(r); dz <= Math.ceil(r); dz++) {
    const d = dx * dx + dz * dz; if (d <= R2 && d > Q2) P(cx + dx, y, cz + dz, m);
  }
}
function cyl(cx, cz, r, y1, y2, m, hollow) { for (let y = y1; y <= y2; y++) disk(cx, y, cz, r, m, hollow ? r - 1 : undefined); }
function lineXZ(x1, z1, x2, z2, y, m, w) {
  const n = Math.max(Math.abs(x2 - x1), Math.abs(z2 - z1)), h = (w || 1) >> 1;
  for (let i = 0; i <= n; i++) {
    const x = Math.round(x1 + (x2 - x1) * i / Math.max(n, 1)), z = Math.round(z1 + (z2 - z1) * i / Math.max(n, 1));
    for (let a = -h; a <= h; a++) for (let b = -h; b <= h; b++) P(x + a, y, z + b, m);
  }
}

// ------------------------------------------------------------------ etats
const OPP = { north: 'south', south: 'north', east: 'west', west: 'east' };
function st(base, facing, half, shape) { return `${base}_stairs[facing=${facing},half=${half || 'bottom'},shape=${shape || 'straight'}]`; }
function sl(base, type) { return `${base}_slab[type=${type || 'bottom'}]`; }
const NETHER_WOOD = { crimson: 1, warped: 1 };   // bois du Nether : tige / hyphes
function log(w, axis) { return `${w}_${NETHER_WOOD[w] ? 'stem' : 'log'}[axis=${axis || 'y'}]`; }
function wood(w, axis) { return `${w}_${NETHER_WOOD[w] ? 'hyphae' : 'wood'}[axis=${axis || 'y'}]`; }
function leaves(w) { return `${w}_leaves[persistent=true]`; }
function trap(w, facing, half, open) { return `${w}_trapdoor[facing=${facing},half=${half || 'top'},open=${open ? 'true' : 'false'}]`; }
function lantern(hang, soul) { return `${soul ? 'soul_' : ''}lantern[hanging=${hang ? 'true' : 'false'}]`; }
function door(x, y, z, w, facing, hinge) {
  S(x, y, z, `${w}_door[facing=${facing},half=lower,hinge=${hinge || 'left'}]`);
  S(x, y + 1, z, `${w}_door[facing=${facing},half=upper,hinge=${hinge || 'left'}]`);
}
function wallBanner(x, y, z, color, facing) { S(x, y, z, `${color}_wall_banner[facing=${facing}]`); }
// Roofs : { full, stairs (base sans _stairs), slab (base sans _slab) }
const ROOF = {
  slate: { full: 'deepslate_tiles 80%, cracked_deepslate_tiles 20%', stairs: 'deepslate_tile', slab: 'deepslate_tile' },
  slateb: { full: 'deepslate_bricks', stairs: 'deepslate_brick', slab: 'deepslate_brick' },
  spruce: { full: 'spruce_planks', stairs: 'spruce', slab: 'spruce' },
  darkoak: { full: 'dark_oak_planks', stairs: 'dark_oak', slab: 'dark_oak' },
  brick: { full: 'bricks', stairs: 'brick', slab: 'brick' },
  mud: { full: 'mud_bricks', stairs: 'mud_brick', slab: 'mud_brick' },
  copper: { full: 'waxed_oxidized_cut_copper', stairs: 'waxed_oxidized_cut_copper', slab: 'waxed_oxidized_cut_copper' },
  wcopper: { full: 'waxed_weathered_cut_copper', stairs: 'waxed_weathered_cut_copper', slab: 'waxed_weathered_cut_copper' },
  nether: { full: 'red_nether_bricks', stairs: 'red_nether_brick', slab: 'red_nether_brick' },
  prism: { full: 'dark_prismarine', stairs: 'dark_prismarine', slab: 'dark_prismarine' },
  stone: { full: 'stone_bricks', stairs: 'stone_brick', slab: 'stone_brick' },
  andesite: { full: 'polished_andesite', stairs: 'polished_andesite', slab: 'polished_andesite' },
  blackstone: { full: 'polished_blackstone_bricks', stairs: 'polished_blackstone_brick', slab: 'polished_blackstone_brick' },
  quartz: { full: 'smooth_quartz', stairs: 'smooth_quartz', slab: 'smooth_quartz' },
};
// melange de toiture : la meme forme avec deux teintes (ex. tuiles neuves / anciennes)
function rmix(roof, other, pct) {
  return { full: roof.full, stairs: (x, y, z) => hash(x, y, z, 77) < pct ? other.stairs : roof.stairs, slab: roof.slab };
}
function RS(roof, x, y, z) { return typeof roof.stairs === 'function' ? roof.stairs(x, y, z) : roof.stairs; }

// ------------------------------------------------------------------ toits
// Toit a deux pans au-dessus du rectangle de murs (x1..x2, z1..z2), egout a y. axis = direction du faitage.
function gable(x1, z1, x2, z2, y, roof, o) {
  o = o || {};
  const axis = o.axis || ((x2 - x1) >= (z2 - z1) ? 'x' : 'z'), ov = o.overhang === undefined ? 1 : o.overhang;
  const gb = o.gable || 'spruce_planks';
  if (axis === 'x') {
    const za = z1 - ov, zb = z2 + ov, n = zb - za + 1, half = Math.floor(n / 2);
    for (let k = 0; k < half; k++) {
      for (let x = x1 - ov; x <= x2 + ov; x++) {
        S(x, y + k, za + k, st(RS(roof, x, y + k, za + k), 'south'));
        S(x, y + k, zb - k, st(RS(roof, x, y + k, zb - k), 'north'));
        if (k > 0) { P(x, y + k - 1, za + k, roof.full); P(x, y + k - 1, zb - k, roof.full); }
        if (o.eaves !== false && k === 0) {
          S(x, y - 1, za, st(RS(roof, x, y - 1, za), 'north', 'top'));
          S(x, y - 1, zb, st(RS(roof, x, y - 1, zb), 'south', 'top'));
        }
      }
      for (const x of [x1, x2]) for (let z = za + k + 1; z <= zb - k - 1; z++) if (z >= z1 && z <= z2) P(x, y + k, z, gb);
    }
    if (n % 2) for (let x = x1 - ov; x <= x2 + ov; x++) { S(x, y + half, za + half, sl(roof.slab)); P(x, y + half - 1, za + half, roof.full); }
    return y + half;
  } else {
    const xa = x1 - ov, xb = x2 + ov, n = xb - xa + 1, half = Math.floor(n / 2);
    for (let k = 0; k < half; k++) {
      for (let z = z1 - ov; z <= z2 + ov; z++) {
        S(xa + k, y + k, z, st(RS(roof, xa + k, y + k, z), 'east'));
        S(xb - k, y + k, z, st(RS(roof, xb - k, y + k, z), 'west'));
        if (k > 0) { P(xa + k, y + k - 1, z, roof.full); P(xb - k, y + k - 1, z, roof.full); }
        if (o.eaves !== false && k === 0) {
          S(xa, y - 1, z, st(RS(roof, xa, y - 1, z), 'west', 'top'));
          S(xb, y - 1, z, st(RS(roof, xb, y - 1, z), 'east', 'top'));
        }
      }
      for (const z of [z1, z2]) for (let x = xa + k + 1; x <= xb - k - 1; x++) if (x >= x1 && x <= x2) P(x, y + k, z, gb);
    }
    if (n % 2) for (let z = z1 - ov; z <= z2 + ov; z++) { S(xa + half, y + half, z, sl(roof.slab)); P(xa + half, y + half - 1, z, roof.full); }
    return y + half;
  }
}
// Toit a croupes (4 pans). Renvoie la hauteur du faitage.
function hip(x1, z1, x2, z2, y, roof, o) {
  o = o || {};
  const ov = o.overhang === undefined ? 1 : o.overhang;
  let xa = x1 - ov, xb = x2 + ov, za = z1 - ov, zb = z2 + ov, k = 0;
  while (xb - xa >= 1 && zb - za >= 1) {
    const yy = y + k;
    for (let x = xa; x <= xb; x++) {
      S(x, yy, za, st(RS(roof, x, yy, za), 'south', 'bottom', x === xa ? 'outer_right' : x === xb ? 'outer_left' : 'straight'));
      S(x, yy, zb, st(RS(roof, x, yy, zb), 'north', 'bottom', x === xa ? 'outer_left' : x === xb ? 'outer_right' : 'straight'));
    }
    for (let z = za + 1; z < zb; z++) {
      S(xa, yy, z, st(RS(roof, xa, yy, z), 'east'));
      S(xb, yy, z, st(RS(roof, xb, yy, z), 'west'));
    }
    if (k > 0) W(xa, yy - 1, za, xb, yy - 1, zb, roof.full);
    if (k === 0 && o.eaves !== false) {
      for (let x = xa; x <= xb; x++) { S(x, yy - 1, za, st(RS(roof, x, yy - 1, za), 'north', 'top')); S(x, yy - 1, zb, st(RS(roof, x, yy - 1, zb), 'south', 'top')); }
      for (let z = za + 1; z < zb; z++) { S(xa, yy - 1, z, st(RS(roof, xa, yy - 1, z), 'west', 'top')); S(xb, yy - 1, z, st(RS(roof, xb, yy - 1, z), 'east', 'top')); }
    }
    xa++; xb--; za++; zb--; k++;
  }
  if (xb >= xa && zb >= za) { F(xa, y + k - 1, za, xb, y + k - 1, zb, roof.full); F(xa, y + k, za, xb, y + k, zb, sl(roof.slab)); }
  return y + k;
}
// Toit conique / fleche de tour ronde, lisse par des escaliers. pow > 1 = fleche qui se creuse.
function cone(cx, cz, r, y, h, roof, o) {
  o = o || {};
  const pw = o.pow || 1.25, flare = o.flare === undefined ? 1 : o.flare;
  const rad = (k) => (r + flare) * Math.pow(Math.max(0, 1 - k / h), pw);
  for (let k = 0; k < h; k++) {
    const rr = rad(k), rn = rad(k + 1), R2 = (rr + 0.5) * (rr + 0.5), N2 = (rn + 0.5) * (rn + 0.5), S2 = (rn - 0.6) * (rn - 0.6);
    const n = Math.ceil(rr) + 1;
    for (let dx = -n; dx <= n; dx++) for (let dz = -n; dz <= n; dz++) {
      const d = dx * dx + dz * dz;
      if (d > R2) continue;
      if (d <= N2) { if (d > S2 || rn < 1.5) P(cx + dx, y + k, cz + dz, roof.full); continue; }
      if (rr < 1.2) { P(cx + dx, y + k, cz + dz, roof.full); continue; }
      const f = Math.abs(dx) > Math.abs(dz) ? (dx > 0 ? 'west' : 'east') : (dz > 0 ? 'north' : 'south');
      S(cx + dx, y + k, cz + dz, st(RS(roof, cx + dx, y + k, cz + dz), f));
    }
  }
  if (o.tip !== false) S(cx, y + h, cz, o.tipBlock || 'lightning_rod');
  return y + h;
}

// ------------------------------------------------------------------ elements d'architecture
// Tour ronde : mur creux, planchers, meurtrieres, machicoulis et creneaux ou fleche.
function tower(cx, cz, r, y1, y2, wall, o) {
  o = o || {};
  cyl(cx, cz, r, y1, y2, wall, true);
  for (let y = y1 + 6; y < y2; y += 6) disk(cx, y, cz, r - 1, o.floor || 'spruce_planks');
  if (r >= 3) {                                        // echelle et lanterne a chaque etage
    for (let y = y1; y < y2; y++) S(cx, y, cz - r + 1, 'ladder[facing=south]');
    for (let y = y1 + 6; y < y2; y += 6) { S(cx, y - 1, cz, lantern(true)); if (r >= 4) { S(cx + r - 2, y + 1, cz, 'barrel[facing=up]'); S(cx - r + 2, y + 1, cz, 'chest[facing=east]'); } }
  }
  // meurtrieres
  const slits = Math.max(4, Math.round(r * 1.6));
  for (let y = y1 + 3; y < y2 - 2; y += 6) for (let i = 0; i < slits; i++) {
    const a = (i + (y / 6) % 2 * 0.5) / slits * Math.PI * 2, x = Math.round(cx + Math.cos(a) * r), z = Math.round(cz + Math.sin(a) * r);
    S(x, y, z, o.glass || 'black_stained_glass_pane'); S(x, y + 1, z, o.glass || 'black_stained_glass_pane');
  }
  // bandeau
  if (o.band) for (let y = y1 + 1; y < y2; y += o.bandStep || 12) cyl(cx, cz, r, y, y, o.band, true);
  // couronne en encorbellement
  const top = y2 + 1;
  disk(cx, top, cz, r + 1, o.corbel || 'polished_andesite', r - 1);
  const n = Math.ceil(r + 1) + 1;
  for (let dx = -n; dx <= n; dx++) for (let dz = -n; dz <= n; dz++) {
    const d = Math.sqrt(dx * dx + dz * dz);
    if (d > r + 0.5 && d <= r + 1.5) {
      let f; if (Math.abs(dx) > Math.abs(dz)) f = dx > 0 ? 'west' : 'east'; else f = dz > 0 ? 'north' : 'south';
      S(cx + dx, top - 1, cz + dz, st(o.corbelStairs || 'polished_andesite', OPP[f], 'top'));
    }
  }
  if (o.spire) {
    disk(cx, top + 1, cz, r + 1, wall, r);
    return cone(cx, cz, r + 1, top + 2, o.spire, o.roof || ROOF.slate, { pow: o.pow || 1.4, flare: 0, tipBlock: o.tipBlock });
  }
  disk(cx, top, cz, r, o.floor || 'spruce_planks');
  // creneaux
  for (let dx = -n; dx <= n; dx++) for (let dz = -n; dz <= n; dz++) {
    const d = Math.sqrt(dx * dx + dz * dz);
    if (d > r + 0.5 && d <= r + 1.5) { P(cx + dx, top + 1, cz + dz, wall); if ((dx + dz + 64) % 2 === 0) P(cx + dx, top + 2, cz + dz, wall); }
  }
  return top + 2;
}
// Creneaux sur une ligne (axe x ou z) a hauteur y.
function crenel(x1, z1, x2, z2, y, m) {
  for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++) for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) {
    P(x, y, z, m); if ((x + z + 64) % 2 === 0) P(x, y + 1, z, m);
  }
}
// Fenetre en arc sur une face (face = direction vers l'exterieur). w impair conseille.
function archWindow(x, y, z, face, w, h, glass, frame) {
  const along = (face === 'north' || face === 'south') ? [1, 0] : [0, 1];
  const half = Math.floor(w / 2);
  for (let i = -half; i <= half; i++) for (let j = 0; j < h; j++) {
    const top = j === h - 1 && Math.abs(i) === half && w > 1;
    const px = x + along[0] * i, pz = z + along[1] * i;
    if (top) { S(px, y + j, pz, st(frame || 'stone_brick', i < 0 ? (along[0] ? 'west' : 'north') : (along[0] ? 'east' : 'south'), 'top')); continue; }
    S(px, y + j, pz, glass);
  }
}
// Arche (porte, passage) : ouverture de largeur w, hauteur h dans un mur d'axe 'x' ou 'z'.
function archway(x, y, z, axis, w, h, depth, trim) {
  const half = Math.floor(w / 2);
  for (let d = 0; d < (depth || 1); d++) for (let i = -half; i <= half; i++) {
    const px = axis === 'x' ? x + i : x + d, pz = axis === 'x' ? z + d : z + i;
    const rise = Math.round(Math.sqrt(Math.max(0, half * half - i * i)) * 0.6);
    for (let j = 0; j < h - 2 + rise; j++) S(px, y + j, pz, 'air');
    if (trim) P(px, y + h - 2 + rise, pz, trim);
  }
}
function lampPost(x, y, z, o) {
  o = o || {};
  S(x, y, z, o.base || 'polished_blackstone_wall');
  S(x, y + 1, z, 'dark_oak_fence'); S(x, y + 2, z, 'dark_oak_fence');
  S(x, y + 3, z, o.top || 'polished_blackstone_wall');
  S(x, y + 4, z, lantern(false, o.soul));
}
function hangLamp(x, y, z, soul) { S(x, y, z, 'iron_chain[axis=y]'); S(x, y - 1, z, lantern(true, soul)); }
function bench(x, y, z, facing, len, w) {
  const along = (facing === 'north' || facing === 'south') ? [1, 0] : [0, 1];
  for (let i = 0; i < len; i++) S(x + along[0] * i, y, z + along[1] * i, st(w || 'spruce', OPP[facing]));
}
function flowerBox(x, y, z, face) {
  S(x, y, z, trap('spruce', OPP[face], 'top', false));
  const fl = ['red_tulip', 'pink_tulip', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'poppy'];
  S(x, y + 1, z, 'potted_' + fl[Math.floor(hash(x, y, z, 9) * fl.length)]);
}

// ------------------------------------------------------------------ arbres (formes organiques, graine = position)
function blob(cx, cy, cz, rx, ry, rz, m, holes, s) {
  for (let dx = -Math.ceil(rx); dx <= Math.ceil(rx); dx++) for (let dy = -Math.ceil(ry); dy <= Math.ceil(ry); dy++) for (let dz = -Math.ceil(rz); dz <= Math.ceil(rz); dz++) {
    const d = (dx * dx) / ((rx + 0.5) * (rx + 0.5)) + (dy * dy) / ((ry + 0.5) * (ry + 0.5)) + (dz * dz) / ((rz + 0.5) * (rz + 0.5));
    if (d <= 1 && !(d > 0.55 && hash(cx + dx, cy + dy, cz + dz, s || 3) < (holes === undefined ? 0.18 : holes))) Pa(cx + dx, cy + dy, cz + dz, m);
  }
}
function branch(x, y, z, dx, dy, dz, len, w) {
  let px = x, py = y, pz = z;
  for (let i = 1; i <= len; i++) {
    const nx = Math.round(x + dx * i), ny = Math.round(y + dy * i), nz = Math.round(z + dz * i);
    const ax = Math.abs(nx - px) >= Math.abs(nz - pz) ? (nx !== px ? 'x' : (ny !== py ? 'y' : 'z')) : 'z';
    S(nx, ny, nz, wood(w, ax === 'y' ? 'y' : ax)); px = nx; py = ny; pz = nz;
  }
  return [px, py, pz];
}
// species : oak | birch | spruce | cherry | dark_oak | pale_oak ; size 0..1
function tree(x, y, z, species, size) {
  const s = Math.floor(hash(x, y, z, 41) * 1e6), r = (k) => hash(x + k, y, z - k, s);
  size = size === undefined ? r(1) : size;
  const L = leaves(species === 'pale_oak' ? 'pale_oak' : species);
  if (species === 'spruce') {
    const h = 9 + Math.floor(size * 10);
    for (let i = 0; i < h; i++) S(x, y + i, z, log('spruce'));
    for (let i = 2; i <= h; i++) {
      const t = (i - 2) / (h - 2), rad = (1 - t) * (2.2 + size * 2.3) * (i % 3 === 0 ? 0.65 : 1);
      disk(x, y + i, z, rad, (a, b, c) => isAir(a, b, c) ? L : Gt(a, b, c));
    }
    S(x, y + h, z, L); S(x, y + h + 1, z, L);
    return;
  }
  if (species === 'birch') {
    const h = 7 + Math.floor(size * 5);
    for (let i = 0; i < h; i++) S(x, y + i, z, log('birch'));
    blob(x, y + h - 2, z, 2.2 + size, 3 + size, 2.2 + size, L, 0.22, s);
    return;
  }
  const big = species === 'dark_oak' || species === 'pale_oak';
  const w = species === 'cherry' ? 'cherry' : species;
  const h = (species === 'cherry' ? 4 : 5) + Math.floor(size * (big ? 4 : 5));
  for (let i = 0; i < h; i++) {
    S(x, y + i, z, log(w));
    if (big) { S(x + 1, y + i, z, log(w)); S(x, y + i, z + 1, log(w)); S(x + 1, y + i, z + 1, log(w)); }
  }
  if (big) { S(x - 1, y, z, log(w)); S(x + 2, y, z + 1, log(w)); S(x, y, z + 2, log(w)); }
  const nb = 3 + Math.floor(r(2) * 3), crown = [];
  for (let b = 0; b < nb; b++) {
    const a = (b / nb + r(3 + b) * 0.3) * Math.PI * 2, by = y + h - 1 - Math.floor(r(10 + b) * 3);
    const len = 2 + Math.floor(size * 3 + r(20 + b) * 2);
    const up = species === 'cherry' ? 0.45 : 0.6;
    crown.push(branch(x, by, z, Math.cos(a), up, Math.sin(a), len, w));
  }
  crown.push([x, y + h, z]);
  const rad = species === 'cherry' ? 2.6 + size * 1.6 : 2.3 + size * 1.6;
  for (const [bx, by, bz] of crown) blob(bx, by + 1, bz, rad, rad * (species === 'cherry' ? 0.6 : 0.75), rad, L, 0.2, s);
  if (species === 'cherry') for (const [bx, by, bz] of crown) for (let k = 0; k < 4; k++) {
    const dx = Math.floor(r(50 + k + bx) * 5) - 2, dz = Math.floor(r(60 + k + bz) * 5) - 2;
    for (let d = 0; d < 2 + Math.floor(r(70 + k) * 2); d++) Pa(bx + dx, by - 1 - d, bz + dz, L);   // pans retombants
  }
}
function bush(x, y, z, m) { blob(x, y, z, 1.2, 0.8, 1.2, m || leaves('oak'), 0.25); }

// ------------------------------------------------------------------ mobilier
// Piece interieure (x1..x2, z1..z2 = cases libres, sol en y - 1, plafond en y + 3). type : living | bedroom | study | hall |
// barracks | storage | chapel | forge. o.door = [x, z] de la porte (rien devant), o.hole = [x, z] de la tremie d'echelle (laissee libre).
const WOOLS = ['red', 'blue', 'green', 'brown', 'cyan', 'purple', 'orange', 'light_gray'];
function put(x, y, z, b) { if (isAir(x, y, z)) S(x, y, z, b); }
function bed(x, y, z, facing, color) {                // pied en (x, z), tete vers facing
  const [dx, dz] = { north: [0, -1], south: [0, 1], east: [1, 0], west: [-1, 0] }[facing];
  if (!isAir(x, y, z) || !isAir(x + dx, y, z + dz)) return;
  S(x, y, z, `${color}_bed[facing=${facing},part=foot,occupied=false]`);
  S(x + dx, y, z + dz, `${color}_bed[facing=${facing},part=head,occupied=false]`);
}
function table(x, y, z, wood) { put(x, y, z, `${wood}_fence`); put(x, y + 1, z, `${wood}_pressure_plate`); }
function rug(x1, z1, x2, z2, y, color) { for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) put(x, y, z, `${color}_carpet`); }
function furnishRoom(x1, z1, x2, z2, y, type, o) {
  o = o || {};
  const w = o.wood || 'spruce', W_ = x2 - x1 + 1, D = z2 - z1 + 1;
  if (W_ < 3 || D < 3) return;
  const h = (k) => hash(x1 * 3 + k, y, z1 * 5 - k, 61), col = WOOLS[Math.floor(h(1) * WOOLS.length)];
  const cx = Math.floor((x1 + x2) / 2), cz = Math.floor((z1 + z2) / 2);
  const free = (x, z) => !(o.door && Math.abs(x - o.door[0]) <= 1 && Math.abs(z - o.door[1]) <= 1) && !(o.hole && x === o.hole[0] && z === o.hole[1]) && !(o.ladder && x === x1 && z === z1);
  const at = (x, z, b) => { if (free(x, z)) put(x, y, z, b); };
  if (type === 'living') {
    at(x2, z1, 'furnace[facing=south,lit=false]'); at(x2 - 1, z1, 'smoker[facing=south,lit=false]'); at(x2 - 2, z1, 'barrel[facing=up]');
    if (W_ >= 5) at(x1 + 1, z1, 'crafting_table');
    at(x1, z2, 'chest[facing=east]'); at(x2, z2, 'barrel[facing=up]');
    for (let z = z1 + 1; z <= Math.min(z2 - 1, z1 + 2); z++) at(x1, z, 'bookshelf');
    if (W_ >= 5 && D >= 5) { if (free(cx, cz)) { table(cx, y, cz, w); at(cx - 1, cz, st(w, 'west')); at(cx + 1, cz, st(w, 'east')); } }
    else at(cx, cz, 'composter');
    if (free(x2, cz)) at(x2, cz, 'flower_pot');
  } else if (type === 'bedroom') {
    bed(x2, y, z2, 'north', col); if (W_ >= 6) bed(x2 - 2, y, z2, 'north', WOOLS[(WOOLS.indexOf(col) + 3) % 8]);
    at(x2, z2 - 2, 'chest[facing=west]'); at(x1, z2, 'barrel[facing=up]'); at(x1 + 1, z2, 'bookshelf');
    at(x2, z1, 'crafting_table'); at(x2 - 1, z1, 'potted_red_tulip');
    rug(cx - 1, cz - 1, cx, cz, y, col);
  } else if (type === 'study') {
    for (let x = x1 + 1; x <= x2; x++) at(x, z1, 'bookshelf');
    at(x1, z2, 'lectern[facing=east,has_book=false]'); at(cx, z2, 'cartography_table'); at(x2, z2, 'chest[facing=north]');
    bed(x2, y, cz, 'north', col);
    rug(cx - 1, cz - 1, cx, cz, y, col);
  } else if (type === 'barracks') {
    for (let x = x1; x <= x2; x += 2) { bed(x, y, z2, 'north', 'red'); at(x, z2 - 2, 'chest[facing=north]'); }
    for (let x = x1 + 1; x <= x2; x += 3) at(x, z1, 'barrel[facing=up]');
    at(x1, z1 + 1, 'grindstone[face=floor,facing=north]'); at(x2, z1 + 1, 'smithing_table');
  } else if (type === 'storage') {
    for (let x = x1; x <= x2; x++) for (const z of [z1, z2]) if (h(x * 7 + z) < 0.7) at(x, z, h(x + z * 3) < 0.5 ? 'barrel[facing=up]' : 'chest[facing=' + (z === z1 ? 'south' : 'north') + ']');
    at(cx, cz, 'hay_block[axis=y]');
  } else if (type === 'hall') {
    for (let x = x1 + 2; x <= x2 - 2; x++) table(x, y, cz, w);
    for (let x = x1 + 2; x <= x2 - 2; x += 1) { at(x, cz - 1, st(w, 'south')); at(x, cz + 1, st(w, 'north')); }
    at(x1, z1, 'barrel[facing=up]'); at(x2, z1, 'barrel[facing=up]'); at(x1, z2, 'chest[facing=east]'); at(x2, z2, 'chest[facing=west]');
    for (let z = z1 + 2; z <= z2 - 2; z += 3) { at(x1, z, 'bookshelf'); at(x2, z, 'bookshelf'); }
  } else if (type === 'forge') {
    at(x1, z1, 'blast_furnace[facing=south,lit=false]'); at(x1 + 1, z1, 'anvil[facing=east]'); at(x2, z1, 'smithing_table'); at(x2 - 1, z1, 'grindstone[face=floor,facing=north]');
    at(x1, z2, 'chest[facing=east]'); at(x2, z2, 'barrel[facing=up]'); at(cx, cz, 'lava_cauldron');
  } else if (type === 'chapel') {
    for (let z = z1 + 2; z <= z2 - 3; z += 2) for (let x = x1 + 1; x <= x2 - 1; x++) if (Math.abs(x - cx) > 1) at(x, z, st(w, 'south'));
    rug(cx - 1, z1 + 1, cx + 1, z2, y, 'red');
    for (const x of [x1, x2]) for (let z = z1 + 1; z <= z2; z += 4) at(x, z, 'candle[candles=3,lit=true]');
  }
  if (type === 'chapel') return;                       // la nef a deja ses lustres
  // lumiere : lanterne pendue au plafond (chaine si le plafond est haut), sinon a une poutre d'un mur a l'autre
  let yc = -1;
  for (let k = 3; k <= 9; k++) if (!isAir(cx, y + k, cz)) { yc = y + k; break; }
  if (!isAir(cx, y + 2, cz)) return;
  if (yc < 0) { for (let x = x1; x <= x2; x++) put(x, y + 3, cz, log(w, 'x')); yc = y + 3; }
  for (let k = yc - 1; k > y + 2; k--) S(cx, k, cz, 'iron_chain[axis=y]');
  S(cx, y + 2, cz, lantern(true));
}

// ------------------------------------------------------------------ maison a colombages parametrable
// Origine = coin nord-ouest du rez-de-chaussee, largeur w (x), profondeur d (z), porte au sud.
// o : floors, roof, wall (enduit), stone (soubassement), frame (bois), jetty, chimney, dormers, axis, seed
function house(x0, z0, w, d, o) {
  o = o || {};
  const fl = o.floors || 2, fh = 4, wood_ = o.frame || 'dark_oak', roof = o.roof || ROOF.slate;
  const stone = o.stone || 'cobblestone 45%, stone_bricks 35%, mossy_cobblestone 12%, andesite 8%';
  const plaster = o.wall || 'white_terracotta 25%, smooth_sandstone 0%, calcite 55%, white_concrete_powder 20%';
  const jet = o.jetty === undefined ? 1 : o.jetty;
  const x1 = x0, x2 = x0 + w - 1, z1 = z0, z2 = z0 + d - 1;
  // fondation et rez-de-chaussee en pierre
  F(x1, -1, z1, x2, -1, z2, 'spruce_planks');
  W(x1, 0, z1, x2, fh - 1, z2, stone);
  for (const [cx, cz] of [[x1, z1], [x2, z1], [x1, z2], [x2, z2]]) F(cx, 0, cz, cx, fh - 1, cz, 'stone_bricks');
  // etages a colombages (encorbellement)
  let top = fh;
  if (fl > 1 && jet && o.axis !== 'z') for (let y = fh; y < fh * (fl - 1); y++) S(x1 + 1, y, z1, `${wood_}_planks`);   // appui de l'echelle
  for (let f = 1; f < fl; f++) {
    const e = jet * f, a1 = x1 - (o.axis === 'z' ? e : 0), a2 = x2 + (o.axis === 'z' ? e : 0);
    const b1 = z1 - (o.axis === 'z' ? 0 : e), b2 = z2 + (o.axis === 'z' ? 0 : e);
    const y0 = fh * f;
    F(a1, y0 - 1, b1, a2, y0 - 1, b2, `${wood_}_planks`);
    W(a1, y0, b1, a2, y0 + fh - 1, b2, plaster);
    // poutres : coins, poteaux tous les 3, sablieres, croix de saint andre
    for (let x = a1; x <= a2; x++) for (const z of [b1, b2]) {
      S(x, y0 - 1, z, log(wood_, 'x')); S(x, y0 + fh - 1, z, log(wood_, 'x'));
      if ((x - a1) % 3 === 0 || x === a2) F(x, y0, z, x, y0 + fh - 2, z, log(wood_));
    }
    for (let z = b1; z <= b2; z++) for (const x of [a1, a2]) {
      S(x, y0 - 1, z, log(wood_, 'z')); S(x, y0 + fh - 1, z, log(wood_, 'z'));
      if ((z - b1) % 3 === 0 || z === b2) F(x, y0, z, x, y0 + fh - 2, z, log(wood_));
    }
    // corbeaux sous l'encorbellement
    if (jet) {
      if (o.axis === 'z') for (let z = b1; z <= b2; z += 3) { S(a1, y0 - 2, z, st(wood_, 'east', 'top')); S(a2, y0 - 2, z, st(wood_, 'west', 'top')); }
      else for (let x = a1; x <= a2; x += 3) { S(x, y0 - 2, b1, st(wood_, 'south', 'top')); S(x, y0 - 2, b2, st(wood_, 'north', 'top')); }
    }
    // fenetres de l'etage
    for (let x = a1 + 2; x <= a2 - 2; x += 3) for (const [z, fc] of [[b1, 'north'], [b2, 'south']]) {
      F(x, y0 + 1, z, x, y0 + 2, z, 'glass_pane');
      const oz = fc === 'north' ? z - 1 : z + 1;
      if (hash(x, y0, z, 5) < 0.6) flowerBox(x, y0, oz, fc);
      S(x - 0, y0 + 3, oz, trap(wood_, fc, 'top', false));
    }
    for (let z = b1 + 2; z <= b2 - 2; z += 3) for (const x of [a1, a2]) F(x, y0 + 1, z, x, y0 + 2, z, 'glass_pane');
    top = y0 + fh;
  }
  // fenetres du rez-de-chaussee et porte
  const dx = x1 + Math.floor(w / 2);
  for (let x = x1 + 2; x <= x2 - 2; x += 3) if (Math.abs(x - dx) > 1) { S(x, 1, z2, 'glass_pane'); S(x, 2, z2, 'glass_pane'); S(x, 1, z1, 'glass_pane'); S(x, 2, z1, 'glass_pane'); S(x, 3, z2 + 1, trap('spruce', 'south', 'top', false)); }
  door(dx, 0, z2, o.doorWood || 'spruce', 'south');
  S(dx, 0, z2 + 1, st('stone_brick', 'north')); S(dx, 3, z2 + 1, lantern(true));
  S(dx - 1, 3, z2 + 1, st(wood_, 'north', 'top')); S(dx + 1, 3, z2 + 1, st(wood_, 'north', 'top'));
  // interieur minimal (sol, lumiere)
  F(x1 + 1, 0, z1 + 1, x2 - 1, fh - 2, z2 - 1, 'air');
  // interieur meuble : rez = piece a vivre, etages = chambres, echelle dans le coin nord-ouest
  furnishRoom(x1 + 1, z1 + 1, x2 - 1, z2 - 1, 0, 'living', { wood: wood_, door: [dx, z2], ladder: fl > 1 });
  for (let f = 1; f < fl; f++) {
    const e = jet * f, a1 = x1 - (o.axis === 'z' ? e : 0), a2 = x2 + (o.axis === 'z' ? e : 0);
    const b1 = z1 - (o.axis === 'z' ? 0 : e), b2 = z2 + (o.axis === 'z' ? 0 : e);
    furnishRoom(a1 + 1, b1 + 1, a2 - 1, b2 - 1, fh * f, f % 2 ? 'bedroom' : 'study', { wood: wood_, ladder: f < fl - 1, hole: [x1 + 1, z1 + 1] });
  }
  if (fl > 1) for (let y = 0; y < fh * (fl - 1); y++) S(x1 + 1, y, z1 + 1, 'ladder[facing=south]');
  // toit
  const e = jet * (fl - 1), a1 = x1 - (o.axis === 'z' ? e : 0), a2 = x2 + (o.axis === 'z' ? e : 0);
  const b1 = z1 - (o.axis === 'z' ? 0 : e), b2 = z2 + (o.axis === 'z' ? 0 : e);
  const axis = o.axis === 'z' ? 'z' : 'x';
  const ridge = (o.hip ? hip : gable)(a1, b1, a2, b2, top, roof, { axis, overhang: 1, gable: plaster });
  // lucarnes
  if (o.dormers && axis === 'x') for (let x = a1 + 2; x <= a2 - 3; x += 5) {
    const zz = b2 + 1, yy = top;
    F(x, yy, zz - 1, x + 2, yy + 2, zz - 1, plaster); S(x + 1, yy + 1, zz - 1, 'glass_pane');
    F(x, yy, zz - 3, x + 2, yy + 2, zz - 2, 'air');
    gable(x, zz - 3, x + 2, zz - 1, yy + 3, roof, { axis: 'z', overhang: 0, gable: plaster, eaves: false });
  }
  // cheminee
  if (o.chimney !== false) {
    const cx = hash(x0, 0, z0, 3) < 0.5 ? a1 + 1 : a2 - 1, cz = b1 + 1;
    F(cx, top - 2, cz, cx, ridge + 2, cz, 'bricks 70%, stone_bricks 30%');
    S(cx, ridge + 3, cz, 'campfire[lit=true,signal_fire=false]');
    S(cx, ridge + 4, cz, 'air');
  }
  return ridge;
}
// Etal de marche avec auvent de laine rayee.
function stall(x, z, color, facing) {
  F(x, -1, z, x + 4, -1, z + 3, 'spruce_planks');
  for (const [a, b] of [[x, z], [x + 4, z], [x, z + 3], [x + 4, z + 3]]) F(a, 0, b, a, 2, b, 'spruce_fence');
  for (let i = 0; i <= 4; i++) for (let j = 0; j <= 3; j++) S(x + i, 3, z + j, (i % 2 ? color : 'white') + '_wool');
  for (let i = 0; i <= 4; i++) S(x + i, 3, z + 4, (i % 2 ? color : 'white') + '_carpet');
  F(x + 1, 0, z + 3, x + 3, 0, z + 3, 'spruce_planks');
  const goods = ['barrel[facing=up]', 'hay_block[axis=y]', 'melon', 'pumpkin', 'chest[facing=south]', 'composter', 'bookshelf'];
  for (let i = 1; i <= 3; i++) S(x + i, 1, z + 3, i === 2 ? 'potted_red_tulip' : goods[Math.floor(hash(x + i, 0, z, 8) * goods.length)]);
  S(x + 2, 2, z + 1, lantern(true));
}
// Fontaine a vasques.
function fountain(cx, cz, r, stone) {
  stone = stone || 'polished_diorite 60%, calcite 40%';
  disk(cx, -1, cz, r, stone); disk(cx, 0, cz, r, stone, r - 1);
  disk(cx, 0, cz, r - 1, 'water');
  disk(cx, -1, cz, r - 1, 'prismarine_bricks');
  cyl(cx, cz, 1, 0, 3, stone);
  disk(cx, 3, cz, 3, stone); disk(cx, 4, cz, 3, stone, 2); disk(cx, 4, cz, 2, 'water');
  cyl(cx, cz, 0, 4, 6, stone);
  disk(cx, 6, cz, 1, stone); S(cx, 7, cz, 'water');
  S(cx, 8, cz, 'air');
}
