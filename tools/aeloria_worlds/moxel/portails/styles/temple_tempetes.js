// Temple des Tempetes : colonnes de marbre brisees, blocs flottants retenus par des chaines, paratonnerres et eclair de verre.
const MARBRE = 'mmorpg:marbre 50%, calcite 30%, polished_diorite 20%';
threshold('mmorpg:marbre_poli', 'polished_diorite');
for (let z = -1; z <= 1; z++) for (let y = 1; y <= 7; y++) M(3, y, z, z === 0 ? 'mmorpg:colonne_marbre' : MARBRE);
for (let y = 0; y <= 5; y++) M(4, y, 0, MARBRE); M(4, 6, 0, 'diorite_wall');
// linteau fendu : la moitie droite flotte, decalee
for (let z = -1; z <= 1; z++) { for (let x = -3; x <= 0; x++) P(x, 8, z, MARBRE); for (let x = 1; x <= 3; x++) P(x, 9, z, MARBRE); }
for (let x = 1; x <= 2; x++) P(x, 8, 0, 'iron_chain[axis=y]');
// iles flottantes au-dessus, liees par des chaines
const isle = (cx, cy, cz, r) => { const q = Math.ceil(r); for (let a = -q; a <= q; a++) for (let b = -q; b <= q; b++) { const d = Math.hypot(a, b); if (d > r + .3) continue; P(cx + a, cy, cz + b, 'grass_block'); if (d < r - .5) P(cx + a, cy - 1, cz + b, MARBRE); if (d < r - 1.4) P(cx + a, cy - 2, cz + b, 'mmorpg:pierre_azur'); } };
isle(-1, 13, 0, 2.4); isle(5, 12, 1, 1.4); isle(-5, 11, -1, 1.2);
for (let y = 9; y <= 10; y++) P(-1, y, 0, 'iron_chain[axis=y]'); P(-1, 11, 0, 'iron_chain[axis=y]');
P(-1, 14, 0, 'mmorpg:colonne_marbre'); P(-1, 15, 0, 'mmorpg:colonne_marbre'); P(-1, 16, 0, 'lightning_rod'); P(5, 13, 1, 'lightning_rod'); P(-5, 12, -1, 'end_rod[facing=up]');
P(0, 14, -1, 'short_grass'); P(-2, 14, 1, 'short_grass');
// eclair de verre bleu pale qui frappe la colonne
for (const [x, y] of [[5, 10], [6, 9], [5, 8], [6, 7], [7, 6]]) P(x, y, -2, 'light_blue_stained_glass');
// fragments au sol
M(5, 0, -2, 'mmorpg:marbre'); M(6, 0, -3, MARBRE); M(6, 1, -3, 'polished_diorite_slab[type=bottom]'); M(5, 0, 2, 'mmorpg:colonne_marbre');
M(2, 7, -2, 'iron_chain[axis=y]'); M(2, 6, -2, 'end_rod[facing=down]');
voile();
