// Cite du Silence : grand cadre de deepslate renforcee a la silhouette de gardien, sculk, feux d'ame cyan.
const PIERRE = 'deepslate_tiles 50%, cracked_deepslate_tiles 15%, deepslate_bricks 25%, polished_deepslate 10%';
threshold('polished_deepslate', 'deepslate_tile');
// cadre de deepslate renforcee (silhouette de la cite antique)
for (let z = -1; z <= 1; z += 2) {
  for (let y = 0; y <= 8; y++) M(3, y, z, 'reinforced_deepslate');
  for (let y = 4; y <= 10; y++) M(4, y, z, 'reinforced_deepslate');
  for (let x = 3; x <= 5; x++) M(x, 10, z, 'reinforced_deepslate'); M(5, 11, z, 'reinforced_deepslate'); M(5, 12, z, 'reinforced_deepslate');
  for (let x = -2; x <= 2; x++) P(x, 8, z, 'reinforced_deepslate'); for (let x = -1; x <= 1; x++) P(x, 9, z, 'reinforced_deepslate');
}
for (let y = 1; y <= 8; y++) M(3, y, 0, PIERRE); for (let x = -2; x <= 2; x++) P(x, 8, 0, PIERRE);
// socle et murets de tuiles
for (let x = 5; x <= 7; x++) for (let z = -2; z <= 2; z++) { const h = 3 - (x - 5); for (let y = 0; y <= h; y++) M(x, y, z, PIERRE); }
for (let x = 4; x <= 6; x++) M(x, 0, -3, 'deepslate_tile_slab[type=bottom]');
// sculk qui gagne la pierre
for (const [x, y, z] of [[5, 3, -2], [6, 2, -1], [3, 0, -3], [7, 1, 0], [4, 3, 2], [5, 3, 1]]) M(x, y, z, 'sculk');
M(5, 4, -2, 'sculk_sensor'.replace('sculk_sensor', 'sculk_vein[up=false,down=true]'));
M(6, 3, 0, 'sculk_catalyst');
// feux d'ame et bougies cyan
M(5, 4, 0, 'soul_soil'); M(5, 5, 0, 'soul_campfire[lit=true]'); M(4, 1, -3, 'cyan_candle[candles=4,lit=true]'); M(6, 3, -1, 'cyan_candle[candles=2,lit=true]');
M(4, 11, -1, 'soul_lantern[hanging=false]'); P(0, 10, -1, 'soul_lantern[hanging=false]'); P(0, 10, 1, 'skeleton_skull[rotation=0]');
M(2, 7, -2, 'iron_chain[axis=y]'); M(2, 6, -2, lantern(true, true)); M(2, 8, -2, 'deepslate_tile_wall');
voile();
