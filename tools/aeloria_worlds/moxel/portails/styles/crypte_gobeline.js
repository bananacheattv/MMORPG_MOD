// Crypte Gobeline : entree d'un tertre royal pille, trilithe moussu, etais gobelins, cranes sur pieux.
const PIERRE = 'mossy_stone_bricks 45%, stone_bricks 25%, cracked_stone_bricks 15%, mossy_cobblestone 15%';
const TERRE = 'coarse_dirt 30%, rooted_dirt 25%, moss_block 30%, dirt 15%';
threshold('mossy_stone_bricks', 'mossy_cobblestone');
// tertre : une butte de terre et de mousse qui avale l'arriere de l'arche
for (let x = -7; x <= 7; x++) for (let z = 0; z <= 4; z++) { const d = Math.hypot(x / 7.5, (z - 4) / 4.2), h = Math.round(10.5 * Math.sqrt(Math.max(0, 1 - d * d)) + hash(x, 1, z, 2) * 1.2); for (let y = 0; y <= h; y++) if (!(Math.abs(x) <= 2 && y <= 8)) P(x, y, z, TERRE); }
for (let x = -7; x <= 7; x++) for (let z = 0; z <= 4; z++) { let y = 12; while (y > 0 && !hash(x, y, z, 0) && false) y--; }
// trilithe : deux menhirs et une dalle
for (let z = -1; z <= 1; z++) { pillar(3, 1, 7, z, z, PIERRE); }
box(-4, 8, -1, 4, 8, 1, PIERRE); M(4, 8, -2, st('mossy_stone_brick', 'north')); P(0, 8, -2, 'chiseled_stone_bricks');
M(4, 7, -1, st('mossy_stone_brick', 'west', 'top')); M(2, 7, -1, st('mossy_stone_brick', 'east', 'top'));
// mousse qui deborde de la dalle, racines pendantes
for (let x = -4; x <= 4; x++) { P(x, 9, -1, 'moss_carpet'); P(x, 9, 0, TERRE); }
for (const x of [-2, 0, 1]) P(x, 7, -1, 'hanging_roots');
// etais gobelins de travers et crane royal
M(4, 1, -2, log('spruce_log')); M(4, 2, -2, log('spruce_log')); M(4, 3, -2, 'spruce_fence'); M(4, 4, -2, 'skeleton_skull[rotation=8]');
M(6, 1, -2, 'spruce_fence'); M(6, 2, -2, 'spruce_fence'); M(6, 3, -2, 'spruce_fence'); M(6, 4, -2, 'skeleton_skull[rotation=8]');
P(0, 9, -2, 'skeleton_skull[rotation=0]');
// bougies vertes et lanternes sur les pierres
M(5, 1, -1, 'mossy_cobblestone'); M(5, 2, -1, 'green_candle[candles=3,lit=true]'); M(3, 9, -1, 'green_candle[candles=2,lit=true]');
M(3, 6, -2, lantern(false)); M(3, 5, -2, 'mossy_cobblestone_wall');
M(3, 4, -2, 'mossy_cobblestone_wall'); M(3, 3, -2, 'mossy_cobblestone_wall'); M(3, 2, -2, 'mossy_cobblestone_wall'); M(3, 1, -2, 'mossy_cobblestone');
// banniere de clan et toiles
M(2, 6, -2, 'cobweb'); P(-5, 5, 0, 'cobweb');
M(5, 1, -3, 'fern'); M(7, 1, -1, 'large_fern'); M(6, 1, -3, 'moss_carpet');
voile();
