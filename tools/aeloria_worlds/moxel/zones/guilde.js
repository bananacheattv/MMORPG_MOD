// Guilde des aventuriers (111 x 101, centre (-140, 5)) : grande maison de guilde, cour au tableau des quetes, terrain d'entrainement.
SEED = 105;
const PAVE = 'cobblestone 30%, stone_bricks 30%, andesite 15%, mossy_cobblestone 15%, polished_andesite 10%';
const STONE = 'stone_bricks 45%, cracked_stone_bricks 15%, mossy_stone_bricks 15%, tuff_bricks 15%, andesite 10%';
const PL = 'calcite 60%, white_terracotta 25%, white_concrete_powder 15%';
F(-55, -1, -50, 55, -1, 50, { noise: ['grass_block', 'grass_block', 'grass_block', 'coarse_dirt', 'moss_block'], scale: 6 });
F(-40, -1, -52, 40, -1, -8, PAVE);
// muret d'enceinte bas avec haie
for (let x = -54; x <= 54; x++) for (const z of [-50, 50]) { if (Math.abs(x) > 4) { P(x, 0, z, 'mossy_stone_brick_wall 40%, stone_brick_wall 60%'); } }
for (let z = -50; z <= 50; z++) for (const x of [-54, 54]) { if (Math.abs(z - 5) > 4) P(x, 0, z, 'mossy_stone_brick_wall 40%, stone_brick_wall 60%'); }
// maison de guilde (x -26..26, z -48..-26), 3 niveaux
const X1 = -26, X2 = 26, Z1 = -48, Z2 = -26;
F(X1, 0, Z1, X2, 5, Z2, STONE); F(X1 + 1, 0, Z1 + 1, X2 - 1, 4, Z2 - 1, 'air');
F(X1 + 1, -1, Z1 + 1, X2 - 1, -1, Z2 - 1, 'spruce_planks 50%, dark_oak_planks 50%');
for (let x = X1 + 3; x <= X2 - 3; x += 4) { archWindow(x, 1, Z2, 'south', 3, 3, 'glass_pane', 'stone_brick'); archWindow(x, 1, Z1, 'north', 3, 3, 'glass_pane', 'stone_brick'); }
// etages a colombages en encorbellement
for (const [y0, e] of [[6, 1], [11, 2]]) {
  const a1 = X1, a2 = X2, b1 = Z1 - e, b2 = Z2 + e;
  F(a1, y0 - 1, b1, a2, y0 - 1, b2, 'dark_oak_planks');
  W(a1, y0, b1, a2, y0 + 4, b2, PL);
  F(a1 + 1, y0, b1 + 1, a2 - 1, y0 + 3, b2 - 1, 'air');
  for (let x = a1; x <= a2; x++) for (const z of [b1, b2]) {
    S(x, y0 - 1, z, log('dark_oak', 'x')); S(x, y0 + 4, z, log('dark_oak', 'x'));
    if ((x - a1) % 4 === 0) F(x, y0, z, x, y0 + 3, z, log('dark_oak'));
    else if ((x - a1) % 4 === 2) F(x, y0 + 1, z, x, y0 + 2, z, 'glass_pane');
  }
  for (let z = b1; z <= b2; z++) for (const x of [a1, a2]) { if ((z - b1) % 4 === 0) F(x, y0, z, x, y0 + 3, z, log('dark_oak')); }
  for (let x = a1; x <= a2; x += 4) { S(x, y0 - 2, b1, st('dark_oak', 'south', 'top')); S(x, y0 - 2, b2, st('dark_oak', 'north', 'top')); }
}
gable(X1, Z1 - 2, X2, Z2 + 2, 16, rmix(ROOF.slate, ROOF.slateb, 0.15), { axis: 'x', overhang: 1, gable: PL });
// interieurs : salle commune au rez (place du maitre de guilde laissee libre), bibliotheque puis dortoirs, echelle au mur ouest
for (const [xa, xb] of [[X1 + 1, X1 + 16], [X1 + 18, X2 - 18], [X2 - 16, X2 - 1]]) {
  furnishRoom(xa, Z1 + 1, xb, Z2 - 1, 0, 'hall', { wood: 'dark_oak', door: [0, -37], hole: [X1 + 1, Z1 + 3] });
  furnishRoom(xa, Z1, xb, Z2, 6, 'study', { wood: 'dark_oak', hole: [X1 + 1, Z1 + 3] });
  furnishRoom(xa, Z1 - 1, xb, Z2 + 1, 11, xa > X1 + 1 && xb < X2 - 1 ? 'storage' : 'bedroom', { wood: 'dark_oak', hole: [X1 + 1, Z1 + 3] });
}
for (let y = 0; y <= 13; y++) S(X1 + 1, y, Z1 + 3, 'ladder[facing=east]');
// pignon central (avant-corps) avec horloge et banniere
F(-7, 0, Z2 + 3, 7, 15, Z2 + 6, STONE); F(-6, 0, Z2 + 3, 6, 14, Z2 + 5, 'air');
archway(0, 0, Z2 + 6, 'x', 7, 7, 1, 'chiseled_stone_bricks');
for (const y of [9, 12]) archWindow(0, y, Z2 + 6, 'south', 3, 2, 'yellow_stained_glass_pane', 'stone_brick');
gable(-7, Z2 + 3, 7, Z2 + 6, 16, ROOF.slate, { axis: 'z', overhang: 1, gable: STONE });
for (const x of [-5, 5]) { wallBanner(x, 10, Z2 + 7, 'red', 'south'); wallBanner(x, 9, Z2 + 7, 'red', 'south'); }
S(0, 15, Z2 + 7, 'gold_block');
// tours d'angle
for (const x of [X1, X2]) { tower(x, Z2 + 1, 4, 0, 18, STONE, { spire: 14, roof: ROOF.slate, band: 'polished_andesite', bandStep: 9 }); }
// interieur : comptoir du maitre (0, -38), tables
F(-4, 0, -40, 4, 0, -40, 'spruce_planks'); S(0, 1, -40, 'lectern[facing=south]');
for (let x = -20; x <= 20; x += 8) for (const z of [-44, -32]) if (x !== 0) { S(x, 0, z, 'spruce_fence'); S(x, 1, z, 'spruce_pressure_plate'); S(x - 1, 0, z, st('spruce', 'east')); S(x + 1, 0, z, st('spruce', 'west')); }
for (let x = -20; x <= 20; x += 10) hangLamp(x, 4, -37, false);
// cour : tableau des quetes (0, -15)
F(-4, 0, -16, 4, 0, -16, 'spruce_planks');
for (const x of [-4, 4]) F(x, 1, -16, x, 4, -16, log('spruce'));
F(-3, 1, -16, 3, 3, -16, 'spruce_planks');
for (let x = -3; x <= 3; x++) for (let y = 1; y <= 3; y++) if ((x + y) % 2 === 0) S(x, y, -15, 'oak_wall_sign[facing=south]');
gable(-4, -17, 4, -15, 5, ROOF.spruce, { axis: 'x', overhang: 1, eaves: false });
for (const [x, z] of [[-12, -12], [12, -12]]) lampPost(x, 0, z);
for (const [x, z] of [[-34, -20], [34, -20], [-46, -36], [46, -36]]) tree(x, 0, z, 'oak', 0.7);
// terrain d'entrainement (z -4..48) : cercle de duel, mannequins, cibles de tir
F(-30, -1, -4, 30, -1, 48, { noise: ['dirt_path', 'dirt_path', 'coarse_dirt', 'dirt_path', 'packed_mud'], scale: 9 });
disk(0, -1, 26, 11, 'sand 50%, smooth_sandstone 30%, sandstone 20%');
disk(0, -1, 26, 12, 'polished_andesite', 11);
for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; const x = Math.round(Math.cos(a) * 13), z = 26 + Math.round(Math.sin(a) * 13); if (i % 3 === 0) lampPost(x, 0, z); else S(x, 0, z, 'oak_fence'); }
// mannequins (paille + poteau)
for (let i = 0; i < 5; i++) { const x = -26 + i * 4, z = 2; S(x, 0, z, 'oak_fence'); S(x, 1, z, 'hay_block[axis=y]'); S(x, 2, z, 'carved_pumpkin[facing=south]'); S(x - 1, 1, z, 'oak_fence'); S(x + 1, 1, z, 'oak_fence'); }
// cibles de tir a l'arc
for (let i = 0; i < 4; i++) { const x = 14 + i * 4, z = 2; S(x, 0, z, 'hay_block[axis=y]'); S(x, 1, z, 'target'); S(x, 2, z, 'hay_block[axis=y]'); }
F(12, -1, 14, 28, -1, 14, 'white_concrete_powder 50%, calcite 50%');
// abri d'armes de l'instructeur (0, 40)
F(-8, 0, 42, 8, 0, 46, 'spruce_planks');
for (const [x, z] of [[-8, 42], [8, 42], [-8, 46], [8, 46]]) F(x, 1, z, x, 3, z, log('spruce'));
F(-7, 1, 46, 7, 3, 46, 'spruce_planks');
for (let x = -6; x <= 6; x += 3) { S(x, 1, 45, 'grindstone[face=floor,facing=north]'); S(x + 1, 1, 45, 'barrel[facing=up]'); }
gable(-8, 42, 8, 46, 4, ROOF.spruce, { axis: 'x', overhang: 1, gable: 'spruce_planks' });
for (const x of [-9, 9]) { wallBanner(x, 3, 41, 'red', 'south'); }
