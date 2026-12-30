// Forteresse Infernale : porte de briques du Nether a cornes de basalte, herse rougeoyante, braises.
const BRIQUE = 'nether_bricks 55%, red_nether_bricks 30%, cracked_nether_bricks 15%';
threshold('polished_blackstone', 'nether_brick');
for (let z = -1; z <= 1; z++) for (let y = 1; y <= 8; y++) M(3, y, z, BRIQUE);
for (let y = 0; y <= 9; y++) for (let z = -2; z <= 2; z++) { if (Math.abs(z) === 2 && y > 6) continue; M(4, y, z, BRIQUE); }
for (let z = -1; z <= 1; z++) box(-3, 8, z, 3, 9, z, BRIQUE);
// creneaux et cornes
for (let x = -4; x <= 4; x += 2) { P(x, 10, -1, 'nether_brick_fence'); P(x, 10, 1, 'nether_brick_fence'); }
spike(4, 10, 0, 0.55, 1, -0.2, 5, 'basalt[axis=y]', 'polished_basalt[axis=y]', true);
spike(4, 8, -2, 0.8, 0.8, -0.2, 4, 'blackstone', 'polished_blackstone_wall', true);
// herse aux dents de fer et rideau de braise
for (let x = -2; x <= 2; x++) { P(x, 7, -1, 'iron_bars'); P(x, 7, 1, 'iron_bars'); }
P(0, 9, -2, 'crying_obsidian'); M(1, 9, -2, 'magma_block'); P(0, 10, -2, 'wither_skeleton_skull[rotation=0]');
// braseros et chaines
M(5, 1, -2, 'netherrack'); M(5, 2, -2, 'netherrack'); M(5, 3, -2, 'campfire[lit=true]'); M(5, 0, -3, 'magma_block'); M(6, 0, -2, 'magma_block'); M(3, 0, -3, 'magma_block');
M(2, 6, -2, 'iron_chain[axis=y]'); M(2, 5, -2, lantern(true)); M(2, 7, -2, 'nether_brick_fence');
M(5, 1, 2, 'shroomlight'); M(5, 2, 2, 'crimson_fungus'); M(6, 1, -1, 'crimson_roots'); M(6, 0, -1, 'crimson_nylium');
voile();
