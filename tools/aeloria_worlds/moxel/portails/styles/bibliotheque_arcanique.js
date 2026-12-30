// Bibliotheque Arcanique : piles de grimoires geants, etageres, livre ouvert en couronne, table d'enchantement et bougies.
threshold('dark_oak_planks', 'dark_oak');
// pieds : etageres
for (let z = -1; z <= 1; z++) for (let y = 1; y <= 7; y++) M(3, y, z, z === 0 ? 'bookshelf' : y % 3 === 1 ? 'chiseled_bookshelf[facing=north]'.replace('north', z < 0 ? 'north' : 'south') : 'bookshelf');
// grimoires empiles (couvertures de couleurs)
const books = [['blue_terracotta', 'light_blue_terracotta'], ['purple_terracotta', 'magenta_terracotta'], ['red_terracotta', 'orange_terracotta'], ['cyan_terracotta', 'blue_terracotta']];
for (let i = 0; i < 4; i++) for (let z = -2; z <= 2; z++) for (let x = 4; x <= 6; x++) { const y = i; if (x === 6 && i > 2) continue; M(x, y, z, x === 4 + (i % 2) && Math.abs(z) < 2 ? 'white_terracotta' : books[i][x % 2]); }
M(5, 4, -1, 'lectern[facing=north]'); M(5, 4, 1, 'purple_candle[candles=4,lit=true]');
// linteau-reliure et livre ouvert en couronne
for (let z = -1; z <= 1; z++) box(-4, 8, z, 4, 8, z, 'dark_oak_planks 40%, stripped_dark_oak_wood 60%');
for (let x = -5; x <= 5; x++) for (let z = -1; z <= 1; z++) { const y = 9 + Math.round(Math.abs(x) * 0.45); P(x, y, z, x === 0 ? 'blue_wool' : 'white_concrete'); if (Math.abs(x) > 1) P(x, y - 1, z, 'blue_wool'); }
for (let z = -1; z <= 1; z++) P(0, 10, z, 'lapis_block');
P(0, 11, 0, 'enchanting_table'); P(0, 13, 0, 'blue_stained_glass'); P(-2, 13, -1, 'end_rod[facing=up]'); P(2, 13, 1, 'end_rod[facing=up]');
// bougies flottantes et parchemins
for (const [x, y, z] of [[4, 7, -2], [3, 9, -2], [-4, 6, -2], [5, 6, 0]]) P(x, y, z, 'end_rod[facing=up]');
M(2, 7, -2, 'soul_lantern[hanging=true]'); M(2, 8, -2, 'iron_chain[axis=y]'.replace('iron_chain[axis=y]', 'dark_oak_fence'));
M(6, 1, -3, 'blue_candle[candles=3,lit=true]'); M(4, 1, -3, 'dark_oak_slab[type=bottom]');
voile();
