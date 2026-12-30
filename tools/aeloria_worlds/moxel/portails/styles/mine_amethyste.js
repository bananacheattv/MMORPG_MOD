// Mine d'Amethyste : entree de galerie etayee, taillee dans un eboulis de deepslate ou poussent les geodes.
const ROC = 'cobbled_deepslate 40%, deepslate 25%, tuff 20%, polished_deepslate 5%, amethyst_block 6%, budding_amethyst 4%';
threshold('polished_deepslate', 'cobbled_deepslate');
// eboulis : un monticule de roche autour du cadre, plus haut au centre
for (let x = 3; x <= 7; x++) for (let z = -2; z <= 2; z++) {
  const h = Math.round(10 - (x - 3) * 1.7 - Math.abs(z) * 1.2 + hash(x, 0, z, 3) * 1.5);
  for (let y = 0; y <= h; y++) M(x, y, z, ROC);
}
for (let x = -2; x <= 2; x++) for (let z = -2; z <= 2; z++) { const h = 9 + Math.round(1.6 - Math.abs(x) * 0.5 - Math.abs(z) * 0.7 + hash(x, 9, z, 4)); for (let y = 9; y <= h; y++) P(x, y, z, ROC); }
// etais : deux poteaux de chaque cote, chapeau de bois sombre, jambes de force
for (const z of [-1, 1]) { pillar(3, 1, 7, z, z, log('spruce_log')); }
for (const z of [-1, 0, 1]) for (let x = -3; x <= 3; x++) P(x, 8, z, log('dark_oak_log', 'x'));
for (const z of [-1, 1]) { M(2, 7, z, st('spruce', 'west', 'top')); }
P(-4, 8, -1, log('dark_oak_log', 'x')); P(4, 8, -1, log('dark_oak_log', 'x')); P(-4, 8, 1, log('dark_oak_log', 'x')); P(4, 8, 1, log('dark_oak_log', 'x'));
M(3, 1, 0, 'cobbled_deepslate'); for (let y = 2; y <= 7; y++) M(3, y, 0, 'spruce_planks');
// geodes qui percent la roche et l'etai
const clusters = [[4, 6, -2, 'north'], [5, 4, -2, 'north'], [4, 9, -1, 'up'], [3, 9, 1, 'up'], [6, 3, -1, 'up'], [-1, 11, 0, 'up'], [1, 10, -2, 'north'], [4, 2, -3, 'north'], [5, 7, 2, 'south'], [6, 5, 0, 'up']];
for (const [x, y, z, f] of clusters) { M(x, y, z, `amethyst_cluster[facing=${f}]`); }
M(5, 2, -3, 'large_amethyst_bud[facing=up]'); M(6, 1, -3, 'medium_amethyst_bud[facing=up]'); M(3, 1, -3, 'amethyst_block'); M(3, 2, -3, 'small_amethyst_bud[facing=up]');
M(4, 1, -3, 'cobbled_deepslate'); M(5, 1, -3, 'tuff');
// lanternes accrochees au chapeau, chaines, une cloche de mineur
M(2, 7, -2, lantern(true)); M(2, 8, -2, 'iron_chain[axis=y]'); P(0, 7, -2, 'iron_chain[axis=y]'); P(0, 6, -2, lantern(true));
M(2, 7, 2, lantern(true)); M(2, 8, 2, 'iron_chain[axis=y]');
// tonneaux et minerai au pied
M(4, 1, 3, 'barrel[facing=up]'); M(4, 2, 3, 'barrel[facing=north]'); M(5, 1, 3, 'deepslate_iron_ore');
// enseigne gobeline : crane sur pieu
M(6, 1, -3, 'spruce_fence'); M(6, 2, -3, 'spruce_fence'); M(6, 3, -3, 'skeleton_skull[rotation=0]');
voile();
