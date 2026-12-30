// Chateau d'Aeloria : zone 151 x 131 centree sur (0, -150), plateau y = 82 (y local 0 = cour).
// Enceinte grise a tours rondes coiffees d'ardoise, palais blanc a toits de cuivre, donjon a fleche.
SEED = 101;
const WALL = 'stone_bricks 46%, cracked_stone_bricks 12%, mossy_stone_bricks 10%, tuff_bricks 14%, polished_andesite 10%, andesite 8%';
const BASE = { grad: ['mossy_cobblestone', 'cobblestone 60%, mossy_stone_bricks 40%', WALL], y0: 0, y1: 5 };
const PALE = 'calcite 45%, polished_diorite 30%, smooth_quartz 10%, diorite 15%';
const TRIM = 'polished_deepslate';
const CU = rmix(ROOF.copper, ROOF.wcopper, 0.18);
const SL = ROOF.slate;

// ---- sol du plateau
F(-75, -1, -65, 75, -1, 65, { noise: ['grass_block', 'grass_block', 'grass_block', 'moss_block', 'coarse_dirt'], scale: 7 });
// ---- enceinte
const X1 = -62, X2 = 62, Z1 = -54, Z2 = 54, WH = 14;
function curtain(xa, za, xb, zb) {
  const ax = za === zb ? 'x' : 'z';
  for (let t = 0; t < 4; t++) {
    const ox = ax === 'x' ? 0 : (xa < 0 ? t : -t), oz = ax === 'x' ? (za < 0 ? t : -t) : 0;
    F(xa + ox, 0, za + oz, xb + ox, WH, zb + oz, { grad: BASE.grad, y0: 0, y1: 5 });
  }
  // chemin de ronde (dalles) et parapet exterieur creneles
  const ix = ax === 'x' ? 0 : (xa < 0 ? 1 : -1), iz = ax === 'x' ? (za < 0 ? 1 : -1) : 0;
  F(xa + ix, WH, za + iz, xb + ix * 3, WH, zb + iz * 3, 'stone_brick_slab[type=top] 70%, andesite_slab[type=top] 30%');
  crenel(xa, za, xb, zb, WH + 1, WALL);
  // machicoulis : escaliers renverses sous le parapet
  const fx = ax === 'x' ? 0 : (xa < 0 ? -1 : 1), fz = ax === 'x' ? (za < 0 ? -1 : 1) : 0;
  const face = fx < 0 ? 'west' : fx > 0 ? 'east' : fz < 0 ? 'north' : 'south';
  for (let x = Math.min(xa, xb); x <= Math.max(xa, xb); x++) for (let z = Math.min(za, zb); z <= Math.max(za, zb); z++) {
    S(x + fx, WH, z + fz, st('stone_brick', OPP[face], 'top'));
    P(x + fx, WH + 1, z + fz, WALL);
    if ((x + z) % 2 === 0) P(x + fx, WH + 2, z + fz, WALL);
    // contreforts tous les 10 blocs
    if ((ax === 'x' ? x : z) % 10 === 0) for (let y = 0; y < WH - 4; y++) {
      const d = y < 4 ? 2 : 1;
      for (let k = 1; k <= d; k++) P(x + fx * k, y, z + fz * k, BASE);
      if (y === WH - 5) S(x + fx, y + 1, z + fz, st('stone_brick', OPP[face]));
    }
  }
}
curtain(X1, Z1, X2, Z1); curtain(X1, Z2, X2, Z2); curtain(X1, Z1, X1, Z2); curtain(X2, Z1, X2, Z2);
// tours d'angle et tours de courtine
const TW = { band: 'polished_andesite', bandStep: 9, corbel: 'polished_andesite', corbelStairs: 'polished_andesite' };
for (const [x, z] of [[X1, Z1], [X2, Z1], [X1, Z2], [X2, Z2]]) {
  F(x - 8, -1, z - 8, x + 8, -1, z + 8, WALL);
  cyl(x, z, 8, 0, 3, BASE); // talus
  tower(x, z, 7, 0, 24, { grad: BASE.grad, y0: 0, y1: 6 }, Object.assign({ spire: 20, roof: SL, tipBlock: 'lightning_rod' }, TW));
  S(x, 48, z, 'gold_block');
}
for (const [x, z] of [[0, Z1], [X1, 0], [X2, 0], [X1, -27], [X2, -27], [X1, 27], [X2, 27]]) {
  tower(x, z, 5, 0, 18, { grad: BASE.grad, y0: 0, y1: 6 }, Object.assign({ spire: 13, roof: SL }, TW));
}
// ---- chatelet (porte sud)
for (const gx of [-9, 9]) {
  cyl(gx, Z2 + 1, 7, 0, 3, BASE);
  tower(gx, Z2 + 1, 6, 0, 22, { grad: BASE.grad, y0: 0, y1: 6 }, Object.assign({ spire: 16, roof: SL }, TW));
}
F(-5, 0, Z2 - 4, 5, 19, Z2 + 3, { grad: BASE.grad, y0: 0, y1: 5 });
crenel(-5, Z2 + 3, 5, Z2 + 3, 20, WALL);
F(-4, 0, Z2 - 4, 4, 9, Z2 + 3, 'air');
for (let i = -4; i <= 4; i++) { const r = Math.round(Math.sqrt(16 - i * i) * 0.8); for (let j = 9; j < 9 + r; j++) { S(i, j, Z2 + 3, 'air'); S(i, j, Z2 - 4, 'air'); } }
for (const z of [Z2 + 3, Z2 - 4]) for (let i = -5; i <= 5; i++) { const r = Math.round(Math.sqrt(Math.max(0, 16 - i * i)) * 0.8); P(i, 9 + r, z, TRIM); }
F(-4, 10, Z2 + 1, 4, 10, Z2 + 1, 'iron_bars');            // herse relevee
F(-4, -1, Z2 - 4, 4, -1, Z2 + 3, 'polished_andesite 50%, stone_bricks 50%');
for (const gx of [-3, 3]) { wallBanner(gx, 15, Z2 + 4, 'blue', 'south'); wallBanner(gx, 14, Z2 + 4, 'blue', 'south'); }
S(0, 17, Z2 + 4, 'gold_block'); S(0, 16, Z2 + 4, 'gold_block');
// pont-levis (abaisse) jusqu'au bord de la zone
F(-4, -1, Z2 + 4, 4, -1, 65, 'spruce_planks 60%, dark_oak_planks 40%');
for (let z = Z2 + 4; z <= 65; z++) { S(-5, 0, z, 'dark_oak_fence'); S(5, 0, z, 'dark_oak_fence'); }
for (const z of [Z2 + 6, 64]) { lampPost(-5, 0, z); lampPost(5, 0, z); }
S(-5, 0, 60, 'iron_chain[axis=y]');

// ---- cour : allee, pelouses, puits, arbres
F(-4, -1, -8, 4, -1, Z2 - 5, 'polished_andesite 35%, stone_bricks 35%, andesite 20%, cobblestone 10%');
F(-1, -1, -8, 1, -1, Z2 - 5, 'calcite 60%, polished_diorite 40%');
for (let z = 0; z <= 44; z += 11) { lampPost(-6, 0, z, { soul: false }); lampPost(6, 0, z); }
for (const [x, z, sp] of [[-30, 20, 'oak'], [30, 20, 'oak'], [-44, 38, 'cherry'], [44, 38, 'cherry'], [-48, 6, 'birch'], [48, 6, 'birch'], [-20, 40, 'cherry'], [20, 40, 'cherry']]) tree(x, 0, z, sp, 0.7);
// puits
W(-22, 0, 28, -18, 1, 32, 'cobblestone 60%, mossy_cobblestone 40%'); F(-21, -1, 29, -19, -1, 31, 'water');
for (const [x, z] of [[-22, 28], [-18, 28], [-22, 32], [-18, 32]]) F(x, 2, z, x, 3, z, 'spruce_fence');
hip(-22, 28, -18, 32, 4, ROOF.spruce, { overhang: 0, eaves: false });
// ecuries le long du mur est
F(40, -1, 8, 58, -1, 22, 'coarse_dirt 50%, packed_mud 30%, dirt_path 20%');
for (let z = 8; z <= 22; z += 3) for (let y = 0; y < 4; y++) S(58, y, z, log('spruce'));
F(58, 0, 8, 58, 3, 22, 'spruce_planks');
for (let z = 9; z <= 21; z += 3) F(50, 0, z, 57, 1, z, 'spruce_fence');
for (const z of [8, 22]) F(46, 0, z, 46, 3, z, log('spruce'));
gable(46, 8, 58, 22, 4, ROOF.spruce, { axis: 'z', overhang: 1, gable: 'spruce_planks' });
for (let z = 10; z <= 20; z += 3) S(54, 0, z, 'hay_block[axis=y]');

// ---- palais
const PX1 = -26, PX2 = 26, PZ1 = -40, PZ2 = -12, PH = 16;
F(PX1 - 2, -1, PZ1 - 2, PX2 + 2, -1, PZ2 + 6, 'polished_andesite 50%, stone_bricks 50%');
F(PX1, 0, PZ1, PX2, 1, PZ2, 'polished_andesite');                    // soubassement
W(PX1, 2, PZ1, PX2, PH, PZ2, PALE);
F(PX1 + 1, 1, PZ1 + 1, PX2 - 1, 1, PZ2 - 1, 'polished_deepslate 50%, polished_blackstone 25%, deepslate_tiles 25%');
F(PX1 + 1, 2, PZ1 + 1, PX2 - 1, PH, PZ2 - 1, 'air');
for (const y of [2, 9, PH]) { F(PX1, y, PZ1, PX2, y, PZ1, TRIM); F(PX1, y, PZ2, PX2, y, PZ2, TRIM); F(PX1, y, PZ1, PX1, y, PZ2, TRIM); F(PX2, y, PZ1, PX2, y, PZ2, TRIM); }
// pilastres + hautes fenetres en arc (vitraux bleus)
for (let x = PX1 + 3; x <= PX2 - 3; x += 4) for (const [z, f] of [[PZ1, 'north'], [PZ2, 'south']]) {
  F(x - 2, 3, z, x - 2, PH - 1, z, 'polished_diorite'); if (Math.abs(x) > 4) archWindow(x, 4, z, f, 3, 4, 'light_blue_stained_glass_pane', 'polished_diorite');
  if (Math.abs(x) > 4) archWindow(x, 11, z, f, 1, 3, 'light_blue_stained_glass_pane');
}
for (let z = PZ1 + 4; z <= PZ2 - 4; z += 4) for (const [x, f] of [[PX1, 'west'], [PX2, 'east']]) archWindow(x, 4, z, f, 3, 4, 'light_blue_stained_glass_pane', 'polished_diorite');
// portail du palais + perron
F(-4, 2, PZ2, 4, 10, PZ2, PALE); F(-3, 2, PZ2, 3, 8, PZ2, 'air');
for (let i = -3; i <= 3; i++) S(i, 8 + (Math.abs(i) < 2 ? 1 : 0), PZ2, Math.abs(i) < 2 ? 'air' : st('polished_diorite', i < 0 ? 'east' : 'west', 'top'));
for (let k = 0; k < 2; k++) F(-6, 1 - k, PZ2 + 1 + k, 6, 1 - k, PZ2 + 1 + k, st('polished_andesite', 'north'));
F(-6, 0, PZ2 + 1, 6, 0, PZ2 + 1, 'polished_andesite');
for (const x of [-6, 6]) { F(x, 1, PZ2 + 1, x, 10, PZ2 + 1, 'quartz_pillar[axis=y]'); S(x, 11, PZ2 + 1, 'chiseled_quartz_block'); }
F(-6, 11, PZ2 + 1, 6, 11, PZ2 + 3, PALE);
gable(-6, PZ2 + 1, 6, PZ2 + 4, 12, CU, { axis: 'z', overhang: 0, gable: PALE });
for (const x of [-3, 3]) wallBanner(x, 7, PZ2 + 1, 'blue', 'south');
S(0, 15, PZ2 + 1, 'gold_block');
// salle du trone (interieur)
F(-2, 1, PZ1 + 3, 2, 1, PZ2 - 1, 'red_carpet 0%, blue_carpet');
for (const [xa, xb] of [[PX1 + 2, -5], [5, PX2 - 2]]) furnishRoom(xa, PZ1 + 6, xb, PZ2 - 3, 2, 'hall', { wood: 'dark_oak' });
F(-2, 0, PZ1 + 3, 2, 0, PZ2 - 1, 'polished_deepslate');
F(-4, 2, PZ1 + 1, 4, 2, PZ1 + 4, 'polished_andesite'); F(-3, 3, PZ1 + 1, 3, 3, PZ1 + 3, 'blue_carpet');
S(0, 3, PZ1 + 2, st('quartz', 'south')); F(-1, 4, PZ1 + 1, 1, 6, PZ1 + 1, 'gold_block'); S(0, 7, PZ1 + 1, 'gold_block');
for (let z = PZ1 + 6; z <= PZ2 - 3; z += 5) for (const x of [-7, 7]) { F(x, 2, z, x, PH - 1, z, 'quartz_pillar[axis=y]'); hangLamp(x, PH - 3, z + 2, false); }
for (let z = PZ1 + 6; z <= PZ2 - 3; z += 5) hangLamp(0, PH - 1, z, false);
// toit a croupes en cuivre, faitiere doree
const ridge = hip(PX1, PZ1, PX2, PZ2, PH + 1, CU, { overhang: 1 });
// lucarnes sud
for (let x = PX1 + 6; x <= PX2 - 6; x += 8) {
  const zz = PZ2 + 1;
  F(x - 1, PH + 1, zz - 1, x + 1, PH + 3, zz - 1, PALE); S(x, PH + 2, zz - 1, 'light_blue_stained_glass_pane');
  F(x - 1, PH + 1, zz - 4, x + 1, PH + 3, zz - 2, PALE);
  gable(x - 1, zz - 4, x + 1, zz - 1, PH + 4, CU, { axis: 'z', overhang: 0, gable: PALE, eaves: false });
}
// tourelles d'angle du palais
for (const [x, z] of [[PX1, PZ1], [PX2, PZ1], [PX1, PZ2], [PX2, PZ2]]) {
  cyl(x, z, 3, 0, PH + 4, PALE, true);
  cyl(x, z, 3, PH + 5, PH + 5, TRIM);
  cone(x, z, 3, PH + 6, 12, CU, { pow: 1.5, tipBlock: 'gold_block' });
  for (let y = 5; y < PH; y += 5) { S(x + 3, y, z, 'light_blue_stained_glass_pane'); S(x - 3, y, z, 'light_blue_stained_glass_pane'); }
}
// ---- grand donjon a fleche (derriere le palais)
const DZ = -48;
cyl(0, DZ, 10, 0, 3, BASE);
tower(0, DZ, 9, 0, 44, PALE, { band: TRIM, bandStep: 11, corbel: TRIM, corbelStairs: 'polished_deepslate', glass: 'light_blue_stained_glass_pane', spire: 34, roof: CU, pow: 1.6, tipBlock: 'gold_block' });
S(0, 82, DZ, 'gold_block'); S(0, 83, DZ, 'lightning_rod');
// horloge / rosace sur la face sud du donjon
for (let a = 0; a < 16; a++) { const x = Math.round(Math.cos(a * Math.PI / 8) * 3), y = 34 + Math.round(Math.sin(a * Math.PI / 8) * 3); S(x, y, DZ + 9, 'gold_block'); }
F(-1, 33, DZ + 9, 1, 35, DZ + 9, 'light_blue_stained_glass');
// ---- jardin clos nord (derriere le donjon)
for (const [x, z] of [[-30, -48], [30, -48], [-45, -30], [45, -30]]) tree(x, 0, z, 'cherry', 0.8);
for (let x = -50; x <= 50; x += 4) for (const z of [-6, -2]) if (Math.abs(x) > 30) bush(x, 0, z);
