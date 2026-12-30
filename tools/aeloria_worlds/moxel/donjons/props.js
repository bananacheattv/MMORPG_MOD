// Decors de donjon (apres kit.js). y = premiere case libre au-dessus du sol. Rien n'ecrase la coque sauf mention.
function Pf(x, y, z, m) { if (free(x, y, z)) P(x, y, z, m); }                         // pose seulement dans le vide
function Sf(x, y, z, b) { const [a, c] = rxz(x, z); if (free(a + RX, y, c + RZ)) S(x, y, z, b); }
function Pz(x, y, z, m) { const [a, c] = rxz(x, z); if (free(a + RX, y, c + RZ)) P(x, y, z, m); }      // idem, dans un repere tourne
function ceilY(x, y, z) { while (free(x, y + 1, z) && y < 200) y++; return y; }        // derniere case libre sous le plafond
function ring(cx, cz, r, n, ph, fn) { for (let i = 0; i < n; i++) { const a = (ph || 0) + Math.PI * 2 * i / n; fn(Math.round(cx + Math.cos(a) * r), Math.round(cz + Math.sin(a) * r), a, i); } }
function toward(x, z, cx, cz) { return facing(cx - x, cz - z); }
function mirror(xs, fn) { for (const x of xs) { fn(x, 1); fn(-x, -1); } }

/** Colonne : fut, base et chapiteau evases. o : m, stair, h (sinon jusqu'au plafond), r (0 = 1 bloc, 1 = croix, 2 = ronde) */
function column(x, y, z, o) {
  o = Object.assign({ m: STYLE.pil || STYLE.main, stair: STYLE.pilStair || STYLE.stair, r: 0 }, o || {});
  const top = o.h ? y + o.h - 1 : ceilY(x, y, z), r = o.r;
  const cells = r === 0 ? [[0, 0]] : r === 1 ? [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]] : [];
  if (r === 2) for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if (Math.abs(a) + Math.abs(b) < 4) cells.push([a, b]);
  const inC = {}; cells.forEach(([a, b]) => inC[a + ',' + b] = 1);
  for (const [a, b] of cells) for (let q = y; q <= top; q++) Pf(x + a, q, z + b, o.m);
  for (const [a, b] of cells) for (const [vx, vz, f] of DIR4) if (!inC[(a + vx) + ',' + (b + vz)]) {
    const fx = x + a + vx, fz = z + b + vz;
    if (free(fx, y, fz)) S(fx, y, fz, st(o.stair, OPP[f]));
    if (free(fx, top, fz)) S(fx, top, fz, st(o.stair, OPP[f], 'top'));
    if (r > 0 && o.band && free(fx, y + o.band, fz)) S(fx, y + o.band, fz, trap(o.trap || STYLE.trap || 'spruce', f, 'bottom', true));
  }
  if (o.light && r === 0) for (const [vx, vz] of DIR4) { const q = top - 2; if (free(x + vx, q, z + vz)) { P(x + vx, q + 1, z + vz, o.arm || 'iron_bars'); S(x + vx, q, z + vz, lantern(true, o.soul)); } }
  return top;
}
/** Colonne brisee, avec gravats autour. */
function brokenColumn(x, y, z, h, m, stair) {
  m = m || STYLE.pil || STYLE.main; stair = stair || STYLE.stair;
  for (let q = 0; q < h; q++) Pf(x, y + q, z, m);
  Sf(x, y + h, z, sl(stair));
  for (const [vx, vz, f] of DIR4) if (hash(x + vx, y, z + vz, 41) < 0.6) Sf(x + vx, y, z + vz, st(stair, OPP[f]));
  rubble(x + 2, y, z + 1, 2, m, stair);
}
function rubble(x, y, z, r, m, stair) {
  for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) {
    const d = Math.hypot(a, b), h = hash(x + a, y, z + b, 43); if (d > r + 0.3 || h > 0.75 - d / r * 0.4 || !solid(x + a, y - 1, z + b)) continue;
    if (h < 0.14) Pf(x + a, y, z + b, m); else if (h < 0.34) Sf(x + a, y, z + b, sl(stair)); else if (h < 0.5) Sf(x + a, y, z + b, st(stair, FAC[Math.floor(h * 97) % 4])); else if (h < 0.58) Sf(x + a, y, z + b, 'gravel');
  }
}
function candles(x, y, z, color) { const n = 1 + Math.floor(hash(x, y, z, 47) * 4); Sf(x, y, z, `${color ? color + '_' : ''}candle[candles=${n},lit=true]`); }
/** Brasero sur pied. */
function brazier(x, y, z, o) {
  o = Object.assign({ base: STYLE.pil || STYLE.main, stair: STYLE.stair, soul: false, big: false }, o || {});
  if (o.big) {
    for (const [vx, vz, f] of DIR4) Sf(x + vx, y, z + vz, st(o.stair, OPP[f]));
    Pf(x, y, z, o.base); Pf(x, y + 1, z, o.base);
    for (const [vx, vz, f] of DIR4) Sf(x + vx, y + 2, z + vz, st(o.stair, OPP[f], 'top'));
    for (const [a, b] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) Sf(x + a, y + 2, z + b, sl(o.stair, 'top'));
    Pf(x, y + 2, z, o.soul ? 'soul_soil' : 'magma_block'); Sf(x, y + 3, z, `${o.soul ? 'soul_' : ''}campfire[lit=true]`);
  } else { Pf(x, y, z, o.wall || o.base); Sf(x, y + 1, z, `${o.soul ? 'soul_' : ''}campfire[lit=true]`); for (const [vx, vz, f] of DIR4) Sf(x + vx, y + 1, z + vz, trap(o.trap || STYLE.trap || 'spruce', f, 'bottom', true)); }
}
/** Lustre suspendu : chaine jusqu'au plafond, couronne et lanternes. */
function chandelier(x, y, z, r, o) {
  o = Object.assign({ ring: 'dark_oak_fence', soul: false, chain: 'iron_chain[axis=y]' }, o || {});
  const top = ceilY(x, y, z); for (let q = y + 1; q <= top; q++) Sf(x, q, z, o.chain);
  Pf(x, y, z, o.hub || 'dark_oak_planks'); if (free(x, y - 1, z)) S(x, y - 1, z, lantern(true, o.soul));
  for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) {
    const d = Math.hypot(a, b), on = Math.abs(d - r) < 0.5, spoke = (a === 0 || b === 0) && d < r;
    if (!on && !spoke) continue; Pf(x + a, y, z + b, o.ring);
    if (on && (a === 0 || b === 0 || Math.abs(a) === Math.abs(b))) { if (hash(a, 1, b, 5) < 0.5 || o.candle) Sf(x + a, y + 1, z + b, `${o.candle || ''}candle[candles=3,lit=true]`); Sf(x + a, y - 1, z + b, lantern(true, o.soul)); }
  }
}
function hangLantern(x, y, z, o) { o = o || {}; const top = ceilY(x, y, z); for (let q = y + 1; q <= top; q++) Sf(x, q, z, o.chain || 'iron_chain[axis=y]'); if (free(x, y, z)) S(x, y, z, o.lamp || lantern(true, o.soul)); }
/** Statue debout tournee vers f, haute de ~7 : drape, epee ou lance, capuche. */
function statue(x, y, z, f, o) {
  o = Object.assign({ m: STYLE.main, stair: STYLE.stair, wall: null, weapon: 'sword', base: STYLE.pil || STYLE.main, eyes: null }, o || {});
  const m = o.m, s = o.stair, rot = { south: 0, west: 1, north: 2, east: 3 }[f];
  frame(x, z, rot, () => {
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) Pz(a, y, b, o.base);
    for (let a = -2; a <= 2; a++) { Sf(a, y, 2, st(s, 'north')); Sf(a, y, -2, st(s, 'south')); } for (let b = -1; b <= 1; b++) { Sf(2, y, b, st(s, 'west')); Sf(-2, y, b, st(s, 'east')); }
    const q = y + 1;
    // robe evasee
    Pz(0, q, 0, m); Sf(1, q, 0, st(s, 'west')); Sf(-1, q, 0, st(s, 'east')); Sf(0, q, 1, st(s, 'north')); Sf(0, q, -1, st(s, 'south'));
    Pz(0, q + 1, 0, m); Pz(1, q + 1, 0, m); Pz(-1, q + 1, 0, m);
    // buste, epaules, bras
    Pz(0, q + 2, 0, m); Pz(1, q + 2, 0, m); Pz(-1, q + 2, 0, m); Sf(0, q + 2, -1, st(s, 'south', 'top'));
    Sf(2, q + 2, 0, st(s, 'west', 'top')); Sf(-2, q + 2, 0, st(s, 'east', 'top')); Sf(2, q + 3, 0, sl(s)); Sf(-2, q + 3, 0, sl(s));
    Sf(1, q + 3, 0, st(s, 'west')); Sf(-1, q + 3, 0, st(s, 'east')); Pz(0, q + 3, 0, m);
    Sf(1, q + 2, 1, st(s, 'west', 'top')); Sf(-1, q + 2, 1, st(s, 'east', 'top'));
    // tete capuchonnee
    Pz(0, q + 4, 0, o.head || m); Sf(0, q + 5, 0, sl(s)); Sf(0, q + 4, -1, st(s, 'south')); if (o.eyes) Pz(0, q + 4, 0, o.eyes);
    // arme plantee devant
    if (o.weapon === 'sword') { Sf(0, q + 1, 1, 'iron_chain[axis=y]'); Pz(0, q + 2, 1, o.blade || 'iron_bars'); Sf(0, q, 1, o.blade || 'iron_bars'); }
    else if (o.weapon === 'spear') { for (let k = 0; k < 7; k++) Sf(2, q + k, 1, k < 6 ? o.shaft || 'dark_oak_fence' : 'pointed_dripstone[vertical_direction=up,thickness=tip]'); }
    else if (o.weapon === 'lamp') Sf(0, q + 2, 1, o.soul ? 'soul_lantern[hanging=false]' : 'lantern[hanging=false]');
  });
}
/** Sarcophage 3x5 le long de z (tourne par rot). */
function sarcophagus(x, y, z, rot, o) {
  o = Object.assign({ m: STYLE.pil || STYLE.main, stair: STYLE.stair, lid: STYLE.stair, open: false }, o || {});
  frame(x, z, rot, () => {
    for (let b = -2; b <= 2; b++) { Sf(-1, y, b, st(o.stair, 'east', 'top')); Sf(1, y, b, st(o.stair, 'west', 'top')); Pz(0, y, b, o.m); }
    for (let b = -2; b <= 2; b++) for (let a = -1; a <= 1; a++) if (!(o.open && b > -1 && a < 1)) Sf(a, y + 1, b, a === 0 ? (Math.abs(b) === 2 ? sl(o.lid) : o.emblem || sl(o.lid)) : sl(o.lid));
    if (o.open) { Sf(0, y + 1, 1, 'skeleton_skull[rotation=8]'); Sf(-2, y, 1, st(o.lid, 'west')); Sf(-2, y, 0, st(o.lid, 'west')); }
  });
}
/** Cristaux : gerbe d'aiguilles inclinees. */
function crystals(x, y, z, n, len, m, o) {
  o = o || {}; const up = o.down ? -1 : 1;
  for (let i = 0; i < n; i++) {
    const a = Math.PI * 2 * (i + hash(x, i, z, 51)) / n, L = Math.round(len * (0.45 + 0.6 * hash(x, i, z, 52))), t = i === 0 ? 0.05 : 0.35 + 0.5 * hash(x, i, z, 53);
    for (let k = 0; k <= L; k++) { const px = Math.round(x + Math.cos(a) * k * t), pz = Math.round(z + Math.sin(a) * k * t), py = y + up * k; Pf(px, py, pz, m); if (k < L * 0.45 && len > 5) { Pf(px + 1, py, pz, m); Pf(px, py, pz + 1, m); } }
  }
  if (o.bud) for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if (hash(x + a, y, z + b, 54) < 0.4 && solid(x + a, y - up, z + b)) Sf(x + a, y, z + b, `${o.bud}[facing=${o.down ? 'down' : 'up'}]`);
}
/** Concretions d'une salle troglodyte : stalactites et stalagmites epaisses. */
function dripstones(r, dens, m, o) {
  o = o || {};
  for (let dx = -r.hx; dx <= r.hx; dx++) for (let dz = -r.hz; dz <= r.hz; dz++) {
    if (!footprint(r, dx, dz)) continue; const x = r.x + dx, z = r.z + dz, h = hash(x, r.y, z, 61); if (h > dens) continue;
    const y = r.y + 1; if (!free(x, y + 4, z)) continue; const top = ceilY(x, y + 4, z), L = 2 + Math.floor(h / dens * 5);
    if (top - y < 6) continue;
    for (let k = 0; k < L; k++) { Pf(x, top - k, z, m); if (k < L / 2) { for (const [vx, vz] of DIR4) if (hash(x + vx, k, z + vz, 62) < 0.6) Pf(x + vx, top - k, z + vz, m); } }
    if (o.tip !== false) Sf(x, top - L, z, 'pointed_dripstone[vertical_direction=down,thickness=tip]');
    if (o.up && h < dens * 0.4 && free(x, y, z) && !o.up(x, z)) { for (let k = 0; k < L - 2; k++) { Pf(x, y + k, z, m); if (k === 0) for (const [vx, vz] of DIR4) Pf(x + vx, y, z + vz, m); } }
  }
}
/** Rideau de feuillage / chaines / racines tombant du plafond. */
function drapes(r, dens, fn, maxLen) {
  for (let dx = -r.hx; dx <= r.hx; dx++) for (let dz = -r.hz; dz <= r.hz; dz++) {
    if (!footprint(r, dx, dz) || hash(r.x + dx, 7, r.z + dz, 63) > dens) continue; const x = r.x + dx, z = r.z + dz; if (!free(x, r.y + 3, z)) continue;
    const top = ceilY(x, r.y + 3, z), L = 1 + Math.floor(hash(x, 8, z, 64) * maxLen); for (let k = 0; k < L && top - k > r.y + 4; k++) if (free(x, top - k, z)) S(x, top - k, z, fn(k, L));
  }
}
const glowVine = (k, L) => k === L - 1 ? `cave_vines[berries=${L % 2 ? 'true' : 'false'}]` : `cave_vines_plant[berries=${(k * 7 + L) % 3 === 0 ? 'true' : 'false'}]`;
const chainFn = () => 'iron_chain[axis=y]';
/** Vegetation au sol : list [[bloc, proba]...] sur les sols acceptes. */
function sprinkle(r, list, keep) {
  for (let dx = -r.hx; dx <= r.hx; dx++) for (let dz = -r.hz; dz <= r.hz; dz++) {
    if (!footprint(r, dx, dz) || (keep && keep(dx, dz))) continue; const x = r.x + dx, z = r.z + dz, y = r.y + 1; if (!free(x, y, z) || !solid(x, y - 1, z)) continue;
    let h = hash(x, y, z, 65); for (const [b, p] of list) { if (h < p) { P(x, y, z, b); break; } h -= p; }
  }
}
/** Champignon geant. */
function shroom(x, y, z, h, r, o) {
  o = Object.assign({ stem: 'mushroom_stem', cap: 'red_mushroom_block', under: 'shroomlight', spots: 'mushroom_stem' }, o || {});
  const lean = o.lean || [0, 0];
  for (let k = 0; k < h; k++) { const a = Math.round(lean[0] * k / h), b = Math.round(lean[1] * k / h); Pf(x + a, y + k, z + b, o.stem); if (h > 7 && k < h * 0.4) for (const [vx, vz] of DIR4) Pf(x + a + vx, y + k, z + b + vz, o.stem); }
  const cx = x + lean[0], cz = z + lean[1], ty = y + h;
  for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) {
    const d = Math.hypot(a, b); if (d > r + 0.3) continue; const e = Math.round(Math.sqrt(Math.max(0, 1 - d * d / ((r + 0.5) * (r + 0.5)))) * r * 0.62);
    for (let q = Math.max(0, e - (d > r - 1.6 ? e : 1)); q <= e; q++) Pf(cx + a, ty + q, cz + b, hash(cx + a, q, cz + b, 66) < 0.1 ? o.spots : o.cap);
    if (d > r - 1.2) Pf(cx + a, ty - 1, cz + b, o.cap); else if (hash(a, 3, b, 67) < 0.22) Pf(cx + a, ty - 1, cz + b, o.under);
  }
}
/** Rouage vertical (plan selon axis) ou horizontal (axis 'y'). */
function gear(x, y, z, r, axis, m, o) {
  o = Object.assign({ hub: 'polished_blackstone', teeth: 1 }, o || {});
  const put = (a, b, mm) => axis === 'x' ? Pf(x, y + b, z + a, mm) : axis === 'z' ? Pf(x + a, y + b, z, mm) : Pf(x + a, y, z + b, mm);
  const n = Math.max(6, Math.round(r * 1.7));
  for (let a = -r - 2; a <= r + 2; a++) for (let b = -r - 2; b <= r + 2; b++) {
    const d = Math.hypot(a, b), t = (Math.atan2(b, a) + (o.ph || 0)) / (Math.PI * 2) * n, tooth = Math.abs(t - Math.round(t)) < 0.27;
    if (d <= 1.3) put(a, b, o.hub); else if (d > r - 1.4 && d <= r + 0.4) put(a, b, m); else if (d > r + 0.4 && d <= r + 1.5 && tooth) put(a, b, m);
    else if (d <= r) { const s = Math.abs(((Math.atan2(b, a) + (o.ph || 0)) / (Math.PI / 2) % 1 + 1) % 1); if (Math.min(s, 1 - s) * d * 1.57 < 0.7) put(a, b, o.spoke || m); }
  }
}
/** Chute de liquide le long d'un mur, avec bassin. */
function fall(x, yTop, yBot, z, fluid, w, axis) { for (let a = 0; a < (w || 1); a++) for (let q = yBot; q <= yTop; q++) { const px = axis === 'z' ? x : x + a, pz = axis === 'z' ? z + a : z; if (free(px, q, pz)) S(px, q, pz, fluid); } }
function pool(cx, cz, r, y, fluid, rim, o) {      // bassin encastre dans le sol (y = altitude du sol)
  o = o || {}; for (let a = -r - 1; a <= r + 1; a++) for (let b = -r - 1; b <= r + 1; b++) { const d = o.square ? Math.max(Math.abs(a), Math.abs(b)) : Math.hypot(a, b); if (d <= r + 0.3) { P(cx + a, y - 1, cz + b, o.bed || rim); P(cx + a, y, cz + b, fluid); } else if (d <= r + 1.3) P(cx + a, y, cz + b, rim); }
}
/** Squelette geant a demi enfoui : cotes le long de z. */
function ribs(x, y, z, n, w, rot, m) {
  m = m || 'bone_block'; frame(x, z, rot || 0, () => {
    for (let i = 0; i < n; i++) { const b = i * 3 - Math.floor(n * 1.5), s = 1 - Math.abs(i - (n - 1) / 2) / n; const W2 = Math.max(2, Math.round(w * s)), H2 = Math.round(w * 1.2 * s);
      for (const e of [-1, 1]) { for (let q = 0; q < H2; q++) Pz(e * Math.round(W2 * Math.sqrt(1 - Math.pow(q / (H2 + 0.5), 2) * 0.8)), y + q, b, `${m}${m === 'bone_block' ? '[axis=y]' : ''}`); for (let a = 1; a < W2 * 0.5; a++) Pz(e * a, y + H2, b, `${m}${m === 'bone_block' ? '[axis=x]' : ''}`); } }
    for (let b = -Math.floor(n * 1.5) - 1; b <= Math.floor(n * 1.5); b++) Pz(0, y + Math.round(w * 1.2), b, `${m}${m === 'bone_block' ? '[axis=z]' : ''}`);
  });
}
/** Grand crane tourne vers +z du repere. */
function skull(x, y, z, rot, m, eye) {
  m = m || 'bone_block'; eye = eye || 'shroomlight'; frame(x, z, rot || 0, () => {
    for (let a = -3; a <= 3; a++) for (let q = 0; q <= 6; q++) for (let b = -3; b <= 2; b++) {
      const d = (a * a) / 11 + ((q - 3.6) * (q - 3.6)) / 10 + (b * b) / 10; if (q >= 2 ? d > 1 : Math.abs(a) > 2 || b < -1) continue;
      if (b >= 1 && q === 4 && Math.abs(a) >= 1 && Math.abs(a) <= 2) { if (b === 1) Pz(a, y + q, b, Math.abs(a) === 1 ? eye : 'blackstone'); continue; }
      if (b >= 2 && q === 2 && a === 0) continue; if (q === 1 && b >= 1) { if (a % 2 === 0) Pz(a, y + q, b, `${m}`); else if (b === 1) Pz(a, y + q, b, 'blackstone'); continue; } if (q === 0 && (b > 1 || Math.abs(a) > 1)) continue; Pz(a, y + q, b, m); }
  });
}
/** Vitrail encastre et retroeclaire dans le mur : f = direction du mur vu de la salle. */
function window(x, y, z, f, w, h, colors, o) {
  o = Object.assign({ glow: 'sea_lantern', frame: STYLE.band || STYLE.main, tracery: null }, o || {}); const [vx, vz] = VEC[f], sx = vz !== 0 ? 1 : 0, sz = vx !== 0 ? 1 : 0;
  for (let a = -w - 1; a <= w + 1; a++) for (let q = -1; q <= h + 1; q++) {
    const top = h - Math.round(Math.pow(Math.abs(a) / (w + 0.5), 1.8) * w * 0.9), px = x + sx * a, pz = z + sz * a; const inn = Math.abs(a) <= w && q >= 0 && q <= top;
    if (!inn) { if (Math.abs(a) <= w + 1 && q <= top + 1 + (Math.abs(a) > w ? -1 : 0)) P(px, y + q, pz, o.frame); continue; }
    const k = o.fn ? o.fn(a, q, w, h) : colors[Math.floor(hash(Math.abs(a), q, w, 71) * colors.length)];
    if (o.tracery && (a === 0 || q === Math.floor(h * 0.55)) && w > 1) { P(px, y + q, pz, o.tracery); } else S(px, y + q, pz, `${k}_stained_glass`);
    P(px + vx, y + q, pz + vz, o.glow); if (at(px + 2 * vx, y + q, pz + 2 * vz) === VOID) P(px + 2 * vx, y + q, pz + 2 * vz, o.frame);
  }
}
const PEN = {};      // petits meubles
PEN.crate = (x, y, z) => Pf(x, y, z, hash(x, y, z, 72) < 0.5 ? 'barrel[facing=up]' : 'spruce_planks');
function clutter(x, y, z, n, list) { for (let i = 0; i < n; i++) { const a = Math.round((hash(x, i, z, 73) - 0.5) * 4), b = Math.round((hash(x, i, z, 74) - 0.5) * 4); if (free(x + a, y, z + b) && solid(x + a, y - 1, z + b)) { P(x + a, y, z + b, list[Math.floor(hash(x, i, z, 75) * list.length)]); if (hash(x, i, z, 76) < 0.25) Pf(x + a, y + 1, z + b, list[0]); } } }
/** Rayonnages : panneau de bibliotheque adosse, de hauteur h, avec montants et echelle eventuelle. */
function shelf(x, y, z, f, len, h, o) {
  o = Object.assign({ post: 'dark_oak_log', wood: 'dark_oak' }, o || {}); const rot = { south: 0, west: 1, north: 2, east: 3 }[f];
  frame(x, z, rot, () => { for (let a = 0; a < len; a++) for (let q = 0; q < h; q++) { const p = a % 4 === 0 || a === len - 1; const hh = hash(x + a, y + q, z, 77); Pz(a, y + q, 0, p ? o.post : hh < 0.12 ? `chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_5_occupied=true]` : 'bookshelf'); }
    for (let a = 0; a < len; a++) { Sf(a, y + h, 0, sl(o.wood)); if (a % 4 === 0) Sf(a, y + h - 1, 1, st(o.wood, 'north', 'top')); } });
}
/** Estrade a gradins concentriques (salle ronde ou carree). */
function dais(cx, y, cz, r, n, m, stair, o) {
  o = o || {}; for (let k = 0; k < n; k++) { const R1 = r - k; for (let a = -R1; a <= R1; a++) for (let b = -R1; b <= R1; b++) {
    const d = o.square ? Math.max(Math.abs(a), Math.abs(b)) : Math.hypot(a, b); if (d > R1 + 0.3) continue; const e = o.square ? d === R1 : d > R1 - 0.75;
    if (e) { const f = Math.abs(a) > Math.abs(b) ? (a > 0 ? 'west' : 'east') : (b > 0 ? 'north' : 'south'); S(cx + a, y + k, cz + b, Math.abs(a) === Math.abs(b) && o.square ? sl(stair) : st(stair, f)); } else P(cx + a, y + k, cz + b, typeof m === 'function' ? m(a, b) : m); } }
}
/** Trone monumental dos au mur : tourne vers f. */
function throne(x, y, z, f, o) {
  o = Object.assign({ m: STYLE.pil || STYLE.main, stair: STYLE.stair, gem: 'gold_block', cloth: 'red' }, o || {}); const rot = { south: 0, west: 1, north: 2, east: 3 }[f];
  frame(x, z, rot, () => { for (let a = -2; a <= 2; a++) for (let q = 0; q <= 6 - Math.abs(a); q++) Pz(a, y + q, -1, a === 0 && q > 1 && q < 5 ? `${o.cloth}_wool` : Math.abs(a) === 2 || q >= 5 - Math.abs(a) ? o.m : o.m);
    Pz(0, y + 7, -1, o.gem); Sf(1, y + 6, -1, st(o.stair, 'west')); Sf(-1, y + 6, -1, st(o.stair, 'east')); Sf(2, y + 5, -1, st(o.stair, 'west')); Sf(-2, y + 5, -1, st(o.stair, 'east'));
    for (const a of [-1, 0, 1]) Sf(a, y, 0, st(o.stair, 'north')); Pz(2, y, 0, o.m); Pz(-2, y, 0, o.m); Sf(2, y + 1, 0, st(o.stair, 'north')); Sf(-2, y + 1, 0, st(o.stair, 'north')); Sf(2, y, 1, st(o.stair, 'north')); Sf(-2, y, 1, st(o.stair, 'north')); });
}
/** Tapis avec lisere, de (x1,z1) a (x2,z2). */
function rug(x1, y, z1, x2, z2, a, b) { for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++) for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) { const e = x === x1 || x === x2 || z === z1 || z === z2; if (free(x, y, z) && solid(x, y - 1, z)) S(x, y, z, `${e ? b : a}_carpet`); } }
/** Tuyauterie : segments axiaux entre points. */
function pipe(pts, m, joint) { for (let i = 0; i + 1 < pts.length; i++) { const [a, b] = [pts[i], pts[i + 1]], n = Math.max(...a.map((v, k) => Math.abs(b[k] - v))); for (let t = 0; t <= n; t++) { const p = a.map((v, k) => v + Math.sign(b[k] - v) * Math.min(t, Math.abs(b[k] - v))); Pf(p[0], p[1], p[2], t === 0 || t === n ? joint || m : m); } } }
/** Cuve de verre : cylindre avec socle, liquide colore et eventuel contenu. */
function tank(x, y, z, r, h, o) {
  o = Object.assign({ glass: 'lime_stained_glass', fill: 'slime_block', base: 'waxed_weathered_cut_copper', stair: 'waxed_weathered_cut_copper', glow: 'verdant_froglight' }, o || {});
  for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) { const d = Math.hypot(a, b); if (d > r + 0.35) continue; const e = d > r - 0.7; Pf(x + a, y, z + b, o.base); Pf(x + a, y + h, z + b, o.base); for (let q = 1; q < h; q++) Pf(x + a, y + q, z + b, e ? o.glass : q === 1 || (a === 0 && b === 0 && q < h - 1) ? o.glow : q < h * 0.7 ? o.fill : 'air'); }
}
/** Obelisque. */
function obelisk(x, y, z, h, m, tip, stair) { stair = stair || STYLE.stair; for (const [vx, vz, f] of DIR4) Sf(x + vx, y, z + vz, st(stair, OPP[f])); for (let q = 0; q < h; q++) Pf(x, y + q, z, q % 4 === 3 ? STYLE.band || m : m); Pf(x, y + h, z, tip); }
/** Rails en travees. */
function track(x, y, z1, z2) { for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) if (free(x, y, z) && solid(x, y - 1, z)) S(x, y, z, hash(x, y, z, 78) < 0.15 ? 'gravel' : 'rail[shape=north_south]'); }
/** Etais de mine en travers d'un passage : montants, poutre, contrefiches. */
function shoring(x, y, z, hw, h, axis, wd) { const q = (u, v, b) => axis === 'x' ? Sf(x + u, y + v, z, b) : Sf(x, y + v, z + u, b); for (const e of [-1, 1]) { for (let v = 0; v < h; v++) q(e * hw, v, log(wd)); q(e * (hw - 1), h - 1, st(wd, axis === 'x' ? (e > 0 ? 'east' : 'west') : (e > 0 ? 'south' : 'north'), 'top')); } for (let u = -hw; u <= hw; u++) q(u, h, log(wd, axis)); q(0, h - 1, lantern(true)); }
/** Arbre cristallise / mort. */
function deadTree(x, y, z, h, m) { for (let k = 0; k < h; k++) Pf(x, y + k, z, m); for (let i = 0; i < 7; i++) { const a = Math.PI * 2 * i / 7 + hash(x, i, z, 79), L = 2 + Math.floor(hash(x, i, z, 80) * h * 0.4), b = Math.floor(h * (0.45 + 0.08 * i)); let px = x, pz = z; for (let k = 1; k <= L; k++) { px = Math.round(x + Math.cos(a) * k); pz = Math.round(z + Math.sin(a) * k); Pf(px, y + b + Math.floor(k * 0.6), pz, m); } } }
/** Sphere (astre, orbe). */
function orb(x, y, z, r, m) { for (let a = -Math.ceil(r); a <= r; a++) for (let b = -Math.ceil(r); b <= r; b++) for (let c = -Math.ceil(r); c <= r; c++) if (a * a + b * b + c * c <= (r + 0.3) * (r + 0.3)) Pf(x + a, y + b, z + c, m); }
/** Fresque murale : lignes de motifs, legende lettre -> bloc ; (x,y,z) coin haut gauche vu de face, dans l'epaisseur du mur. */
function mural(x, y, z, along, rows, key) { rows.forEach((row, j) => [...row].forEach((c, i) => { if (key[c]) { const px = along === 'x' ? x + i : x, pz = along === 'x' ? z : z + i; S(px, y - j, pz, key[c]); } })); }
/** Pont suspendu : planches, garde-corps et cordes entre deux points alignes. */
function ropeBridge(x, y, z1, z2, wd, hw) { hw = hw || 1; for (let z = z1; z <= z2; z++) { const sag = Math.round(Math.sin((z - z1) / (z2 - z1) * Math.PI) * 0); for (let a = -hw; a <= hw; a++) S(x + a, y - sag, z, sl(wd, 'top')); for (const e of [-1, 1]) if ((z - z1) % 3 === 0) Sf(x + e * (hw + 1), y + 1, z, `${wd}_fence`); else Sf(x + e * (hw + 1), y + 1, z, 'iron_chain[axis=z]'); for (const e of [-1, 1]) if ((z - z1) % 3 === 0) Sf(x + e * (hw + 1), y, z, `${wd}_planks`); } }
/** Piquet orne d'un crane, facon gobeline. */
function skullPole(x, y, z) { for (let q = 0; q < 3; q++) Sf(x, y + q, z, 'spruce_fence'); Sf(x, y + 3, z, 'skeleton_skull[rotation=2]'); }
/** Petite tente de toile. */
function stallTent(x, y, z, c) { for (let a = -2; a <= 2; a++) for (let b = -1; b <= 1; b++) for (const q of [2 - Math.abs(a)]) { Sf(x + a, y + q, z + b, `${(b + 9) % 2 ? c : 'white'}_wool`); } S(x, y, z, 'red_bed[facing=south,part=foot]'); C(x, y, z, x, y, z); Sf(x, y, z, 'hay_block'); }
/** Arche magique adossee, tournee vers f : renvoie la case a franchir. */
function portal(x, y, z, f, frame_, glass) { const [vx, vz] = VEC[f], sx = vz !== 0 ? 1 : 0, sz = vx !== 0 ? 1 : 0; for (let a = -1; a <= 1; a++) for (let q = 0; q <= 3; q++) { if (a !== 0 || q === 3) P(x + sx * a, y + q, z + sz * a, frame_); P(x + sx * a - vx, y + q, z + sz * a - vz, a === 0 && q < 3 ? glass : frame_); } for (let q = 0; q < 3; q++) S(x, y + q, z, 'air'); return [x, y, z]; }
/** Colosse assis (pharaon, roi nain, juge) tourne vers f : 5 de large, 11 de haut. */
function colossus(x, y, z, f, o) {
  o = Object.assign({ m: STYLE.main, stair: STYLE.stair, trim: 'gold_block', face: null, eye: null, crown: 'gold_block' }, o || {}); const rot = { south: 0, west: 1, north: 2, east: 3 }[f];
  frame(x, z, rot, () => {
    const B = (x1, y1, z1, x2, y2, z2, m) => { for (let a = x1; a <= x2; a++) for (let q = y1; q <= y2; q++) for (let b = z1; b <= z2; b++) Pz(a, y + q, b, m); };
    B(-3, 0, -2, 3, 3, 0, o.m); B(-3, 4, -2, 3, 8, -2, o.m); for (const e of [-1, 1]) { B(e * 3, 4, -1, e * 3, 5, 0, o.m); B(e < 0 ? -2 : 1, 0, 1, e < 0 ? -1 : 2, 3, 2, o.m); B(e < 0 ? -2 : 1, 0, 3, e < 0 ? -1 : 2, 0, 3, o.trim); Sf(e * 1, y + 4, 2, st(o.stair, 'north')); Sf(e * 2, y + 4, 2, st(o.stair, 'north')); B(e * 3, 5, 1, e * 3, 5, 2, o.m); }
    B(-2, 4, -1, 2, 8, 0, o.m); B(-2, 8, -1, 2, 8, 0, o.trim); B(-1, 9, -1, 1, 11, 0, o.face || o.m); if (o.eye) for (const e of [-1, 1]) P(e, y + 10, 0, o.eye); Sf(0, y + 9, 1, st(o.stair, 'north', 'top')); B(-1, 12, -1, 1, 12, 0, o.crown); B(0, 13, -1, 0, 13, 0, o.crown);
    for (const e of [-1, 1]) { Sf(e * 2, y + 9, 0, st(o.stair, e > 0 ? 'west' : 'east')); Sf(e * 2, y + 9, -1, st(o.stair, e > 0 ? 'west' : 'east')); }
  });
}
/** Murs d'une salle a ciel ouvert : fn(x, q, z, k) donne le bloc jusqu'a la hauteur h (k = abscisse le long du mur), barriere invisible au-dessus. */
function skyWall(r, h, fn) {
  for (let dx = -r.hx - 1; dx <= r.hx + 1; dx++) for (let dz = -r.hz - 1; dz <= r.hz + 1; dz++) {
    if (footprint(r, dx, dz) || ![-1, 0, 1].some(a => [-1, 0, 1].some(b => footprint(r, dx + a, dz + b)))) continue; const x = r.x + dx, z = r.z + dz;
    for (let q = 1; q <= r.h; q++) { if (at(x, r.y + q, z) <= AIR) continue; if (q > h) S(x, r.y + q, z, 'barrier'); else P(x, r.y + q, z, fn(x, q, z, Math.abs(dx) > Math.abs(dz) * r.hx / r.hz ? dz : dx)); }
  }
}
/** Toit retrousse a l'orientale, demi-largeurs hx, hz a l'egout ; n rangs ; coins releves. */
function eaves(x, y, z, hx, hz, n, stair, tip, ridge) {
  for (let k = 0; k < n; k++) { const a = hx - k, b = hz - k; if (a < 0 || b < 0) break; for (let u = -a; u <= a; u++) for (let w = -b; w <= b; w++) { const ex = Math.abs(u) === a, ez = Math.abs(w) === b; if (!ex && !ez) { if (k === n - 1) Pf(x + u, y + k, z + w, ridge || stair); continue; } if (ex && ez) Pf(x + u, y + k, z + w, sl(stair, 'top')); else Sf(x + u, y + k, z + w, st(stair, ex ? (u > 0 ? 'west' : 'east') : (w > 0 ? 'north' : 'south'))); } }
  for (const e of [-1, 1]) for (const f of [-1, 1]) { Sf(x + e * hx, y + 1, z + f * hz, sl(stair)); Sf(x + e * (hx + 1), y + 1, z + f * (hz + 1), sl(stair)); Sf(x + e * (hx + 1), y, z + f * (hz + 1), tip); }
}
/** Pagode pleine de decor : etages en retrait, poteaux d'angle, claires-voies lumineuses, toits retrousses. */
function pagoda(x, y, z, r, levels, o) {
  o = Object.assign({ post: 'stripped_mangrove_log[axis=y]', wall: 'white_terracotta', stair: 'dark_prismarine', light: 'ochre_froglight', grid: 'mangrove_trapdoor', tip: 'lantern[hanging=true]', gold: 'gold_block' }, o || {}); let q = y, R1 = r;
  for (let l = 0; l < levels; l++) { const h = 4 - (l > 1 ? 1 : 0); for (let v = 0; v < h; v++) for (let a = -R1; a <= R1; a++) for (let b = -R1; b <= R1; b++) { const e = Math.max(Math.abs(a), Math.abs(b)); if (e < R1) continue; const cor = Math.abs(a) === R1 && Math.abs(b) === R1, mid = Math.min(Math.abs(a), Math.abs(b)); Pf(x + a, q + v, z + b, cor ? o.post : v === 1 && mid < R1 && mid % 2 === 0 ? o.light : v === h - 1 ? 'mangrove_planks' : o.wall); if (cor) continue; if (v === 1 && mid % 2 === 0) { const f = Math.abs(a) === R1 ? (a > 0 ? 'east' : 'west') : (b > 0 ? 'south' : 'north'), [vx, vz] = VEC[f]; Sf(x + a + vx, q + v, z + b + vz, `${o.grid}[facing=${f},half=bottom,open=true]`); } }
    q += h; eaves(x, q, z, R1 + 2, R1 + 2, 3, o.stair, o.tip, o.stair === 'dark_prismarine' ? 'dark_prismarine' : o.gold); q += 2; R1 = Math.max(1, R1 - 1); }
  for (let v = 0; v < 4; v++) Pf(x, q + 1 + v, z, v % 2 ? o.gold : 'lightning_rod'); return q;
}
/** Aquarium encastre : vitre au ras du mur en (x, y, z), tournee vers f ; w = demi-largeur, h hauteur, d profondeur d'eau ; coraux et lumieres au fond. */
function aquarium(x, y, z, f, w, h, d, o) {
  o = Object.assign({ glass: 'light_blue_stained_glass', back: 'prismarine 60%, dark_prismarine 40%', frame: 'prismarine_bricks' }, o || {}); const [vx, vz] = VEC[f], sx = vz !== 0 ? 1 : 0, sz = vx !== 0 ? 1 : 0;
  const c = ['tube_coral_block', 'brain_coral_block', 'bubble_coral_block', 'fire_coral_block', 'horn_coral_block'];
  for (let a = -w - 1; a <= w + 1; a++) for (let q = -1; q <= h; q++) for (let k = 0; k <= d + 1; k++) {
    const px = x + sx * a + vx * k, pz = z + sz * a + vz * k, e = Math.abs(a) > w || q < 0 || q === h || k === d + 1, u = hash(px, y + q, pz, 61);
    if (k === 0) { if (e) P(px, y + q, pz, o.frame); else S(px, y + q, pz, o.glass); continue; }
    if (e) { P(px, y + q, pz, (k === d + 1 && u < 0.06) || (q === h && u < 0.3) ? 'sea_lantern' : k === d + 1 && u < 0.3 ? c[Math.floor(u * 50) % 5] : o.back); continue; }
    if (q === 0) { P(px, y, pz, u < 0.3 ? c[Math.floor(u * 100) % 5] : u < 0.36 ? 'sea_lantern' : 'sand'); continue; }
    const g = hash(px, 7, pz, 62); if (g < 0.16 && q < 1 + g * 6 * h) S(px, y + q, pz, q + 1 >= 1 + g * 6 * h || q === h - 1 ? 'kelp[age=25]' : 'kelp_plant'); else if (q === 1 && g < 0.4) S(px, y + q, pz, ['tube_coral', 'brain_coral', 'bubble_coral', 'fire_coral', 'horn_coral', 'sea_pickle'][Math.floor(g * 40) % 6] + (Math.floor(g * 40) % 6 === 5 ? '[pickles=3,waterlogged=true]' : '[waterlogged=true]')); else S(px, y + q, pz, 'water');
  }
}
/** Livre geant ouvert, flottant, d'axe x : w = demi-envergure, l longueur. */
function bigBook(x, y, z, w, l, cover, o) { for (let a = -w; a <= w; a++) for (let b = 0; b < l; b++) { const q = a === 0 ? 0 : Math.abs(a) === 1 ? 1 : 1 + (Math.abs(a) > w - 1 ? 0 : 0); Pf(x + a, y + q - 1, z + b, cover); if (a) P(x + a, y + q, z + b, hash(x + a, y, z + b, 63) < 0.12 ? 'light_gray_concrete' : 'white_concrete'); } }
