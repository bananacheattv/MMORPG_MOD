// Grande place principale (91 x 81, centre (0, 5)) + banque et hotel des ventes au nord.
SEED = 103;
const PAVE = 'stone_bricks 34%, polished_andesite 22%, andesite 14%, cracked_stone_bricks 10%, smooth_stone 12%, mossy_stone_bricks 8%';
const LIGHT = 'calcite 45%, polished_diorite 35%, smooth_quartz 20%';
const DARK = 'polished_deepslate 50%, deepslate_tiles 30%, polished_blackstone_bricks 20%';
F(-45, -1, -40, 45, -1, 40, PAVE);
// rosace : anneaux et rayons
for (let x = -45; x <= 45; x++) for (let z = -40; z <= 40; z++) {
  const r = Math.sqrt(x * x + z * z), a = Math.atan2(z, x);
  if (r > 38) continue;
  const ring = Math.abs(r - 15) < 0.7 || Math.abs(r - 27) < 0.7 || Math.abs(r - 37) < 0.6;
  const ray = r > 12 && r < 37 && Math.abs(Math.sin(a * 8)) < 0.08 * (20 / r);
  if (ring) P(x, -1, z, DARK); else if (ray) P(x, -1, z, LIGHT);
  else if (r > 15 && r < 27 && hash(x, 0, z, 4) < 0.12) P(x, -1, z, 'polished_tuff');
}
// grande fontaine
disk(0, -1, 0, 12, LIGHT);
disk(0, 0, 0, 11, 'polished_diorite', 10); disk(0, 1, 0, 11, sl('polished_diorite'), 10);
disk(0, 0, 0, 10, 'water'); disk(0, -1, 0, 10, 'prismarine_bricks 70%, dark_prismarine 30%');
for (let a = 0; a < 8; a++) { const x = Math.round(Math.cos(a * Math.PI / 4) * 7), z = Math.round(Math.sin(a * Math.PI / 4) * 7); S(x, 0, z, 'sea_lantern'); }
cyl(0, 0, 2, 0, 4, 'polished_diorite');
disk(0, 5, 0, 5, LIGHT); disk(0, 6, 0, 5, sl('smooth_quartz'), 4); disk(0, 6, 0, 4, 'water');
cyl(0, 0, 1, 6, 9, 'polished_diorite');
disk(0, 10, 0, 2, LIGHT); disk(0, 11, 0, 2, sl('smooth_quartz'), 1); S(0, 11, 0, 'water');
for (const [x, z] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) S(x, 12, z, 'air');
S(0, 12, 0, 'end_rod[facing=up]');
// bancs, reverberes et arbres en bac sur l'anneau de 27
for (let i = 0; i < 16; i++) {
  const a = (i + 0.5) / 16 * Math.PI * 2, x = Math.round(Math.cos(a) * 21), z = Math.round(Math.sin(a) * 21);
  if (i % 2) lampPost(x, 0, z); else {
    const f = Math.abs(Math.cos(a)) > Math.abs(Math.sin(a)) ? (x > 0 ? 'west' : 'east') : (z > 0 ? 'north' : 'south');
    S(x, 0, z, st('spruce', OPP[f]));
  }
}
for (const [x, z] of [[-33, -28], [33, -28], [-33, 28], [33, 28], [-40, 0], [40, 0]]) {
  W(x - 2, 0, z - 2, x + 2, 0, z + 2, 'polished_andesite'); F(x - 1, 0, z - 1, x + 1, 0, z + 1, 'grass_block');
  tree(x, 1, z, (x + z) % 2 ? 'cherry' : 'oak', 0.6);
}
// tribune du crieur
F(4, 0, 13, 8, 0, 17, 'polished_andesite'); F(5, 1, 14, 7, 1, 16, 'spruce_planks');
for (const [x, z] of [[5, 14], [7, 14], [5, 16], [7, 16]]) F(x, 2, z, x, 3, z, 'spruce_fence');
S(6, 2, 17, 'oak_wall_sign[facing=south]'); wallBanner(6, 3, 13, 'blue', 'north');
// banque (est) et hotel des ventes (ouest), facades au sud
function hall(x0, z0, roof, banner, sign) {
  const w = 21, d = 13, x1 = x0, x2 = x0 + w - 1, z1 = z0, z2 = z0 + d - 1, H = 9;
  F(x1 - 1, -1, z1 - 1, x2 + 1, -1, z2 + 3, 'polished_andesite');
  F(x1, 0, z1, x2, 0, z2, 'polished_andesite');
  W(x1, 1, z1, x2, H, z2, LIGHT); F(x1 + 1, 1, z1 + 1, x2 - 1, H - 1, z2 - 1, 'air');
  F(x1 + 1, 0, z1 + 1, x2 - 1, 0, z2 - 1, 'polished_deepslate 50%, smooth_quartz 50%');
  for (const y of [1, H]) { F(x1, y, z2, x2, y, z2, 'polished_andesite'); F(x1, y, z1, x2, y, z1, 'polished_andesite'); }
  for (let x = x1 + 2; x <= x2 - 2; x += 4) { F(x, 1, z2 + 1, x, H - 1, z2 + 1, 'quartz_pillar[axis=y]'); S(x, H, z2 + 1, 'chiseled_quartz_block'); }
  F(x1 + 1, H, z2 + 1, x2 - 1, H, z2 + 2, LIGHT);
  for (let x = x1 + 4; x <= x2 - 4; x += 4) archWindow(x, 3, z2, 'south', 1, 4, 'light_blue_stained_glass_pane');
  const mx = x1 + 10; F(mx - 1, 1, z2, mx + 1, 4, z2, 'air'); door(mx, 1, z2, 'dark_oak', 'south', 'left');
  F(mx - 1, 1, z2, mx - 1, 2, z2, 'air'); F(mx + 1, 1, z2, mx + 1, 2, z2, 'air');
  wallBanner(mx - 2, 6, z2 + 2, banner, 'south'); wallBanner(mx + 2, 6, z2 + 2, banner, 'south');
  S(mx, 7, z2 + 1, sign);
  gable(x1, z1, x2, z2 + 2, H + 1, roof, { axis: 'x', overhang: 1, gable: LIGHT });
  furnishRoom(x1 + 1, z1 + 1, x2 - 1, z2 - 1, 1, 'storage', { wood: 'dark_oak', door: [mx, z2] });
  for (let x = x1 + 3; x <= x2 - 3; x += 5) { S(x, H - 1, z1 + 3, 'iron_chain[axis=y]'); S(x, H - 2, z1 + 3, lantern(true)); }
}
hall(20, -54, ROOF.copper, 'yellow', 'gold_block');
hall(-40, -54, ROOF.slate, 'purple', 'emerald_block');
// allees vers les quartiers
for (const [x, z] of [[-10, -40], [10, -40]]) lampPost(x, 0, z);
