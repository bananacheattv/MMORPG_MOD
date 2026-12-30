// Tombeau des Sables : pylone egyptien en talus, corniche peinte, disque solaire d'or, obelisques et braseros.
const GRES = 'smooth_sandstone 55%, sandstone 30%, cut_sandstone 15%';
threshold('cut_sandstone', 'smooth_sandstone');
// deux tours de pylone en talus (x 3..7), hauteur 11
for (let x = 3; x <= 7; x++) for (let z = -2; z <= 2; z++) { const h = 11 - Math.max(0, Math.abs(z) - 1) * 2; const inset = Math.floor((11 - 0) / 6); for (let y = 0; y <= h; y++) { const w = 7 - Math.floor(y / 4); if (x > w) continue; M(x, y, z, x === w || Math.abs(z) === 2 ? 'cut_sandstone' : GRES); } }
// bandeau peint et corniche a gorge
for (let x = 3; x <= 7; x++) for (const z of [-2, 2]) { M(x, 9, z, x % 2 ? 'blue_terracotta' : 'orange_terracotta'); }
for (let x = 3; x <= 6; x++) for (const z of [-3, 3]) M(x, 11, z, st('smooth_sandstone', z < 0 ? 'south' : 'north', 'top'));
// porte : jambages, linteau, disque solaire aile
for (let z = -1; z <= 1; z++) { box(-3, 8, z, 3, 9, z, GRES); }
for (let x = -2; x <= 2; x++) { P(x, 8, -2, 'chiseled_sandstone'); P(x, 9, -2, 'cut_sandstone'); }
P(0, 10, -2, 'gold_block'); P(-1, 10, -2, 'gold_block'); P(1, 10, -2, 'gold_block'); P(0, 11, -2, 'gold_block'); P(0, 9, -3, 'gold_block');
M(2, 10, -2, 'smooth_sandstone_slab[type=bottom]'); for (let x = -3; x <= 3; x++) P(x, 10, -1, GRES);
M(2, 10, -3, 'yellow_glazed_terracotta[facing=north]'); M(3, 10, -3, 'orange_glazed_terracotta[facing=north]');
for (let y = 1; y <= 7; y++) M(3, y, -2, y % 3 === 1 ? 'chiseled_sandstone' : 'cut_sandstone');
// obelisques
for (const x of [6]) { M(x, 1, -4, 'cut_sandstone'); for (let y = 2; y <= 7; y++) M(x, y, -4, y % 3 ? 'smooth_sandstone' : 'chiseled_sandstone'); M(x, 8, -4, 'gold_block'); M(x, 9, -4, 'yellow_stained_glass_pane'.replace('_pane', '')); }
// braseros
M(4, 1, -3, 'cut_sandstone'); M(4, 2, -3, 'campfire[lit=true]'); M(5, 1, -3, 'sandstone_slab[type=bottom]');
// sable entasse au pied (blocs stables) et vases
for (const [x, z] of [[7, -3], [7, 3], [5, 3]]) M(x, 0, z, 'smooth_sandstone_slab[type=bottom]');
M(7, 1, -2, 'decorated_pot'); M(3, 12, 0, 'cut_sandstone_slab[type=bottom]');
voile();
