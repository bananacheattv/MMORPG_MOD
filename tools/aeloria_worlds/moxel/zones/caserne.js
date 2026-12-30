// Caserne et ecuries (101 x 101, centre (160, -155)) : deux dortoirs, ecurie, cour d'exercice, tour de guet. Capitaine (0, 0, -12).
SEED = 110;
const STN = 'stone_bricks 40%, cobblestone 20%, andesite 15%, mossy_cobblestone 10%, cracked_stone_bricks 15%';
F(-50, -1, -50, 50, -1, 50, { noise: ['grass_block', 'grass_block', 'coarse_dirt', 'grass_block'], scale: 7 });
// palissade + porte
for (let x = -48; x <= 48; x++) for (const z of [-48, 48]) if (!(z === 48 && Math.abs(x) <= 3)) { F(x, 0, z, x, 3, z, log('spruce')); if (x % 2 === 0) S(x, 4, z, log('spruce')); }
for (let z = -48; z <= 48; z++) for (const x of [-48, 48]) { F(x, 0, z, x, 3, z, log('spruce')); if (z % 2 === 0) S(x, 4, z, log('spruce')); }
for (const x of [-4, 4]) { F(x, 0, 48, x, 6, 48, log('dark_oak')); wallBanner(x, 5, 49, 'blue', 'south'); }
F(-4, 7, 48, 4, 7, 48, log('dark_oak', 'x'));
// cour d'exercice
F(-30, -1, -8, 30, -1, 30, { noise: ['dirt_path', 'dirt_path', 'coarse_dirt', 'dirt_path', 'packed_mud'], scale: 9 });
for (let i = 0; i < 6; i++) { const x = -25 + i * 10; S(x, 0, 24, 'oak_fence'); S(x, 1, 24, 'hay_block[axis=y]'); S(x, 2, 24, 'carved_pumpkin[facing=north]'); }
for (let i = 0; i < 5; i++) { const x = -20 + i * 10; S(x, 0, 0, 'target'); S(x, 1, 0, 'target'); }
F(-6, -1, -14, 6, -1, -9, 'polished_andesite'); for (const x of [-6, 6]) { S(x, 0, -9, 'polished_blackstone_wall'); S(x, 1, -9, lantern(false)); }
for (const x of [-3, 3]) { F(x, 0, -14, x, 5, -14, 'spruce_fence'); S(x, 6, -14, 'blue_wool'); S(x, 5, -13, 'blue_wall_banner[facing=south]'); }
// dortoirs (est et ouest), murs de pierre, toit d'ardoise
function barrack(x0, z0) {
  const w = 14, d = 36, x1 = x0, x2 = x0 + w - 1, z1 = z0, z2 = z0 + d - 1;
  F(x1, -1, z1, x2, -1, z2, 'spruce_planks');
  W(x1, 0, z1, x2, 5, z2, STN); F(x1 + 1, 0, z1 + 1, x2 - 1, 4, z2 - 1, 'air');
  for (let z = z1 + 3; z <= z2 - 3; z += 4) for (const x of [x1, x2]) { F(x, 2, z, x, 3, z, 'glass_pane'); }
  for (let z = z1; z <= z2; z += 6) for (const x of [x1, x2]) F(x, 0, z, x, 5, z, log('dark_oak'));
  for (let z = z1 + 2; z <= z2 - 2; z += 3) { S(x1 + 1, 0, z, 'red_bed[facing=east,part=foot]'); S(x1 + 2, 0, z, 'red_bed[facing=east,part=head]'); S(x2 - 1, 0, z, 'red_bed[facing=west,part=foot]'); S(x2 - 2, 0, z, 'red_bed[facing=west,part=head]'); }
  door(x0 + (x0 < 0 ? w - 1 : 0), 0, z0 + 18, 'spruce', x0 < 0 ? 'east' : 'west');
  furnishRoom(x1 + 1, z1 + 1, x2 - 1, z2 - 1, 0, 'storage', { wood: 'spruce', door: [x0 + (x0 < 0 ? w - 2 : 1), z0 + 18] });
  gable(x1, z1, x2, z2, 6, rmix(ROOF.slate, ROOF.slateb, 0.2), { axis: 'z', overhang: 1, gable: STN });
  for (let z = z1 + 6; z <= z2 - 6; z += 12) { const cx = x0 + 7; F(cx, 6, z, cx, 13, z, 'bricks 60%, stone_bricks 40%'); S(cx, 14, z, 'campfire[lit=true]'); }
}
barrack(-46, -44); barrack(33, -44);
// ecurie au sud-ouest
const EX = -46, EZ = 6;
F(EX, -1, EZ, EX + 12, -1, EZ + 34, 'coarse_dirt 50%, packed_mud 30%, dirt_path 20%');
F(EX, 0, EZ, EX, 3, EZ + 34, 'spruce_planks'); for (let z = EZ; z <= EZ + 34; z += 4) F(EX, 0, z, EX, 3, z, log('spruce'));
for (let z = EZ; z <= EZ + 34; z += 4) { F(EX + 1, 0, z, EX + 8, 1, z, 'spruce_fence'); F(EX + 12, 0, z, EX + 12, 3, z, log('spruce')); S(EX + 3, 0, z + 2, 'hay_block[axis=y]'); }
gable(EX, EZ, EX + 12, EZ + 34, 4, ROOF.spruce, { axis: 'z', overhang: 1, gable: 'spruce_planks' });
// enclos a chevaux
for (let x = 10; x <= 44; x++) for (const z of [8, 40]) S(x, 0, z, 'oak_fence');
for (let z = 8; z <= 40; z++) for (const x of [10, 44]) S(x, 0, z, 'oak_fence');
S(10, 0, 24, 'oak_fence_gate[facing=east]'); F(30, 0, 22, 32, 0, 24, 'water'); F(30, -1, 22, 32, -1, 24, 'water');
// tour de guet (nord, au centre)
tower(0, -38, 5, 0, 22, STN, { spire: 12, roof: ROOF.slate, band: 'polished_andesite', bandStep: 8 });
F(-1, 0, -33, 1, 2, -33, 'air'); door(0, 0, -33, 'spruce', 'south');
// armurerie (petit batiment pres du capitaine)
F(-14, -1, -30, -6, -1, -22, 'cobblestone'); W(-14, 0, -30, -6, 4, -22, STN); F(-13, 0, -29, -7, 3, -23, 'air');
for (let x = -13; x <= -7; x += 2) S(x, 0, -29, 'smithing_table'); S(-10, 0, -23, 'air'); door(-10, 0, -22, 'spruce', 'south');
furnishRoom(-13, -29, -7, -23, 0, 'forge', { wood: 'spruce', door: [-10, -22] });
gable(-14, -30, -6, -22, 5, ROOF.slate, { axis: 'x', overhang: 1, gable: STN });
F(6, -1, -30, 14, -1, -22, 'cobblestone'); S(10, 0, -26, 'anvil[facing=north]'); S(8, 0, -26, 'blast_furnace[facing=south,lit=true]'); S(12, 0, -26, 'grindstone[face=floor,facing=north]');
for (const [x, z] of [[6, -30], [14, -30], [6, -22], [14, -22]]) F(x, 0, z, x, 3, z, log('spruce'));
hip(6, -30, 14, -22, 4, ROOF.spruce, { overhang: 1 });
for (const [x, z] of [[-20, 40], [20, 40], [-38, -6], [38, -6]]) tree(x, 0, z, 'oak', 0.6);
