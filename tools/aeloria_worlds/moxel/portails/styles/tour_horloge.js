// Tour de l'Horloge : porte de briques et de cuivre surmontee d'un cadran, engrenages, balanciers dores.
const BRIQUE = 'bricks 65%, waxed_cut_copper 15%, mud_bricks 20%';
threshold('waxed_cut_copper', 'waxed_cut_copper');
for (let z = -1; z <= 1; z++) { for (let y = 1; y <= 8; y++) M(3, y, z, y % 4 === 0 ? 'waxed_copper_block' : BRIQUE); box(-3, 8, z, 3, 8, z, BRIQUE); }
for (let y = 0; y <= 10; y++) for (let z = -1; z <= 1; z++) M(4, y, z, y === 10 ? 'waxed_copper_block' : BRIQUE);
// cadran : couronne de cuivre, fond de quartz, heures en or, aiguilles
for (let x = -4; x <= 4; x++) for (let y = 9; y <= 17; y++) { const d = Math.hypot(x, y - 13); if (d <= 4.4) P(x, y, 0, d > 3.4 ? 'waxed_exposed_cut_copper' : 'smooth_quartz'); }
for (const [x, y] of [[0, 16], [3, 13], [0, 10], [-3, 13], [2, 15], [-2, 15], [2, 11], [-2, 11]]) P(x, y, -1, Math.abs(x) + Math.abs(y - 13) === 3 ? 'gold_block' : 'waxed_copper_bulb[lit=true]');
P(0, 13, -1, 'gold_block'); P(0, 14, -1, 'iron_bars'); P(0, 15, -1, 'iron_bars'); P(1, 13, -1, 'iron_bars'); P(2, 13, -1, 'end_rod[facing=east]');
for (let x = -3; x <= 3; x++) for (let y = 10; y <= 16; y++) { const d = Math.hypot(x, y - 13); if (d <= 3.4) P(x, y, 1, 'bricks'); }
// engrenages lateraux (dents de cuivre)
const gear = (cx, cy, z) => { for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) { const d = Math.hypot(a, b); if (d <= 1.6 || (d <= 2.3 && (a === 0 || b === 0))) M(cx + a, cy + b, z, d < 0.5 ? 'waxed_copper_block' : 'waxed_oxidized_cut_copper'); } };
gear(5, 6, 0); gear(5, 2, -1);
// balanciers dores
for (let y = 3; y <= 8; y++) M(5, y, -2, 'iron_chain[axis=y]'); M(5, 2, -2, 'gold_block');
M(5, 9, -2, BRIQUE);
M(2, 7, -2, lantern(true)); M(2, 8, -2, 'iron_chain[axis=y]');
voile();
