// Jardins Suspendus : pergola de calcite envahie d'azalees fleuries, jardinieres et treille.
threshold('polished_diorite', 'polished_diorite');
for (let z = -1; z <= 1; z += 2) for (let y = 1; y <= 6; y++) M(3, y, z, y === 1 ? 'chiseled_quartz_block' : 'quartz_pillar');
for (let y = 1; y <= 6; y++) M(3, y, 0, 'iron_bars');
// arc de feuillage
for (let z = -1; z <= 1; z++) ring(5, 3.8, 1.4, (x, y) => P(x, y, z, z === 0 ? 'flowering_azalea_leaves 60%, azalea_leaves 40%' : 'flowering_azalea_leaves 45%, azalea_leaves 35%, oak_leaves 20%'), 6);
for (let z = -2; z <= 2; z += 4) ring(5, 3.4, 1, (x, y) => { if (hash(x, y, z, 2) < 0.7) P(x, y, z, 'flowering_azalea_leaves 50%, azalea_leaves 50%'); }, 7);
// linteau de calcite sous le feuillage
for (let z = -1; z <= 1; z += 2) for (let x = -3; x <= 3; x++) P(x, 7, z, 'smooth_quartz_slab[type=top]');
// jardinieres de terre cuite et arbustes
for (const z of [-2, 2]) { M(4, 0, z, 'white_terracotta'); M(4, 1, z, 'flowering_azalea'); M(5, 0, z, 'white_terracotta'); M(5, 1, z, 'azalea'); }
M(4, 0, -3, 'cut_sandstone'); M(4, 1, -3, 'potted_red_tulip'); M(6, 0, 0, 'white_terracotta'); M(6, 1, 0, 'rose_bush'); M(6, 2, 0, 'rose_bush[half=upper]');
// lierre et petales
for (const [x, y] of [[4, 2], [4, 4], [4, 6]]) M(x, y, -1, 'oak_leaves'); M(4, 7, 0, 'oak_leaves'); M(5, 6, 0, 'azalea_leaves');
for (const [x, z] of [[4, -3], [5, -3], [3, 3], [-4, -3]]) P(x, 1, z, 'pink_petals[flower_amount=3,facing=north]');
// lanternes suspendues sous l'arc
M(2, 6, -2, lantern(true)); M(2, 7, -2, 'iron_chain[axis=y]'); M(2, 8, -2, 'azalea_leaves');
voile(plein, 'flowering_azalea_leaves');
