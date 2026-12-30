// Forge des Profondeurs : porte naine massive de pierre noire et d'or, marteau de linteau, coulees de magma.
const BLOC = 'polished_blackstone_bricks 60%, polished_basalt[axis=y] 20%, gilded_blackstone 6%, cracked_polished_blackstone_bricks 14%';
threshold('polished_blackstone', 'polished_blackstone_brick');
// jambages larges et en gradins
for (let z = -2; z <= 2; z++) for (let x = 3; x <= 5; x++) { const h = 10 - (x - 3) * 2 - (Math.abs(z) === 2 ? 1 : 0); for (let y = 0; y <= h; y++) M(x, y, z, x === 3 && Math.abs(z) <= 1 && y >= 1 ? 'polished_basalt[axis=y]' : BLOC); }
// linteau a gradins et fronton nain
for (let z = -2; z <= 2; z++) for (let x = -3; x <= 3; x++) P(x, 8, z, BLOC);
for (let z = -1; z <= 1; z++) for (let x = -3; x <= 3; x++) P(x, 9, z, BLOC);
for (let z = -1; z <= 1; z++) for (let x = -2; x <= 2; x++) P(x, 10, z, BLOC);
for (let x = -1; x <= 1; x++) P(x, 11, 0, 'gold_block');
// marteau grave au fronton
P(0, 9, -2, 'iron_block'); P(-1, 9, -2, 'iron_block'); P(1, 9, -2, 'iron_block'); P(0, 10, -2, 'iron_block'); P(0, 8, -3, 'chiseled_polished_blackstone');
for (let x = -2; x <= 2; x++) P(x, 7, -1, st('polished_blackstone_brick', x < 0 ? 'east' : x > 0 ? 'west' : 'south', 'top'));
// runes dorees sur les jambages
for (const y of [2, 4, 6]) M(3, y, -2, 'gilded_blackstone');
// herse relevee (dents de fer)
for (let x = -2; x <= 2; x++) P(x, 7, 1, 'iron_bars');
// coulees de magma et braises au pied
for (const [x, z] of [[4, -3], [5, -3], [6, -2], [6, -1], [3, -3]]) M(x, 0, z, 'magma_block');
M(6, 1, -1, 'lava_cauldron'); M(4, 1, -3, 'blast_furnace[facing=north,lit=true]'); M(5, 1, -3, 'polished_blackstone_brick_wall'); M(5, 2, -3, lantern(false));
// chaines et lanternes
M(2, 6, -2, lantern(true)); M(2, 7, -2, 'iron_chain[axis=y]');
M(6, 1, 2, 'smithing_table'); M(6, 2, 2, 'iron_chain[axis=y]'); M(6, 1, 1, 'grindstone[face=floor,facing=north]');
// cheminee de forge derriere
for (let y = 9; y <= 14; y++) { M(4, y, 2, y > 12 ? 'polished_blackstone_brick_wall' : BLOC); } M(4, 15, 2, 'campfire[lit=true,signal_fire=true]');
voile();
