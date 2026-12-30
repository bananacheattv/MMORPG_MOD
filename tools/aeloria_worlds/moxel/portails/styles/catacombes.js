// Catacombes de la Liche : portail gothique de basalte et d'ossements, rosace pourpre, pinacles aux lanternes d'ame.
const NOIR = 'polished_blackstone_bricks 55%, cracked_polished_blackstone_bricks 15%, deepslate_bricks 30%';
threshold('polished_blackstone', 'polished_blackstone_brick');
// piedroits en faisceau
for (let z = -1; z <= 1; z++) for (let y = 1; y <= 9; y++) { M(3, y, z, z === 0 ? 'bone_block[axis=y]' : NOIR); }
for (let y = 1; y <= 10; y++) M(4, y, 0, NOIR);
// ogive : arc brise a deux centres
for (let z = -1; z <= 1; z++) for (let x = -3; x <= 3; x++) for (let y = 6; y <= 11; y++) { const dl = Math.hypot(x + 1.5, y - 5.5), dr = Math.hypot(x - 1.5, y - 5.5); const out = Math.max(dl, dr); if (out <= 4.6 && out > 3.6 && !ogive(x, y)) P(x, y, z, z === 0 ? 'bone_block[axis=y]' : NOIR); }
P(0, 10, 0, 'bone_block[axis=y]'); P(0, 11, -1, 'chiseled_polished_blackstone'); P(0, 11, 1, 'chiseled_polished_blackstone');
// cle de voute : crane
P(0, 10, -2, 'wither_skeleton_skull[rotation=0]'); P(0, 9, -2, st('polished_blackstone_brick', 'south', 'top'));
// rosace au-dessus (z = 1, vitrail pourpre)
for (let x = -3; x <= 3; x++) for (let y = 11; y <= 15; y++) { const d = Math.hypot(x, y - 13); if (d <= 2.6) P(x, y, 1, d < 1.2 ? 'purple_stained_glass' : d < 2 ? 'magenta_stained_glass' : NOIR); }
for (let x = -4; x <= 4; x++) for (let y = 10; y <= 16; y++) { const d = Math.hypot(x, y - 13); if (d > 2.6 && d <= 3.5) P(x, y, 1, NOIR); }
P(0, 17, 1, 'polished_blackstone_wall'); P(0, 18, 1, 'polished_blackstone_wall');
// pinacles
for (let y = 10; y <= 13; y++) M(4, y, 0, y === 13 ? 'polished_blackstone_wall' : NOIR); M(4, 14, 0, lantern(false, true));
// arcs-boutants vers des contreforts
for (let y = 1; y <= 6; y++) M(6, y, 1, NOIR); M(6, 7, 1, st('polished_blackstone_brick', 'west')); M(5, 8, 1, st('polished_blackstone_brick', 'west')); M(5, 7, 1, st('polished_blackstone_brick', 'east', 'top'));
M(6, 8, 1, 'polished_blackstone_wall'); M(6, 9, 1, 'soul_lantern[hanging=false]');
// ossuaire : cranes et os en tas, bougies pourpres
M(5, 1, -2, 'bone_block[axis=x]'); M(5, 2, -2, 'skeleton_skull[rotation=0]'); M(4, 1, -2, 'polished_blackstone_brick_wall'); M(4, 2, -2, 'purple_candle[candles=4,lit=true]');
M(6, 1, -1, 'bone_block[axis=z]'); M(5, 1, -3, 'purple_candle[candles=2,lit=true]');
M(3, 10, -2, 'iron_chain[axis=y]'); M(3, 9, -2, lantern(true, true)); M(2, 9, -2, 'cobweb');
voile(ogive, NOIR);
