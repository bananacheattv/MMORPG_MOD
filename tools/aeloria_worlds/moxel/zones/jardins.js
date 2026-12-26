// Jardins et fontaines (111 x 125, centre (160, 150)) : parterres de buis, allees de gravier, kiosque, bassins, serre. Jardinier (0, 1, -6).
SEED = 108;
const GRAV = 'gravel 50%, dirt_path 25%, coarse_dirt 15%, smooth_stone 10%';
const HEDGE = leaves('oak');
F(-55, -1, -62, 55, -1, 62, 'grass_block');
// allees en croix et diagonales
for (let x = -55; x <= 55; x++) for (let z = -62; z <= 62; z++) {
  const ax = Math.abs(x), az = Math.abs(z);
  if (ax <= 2 || az <= 2 || Math.abs(ax - az * 0.88) <= 1.5) P(x, -1, z, GRAV);
  const r = Math.sqrt(x * x + z * z);
  if (Math.abs(r - 30) < 1.6) P(x, -1, z, GRAV);
}
// parterres : haies basses en bordure des quartiers, massifs de fleurs
const FL = ['red_tulip', 'pink_tulip', 'white_tulip', 'orange_tulip', 'allium', 'azure_bluet', 'cornflower', 'oxeye_daisy', 'lily_of_the_valley', 'blue_orchid'];
for (let x = -53; x <= 53; x++) for (let z = -60; z <= 60; z++) {
  if (!isAir(x, 0, z)) continue;
  const g = Gt(x, -1, z);
  if (!g || g.indexOf('grass_block') < 0) continue;
  const r = Math.sqrt(x * x + z * z);
  let edge = false;
  for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = Gt(x + dx, -1, z + dz); if (n && n.indexOf('grass_block') < 0) edge = true; }
  if (edge && r > 14) S(x, 0, z, HEDGE);
  else if (r > 14 && r < 50 && hash(x, 0, z, 12) < 0.55) S(x, 0, z, FL[Math.floor(vnoise(x, z, 6, 13) * FL.length)]);
}
// bassin central et kiosque
disk(0, -1, 0, 13, 'polished_diorite 50%, calcite 50%');
disk(0, 0, 0, 12, 'polished_diorite', 11); disk(0, 0, 0, 11, 'water'); disk(0, -1, 0, 11, 'prismarine_bricks');
for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; S(Math.round(Math.cos(a) * 8), 0, Math.round(Math.sin(a) * 8), 'lily_pad'); }
disk(0, 0, 0, 5, 'polished_diorite'); disk(0, 1, 0, 5, 'smooth_quartz_slab[type=bottom]');
for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, x = Math.round(Math.cos(a) * 4), z = Math.round(Math.sin(a) * 4); F(x, 1, z, x, 4, z, 'birch_fence'); }
disk(0, 5, 0, 5, 'birch_planks');
cone(0, 0, 5, 6, 6, ROOF.copper, { pow: 1.1, flare: 1, tipBlock: 'gold_block' });
for (const [x, z] of [[0, -12], [0, 12], [-12, 0], [12, 0]]) { S(x, 0, z, 'spruce_planks'); S(x, 1, z, 'air'); }
hangLamp(0, 5, 0, false);
// quatre petites fontaines aux coins de l'anneau
for (const [x, z] of [[-21, -24], [21, -24], [-21, 24], [21, 24]]) fountain(x, z, 4);
// allees de cerisiers
for (let z = -54; z <= 54; z += 12) if (Math.abs(z) > 16) { tree(-7, 0, z, 'cherry', 0.1); tree(7, 0, z + 6, 'cherry', 0.1); lampPost(-4, 0, z + 6); lampPost(4, 0, z); }
for (let x = -50; x <= 50; x += 14) if (Math.abs(x) > 16) { tree(x, 0, -7, 'birch', 0.2); tree(x + 7, 0, 7, 'birch', 0.2); }
// serre au nord-est
const GX = 26, GZ = -56;
F(GX, -1, GZ, GX + 20, -1, GZ + 12, 'mossy_stone_bricks 50%, stone_bricks 50%');
W(GX, 0, GZ, GX + 20, 0, GZ + 12, 'mossy_stone_bricks');
W(GX, 1, GZ, GX + 20, 4, GZ + 12, 'glass');
for (let x = GX; x <= GX + 20; x += 4) for (const z of [GZ, GZ + 12]) F(x, 1, z, x, 4, z, log('birch'));
gable(GX, GZ, GX + 20, GZ + 12, 5, { full: 'glass', stairs: 'birch', slab: 'birch' }, { axis: 'x', overhang: 0, gable: 'glass', eaves: false });
for (let x = GX + 2; x <= GX + 18; x += 2) for (const z of [GZ + 3, GZ + 9]) { S(x, 0, z, 'moss_block'); S(x, 1, z, ['fern', 'azalea', 'flowering_azalea', 'fern', 'blue_orchid'][Math.floor(hash(x, 0, z, 3) * 5)]); }
door(GX + 10, 0, GZ + 12, 'birch', 'south');
// etang au sud-ouest avec pont
for (let x = -50; x <= -20; x++) for (let z = 30; z <= 58; z++) {
  const d = ((x + 35) / 15) ** 2 + ((z - 44) / 13) ** 2;
  if (d < 1) { S(x, -1, z, 'water'); S(x, -2, z, 'water'); if (isAir(x, 0, z) === false) S(x, 0, z, 'air'); if (d > 0.75) S(x, -1, z, 'water'); }
  else if (d < 1.25) { P(x, -1, z, 'grass_block 60%, moss_block 20%, coarse_dirt 20%'); S(x, 0, z, hash(x, 0, z, 4) < 0.3 ? 'fern' : 'air'); }
}
for (let x = -45; x <= -25; x++) { S(x, 0, 44, 'spruce_planks'); S(x, 1, 43, 'spruce_fence'); S(x, 1, 45, 'spruce_fence'); }
for (const [x, z] of [[-38, 38], [-30, 50], [-42, 52]]) S(x, -1, z, 'water');
for (let i = 0; i < 6; i++) S(-40 + i * 3, -1, 40 + (i % 2) * 6, 'water');
for (let i = 0; i < 10; i++) { const x = -48 + Math.floor(hash(i, 0, 5, 9) * 26), z = 32 + Math.floor(hash(i, 1, 5, 9) * 24); if (Gt(x, -1, z) && Gt(x, -1, z).indexOf('water') >= 0 && isAir(x, 0, z)) S(x, 0, z, 'lily_pad'); }
tree(-18, 0, 40, 'oak', 1.0);
// bancs
for (const [x, z, f] of [[-4, -30, 'south'], [3, 30, 'north'], [30, -4, 'west'], [-30, 3, 'east']]) bench(x, 0, z, f, 2);
for (const [x, z] of [[4, -16], [-4, 16], [16, 4], [-16, -4]]) lampPost(x, 0, z);
