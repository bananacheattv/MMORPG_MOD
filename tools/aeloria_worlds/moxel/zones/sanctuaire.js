// Sanctuaire magique et cercle des 7 portails (149 x 149, centre (0, 140)). Autel en (0, 72, 135) monde.
SEED = 106;
const MARBLE = 'calcite 50%, polished_diorite 30%, smooth_quartz 20%';
const PAVE = 'stone_bricks 35%, polished_andesite 25%, smooth_stone 15%, andesite 15%, mossy_stone_bricks 10%';
F(-74, -1, -74, 74, -1, 74, { noise: ['grass_block', 'grass_block', 'grass_block', 'moss_block', 'grass_block'], scale: 8 });
// anneau des portails (r 66) et rayons vers chaque portail
for (let x = -74; x <= 74; x++) for (let z = -74; z <= 74; z++) {
  const r = Math.sqrt(x * x + z * z);
  if (Math.abs(r - 66) <= 2.5) P(x, -1, z, PAVE);
  if (Math.abs(r - 66) <= 0.6) P(x, -1, z, 'polished_deepslate');
  if (r <= 24) P(x, -1, z, MARBLE);
  if (Math.abs(r - 24) < 0.8) P(x, -1, z, 'polished_deepslate');
}
lineXZ(0, -74, 0, -20, -1, PAVE, 5);
lineXZ(0, -74, 0, -20, -1, 'calcite', 1);
// portails : [region, x, z, couleur de verre, bloc d'accent]
const PORTALS = [['GOBLIN', -57, -33, 'brown', 'moss_block'], ['IGNIS', -65, 11, 'red', 'magma_block'], ['CINDER', -42, 51, 'orange', 'orange_terracotta'],
  ['VOID', 42, 51, 'purple', 'purpur_block'], ['ACID', 65, 11, 'yellow', 'yellow_terracotta'], ['START', 57, -33, 'lime', 'mossy_stone_bricks'], ['CROWN', 0, 66, 'light_gray', 'gold_block']];
for (const [reg, px, pz, glass, acc] of PORTALS) {
  lineXZ(Math.round(px * 0.36), Math.round(pz * 0.36), px, pz, -1, PAVE, 3);
  // plate-forme
  disk(px, -1, pz, 6, 'polished_blackstone_bricks 60%, polished_deepslate 40%');
  disk(px, 0, pz, 5, sl('polished_blackstone_brick'));
  // anneau vertical dont le plan est perpendiculaire au rayon
  const L = Math.hypot(px, pz), tx = -pz / L, tz = px / L, R0 = 5.5;
  const cells = new Map();
  for (let u = -8; u <= 8; u += 0.25) for (let v = -1; v <= 13; v += 0.25) {
    const d = Math.hypot(u, v - 6);
    const x = Math.round(px + tx * u), z = Math.round(pz + tz * u), y = Math.round(1 + v);
    const k = x + ',' + y + ',' + z;
    if (d >= R0 - 0.6 && d <= R0 + 0.9) cells.set(k, 'frame');
    else if (d < R0 - 0.6 && !cells.has(k)) cells.set(k, 'glass');
  }
  for (const [k, t] of cells) {
    const [x, y, z] = k.split(',').map(Number);
    if (y < 1) continue;
    if (t === 'frame') P(x, y, z, hash(x, y, z, 7) < 0.25 ? acc : 'polished_blackstone_bricks 50%, chiseled_polished_blackstone 15%, polished_deepslate 35%');
    else S(x, y, z, glass + '_stained_glass');
  }
  S(px, 13, pz, 'end_rod[facing=up]');
  // bornes lumineuses et banniere
  for (const s of [-1, 1]) { const bx = Math.round(px + tx * s * 8), bz = Math.round(pz + tz * s * 8); S(bx, 0, bz, 'polished_blackstone_wall'); S(bx, 1, bz, 'polished_blackstone_wall'); S(bx, 2, bz, lantern(false, true)); }
}
// temple circulaire : colonnade r 16, sanctuaire r 10, coupole
const TR = 16;
for (let k = 0; k < 3; k++) disk(0, k - 1, 0, TR + 3 - k, MARBLE);
for (let i = 0; i < 20; i++) {
  const a = i / 20 * Math.PI * 2, x = Math.round(Math.cos(a) * TR), z = Math.round(Math.sin(a) * TR);
  S(x, 2, z, 'polished_diorite'); F(x, 3, z, x, 11, z, 'quartz_pillar[axis=y]'); S(x, 12, z, 'chiseled_quartz_block');
}
disk(0, 13, 0, TR + 1, MARBLE, TR - 2); disk(0, 14, 0, TR + 1, sl('smooth_quartz'), TR - 1);
for (let a = 0; a < 64; a++) { const x = Math.round(Math.cos(a / 64 * Math.PI * 2) * (TR + 1)), z = Math.round(Math.sin(a / 64 * Math.PI * 2) * (TR + 1)); S(x, 12, z, 'smooth_quartz_slab[type=top]'); }
// cella
cyl(0, 0, 10, 2, 13, MARBLE, true);
for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * Math.PI * 2, x = Math.round(Math.cos(a) * 10), z = Math.round(Math.sin(a) * 10); F(x, 4, z, x, 9, z, 'light_blue_stained_glass'); }
for (const [x, z] of [[0, -10], [0, 10], [-10, 0], [10, 0]]) F(x - (z ? 1 : 0), 2, z - (x ? 1 : 0), x + (z ? 1 : 0), 6, z + (x ? 1 : 0), 'air');
// coupole de cuivre a nervures dorees
for (let y = 0; y <= 11; y++) {
  const r = Math.sqrt(Math.max(0, 121 - (y * y * 121 / 121))) * (1 - y / 30);
  disk(0, 14 + y, 0, r, (x, yy, z) => (Math.abs(Math.atan2(z, x) * 8 / Math.PI % 2) < 0.12 ? 'gold_block' : 'waxed_oxidized_copper 70%, waxed_weathered_copper 30%'), Math.max(0, r - 1.5));
}
cyl(0, 0, 1, 25, 27, 'gold_block'); S(0, 28, 0, 'end_rod[facing=up]');
// autel et cristal (autel monde (0, 72, 135) -> local (0, 1, -5))
F(-3, 1, -7, 3, 1, -3, 'polished_deepslate'); F(-2, 2, -6, 2, 2, -4, 'chiseled_quartz_block');
F(-1, 3, -6, 1, 3, -4, 'amethyst_block'); S(0, 4, -5, 'amethyst_block'); S(0, 5, -5, 'amethyst_cluster[facing=up]');
disk(0, 1, 0, 3, MARBLE); disk(0, 2, 0, 3, 'polished_diorite', 2); disk(0, 2, 0, 2, 'water'); S(0, 2, 0, 'sea_lantern');
for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; S(Math.round(Math.cos(a) * 7), 2, Math.round(Math.sin(a) * 7), 'amethyst_cluster[facing=up]'); }
hangLamp(0, 13, 0, true); for (const [x, z] of [[5, 5], [-5, 5], [5, -5], [-5, -5]]) hangLamp(x, 12, z, true);
// jardins sacres entre les rayons
for (let i = 0; i < 14; i++) { const a = (i + 0.5) / 14 * Math.PI * 2, x = Math.round(Math.cos(a) * 42), z = Math.round(Math.sin(a) * 42); tree(x, 0, z, i % 2 ? 'cherry' : 'birch', 0.55); }
for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2, x = Math.round(Math.cos(a) * 30), z = Math.round(Math.sin(a) * 30); if (i % 4 === 0) lampPost(x, 0, z); else S(x, 0, z, ['allium', 'oxeye_daisy', 'cornflower', 'blue_orchid', 'azure_bluet', 'pink_tulip'][i % 6]); }
