// Catacombes de la Liche : cathedrale souterraine. Nef centrale, deux boucles laterales, hypogee sous le dallage, rotonde du boss.
SEED = 35; grid(-66, -30, -12, 66, 48, 190);
STYLE = {
  main: 'deepslate_bricks 72%, cracked_deepslate_bricks 10%, deepslate_tiles 18%', stair: 'deepslate_brick', base: 'polished_deepslate', band: 'chiseled_deepslate', trap: 'dark_oak', panel: 'deepslate_tiles 80%, cracked_deepslate_tiles 20%',
  pil: 'polished_tuff', pilStair: 'polished_tuff', corniceStair: 'polished_tuff', archStair: 'polished_tuff', rib: 'tuff_bricks', ceil: 'deepslate_tiles 75%, deepslate_bricks 25%', step: 6, sill: 1, frame: 'polished_tuff', gate: 'iron_bars',
  floor: flTiles('polished_deepslate', 'polished_andesite', 'tuff_bricks', 2),
  sconce: (x, y, z, f, p, r) => { if (r.kind === 'couloir' ? hash(x, y, z, 3) < 0.55 : hash(x, y, z, 3) < 0.7) { S(x, y, z, `polished_tuff_wall`); S(x, y + 1, z, 'soul_lantern[hanging=false]'); } },
  niche: (x, y, z, f, p, r) => { const h = hash(x, y, z, 9); if (r.kind === 'nef') { if (h < 0.7) { S(x, y, z, `skeleton_skull[rotation=${{ north: 0, south: 8, east: 4, west: 12 }[f]}]`); } return; } if (h < 0.22) candles(x, y, z, 'white'); else if (h < 0.4) S(x, y, z, 'cobweb'); else if (h < 0.5) S(x, y, z, 'skeleton_skull[rotation=4]'); },
};
const bone = 'bone_block[axis=y] 70%, bone_block[axis=x] 30%', PURP = ['purple', 'magenta', 'blue', 'light_blue'];

// ---------------------------------------------------------------- volumes
const narthex = room({ name: 'Narthex', kind: 'entree', x: 0, z: 6, shape: 'oct', r: 9, h: 8, roof: 'dome', rise: 5, floor: flStar('polished_tuff', 'polished_blackstone', 'polished_deepslate', 8, 6) });
hall(0, 15, 0, 22, 0, { hw: 3, h: 6, rise: 3 });
const nef = room({ name: 'Nef des Âmes', kind: 'nef', x: 0, z: 50, hx: 14, hz: 28, h: 15, roof: 'nave', nave: 7, rise: 11, axis: 'z', floor: flRunner('purple_terracotta', 'polished_tuff', flTiles('polished_deepslate', 'polished_andesite', null, 2), 2) });
// boucle ouest : vitraux puis nef noyee
hall(-15, 32, -21, 32, 0);
const vit = room({ name: 'Chapelle des Vitraux', x: -32, z: 32, hx: 10, hz: 9, h: 10, roof: 'point', rise: 6, axis: 'x' });
hall(-32, 41, -32, 46, 0);
const noy = room({ name: 'Nef Noyée', x: -34, z: 65, hx: 12, hz: 18, h: 11, roof: 'point', rise: 7, axis: 'z' });
hall(-15, 74, -22, 74, 0);
// boucle est : ossuaire puis orgue
hall(15, 32, 21, 32, 0);
const oss = room({ name: 'Ossuaire', x: 34, z: 32, shape: 'oct', r: 12, h: 9, roof: 'dome', rise: 7, floor: flRings(['polished_deepslate', 'deepslate_tiles', 'polished_tuff'], 'polished_blackstone', 2) });
hall(34, 44, 34, 48, 0);
const org = room({ name: 'Tribune de l\'Orgue', x: 34, z: 62, hx: 12, hz: 14, h: 13, roof: 'point', rise: 7, axis: 'z' });
hall(15, 66, 22, 66, 0);
// hypogee sous la nef
const e1 = stairs(-11, 0, 70, 'north', -16, { hw: 1, h: 5 });
const ante = room({ name: 'Hypogée', kind: 'couloir', x: 0, y: -16, z: 50, hx: 15, hz: 4, h: 6, roof: 'barrelx', rise: 3 });
const gar = room({ name: 'Salle des Trois Gardiens', x: 0, y: -16, z: 35, hx: 13, hz: 10, h: 8, roof: 'step', rise: 3 });
hall(0, 25, 0, 19, -16);
const eli = room({ name: 'Tombeau du Champion', x: 0, y: -16, z: 6, shape: 'cyl', r: 13, h: 7, roof: 'dome', rise: 2, floor: flStar('crying_obsidian', 'polished_blackstone', flRings(['polished_deepslate', 'deepslate_tiles'], 'polished_tuff', 2), 6, 6) });
// antre
hall(0, 78, 0, 90, 0, { hw: 4, h: 8, rise: 4, kind: 'couloir', name: 'Porte des Sceaux' });
const ant = room({ name: 'Rotonde de la Liche', kind: 'boss', x: 0, z: 115, shape: 'cyl', r: 25, h: 15, roof: 'dome', rise: 17, pilasters: 16, floor: flStar('purple_terracotta', 'crying_obsidian', flRings(['polished_deepslate', 'deepslate_tiles', 'polished_deepslate', 'polished_andesite'], 'polished_blackstone', 3), 8, 9) });
hall(0, 140, 0, 146, 0);
const tre = room({ name: 'Reliquaire', kind: 'tresor', x: 0, z: 154, shape: 'oct', r: 8, h: 7, roof: 'dome', rise: 5 });
const n1 = pit(-45, 52, -23, 78, 0, -8, 'water', 5);
shell(); arena(ant); ambiance(5, 9); spawnAt(0, 1, 2, 0);
mood({ ambient: '#2c2a40', tint: '#c8e8ff', fog: '#0c0a18', start: 20, end: 130, water: '#2a4a8a', particle: ['white_ash', 0.004], sound: 'soul_sand_valley' });

// ---------------------------------------------------------------- narthex
for (const [a, b] of [[-5, 2], [5, 2], [-5, 10], [5, 10]]) column(a, 1, b, { r: 0 });
chandelier(0, 8, 6, 2, { soul: true, ring: 'dark_oak_fence' });
sarcophagus(-7, 1, 6, 0, { emblem: 'chiseled_tuff_bricks' }); sarcophagus(7, 1, 6, 0, { emblem: 'chiseled_tuff_bricks', open: true });

// ---------------------------------------------------------------- nef : piliers composes, triforium, vitraux, gisants, lustres
for (let z = 26; z <= 74; z += 8) mirror([8], (x, s) => {
  column(x, 1, z, { r: 1, band: 9, trap: 'dark_oak' });
  for (let q = 1; q <= 12; q++) Pf(x - s * 2, q, z, q % 6 === 0 ? 'chiseled_tuff_bricks' : 'polished_tuff');
  S(x - s * 3, 9, z, 'polished_tuff_wall'); S(x - s * 3, 10, z, 'soul_lantern[hanging=false]');
  wallBanner(x - s * 3, 7, z, 'purple', s > 0 ? 'west' : 'east');
  // arcs entre piliers
  if (z < 74) for (let k = 1; k <= 7; k++) { const t = Math.abs(k - 4), h = 12 - Math.round(t * t * 0.28); for (let q = h; q <= 12; q++) Pf(x, q, z + k, q === h ? 'polished_tuff' : 'tuff_bricks'); if (t > 0) Sf(x, h - 1, z + k, st('polished_tuff', k < 4 ? 'north' : 'south', 'top')); Pf(x, 13, z + k, 'chiseled_tuff_bricks'); }
});
for (let z = 38; z <= 70; z += 16) chandelier(0, 13, z, 3, { soul: true, ring: 'dark_oak_fence' });
for (const z of [30, 46, 54, 62]) mirror([15], (x, s) => { if (z !== 30) window(x, 5, z, s > 0 ? 'east' : 'west', 2, 7, PURP, { frame: 'polished_tuff', glow: 'pearlescent_froglight', tracery: 'polished_tuff' }); });
for (const z of [28, 36, 52, 60, 68]) mirror([4], (x) => { for (let k = 0; k < 3; k++) if (z !== 60) { S(x, 1, z + k - 1, st('dark_oak', 'north')); S(x + (x > 0 ? 1 : -1), 1, z + k - 1, st('dark_oak', 'north')); } });
sarcophagus(11, 1, 46, 0, { emblem: 'chiseled_deepslate' }); sarcophagus(11, 1, 55, 0, { emblem: 'chiseled_deepslate' });
for (const z of [27, 41, 57, 71]) mirror([3], (x) => { S(x, 1, z, 'polished_tuff_wall'); candles(x, 2, z, 'purple'); });
for (let z = 65; z <= 71; z++) Sf(-9, 1, z, 'iron_bars'); Sf(-13, 1, 71, 'iron_bars');
// chevet : la grande porte et le verrou aux symboles
const porte = gate(0, 0, 80, 'x', { w: 5, h: 7, block: 'polished_blackstone_bricks', frame: 'polished_tuff', stair: 'polished_tuff', key: 'crying_obsidian', reach: 6 });
statue(-6, 1, 75, 'north', { m: 'polished_tuff', stair: 'polished_tuff', weapon: 'spear', eyes: 'crying_obsidian' }); statue(6, 1, 75, 'north', { m: 'polished_tuff', stair: 'polished_tuff', weapon: 'spear', eyes: 'crying_obsidian' });

// ---------------------------------------------------------------- chapelle des vitraux
const gVit = gate(-32, 0, 43, 'x', { w: 3, h: 4 });
eVitrail(vit, gVit, { x: -40, y: 4, z: 22, along: 'x' }, { x: -30, y: 4, z: 22, along: 'x' }, { w: 3, h: 3, cell: 2, colors: ['red_stained_glass', 'blue_stained_glass', 'yellow_stained_glass', 'lime_stained_glass'], rim: 'polished_tuff' });
F(-41, 3, 21, -24, 10, 21, 'sea_lantern'); F(-33, 3, 22, -31, 10, 22, 'polished_tuff');
for (const x of [-42, -32, -22]) column(x, 1, 24, {});
for (const x of [-37, -27]) { dais(x, 1, 26, 1, 1, 'polished_tuff', 'polished_tuff', { square: true }); }
S(-32, 1, 26, 'polished_tuff'); candles(-32, 2, 26, 'white'); chandelier(-32, 11, 32, 2, { soul: true });
for (const x of [-39, -25]) for (const z of [31, 34, 37]) for (let a = 0; a < 4; a++) Sf(x + a - 1, 1, z, st('dark_oak', 'south'));

// ---------------------------------------------------------------- nef noyee : parcours sur les gisants et les piliers effondres
const SAR = 'polished_tuff', path = [];
const pf = (x, y, z, w, d) => { plat(x, y, z, w, d, SAR, 'tuff_bricks'); for (let q = y - 2; q > -8; q--) if (Math.abs(x) > 0) Pf(x + (w >> 1), q, z + (d >> 1), 'tuff_bricks'); };
pf(-35, 0, 53, 3, 2); pf(-39, 0, 56, 2, 2); pf(-42, 1, 59, 2, 2); pf(-38, 1, 62, 1, 2); pf(-34, 1, 63, 2, 2);
pf(-30, 1, 65, 1, 1); pf(-26, 1, 66, 2, 3); pf(-29, 2, 71, 1, 1); pf(-33, 2, 72, 2, 1); pf(-37, 2, 73, 1, 1); pf(-41, 2, 74, 2, 2);
const bl = { a: pads(-38, 1, 76, 2, 2), b: pads(-34, 1, 77, 2, 2) }; [...bl.a, ...bl.b].forEach(p => S(...p, 'purple_stained_glass'));
F(-31, 0, 73, -22, 0, 79, 'polished_tuff');
const gNoy = gate(-19, 0, 74, 'z', { w: 3, h: 4 });
pCourse({ title: 'LA NEF NOYÉE', hint: 'Sautez de gisant en gisant ; les dalles violettes vont et viennent', box: [-46, -8, 47, -21, 12, 83], gate: gNoy, start: [-33, 1, 50, 0], fall: -2, points: [[-42, 1, 59, -40, 4, 60], [-26, 1, 66, -24, 4, 68], [-41, 2, 74, -40, 5, 75]], end: [-30, 1, 73, -22, 3, 79], blink: [bl], size: [1, 1, 1] });
for (const z of [55, 63, 71]) mirror([12], (dx) => { const x = -34 + dx; window(x + (dx > 0 ? 1 : -1), 4, z, dx > 0 ? 'east' : 'west', 1, 5, ['cyan', 'light_blue', 'blue'], { frame: 'polished_tuff' }); });
for (const [x, z] of [[-44, 54], [-24, 58], [-44, 68], [-24, 71]]) { brokenColumn(x, -7, z, 12, 'polished_tuff', 'polished_tuff'); }
drapes(noy, 0.02, chainFn, 5); for (const z of [56, 66, 76]) hangLantern(-34, 9, z, { soul: true });
ribs(-30, -7, 60, 5, 5, 0);

// ---------------------------------------------------------------- ossuaire : murs de cranes, pyramide d'os
const gOss = gate(34, 0, 46, 'x', { w: 3, h: 4 });
for (const p of oss.per || []) if (!p.open && !p.pil) for (let q = 2; q <= 7; q++) { const k = (q + p.x + p.z) % 3; P(p.x + p.vx, q, p.z + p.vz, k === 0 ? 'bone_block[axis=y]' : bone); if (k === 0 && hash(p.x, q, p.z, 8) < 0.45) Sf(p.x, q, p.z, `skeleton_wall_skull[facing=${OPP[p.f]}]`); }
dais(34, 1, 32, 3, 1, 'polished_tuff', 'polished_tuff'); skull(34, 2, 32, 2, 'bone_block', 'crying_obsidian');
ring(34, 32, 8, 4, Math.PI / 4, (x, z) => brazier(x, 1, z, { soul: true, big: true, base: 'polished_tuff', stair: 'polished_tuff' }));
chandelier(34, 10, 32, 3, { soul: true, ring: 'bone_block', hub: 'bone_block' });
cVagues(oss, gOss, [[27, 1, 32], [41, 1, 32], [34, 1, 25], [29, 1, 37], [39, 1, 37], [29, 1, 27], [39, 1, 27]], { title: 'LES MORTS SANS REPOS' });

// ---------------------------------------------------------------- orgue
const gOrg = gate(19, 0, 66, 'z', { w: 3, h: 4 });
for (let a = -9; a <= 9; a++) { const L = 11 - Math.round(Math.abs(Math.abs(a) - 5) * 1.1), x = 34 + a; for (let q = 3; q <= L + 2; q++) P(x, q, 75, q === L + 2 ? 'chiseled_copper' : a % 2 ? 'waxed_cut_copper' : 'waxed_copper_block'); if (a % 2 === 0) S(x, L + 3, 75, 'candle[candles=3,lit=true]'); }
F(24, 1, 74, 44, 2, 76, 'dark_oak_planks'); for (let a = -9; a <= 9; a++) Sf(34 + a, 3, 74, sl('dark_oak'));
F(31, 1, 72, 37, 1, 73, 'dark_oak_planks'); for (let a = 31; a <= 37; a++) { S(a, 2, 73, a % 2 ? 'quartz_block' : 'polished_blackstone'); } S(34, 1, 71, st('dark_oak', 'south'));
for (const x of [24, 44]) for (let q = 1; q < 12; q++) Pf(x, q, 74, 'dark_oak_log[axis=y]');
const kx = [27, 30, 34, 38, 41]; eMelodie(org, gOrg, [34, 1, 62], kx.map((x, i) => [x, 1, 66 + Math.abs(i - 2) * -1 + 1]), { title: 'LE REQUIEM', face: 'north' });
chandelier(34, 13, 60, 3, { soul: true }); for (const z of [52, 57]) for (const e of [-1, 1]) for (let a = 0; a < 5; a++) Sf(34 + e * (3 + a), 1, z, st('dark_oak', 'south'));
for (const z of [54, 62]) window(47, 4, z, 'east', 2, 7, PURP, { frame: 'polished_tuff', tracery: 'polished_tuff' });

// ---------------------------------------------------------------- hypogee
for (const x of [-9, 0, 9]) hangLantern(x, -9, 50, { soul: true }); sarcophagus(5, -15, 52, 1, {}); sarcophagus(11, -15, 52, 1, { open: true }); clutter(13, -15, 48, 6, ['bone_block', 'skeleton_skull[rotation=3]', 'cobweb']);
const T = { m: 'polished_tuff', stair: 'polished_tuff' };
const gGar = gate(0, -16, 23, 'x', { w: 3, h: 4 });
statue(-4, -15, 28, 'south', { ...T, weapon: 'sword' }); statue(4, -15, 28, 'south', { ...T, weapon: 'sword' }); statue(0, -15, 41, 'north', { ...T, weapon: 'lamp', soul: true });
const talk = [[-11, -14, 37], [0, -14, 38], [11, -14, 37]];
talk.forEach(([x, , z]) => { P(x, -15, z, 'chiseled_deepslate'); });
eMenteurs(gar, gGar, talk, [[-8, -14, 25], [0, -15, 32], [8, -14, 25]], { ok: 'gold_block', eye: 'lapis_block', hatch: 'chiseled_tuff_bricks', spawn: [[-5, -15, 35], [5, -15, 35]] });
for (const x of [-12, 12]) for (const z of [42, 30]) brazier(x, -15, z, { soul: true });
for (const x of [-7, 0, 7]) hangLantern(x, -8, 35, { soul: true });
ring(0, 6, 9, 6, 0.3, (x, z, a, i) => { if (z < 15) sarcophagus(x, -15, z, Math.abs(Math.cos(a)) > 0.7 ? 1 : 0, { open: i % 2 === 0, emblem: 'chiseled_deepslate' }); });
throne(0, -15, -6, 'south', { ...T, gem: 'crying_obsidian', cloth: 'purple' }); ring(0, 6, 11, 8, 0.2, (x, z) => Sf(x, -15, z, 'soul_lantern[hanging=false]'));
cElite(eli, null, [[0, -15, 2], [-6, -15, 6], [6, -15, 6], [-4, -15, 11], [4, -15, 11]], { title: 'LE CHAMPION EMBAUMÉ' });
chest(3, -15, -5, 'south', 1); chest(-22, 1, 34, 'east', 0); chest(43, 1, 26, 'west', 0); chest(-24, 1, 82, 'north', 0); chest(24, 1, 50, 'east', 0);

// ---------------------------------------------------------------- verrou : quatre symboles caches dans les ailes
const cl = [[-28, 5, 42], [34, 5, 19], [28, 5, 47], [-16, -12, 50]];
eCadrans(nef, null, [[-4, 2, 78], [-3, 2, 78], [3, 2, 78], [4, 2, 78]].map(([x, y, z]) => [x, y, 77]), cl, { title: 'LE VERROU DES ÂMES' });
[-4, -3, 3, 4].forEach(x => S(x, 1, 77, 'polished_tuff'));
[-3, -2, -1, 0, 1, 2, 3].forEach((x) => seal(x, 9 + (Math.abs(x) < 2 ? 1 : 0), 79)); sealedDoor(porte, 'polished_blackstone', 'pearlescent_froglight');

// ---------------------------------------------------------------- rotonde de la Liche
ring(0, 115, 21, 8, Math.PI / 8, (x, z, a) => { column(x, 1, z, { r: 1, h: 14, band: 8, trap: 'dark_oak' }); });
ring(0, 115, 21, 8, 0, (x, z, a, i) => { if (i % 2 === 1) { statue(x, 1, z, toward(x, z, 0, 115), { m: 'polished_tuff', stair: 'polished_tuff', weapon: i % 4 === 1 ? 'sword' : 'spear', eyes: 'crying_obsidian' }); } });
ring(0, 115, 15, 8, 0.4, (x, z) => brazier(x, 1, z, { soul: true }));
chandelier(0, 19, 115, 6, { soul: true, ring: 'bone_block', hub: 'crying_obsidian' }); chandelier(0, 23, 115, 3, { soul: true, ring: 'bone_block', hub: 'crying_obsidian' });
// reliquaire
dais(0, 1, 157, 3, 2, 'polished_tuff', 'polished_tuff', { square: true }); chest(0, 3, 157, 'north', 2); for (const x of [-3, 3]) brazier(x, 1, 153, { soul: true }); hangLantern(0, 8, 154, { soul: true }); clutter(-5, 1, 154, 5, ['gold_block', 'raw_gold_block']); clutter(5, 1, 154, 5, ['gold_block', 'raw_gold_block']);
cEmbuscade([-15, -17, 46, 15, -8, 54], [[4, -15, 50], [-3, -15, 49], [8, -15, 49]]);
