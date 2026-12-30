// Temple de Jade : portique a toits courbes (torii) de cuivre vert-de-gris et de prismarine, lanternes de pierre.
threshold('dark_prismarine', 'dark_prismarine');
// piliers de jade
for (let y = 1; y <= 8; y++) { M(3, y, 0, y === 1 ? 'polished_andesite' : 'waxed_oxidized_cut_copper'); }
M(3, 1, -1, st('polished_andesite', 'south')); M(3, 1, 1, st('polished_andesite', 'north'));
// traverse basse (nuki) qui depasse
for (let x = -4; x <= 4; x++) P(x, 7, 0, x === 0 ? 'emerald_block' : 'dark_prismarine');
M(4, 7, -1, 'waxed_oxidized_cut_copper_slab[type=top]');
// kasagi : toit courbe a deux niveaux, pointes relevees
for (let x = -6; x <= 6; x++) { const lift = Math.abs(x) >= 5 ? 1 : 0; for (let z = -1; z <= 1; z++) P(x, 9 + lift, z, Math.abs(x) >= 5 ? st('waxed_oxidized_cut_copper', x < 0 ? 'east' : 'west', 'top') : 'waxed_oxidized_cut_copper'); }
for (let x = -5; x <= 5; x++) { const lift = Math.abs(x) >= 4 ? 1 : 0; P(x, 10 + lift, 0, Math.abs(x) >= 4 ? st('dark_prismarine', x < 0 ? 'east' : 'west') : 'dark_prismarine'); }
for (let x = -3; x <= 3; x++) { P(x, 11, -1, st('dark_prismarine', 'south')); P(x, 11, 1, st('dark_prismarine', 'north')); }
for (let x = -2; x <= 2; x++) P(x, 8, 0, x === 0 ? 'emerald_block' : 'waxed_oxidized_copper');
P(0, 8, -1, 'oxidized_copper_bulb[lit=true]');
// lanternes de pierre (toro)
for (const x of [5]) { M(x, 1, -3, 'polished_andesite'); M(x, 2, -3, 'andesite_wall'); M(x, 3, -3, 'waxed_oxidized_cut_copper'); M(x, 4, -3, lantern(false)); M(x, 5, -3, 'waxed_oxidized_cut_copper_slab[type=bottom]'); }
// cloches de vent et dalles
M(2, 6, -1, 'bell[attachment=ceiling,facing=north]');
for (const [x, z] of [[4, -2], [4, 2], [6, 0]]) M(x, 0, z, 'mossy_stone_bricks'); M(4, 1, 2, 'azalea'); M(6, 1, 0, 'moss_carpet');
M(4, 1, -1, 'potted_bamboo'); M(6, 1, -2, 'jungle_leaves');
voile();
