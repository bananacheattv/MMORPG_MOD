// Temple Englouti : arche de prismarine aux colonnes ruisselantes, conduit en cle de voute, coraux et lanternes marines.
const PRIS = 'prismarine_bricks 60%, prismarine 25%, dark_prismarine 15%';
threshold('dark_prismarine', 'prismarine_brick');
for (let z = -1; z <= 1; z++) { for (let y = 1; y <= 5; y++) M(3, y, z, z === 0 ? 'sea_lantern' : PRIS); ring(5, 3.6, 1.2, (x, y) => P(x, y, z, PRIS)); M(2, 7, z, PRIS); }
for (let y = 1; y <= 5; y += 2) M(3, y, 0, PRIS);
// colonnes devant, chapiteaux
for (let y = 1; y <= 7; y++) M(4, y, -2, y === 7 ? 'dark_prismarine' : 'prismarine_wall'); M(4, 8, -2, 'sea_lantern');
// fronton et conduit
for (let x = -4; x <= 4; x++) P(x, 9, 0, x === 0 ? 'dark_prismarine' : st('prismarine_brick', x < 0 ? 'east' : 'west'));
P(0, 10, 0, 'conduit'); P(0, 9, -1, 'dark_prismarine'); for (let x = -2; x <= 2; x++) P(x, 10, 1, 'prismarine_brick_slab[type=bottom]');
// coraux morts et vivants (fixes) et eponges
M(5, 1, -2, 'dead_brain_coral_block'); M(5, 2, -2, 'dead_tube_coral_fan'); M(5, 1, -1, 'dead_horn_coral_block'); M(6, 1, -1, 'wet_sponge');
M(4, 9, -2, 'dead_fire_coral_fan'); M(3, 0, -3, 'prismarine'); M(4, 1, -3, 'sea_pickle[pickles=3,waterlogged=false]'.replace(',waterlogged=false', ''));
M(6, 1, 1, 'dark_prismarine'); M(6, 2, 1, 'pearlescent_froglight'); M(5, 1, 1, 'tube_coral_block'.replace('tube', 'dead_tube'));
// algues sechees qui pendent, chaines d'ancre
M(2, 6, -2, 'iron_chain[axis=y]'); M(2, 5, -2, 'sea_lantern');
voile(plein);
