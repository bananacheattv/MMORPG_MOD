// Citadelle du Neant : piliers de purpur et d'obsidienne, couronne flottante d'or au-dessus du vide, chorus et barres de l'End.
threshold('end_stone_bricks', 'end_stone_brick');
for (let z = -1; z <= 1; z++) for (let y = 1; y <= 8; y++) M(3, y, z, z === 0 ? 'crying_obsidian 30%, obsidian 70%' : 'purpur_pillar[axis=y]');
for (let y = 0; y <= 10; y++) M(4, y, 0, y > 8 ? 'purpur_block' : 'end_stone_bricks');
for (let z = -1; z <= 1; z++) box(-3, 8, z, 3, 8, z, 'purpur_block');
for (let x = -4; x <= 4; x++) { P(x, 9, -1, x === 0 ? 'purpur_block' : st('purpur', 'south')); P(x, 9, 1, st('purpur', 'north')); P(x, 9, 0, 'purpur_block'); }
for (let x = -3; x <= 3; x++) P(x, 10, 0, Math.abs(x) === 3 ? 'purpur_slab[type=bottom]' : 'obsidian');
P(0, 11, 0, 'dragon_head[rotation=0]');
// couronne flottante (anneau d'or, pointes d'amethyste)
for (let a = 0; a < 16; a++) { const t = a * Math.PI / 8, x = Math.round(Math.cos(t) * 3), z = Math.round(Math.sin(t) * 2); P(x, 15, z, 'gold_block'); }
for (const [x, z] of [[3, 0], [-3, 0], [0, 2], [0, -2], [2, -1], [-2, 1]]) P(x, 16, z, 'amethyst_cluster[facing=up]');
P(0, 14, 0, 'end_rod[facing=down]'); P(0, 13, 0, 'end_rod[facing=down]');
// chorus sur l'ile de pierre de l'End
for (let x = 5; x <= 7; x++) for (let z = -2; z <= 1; z++) if (Math.hypot(x - 6, z + 0.5) <= 1.8) M(x, 0, z, 'end_stone');
for (let y = 1; y <= 4; y++) M(6, y, -1, 'chorus_plant[down=true,up=' + (y < 4) + ']'); M(6, 5, -1, 'chorus_flower[age=5]');
M(5, 3, -1, 'chorus_plant[east=true]'); M(5, 4, -1, 'chorus_flower[age=5]');
// barres de l'End
M(5, 1, 1, 'end_rod[facing=up]'); M(4, 11, 0, 'end_rod[facing=up]'); M(7, 1, 0, 'end_rod[facing=up]');
M(2, 7, -2, 'iron_chain[axis=y]'); M(2, 6, -2, 'end_rod[facing=down]');
voile();
