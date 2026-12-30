// Manoir des Soupirs : porche de chene sombre a ogive, fenetres brisees, cheminee de travers, mousse pale et toiles.
const BOIS = 'dark_oak_planks 60%, stripped_dark_oak_wood 25%, pale_oak_planks 15%';
threshold('dark_oak_planks', 'dark_oak');
// facade : murs de colombages (z = 1)
for (let x = 3; x <= 7; x++) for (let y = 0; y <= 9; y++) { if (y > 9 - (x - 3)) continue; const post = x === 3 || x === 7 || y === 0 || y === 5; M(x, y, 1, post ? log('dark_oak_log', y === 5 && x > 3 && x < 7 ? 'x' : 'y') : 'pale_oak_planks 50%, stripped_pale_oak_wood 50%'); }
// fenetres brisees
for (const [x, y] of [[5, 2], [5, 3], [5, 7]]) M(x, y, 1, y === 7 ? 'gray_stained_glass_pane' : 'black_stained_glass_pane'); M(6, 3, 1, 'cobweb');
M(5, 1, 0, 'dark_oak_trapdoor[facing=north,half=top,open=false]');
// porche : poteaux et ogive de bois
for (let z = -1; z <= 0; z++) for (let y = 1; y <= 6; y++) M(3, y, z, z === -1 ? log('dark_oak_log') : BOIS);
for (let z = -1; z <= 0; z++) { M(2, 6, z, BOIS); M(2, 7, z, BOIS); M(1, 7, z, st('dark_oak', 'east', 'top')); P(0, 8, z, BOIS); M(1, 8, z, BOIS); M(3, 7, z, BOIS); M(2, 8, z, st('dark_oak', 'west')); P(0, 9, z, st('dark_oak', 'south')); }
// toit pentu du porche
for (let x = -4; x <= 4; x++) { const y = 10 - Math.abs(x); P(x, y, -2, st('deepslate_tile', x < 0 ? 'east' : x > 0 ? 'west' : 'north')); P(x, y, -1, st('deepslate_tile', x < 0 ? 'east' : x > 0 ? 'west' : 'north')); P(x, y, 0, x === 0 ? 'deepslate_tiles' : st('deepslate_tile', x < 0 ? 'east' : 'west')); }
P(0, 11, -1, 'deepslate_tile_wall'); P(0, 12, -1, 'lightning_rod');
// cheminee de travers
for (let y = 6; y <= 13; y++) M(6, y, 2, 'bricks 60%, mossy_stone_bricks 40%'); M(5, 14, 2, 'bricks'); M(5, 15, 2, 'campfire[lit=false]'.replace('campfire', 'campfire'));
// mousse pale qui pend, toiles, bougies
for (const [x, z] of [[-3, -2], [2, -2], [4, -1], [-1, -2]]) P(x, 9 - Math.abs(x), z, 'pale_hanging_moss[tip=true]');
M(2, 6, -2, 'cobweb'); M(4, 1, -2, 'dark_oak_fence'); M(4, 2, -2, 'white_candle[candles=3,lit=true]'.replace('white_candle', 'candle'));
M(4, 1, -3, 'pale_moss_carpet[bottom=true]'); M(6, 1, -2, 'iron_bars'); M(6, 2, -2, 'iron_bars'); M(7, 1, -2, 'iron_bars'); M(6, 3, -2, 'jack_o_lantern[facing=north]');
M(3, 7, -2, lantern(true, true)); M(3, 8, -2, 'iron_chain[axis=y]'.replace('iron_chain[axis=y]', 'dark_oak_fence'));
voile(ogive, BOIS);
