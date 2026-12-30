// Laboratoire Corrompu : sas d'alchimiste en fer et cuivre, cuves de liqueur verte, tuyaux, paratonnerres.
const METAL = 'iron_block 35%, heavy_core 0%, polished_tuff 30%, chiseled_tuff 15%, tuff_bricks 20%';
threshold('polished_tuff', 'polished_tuff');
for (let z = -1; z <= 1; z++) { for (let y = 1; y <= 7; y++) M(3, y, z, z === 0 ? 'waxed_copper_grate' : METAL); box(-3, 8, z, 3, 8, z, METAL); }
for (let x = -2; x <= 2; x++) P(x, 8, -2, x % 2 ? 'waxed_cut_copper' : 'waxed_copper_bulb[lit=true]');
// cuves de verre lime (eclairees de l'interieur)
const tank = (x, z, h) => { for (let y = 1; y <= h; y++) for (const [a, b] of [[0, 0]]) M(x + a, y, z + b, y === 1 ? 'polished_tuff' : y === h ? 'waxed_cut_copper_slab[type=bottom]' : y === 3 ? 'verdant_froglight' : 'lime_stained_glass'); };
tank(5, -1, 6); tank(5, 1, 5); M(6, 1, 0, 'cauldron'); M(6, 2, 0, 'iron_bars');
// tuyaux de cuivre qui courent sur le cadre
for (let y = 2; y <= 9; y++) M(4, y, 0, 'lightning_rod[facing=up]'.replace('lightning_rod[facing=up]', y === 9 ? 'waxed_copper_block' : 'waxed_cut_copper'));
for (let x = 0; x <= 4; x++) M(x, 9, 0, 'waxed_copper_grate'); P(0, 10, 0, 'waxed_copper_block'); P(0, 11, 0, 'lightning_rod');
M(3, 9, -1, 'lightning_rod'); M(5, 7, -1, 'lightning_rod');
// paillasse : alambic et fioles
M(4, 1, -3, 'polished_tuff'); M(4, 2, -3, 'brewing_stand'); M(5, 1, -3, 'polished_tuff_slab[type=top]'); M(5, 2, -3, 'lime_candle[candles=3,lit=true]');
// fuites d'acide : blocs de slime et mousse
M(3, 0, -2, 'slime_block'); M(6, 0, -2, 'slime_block'); M(2, 7, -2, 'slime_block'); P(0, 7, 1, 'slime_block');
M(4, 1, 2, 'barrel[facing=up]'); M(4, 2, 2, 'green_candle[candles=1,lit=true]');
voile();
