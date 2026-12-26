// Quartier marchand (131 x 111, centre (140, 5)) : halle a colombages au centre, etals, maisons de marchands.
SEED = 104;
const PAVE = 'cobblestone 30%, stone_bricks 25%, andesite 15%, mossy_cobblestone 10%, gravel 8%, polished_andesite 12%';
F(-65, -1, -55, 65, -1, 55, PAVE);
// place du marche (dalles plus claires)
for (let x = -34; x <= 34; x++) for (let z = -24; z <= 24; z++) P(x, -1, z, 'stone_bricks 40%, polished_andesite 30%, smooth_stone 15%, andesite 15%');
// halle : rez-de-chaussee ouvert sur piliers, etage a colombages, grand toit
const HX1 = -20, HX2 = 20, HZ1 = -10, HZ2 = 10;
F(HX1, -1, HZ1, HX2, -1, HZ2, 'spruce_planks 70%, stripped_spruce_wood[axis=y] 30%');
for (let x = HX1; x <= HX2; x += 4) for (const z of [HZ1, HZ2, 0]) { F(x, 0, z, x, 4, z, z === 0 ? log('spruce') : 'stone_bricks'); }
for (let z = HZ1; z <= HZ2; z += 4) for (const x of [HX1, HX2]) F(x, 0, z, x, 4, z, 'stone_bricks');
F(HX1, 5, HZ1, HX2, 5, HZ2, 'spruce_planks');
for (let x = HX1; x <= HX2; x++) for (const z of [HZ1, HZ2]) { S(x, 5, z, log('dark_oak', 'x')); S(x, 4, z, (x - HX1) % 4 === 0 ? 'stone_bricks' : st('dark_oak', z < 0 ? 'south' : 'north', 'top')); }
W(HX1, 6, HZ1, HX2, 9, HZ2, 'white_terracotta 30%, calcite 70%');
for (let x = HX1; x <= HX2; x += 4) for (const z of [HZ1, HZ2]) F(x, 6, z, x, 9, z, log('dark_oak'));
for (let z = HZ1; z <= HZ2; z += 4) for (const x of [HX1, HX2]) F(x, 6, z, x, 9, z, log('dark_oak'));
for (let x = HX1 + 2; x <= HX2 - 2; x += 4) for (const z of [HZ1, HZ2]) F(x, 7, z, x, 8, z, 'glass_pane');
F(HX1 + 1, 6, HZ1 + 1, HX2 - 1, 9, HZ2 - 1, 'air');
gable(HX1, HZ1, HX2, HZ2, 10, rmix(ROOF.brick, ROOF.mud, 0.2), { axis: 'x', overhang: 2, gable: 'white_terracotta 30%, calcite 70%' });
// lanterneau et girouette
F(-3, 20, -1, 3, 22, 1, 'spruce_planks'); gable(-3, -1, 3, 1, 23, ROOF.slate, { axis: 'x', overhang: 1 }); S(0, 25, 0, 'lightning_rod');
// comptoirs des 5 marchands (x -8..8, z -2..3)
for (const [x, z] of [[-8, -2], [0, -2], [8, -2], [-8, 3], [8, 3]]) { F(x - 1, 0, z - 1, x + 1, 0, z - 1, 'barrel[facing=up]'); S(x, 1, z - 1, 'potted_red_tulip'); hangLamp(x, 4, z, false); }
for (let x = HX1 + 2; x <= HX2 - 2; x += 8) hangLamp(x, 4, HZ1 + 2, false);
// etals autour de la halle
const COLORS = ['red', 'blue', 'yellow', 'green', 'orange', 'purple', 'cyan', 'lime'];
let ci = 0;
for (let x = -32; x <= 26; x += 8) for (const z of [-22, 17]) stall(x, z, COLORS[ci++ % COLORS.length]);
for (const z of [-6, 2]) { stall(-32, z, COLORS[ci++ % 8]); stall(28, z, COLORS[ci++ % 8]); }
for (const [x, z] of [[-30, -14], [30, -14], [-30, 12], [30, 12]]) lampPost(x, 0, z);
// maisons de marchands le long des bords (portes vers la place)
const ROOFS = [ROOF.slate, rmix(ROOF.brick, ROOF.mud, 0.25), ROOF.darkoak, ROOF.slate, ROOF.spruce];
const WALLS = ['calcite 60%, white_terracotta 25%, white_concrete_powder 15%', 'smooth_sandstone 50%, sandstone 20%, calcite 30%', 'calcite 70%, light_gray_terracotta 30%'];
function hrow(z0, flip) {
  let x = -60;
  let i = 0;
  while (x < 52) {
    const w = 9 + Math.floor(hash(x, 0, z0, 21) * 4), d = 9 + Math.floor(hash(x, 1, z0, 21) * 3);
    if (Math.abs(x + w / 2) > 4 || !flip) house(x, flip ? z0 : z0 - d + 1, w, d, { floors: 2 + Math.floor(hash(x, 2, z0, 21) * 2), roof: ROOFS[i % ROOFS.length], wall: WALLS[i % WALLS.length], frame: i % 3 ? 'dark_oak' : 'spruce', dormers: w >= 11 });
    x += w + 3; i++;
  }
}
hrow(-52, true);   // rangee nord, facade au sud
// rangee sud : maisons tournees (porte au nord) -> dessinees dans une zone separee et miroir
for (let x = -60; x < 52; x += 14) {
  const w = 10, d = 9, z0 = 44;
  F(x, -1, z0, x + w - 1, -1, z0 + d - 1, 'spruce_planks');
  house(x, z0, w, d, { floors: 2, roof: ROOFS[(x + 64) % 5], wall: WALLS[(x + 64) % 3], frame: 'dark_oak', chimney: true });
  // porte arriere cote place (nord)
  door(x + 5, 0, z0, 'spruce', 'north'); S(x + 5, 3, z0 - 1, lantern(true));
}
// arbres d'ombrage
for (const [x, z] of [[-45, -30], [45, -30], [-45, 30], [45, 30], [55, 0], [-55, 0]]) { W(x - 1, 0, z - 1, x + 1, 0, z + 1, 'stone_brick_wall'); S(x, 0, z, 'grass_block'); tree(x, 0, z, 'oak', 0.5); }
// puits de la place
cyl(0, 30, 2, 0, 1, 'cobblestone 60%, mossy_cobblestone 40%'); disk(0, 1, 30, 1, 'water'); disk(0, 0, 30, 1, 'water');
for (const [x, z] of [[-2, 28], [2, 28], [-2, 32], [2, 32]]) F(x, 2, z, x, 3, z, 'spruce_fence');
hip(-2, 28, 2, 32, 4, ROOF.spruce, { overhang: 0, eaves: false });
