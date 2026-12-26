// Quartier residentiel (111 x 125, centre (-160, 150)) : maisons a colombages le long de ruelles courbes, jardinets, placette.
SEED = 107;
const LANE = 'dirt_path 30%, coarse_dirt 20%, gravel 20%, cobblestone 20%, mossy_cobblestone 10%';
F(-55, -1, -62, 55, -1, 62, { noise: ['grass_block', 'grass_block', 'grass_block', 'moss_block', 'grass_block', 'coarse_dirt'], scale: 6 });
// ruelle principale en S (nord-sud) et deux transversales
const laneX = (z) => Math.round(Math.sin(z / 22) * 10);
for (let z = -62; z <= 62; z++) for (let dx = -2; dx <= 2; dx++) P(laneX(z) + dx, -1, z, LANE);
for (const z0 of [-25, 25]) for (let x = -55; x <= 55; x++) { const z = z0 + Math.round(Math.sin(x / 15) * 3); for (let dz = -1; dz <= 1; dz++) P(x, -1, z + dz, LANE); }
// placette avec puits au croisement nord
disk(laneX(-25), -1, -25, 6, 'cobblestone 40%, stone_bricks 30%, mossy_cobblestone 30%');
cyl(laneX(-25), -25, 1, 0, 0, 'mossy_cobblestone'); S(laneX(-25), 0, -25, 'water');
tree(laneX(-25) + 4, 0, -21, 'oak', 0.9);
// lots de maisons : [x, z, w, d, rot] (rot: porte vers la ruelle)
const ROOFS = [ROOF.slate, rmix(ROOF.brick, ROOF.mud, 0.25), ROOF.darkoak, ROOF.spruce, rmix(ROOF.slate, ROOF.slateb, 0.3)];
const WALLS = ['calcite 60%, white_terracotta 25%, white_concrete_powder 15%', 'smooth_sandstone 45%, calcite 35%, sandstone 20%', 'calcite 55%, light_gray_terracotta 25%, white_terracotta 20%', 'white_terracotta 40%, calcite 60%'];
let n = 0;
for (let z = -56; z <= 50; z += 15) {
  if (Math.abs(z + 25) < 8 || Math.abs(z - 25) < 8) continue;
  for (const side of [-1, 1]) {
    const lx = laneX(z + 5);
    for (let k = 0; k < 2; k++) {
      const w = 9 + Math.floor(hash(z, k, side, 31) * 3), d = 8 + Math.floor(hash(z, k + 3, side, 31) * 3);
      const x0 = side < 0 ? lx - 5 - w - k * (w + 6) : lx + 5 + k * (w + 6);
      if (x0 < -53 || x0 + w > 53) continue;
      // jardinet clos devant (sud) + haie
      F(x0, -1, z + d, x0 + w - 1, -1, z + d + 3, 'grass_block');
      for (let x = x0; x < x0 + w; x++) S(x, 0, z + d + 3, x === x0 + (w >> 1) ? 'air' : 'spruce_fence');
      for (let x = x0 + 1; x < x0 + w - 1; x += 2) if (hash(x, 0, z, 6) < 0.5) S(x, 0, z + d + 1, ['poppy', 'allium', 'red_tulip', 'oxeye_daisy', 'cornflower'][Math.floor(hash(x, 1, z, 6) * 5)]);
      for (let zz = z + d + 1; zz <= z + d + 3; zz++) P(x0 + (w >> 1), -1, zz, LANE);
      house(x0, z, w, d, { floors: 2 + (hash(x0, 0, z, 33) < 0.3 ? 1 : 0), roof: ROOFS[n % 5], wall: WALLS[n % 4], frame: n % 3 ? 'dark_oak' : 'spruce', dormers: w >= 11, hip: n % 7 === 3 });
      n++;
    }
  }
}
// arbres fruitiers et potagers en bordure
for (let i = 0; i < 18; i++) {
  const x = -50 + Math.floor(hash(i, 0, 0, 34) * 100), z = -58 + Math.floor(hash(i, 1, 0, 34) * 116);
  if (isAir(x, 0, z) && isAir(x, 3, z) && Math.abs(x - laneX(z)) > 5) tree(x, 0, z, hash(i, 2, 0, 34) < 0.4 ? 'cherry' : 'oak', 0.4);
}
for (let z = -18; z <= 18; z += 3) for (const xx of [-48, -40, 40, 48]) { F(xx, -1, z, xx + 4, -1, z, 'farmland[moisture=7]'); F(xx, 0, z, xx + 4, 0, z, ['wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]'][(z + 18) / 3 % 3]); }
for (let z = -18; z <= 18; z += 3) for (const xx of [-48, -40, 40, 48]) S(xx - 1, -1, z, 'water');
for (let z = -15; z <= 15; z += 15) for (const x of [laneX(z) - 3, laneX(z) + 3]) lampPost(x, 0, z);
