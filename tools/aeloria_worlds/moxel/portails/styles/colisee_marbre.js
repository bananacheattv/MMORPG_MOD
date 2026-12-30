// Colisee des Champions : arc de triomphe de marbre blanc et d'or, attique sculpte, couronne de laurier, bannieres.
const MARBRE = 'smooth_quartz 55%, quartz_bricks 30%, mmorpg:marbre_poli 15%';
threshold('mmorpg:marbre_poli', 'smooth_quartz');
// colonnes engagees et piles
for (let z = -1; z <= 1; z++) for (let x = 3; x <= 5; x++) for (let y = 0; y <= 8; y++) M(x, y, z, MARBRE);
for (const z of [-2, 2]) for (let y = 0; y <= 8; y++) { M(4, y, z, y === 0 ? 'chiseled_quartz_block' : y === 8 ? 'mmorpg:marbre_dore' : 'quartz_pillar[axis=y]'); }
// voute en plein cintre (claveaux)
for (let z = -1; z <= 1; z++) ring(5, 3.6, 1.2, (x, y) => P(x, y, z, Math.abs(x) <= 0 ? 'chiseled_quartz_block' : MARBRE));
for (let z = -1; z <= 1; z++) M(2, 7, z, MARBRE);
// entablement dore et attique
for (let z = -2; z <= 2; z++) for (let x = -6; x <= 6; x++) { if (Math.abs(x) === 6 && Math.abs(z) === 2) continue; P(x, 9, z, Math.abs(z) === 2 ? 'mmorpg:marbre_dore' : MARBRE); }
for (let z = -1; z <= 1; z++) for (let x = -5; x <= 5; x++) { P(x, 10, z, MARBRE); P(x, 11, z, z === 0 ? MARBRE : (Math.abs(x) % 2 ? 'chiseled_quartz_block' : MARBRE)); }
for (let x = -5; x <= 5; x++) { P(x, 12, -1, st('smooth_quartz', 'south')); P(x, 12, 1, st('smooth_quartz', 'north')); P(x, 12, 0, 'smooth_quartz'); }
// couronne de laurier et quadrige stylise
for (let x = -2; x <= 2; x++) P(x, 13, 0, Math.abs(x) === 2 ? 'gold_block' : 'oak_leaves');
P(-1, 14, 0, 'oak_leaves'); P(1, 14, 0, 'oak_leaves'); P(0, 14, 0, 'gold_block'); P(0, 15, 0, 'mmorpg:marbre_dore');
M(5, 13, 0, 'mmorpg:marbre_dore'); M(5, 14, 0, 'end_rod[facing=up]');
// bannieres pourpres et or sur les piles
M(4, 7, -3, 'red_wall_banner[facing=north]'); M(4, 7, 3, 'red_wall_banner[facing=south]');
// trepieds et vasques de feu
M(6, 0, -3, 'mmorpg:marbre_poli'); M(6, 1, -3, 'quartz_pillar[axis=y]'); M(6, 2, -3, 'campfire[lit=true]');
M(2, 6, -2, 'iron_chain[axis=y]'); M(2, 5, -2, lantern(true)); M(2, 7, -2, MARBRE);
voile(plein);
