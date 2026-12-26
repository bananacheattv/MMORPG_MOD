// Statue monumentale : chevalier d'Aeloria, epee levee, sur socle a degres. Zone 17 x 17 centree sur (0, -62).
SEED = 102;
const STN = 'polished_andesite 50%, stone_bricks 30%, polished_tuff 20%';
const MARBLE = 'calcite 55%, polished_diorite 35%, smooth_quartz 10%';
for (let k = 0; k < 3; k++) F(-8 + k, k - 1, -8 + k, 8 - k, k - 1, 8 - k, k === 0 ? STN : STN);
F(-4, 2, -4, 4, 6, 4, 'polished_deepslate');
F(-5, 7, -5, 5, 7, 5, 'polished_blackstone_bricks');
for (const [x, z] of [[-5, -5], [5, -5], [-5, 5], [5, 5]]) { S(x, 2, z, 'polished_blackstone_wall'); S(x, 3, z, lantern(false, true)); }
for (const [x, z] of [[-4, 4], [4, 4], [-4, -4], [4, -4]]) F(x, 2, z, x, 6, z, 'chiseled_polished_blackstone');
S(0, 4, 5, 'gold_block'); S(-1, 4, 5, st('smooth_quartz', 'west')); S(1, 4, 5, 'smooth_quartz_stairs[facing=east,half=bottom,shape=straight]');
// silhouette (y local 8 = pieds)
const Y = 8;
F(-2, Y, -1, -1, Y + 5, 0, MARBLE); F(1, Y, -1, 2, Y + 5, 0, MARBLE);           // jambes
F(-2, Y, 1, -1, Y, 1, MARBLE); F(1, Y, 1, 2, Y, 1, MARBLE);                       // pointes de pied
F(-3, Y + 6, -2, 3, Y + 11, 1, MARBLE);                                          // torse
F(-2, Y + 9, 2, 2, Y + 9, 2, 'gold_block');                                       // baudrier
F(-4, Y + 6, -3, 4, Y + 11, -3, 'blue_terracotta 60%, blue_concrete 40%');        // cape
F(-3, Y + 2, -4, 3, Y + 5, -4, 'blue_terracotta 60%, blue_concrete 40%');
F(-4, Y + 10, -2, -4, Y + 11, 1, MARBLE); F(4, Y + 10, -2, 4, Y + 11, 1, MARBLE); // epaulieres
F(-5, Y + 5, -1, -4, Y + 9, 0, MARBLE);                                          // bras gauche (bouclier)
F(-6, Y + 4, -2, -6, Y + 9, 2, 'polished_blackstone_bricks'); S(-7, Y + 7, 0, 'gold_block');
F(4, Y + 11, -1, 5, Y + 15, 0, MARBLE);                                          // bras droit leve
F(-1, Y + 12, -2, 1, Y + 14, 0, MARBLE); S(0, Y + 13, 1, 'polished_diorite');    // tete
F(-1, Y + 15, -2, 1, Y + 15, 0, 'gold_block'); S(0, Y + 16, -1, 'gold_block');   // couronne
F(5, Y + 16, 0, 5, Y + 26, 0, 'iron_block'); F(4, Y + 16, 0, 6, Y + 16, 0, 'gold_block');
S(5, Y + 27, 0, 'end_rod[facing=up]');
for (const [x, z] of [[-7, -7], [7, -7], [-7, 7], [7, 7]]) { tree(x, 0, z, 'cherry', 0.15); }
