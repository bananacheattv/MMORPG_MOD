// Jardins Suspendus : terrasses de marbre et de verdure a ciel ouvert, bassins, haies, passerelles au-dessus du vide. Montee en gradins.
SEED = 26; grid(-64, -30, -12, 64, 58, 206);
const MARB = 'mmorpg:marbre 60%, calcite 25%, smooth_quartz 15%', OLD = 'calcite 40%, moss_block 18%, smooth_quartz 22%, mossy_stone_bricks 20%', HEDGE = 'azalea_leaves[persistent=true] 55%, flowering_azalea_leaves[persistent=true] 20%, oak_leaves[persistent=true] 25%';
const FL = [['pink_petals[flower_amount=4]', 0.05], ['short_grass', 0.12], ['allium', 0.015], ['oxeye_daisy', 0.02], ['pink_tulip', 0.015], ['white_tulip', 0.012], ['fern', 0.04]];
STYLE = {
  main: OLD, stair: 'quartz', base: 'smooth_quartz', band: 'chiseled_quartz_block', panel: 'moss_block 45%, mossy_stone_bricks 30%, calcite 25%', pil: 'quartz_pillar[axis=y]', pilStair: 'smooth_quartz', rib: 'smooth_quartz', ceil: 'calcite 60%, moss_block 40%', step: 6, frame: 'smooth_quartz', gate: 'birch_fence', trap: 'birch',
  floor: flTiles('smooth_quartz', 'polished_diorite', 'mossy_stone_bricks', 2),
  sconce: (x, y, z, f) => { if (hash(x, y, z, 3) < 0.5) { S(x, y, z, `glow_lichen[${f}=true]`); } }, niche: (x, y, z, f) => { const h = hash(x, y, z, 9); if (h < 0.35) S(x, y, z, 'flowering_azalea'); else if (h < 0.6) S(x, y, z, 'azalea'); else if (h < 0.7) S(x, y, z, 'potted_blue_orchid'); },
  cave: caveDress({ dens: 0, drape: glowVine, drapeDens: 0.03 }),
};
const G = { block: 'birch_fence', frame: 'smooth_quartz' };
const garden = (dx, dz, r, x, z) => { const n = vnoise(x, z, 6, 3); return n < 0.7 ? 'grass_block' : 'moss_block'; };
// ---------------------------------------------------------------- volumes ; les jardins sont ouverts sur le ciel, sur trois niveaux
const ent = room({ name: 'Grotte des Nymphes', kind: 'entree', x: 0, z: 5, shape: 'cyl', r: 9, h: 7, roof: 'dome', rise: 5, floor: flRings(['smooth_quartz', 'prismarine_bricks', 'polished_diorite'], 'moss_block', 2) });
stairs(0, 0, 15, 'south', 4, { hw: 2, h: 6 });
const jar = room({ name: 'Jardin des Eaux', kind: 'nef', x: 0, y: 4, z: 46, hx: 30, hz: 27, h: 34, sky: true, floor: garden });
const ser = room({ name: 'Serre aux Orchidées', x: -45, y: 4, z: 42, hx: 11, hz: 14, h: 8, roof: 'gable', rise: 8, axis: 'z' }); hall(-31, 42, -34, 42, 4, { hw: 2 });
const roc = room({ name: 'Grotte aux Miroirs', x: 45, y: 4, z: 42, shape: 'oct', r: 12, h: 8, roof: 'dome', rise: 6 }); hall(31, 42, 34, 42, 4, { hw: 2 });
stairs(0, 4, 74, 'south', 6, { hw: 4, h: 10 });
const lab = room({ name: 'Parterres du Pas Unique', x: 0, y: 10, z: 96, hx: 20, hz: 16, h: 26, sky: true, floor: garden });
const pav = room({ name: 'Pavillon des Glycines', x: -36, y: 10, z: 96, shape: 'oct', r: 11, h: 7, roof: 'dome', rise: 6 }); hall(-21, 96, -25, 96, 10, { hw: 2 });
const abi = room({ name: 'L\'Abîme Fleuri', x: 38, y: 10, z: 104, hx: 14, hz: 26, h: 24, sky: true }); hall(21, 88, 24, 88, 10, { hw: 2 });
const vide = pit(24, 83, 52, 126, 10, -16, 'water', 3); 
hall(23, 128, 11, 128, 10, { hw: 1 }); const ros = room({ name: 'Roseraie du Gardien', x: 0, y: 10, z: 134, shape: 'cyl', r: 13, h: 24, sky: true, floor: flRings(['moss_block', 'smooth_quartz', 'grass_block'], 'moss_block', 3) });
hall(0, 113, 0, 121, 10, { hw: 2 });
hall(0, 148, 0, 158, 10, { hw: 5, h: 10, rise: 4, name: 'Arche des Saisons' });
const som = room({ name: 'Couronne du Jardin', kind: 'boss', x: 0, y: 10, z: 180, shape: 'cyl', r: 21, h: 30, sky: true, floor: flStar('moss_block', 'smooth_quartz', flRings(['grass_block', 'polished_diorite', 'grass_block', 'moss_block'], 'smooth_quartz', 4), 8, 8) });
shell(); arena(som, { deep: 'calcite' }); ambiance(6, 11); spawnAt(0, 1, -1, 0);
mood({ ciel: { sun: 68, clouds: '#a0ffd8d0', light: '#ffe8d8' }, ambient: '#4a4a40', tint: '#fff0c8', fog: '#f0c8a0', start: 30, end: 130, sky: '#f2a878', water: '#3fc0b8', particle: ['cherry_leaves', 0.0016], sound: 'cave' });

// murs des jardins : balustrades et arcades au lieu de parois nues
const wallTop = (r, y, o) => { for (let dx = -r.hx - 1; dx <= r.hx + 1; dx++) for (let dz = -r.hz - 1; dz <= r.hz + 1; dz++) { if (footprint(r, dx, dz) || ![-1, 0, 1].some(a => [-1, 0, 1].some(b => footprint(r, dx + a, dz + b)))) continue; const x = r.x + dx, z = r.z + dz; for (let q = 1; q <= r.h; q++) { const v = r.y + q; if (at(x, v, z) <= AIR) continue; if (q > o.h) S(x, v, z, 'barrier'); else if (q === o.h) P(x, v, z, 'smooth_quartz'); else if (q > 2 && (dx + dz) % 6 !== 0 && q < o.h - 1) P(x, v, z, HEDGE); else P(x, v, z, (dx + dz) % 6 === 0 ? 'quartz_pillar[axis=y]' : OLD); } } };
for (const r of [jar, lab, abi, ros]) wallTop(r, r.y, { h: r === jar ? 9 : 7 }); wallTop(som, 10, { h: 8 });
const arbre = (x, y, z, s) => { origin(0, 0, 0); tree(x, y, z, s, 1); };
const bosq = (x, y, z, c, h, r) => { for (let q = 0; q < h; q++) Pf(x, y + q, z, 'cherry_log[axis=y]'); for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) for (let q = -2; q <= 2; q++) { const d = (a * a + b * b) / (r * r) + q * q / 5; if (d < 0.75 + 0.4 * hash(x + a, y + q, z + b, 5)) Pf(x + a, y + h + q, z + b, c); } };
const CH = 'cherry_leaves[persistent=true]', AZ = 'flowering_azalea_leaves[persistent=true]';

// ---------------------------------------------------------------- grotte d'entree
ring(0, 5, 6, 6, 0, (x, z) => column(x, 1, z, {})); pool(0, 5, 2, 0, 'water', 'smooth_quartz', { bed: 'sea_lantern' }); drapes(ent, 0.06, glowVine, 4);
// ---------------------------------------------------------------- jardin des eaux : grand bassin, cascades en gradins, allees, topiaires
for (let x = -30; x <= 30; x++) for (let z = 19; z <= 73; z++) { const a = Math.abs(x) <= 2 || Math.abs(z - 42) <= 2, b = Math.hypot(x, z - 46); if (a || Math.abs(b - 13) < 1.6) P(x, 4, z, (x + z) % 2 ? 'smooth_quartz' : 'polished_diorite'); }
pool(0, 46, 9, 4, 'water', 'smooth_quartz', { bed: 'prismarine' }); for (let k = 0; k < 3; k++) { dais(0, 5 + k, 46, 5 - k * 1.5 | 0, 1, 'smooth_quartz', 'smooth_quartz'); } for (let q = 7; q <= 14; q++) P(0, q, 46, 'quartz_pillar[axis=y]'); for (const [r2, y] of [[4, 9], [2, 13]]) for (let a = -r2; a <= r2; a++) for (let b = -r2; b <= r2; b++) { const d = Math.hypot(a, b); if (d <= r2 + 0.3 && d > 0) { P(a, y, 46 + b, 'smooth_quartz'); S(a, y + 1, 46 + b, d > r2 - 0.7 ? sl('smooth_quartz') : 'water'); } } S(0, 15, 46, 'sea_lantern');
for (const [vx, vz] of DIR4) { fall(vx * 5, 9, 5, 46 + vz * 5, 'water', 1); fall(vx * 3, 13, 11, 46 + vz * 3, 'water', 1); S(vx * 4, 10, 46 + vz * 4, 'water'); S(vx * 2, 14, 46 + vz * 2, 'water'); }
for (let z = 33; z <= 59; z++) for (const a of [-1, 0, 1]) if (Math.hypot(a, z - 46) <= 10 && Math.hypot(a, z - 46) > 6) S(a, 4, z, 'smooth_quartz');
for (const [x, z] of [[-22, 28], [22, 28], [-22, 64], [22, 64], [-14, 26], [14, 26]]) bosq(x, 5, z, Math.abs(x) > 20 ? CH : AZ, 6 + Math.abs(x) % 3, 5); for (const [x, z] of [[-9, 24], [9, 24], [-9, 68], [9, 68], [-26, 48], [26, 48], [-26, 36], [26, 36]]) { for (let q = 0; q < 4; q++) Pf(x, 5 + q, z, HEDGE); for (const [a, b] of DIR4) { Pf(x + a, 5, z + b, HEDGE); Pf(x + a, 6, z + b, HEDGE); } S(x, 9, z, 'ochre_froglight'); }
sprinkle(jar, FL); mirror([4], (x) => { for (const z of [22, 30, 62, 70]) { S(x, 5, z, 'quartz_block'); S(x, 6, z, 'lantern[hanging=false]'); } });
cCercles(jar, gate(0, 10, 79, 'x', { w: 5, h: 5, ...G, reach: 5 }), [[-16, 5, 36], [16, 5, 36], [0, 5, 66]], [[-20, 5, 44], [20, 5, 44], [-6, 5, 62], [6, 5, 62], [-12, 5, 30], [12, 5, 30], [10, 5, 60]], { title: 'LES ROSES DES VENTS' }); for (const [x, z] of [[-16, 36], [16, 36], [0, 66]]) for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) if (Math.hypot(a, b) <= 3.3) { P(x + a, 4, z + b, Math.hypot(a, b) > 2.3 ? 'pink_glazed_terracotta' : 'smooth_quartz'); S(x + a, 5, z + b, 'air'); S(x + a, 6, z + b, 'air'); }

// ---------------------------------------------------------------- serre : lumieres
eLumieres(ser, null, { off: 'moss_block', on: 'pearlescent_froglight', rim: 'smooth_quartz', title: 'LES NYMPHÉAS DORMANTS' }); for (let z = 30; z <= 54; z += 4) for (let q = 5; q <= 12; q++) for (const e of [-1, 1]) if (at(-45 + e * 12, q, z) > AIR && q > 6 && z !== 42) S(-45 + e * 12, q, z, 'lime_stained_glass');
for (const z of [31, 35, 49, 53]) mirror([9], (a) => { bosq(-45 + a, 5, z, AZ, 3, 2); }); chest(-45, 5, 54, 'north', 0); sprinkle(ser, [['potted_blue_orchid', 0.02]], (a, b) => Math.abs(a) < 7 && Math.abs(b) < 7); drapes(ser, 0.05, glowVine, 4); for (const z of [34, 50]) hangLantern(-45, 12, z);
// ---------------------------------------------------------------- grotte aux miroirs : rayons
eRayons(roc, null, 39, 4, 37, MAPS.rayons[1], { cell: 2, stand: 'smooth_quartz', wall: HEDGE, wallSlab: 'smooth_quartz', off: 'light_blue_stained_glass', on: 'sea_lantern', emit: 'ochre_froglight', color: 0xFFE070, title: 'LE CHEMIN DU SOLEIL' }); ring(45, 42, 10, 8, 0.39, (x, z) => column(x, 5, z, { h: 6 })); hangLantern(45, 14, 42); chest(55, 5, 42, 'west', 0);
// ---------------------------------------------------------------- parterres : dalles a fouler
const gLab = gate(0, 10, 115, 'x', { w: 3, h: 4, ...G });
eDalles(lab, gLab, -5, 10, 84, flipZ(MAPS.dalles[0]), { off: 'polished_diorite', on: 'ochre_froglight', rim: 'moss_block', block: HEDGE, title: 'LE PARTERRE DU PAS UNIQUE' }); for (let x = -8; x <= 7; x++) for (let z = 81; z <= 96; z++) if (x < -5 || x > 4 || z < 84 || z > 93) P(x, 10, z, 'smooth_quartz');
for (const [x, z] of [[-15, 86], [15, 104], [-14, 106], [14, 84]]) bosq(x, 11, z, CH, 5, 4); for (let k = 0; k < 24; k++) { const z = 98 + (k % 3) * 4, x = -10 + (k >> 3) * 0 + (k % 8) * 3 - 1; if (Math.abs(x) > 2) { Pf(x, 11, z, HEDGE); Pf(x, 12, z, HEDGE); } } sprinkle(lab, FL, (a, b) => Math.abs(a) < 8 && b < 1); for (const [x, z] of [[-10, 88], [10, 96], [3, 108], [-3, 108]]) { S(x, 11, z, 'quartz_block'); S(x, 12, z, 'lantern[hanging=false]'); }
// ---------------------------------------------------------------- pavillon : vitrail de glycines
eVitrail(pav, null, { x: -45, y: 13, z: 86, along: 'x' }, { x: -33, y: 13, z: 86, along: 'x' }, { w: 3, h: 3, cell: 2, colors: ['pink_wool', 'purple_wool', 'white_wool', 'yellow_wool'], rim: 'smooth_quartz', title: 'LA TAPISSERIE DE FLEURS' });
for (let x = -47; x <= -25; x++) for (let q = 11; q <= 20; q++) if (free(x, q, 85)) P(x, q, 85, HEDGE); for (let x = -48; x <= -24; x++) for (let q = 11; q <= 20; q++) if (free(x, q, 86) && at(x, q, 86) === AIR && (x > -38 && x < -34)) P(x, q, 86, HEDGE); for (const x of [-46, -26]) column(x, 11, 88, {}); ring(-36, 96, 8, 6, 0.6, (x, z) => { if (z > 94) column(x, 11, z, {}); }); drapes(pav, 0.08, glowVine, 4); chest(-36, 11, 105, 'north', 0);
// ---------------------------------------------------------------- abime : parcours de jardinieres suspendues
const jd = (x, y, z, w, d, c) => { plat(x, y, z, w, d, 'moss_block', 'smooth_quartz'); if (w > 2 && d > 2) { Sf(x, y + 1, z, 'pink_tulip'); Sf(x + w - 1, y + 1, z + d - 1, 'allium'); } for (let q = y + 1; q < 34; q++) if (w > 2) Sf(x + w - 1, q, z, 'iron_chain[axis=y]'); };
F(24, 10, 79, 52, 10, 85, 'smooth_quartz'); jd(40, 10, 88, 2, 2); jd(44, 11, 90, 3, 3); jd(48, 12, 94, 2, 2); jd(45, 13, 97, 1, 2); const bj = { a: pads(41, 13, 98, 2, 2), b: pads(38, 13, 99, 2, 2) }; bj.a.concat(bj.b).forEach(p => S(...p, 'pink_stained_glass')); jd(33, 13, 99, 3, 3); jd(29, 14, 103, 2, 2); jd(27, 15, 107, 3, 2);
const cj = [pads(31, 15, 108, 2, 2), pads(35, 15, 109, 2, 2), pads(39, 15, 110, 2, 2)]; cj.flat().forEach(p => S(...p, 'azalea_leaves[persistent=true]')); jd(43, 15, 111, 3, 3); jd(47, 14, 115, 2, 2); jd(44, 13, 118, 2, 1); jd(40, 12, 119, 2, 2); jd(36, 11, 121, 2, 2);
const gAb = gate(21, 10, 128, 'z', { w: 1, h: 3, ...G }); F(24, 10, 125, 52, 10, 130, 'smooth_quartz');
pCourse({ title: 'LES JARDINIÈRES DU VIDE', hint: 'De jardinière en jardinière, au-dessus des cascades', box: [23, -16, 78, 53, 34, 131], gate: gAb, start: [38, 11, 82, 0], fall: 6, points: [[44, 12, 90, 46, 15, 92], [33, 14, 99, 35, 17, 101], [43, 16, 111, 45, 19, 113]], end: [24, 11, 125, 52, 14, 130], blink: [bj], crumble: cj, size: [1, 1, 1] });
for (const z of [92, 104, 116]) { fall(24, 18, -12, z, 'water', 2, 'z'); fall(52, 18, -12, z + 5, 'water', 2, 'z'); } for (let k = 0; k < 26; k++) { const x = 25 + Math.floor(hash(k, 1, 1, 9) * 27), z = 86 + Math.floor(hash(k, 2, 1, 9) * 38); Sf(x, -12, z, 'lily_pad'); }
// ---------------------------------------------------------------- roseraie : gardien
cElite(ros, null, [[0, 11, 138], [-6, 11, 134], [6, 11, 134], [-4, 11, 128], [4, 11, 128]], { title: 'LE JARDINIER ÉTERNEL' }); ring(0, 134, 10, 8, 0.39, (x, z, a, i) => { for (let q = 0; q < 3; q++) Pf(x, 11 + q, z, HEDGE); S(x, 14, z, i % 2 ? 'ochre_froglight' : AZ); }); chest(9, 11, 142, 'north', 1);
bossDoor(0, 10, 153, 'x', { w: 5, h: 7, block: 'cherry_planks', frame: 'smooth_quartz', stair: 'smooth_quartz', key: 'ochre_froglight', off: 'moss_block', on: 'pearlescent_froglight', reach: 7 });
// ---------------------------------------------------------------- couronne : arbre-monde en fond, colonnade
ring(0, 180, 18, 12, Math.PI / 12, (x, z, a, i) => { if (z > 163) { column(x, 11, z, { r: 1, m: 'quartz_pillar[axis=y]', stair: 'smooth_quartz', h: 11 }); P(x, 22, z, 'chiseled_quartz_block'); S(x, 23, z, i % 2 ? 'ochre_froglight' : 'pearlescent_froglight'); } }); for (let k = 0; k < 120; k++) { const a = k / 120 * Math.PI * 2, x = Math.round(Math.cos(a) * 18), z = 180 + Math.round(Math.sin(a) * 18); Pf(x, 22, z, 'smooth_quartz'); if (k % 3 === 0) { Pf(x, 21, z, HEDGE); if (k % 6 === 0) Pf(x, 20, z, HEDGE); } }
for (const [x, z] of [[-13, 192], [13, 192], [-15, 172], [15, 172]]) bosq(x, 11, z, CH, 8, 5); chest(-3, 11, 197, 'north', 2); chest(3, 11, 197, 'north', 1); sprinkle(som, FL, (a, b) => Math.hypot(a, b) < 8);
done();
