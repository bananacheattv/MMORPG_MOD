// Lieux de The Shattered Realms (open world), un style par region. Variables fournies par l'appelant :
// KEY (cle du lieu dans plan.POIS), KIND (ville, village, donjon, arene, passage, poi, mine, grotte), REGION, RAD (rayon au sol).
// Origine = centre du lieu, y = 0 au-dessus du plateau. Meme script dans Moxel (apercu) et dans openworld.py.

// ------------------------------------------------------------------ styles par region
const STY = {
  START: { wall: 'stone_bricks 45%, cracked_stone_bricks 12%, mossy_stone_bricks 13%, andesite 15%, tuff_bricks 15%', base: 'cobblestone 50%, mossy_cobblestone 25%, stone_bricks 25%',
    plaster: 'calcite 60%, white_terracotta 25%, white_concrete_powder 15%', frame: 'dark_oak', roofs: [ROOF.slate, rmix(ROOF.brick, ROOF.mud, 0.25), ROOF.darkoak, ROOF.spruce],
    street: 'cobblestone 30%, stone_bricks 25%, andesite 15%, gravel 15%, mossy_cobblestone 15%', ground: 'grass_block', lamp: false, banner: 'blue', tree: 'oak', glass: 'glass_pane', accent: 'gold_block' },
  GOBLIN: { wall: 'spruce_log[axis=y] 60%, stripped_spruce_log[axis=y] 20%, dark_oak_log[axis=y] 20%', base: 'mud_bricks 40%, packed_mud 30%, cobblestone 30%',
    plaster: 'packed_mud 50%, mud_bricks 30%, coarse_dirt 20%', frame: 'spruce', roofs: [ROOF.spruce, ROOF.darkoak, ROOF.mud],
    street: 'coarse_dirt 35%, dirt_path 35%, rooted_dirt 15%, gravel 15%', ground: 'grass_block', lamp: false, banner: 'brown', tree: 'dark_oak', glass: 'spruce_fence', accent: 'bone_block[axis=y]' },
  ACID: { wall: 'waxed_weathered_copper 30%, waxed_oxidized_copper 25%, deepslate_bricks 25%, waxed_exposed_copper 20%', base: 'deepslate_bricks 50%, cobbled_deepslate 30%, mud_bricks 20%',
    plaster: 'waxed_weathered_cut_copper 35%, mud_bricks 35%, packed_mud 30%', frame: 'mangrove', roofs: [ROOF.copper, ROOF.wcopper, ROOF.mud],
    street: 'mud 25%, packed_mud 30%, mud_bricks 25%, moss_block 20%', ground: 'moss_block', lamp: false, banner: 'lime', tree: 'mangrove', glass: 'lime_stained_glass_pane', accent: 'verdant_froglight[axis=y]' },
  BONE: { wall: 'polished_blackstone_bricks 40%, cracked_polished_blackstone_bricks 20%, deepslate_bricks 25%, bone_block[axis=y] 15%', base: 'deepslate_bricks 50%, cobbled_deepslate 30%, polished_blackstone_bricks 20%',
    plaster: 'bone_block[axis=y] 30%, calcite 35%, smooth_basalt 15%, tuff 20%', frame: 'dark_oak', roofs: [ROOF.slate, ROOF.blackstone, ROOF.slateb],
    street: 'gravel 30%, tuff 25%, cobbled_deepslate 25%, coarse_dirt 20%', ground: 'coarse_dirt', lamp: true, banner: 'black', tree: 'pale_oak', glass: 'gray_stained_glass_pane', accent: 'soul_lantern' },
  IGNIS: { wall: 'nether_bricks 40%, red_nether_bricks 20%, polished_blackstone_bricks 25%, cracked_nether_bricks 15%', base: 'blackstone 40%, basalt[axis=y] 30%, polished_blackstone 30%',
    plaster: 'red_nether_bricks 40%, blackstone 30%, smooth_basalt 30%', frame: 'crimson', roofs: [ROOF.nether, ROOF.blackstone],
    street: 'blackstone 35%, polished_blackstone 25%, basalt[axis=y] 25%, magma_block 15%', ground: 'blackstone', lamp: true, banner: 'red', tree: null, glass: 'red_stained_glass_pane', accent: 'magma_block' },
  FROST: { wall: 'stone_bricks 40%, polished_andesite 20%, packed_ice 15%, snow_block 10%, cracked_stone_bricks 15%', base: 'cobblestone 40%, stone_bricks 40%, packed_ice 20%',
    plaster: 'snow_block 30%, calcite 40%, white_terracotta 30%', frame: 'spruce', roofs: [ROOF.spruce, ROOF.darkoak, ROOF.slate],
    street: 'packed_ice 20%, snow_block 30%, cobblestone 25%, gravel 25%', ground: 'snow_block', lamp: false, banner: 'light_blue', tree: 'spruce', glass: 'light_blue_stained_glass_pane', accent: 'blue_ice' },
  VOID: { wall: 'purpur_block 40%, end_stone_bricks 35%, obsidian 10%, purpur_pillar[axis=y] 15%', base: 'end_stone_bricks 50%, obsidian 25%, end_stone 25%',
    plaster: 'end_stone_bricks 45%, purpur_block 35%, calcite 20%', frame: 'warped', roofs: [{ full: 'purpur_block', stairs: 'purpur', slab: 'purpur' }, ROOF.prism],
    street: 'end_stone_bricks 40%, end_stone 35%, obsidian 10%, purpur_block 15%', ground: 'end_stone', lamp: true, banner: 'purple', tree: null, glass: 'purple_stained_glass_pane', accent: 'amethyst_block' },
  CROWN: { wall: 'stone_bricks 45%, cracked_stone_bricks 15%, andesite 20%, mossy_stone_bricks 20%', base: 'cobblestone 50%, stone_bricks 50%',
    plaster: 'calcite 50%, light_gray_terracotta 50%', frame: 'spruce', roofs: [ROOF.slate, ROOF.spruce],
    street: 'cobblestone 40%, gravel 30%, andesite 30%', ground: 'stone', lamp: false, banner: 'gray', tree: 'spruce', glass: 'glass_pane', accent: 'gold_block' },
  CINDER: { wall: 'blackstone 35%, red_sandstone 25%, terracotta 20%, orange_terracotta 20%', base: 'blackstone 50%, red_sandstone 50%',
    plaster: 'red_sandstone 40%, smooth_red_sandstone 30%, terracotta 30%', frame: 'acacia', roofs: [ROOF.mud, ROOF.brick, ROOF.blackstone],
    street: 'red_sand 30%, coarse_dirt 25%, red_sandstone 25%, gravel 20%', ground: 'red_sand', lamp: true, banner: 'orange', tree: 'acacia', glass: 'orange_stained_glass_pane', accent: 'shroomlight' },
};
// Dans Moxel : ce fichier est une bibliotheque (save_as "poi") ; chaque lieu = KEY/KIND/REGION/RAD puis poiBuild().
let T = STY.START, sh = null;
function light(x, y, z) { lampPost(x, y, z, { soul: T.lamp }); }

// ------------------------------------------------------------------ petits elements
function roofOf(i) { return T.roofs[i % T.roofs.length]; }
// cabane ronde (gobelins) : murs de terre, toit conique de paille
function hut(cx, cz, r) {
  disk(cx, -1, cz, r, 'packed_mud 50%, coarse_dirt 50%');
  cyl(cx, cz, r, 0, 3, T.plaster, true);
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; F(Math.round(cx + Math.cos(a) * r), 0, Math.round(cz + Math.sin(a) * r), Math.round(cx + Math.cos(a) * r), 3, Math.round(cz + Math.sin(a) * r), log('spruce')); }
  F(cx - 1, 0, cz + r, cx + 1, 2, cz + r, 'air'); S(cx, 3, cz + r + 1, 'skeleton_skull[rotation=0]');
  cone(cx, cz, r, 4, r + 3, { full: 'hay_block[axis=y]', stairs: 'spruce', slab: 'spruce' }, { pow: 1.1, flare: 1, tipBlock: 'spruce_fence' });
  S(cx, 0, cz, 'campfire[lit=true]');
  if (r >= 3) { put(cx - r + 1, 0, cz, 'barrel[facing=up]'); put(cx + r - 1, 0, cz, 'hay_block[axis=y]'); put(cx, 0, cz - r + 1, 'brown_bed[facing=east,part=foot,occupied=false]'); put(cx + 1, 0, cz - r + 1, 'brown_bed[facing=east,part=head,occupied=false]'); put(cx - 1, 0, cz - r + 1, 'chest[facing=south]'); }
}
// maison du style de la region, porte tournee vers rot (0 = sud)
function styledHouse(cx, cz, w, d, rot, i) {
  if (REGION === 'GOBLIN') { hut(cx, cz, Math.max(3, Math.floor(Math.min(w, d) / 2))); return; }
  frame(cx, cz, rot, () => {
    house(-Math.floor(w / 2), -Math.floor(d / 2), w, d, { floors: 2 + (sh(cx, cz) < 0.3 ? 1 : 0), roof: roofOf(i), wall: T.plaster, stone: T.base, frame: T.frame,
      dormers: w >= 11, hip: i % 5 === 2, doorWood: T.frame === 'mangrove' || T.frame === 'crimson' || T.frame === 'warped' || T.frame === 'acacia' ? T.frame : 'spruce' });
    if (REGION === 'FROST') for (let x = -Math.floor(w / 2) - 1; x <= w - Math.floor(w / 2); x++) for (let z = -Math.floor(d / 2) - 2; z <= d - Math.floor(d / 2) + 1; z++) {
      for (let y = 18; y > 4; y--) { const g = Gt(x, y, z); if (g && !isAir(x, y, z)) { if (isAir(x, y + 1, z) && g.indexOf('stairs') < 0 && g.indexOf('slab') < 0) S(x, y + 1, z, 'snow[layers=1]'); break; } }
    }
  });
}
function well(cx, cz) {
  F(cx - 2, 0, cz - 2, cx + 2, 0, cz + 2, T.base); disk(cx, 0, cz, 1, 'water'); disk(cx, -1, cz, 1, 'water');   // margelle carree : les poteaux d'angle portent
  for (const [x, z] of [[-2, -2], [2, -2], [-2, 2], [2, 2]]) F(cx + x, 1, cz + z, cx + x, 2, cz + z, T.frame + '_fence');
  hip(cx - 2, cz - 2, cx + 2, cz + 2, 3, roofOf(0), { overhang: 0, eaves: false });
}
function brazier(x, y, z) { S(x, y, z, 'polished_blackstone_wall'); S(x, y + 1, z, T.lamp ? 'soul_campfire[lit=true]' : 'campfire[lit=true]'); }
function banners(x, y, z, face) { wallBanner(x, y, z, T.banner, face); }
function planter(x, z) { if (!T.tree) return; tree(x, 0, z, T.tree === 'mangrove' ? 'oak' : T.tree === 'acacia' ? 'oak' : T.tree, 0.5); }

// ------------------------------------------------------------------ enceinte circulaire a tours et 4 portes
function townWall(rw, h) {
  const gates = [[0, 1], [0, -1], [1, 0], [-1, 0]];
  for (let x = -rw - 2; x <= rw + 2; x++) for (let z = -rw - 2; z <= rw + 2; z++) {
    const d = Math.hypot(x, z);
    if (d < rw - 1.5 || d > rw + 0.5) continue;
    const gate = (Math.abs(x) <= 3 && Math.abs(z) > rw * 0.7) || (Math.abs(z) <= 3 && Math.abs(x) > rw * 0.7);
    if (gate) { F(x, h - 2, z, x, h, z, T.wall); continue; }
    F(x, 0, z, x, h, z, { grad: [T.base, T.wall], y0: 0, y1: 4 });
    if (d > rw - 0.5) { P(x, h + 1, z, T.wall); if ((x + z + 999) % 2) P(x, h + 2, z, T.wall); }
  }
  const nt = Math.max(8, Math.round(rw * Math.PI * 2 / 36));
  for (let i = 0; i < nt; i++) {
    const a = (i + 0.5) / nt * Math.PI * 2, x = Math.round(Math.cos(a) * rw), z = Math.round(Math.sin(a) * rw);
    tower(x, z, 4, 0, h + 5, T.wall, { spire: REGION === 'GOBLIN' ? 0 : 9, roof: roofOf(0), band: T.base, bandStep: 7, corbel: T.base, corbelStairs: REGION === 'VOID' ? 'purpur' : REGION === 'IGNIS' ? 'nether_brick' : 'stone_brick' });
  }
  for (const [gx, gz] of gates) {
    const x = gx * rw, z = gz * rw;
    for (const s of [-1, 1]) tower(x + (gz ? s * 6 : 0), z + (gx ? s * 6 : 0), 4, 0, h + 7, T.wall, { spire: 10, roof: roofOf(1), band: T.base, bandStep: 7, corbelStairs: 'stone_brick' });
    for (const s of [-2, 2]) banners(x + (gz ? s : gx * 2), h - 3, z + (gx ? s : gz * 2), gz > 0 ? 'south' : gz < 0 ? 'north' : gx > 0 ? 'east' : 'west');
  }
}

// ------------------------------------------------------------------ monuments centraux
function cathedral() {           // Aetherfall
  const W1 = -9, W2 = 9, N1 = -34, N2 = 8, H = 18, wall = 'calcite 55%, polished_diorite 30%, diorite 15%';
  F(W1 - 2, -1, N1 - 2, W2 + 2, -1, N2 + 6, 'polished_andesite 50%, stone_bricks 50%');
  W(W1, 0, N1, W2, H, N2, wall); F(W1 + 1, 0, N1 + 1, W2 - 1, H - 1, N2 - 1, 'air');
  F(-20, 0, -22, 20, H - 4, -14, wall); F(-19, 0, -21, 19, H - 5, -15, 'air');                     // transept
  for (let z = N1 + 3; z <= N2 - 3; z += 5) for (const [x, f] of [[W1, 'west'], [W2, 'east']]) { archWindow(x, 4, z, f, 3, 8, 'light_blue_stained_glass_pane', 'polished_diorite'); F(x + (f === 'west' ? -1 : 1), 0, z + 2, x + (f === 'west' ? -2 : 2), H - 6, z + 2, wall); }
  for (const x of [-20, 20]) { archWindow(x, 4, -18, x < 0 ? 'west' : 'east', 5, 8, 'blue_stained_glass_pane', 'polished_diorite'); }
  gable(W1, N1, W2, N2, H + 1, ROOF.slate, { axis: 'z', overhang: 1, gable: wall });
  gable(-20, -22, 20, -14, H - 3, ROOF.slate, { axis: 'x', overhang: 1, gable: wall });
  // facade sud : portail, rosace, deux tours
  // rosace : rayons bleus, coeur dore, cercle de pierre
  for (let dx = -6; dx <= 6; dx++) for (let dy = -6; dy <= 6; dy++) {
    const d = Math.hypot(dx, dy), a = Math.atan2(dy, dx); if (d > 6.4) continue;
    S(dx, 12 + dy, N2, d > 5.5 || (d > 2.6 && d < 3.4) ? 'polished_diorite' : d < 1.6 ? 'yellow_stained_glass' : Math.floor((a + Math.PI) / (Math.PI / 6)) % 2 ? 'blue_stained_glass' : 'light_blue_stained_glass');
  }
  // portail en retrait : piedroits, voussure, marches
  for (let d = 0; d < 3; d++) { const hw = 4 - d; for (let x = -hw; x <= hw; x++) for (let y = 0; y < 6 + hw; y++) S(x, y, N2 - d + 1, Math.abs(x) === hw || y === 5 + hw ? 'chiseled_stone_bricks' : 'air'); }
  door(-1, 0, N2 - 1, 'dark_oak', 'south', 'left'); door(0, 0, N2 - 1, 'dark_oak', 'south', 'left'); door(1, 0, N2 - 1, 'dark_oak', 'south', 'right');
  for (let k = 0; k < 3; k++) F(-5 - k, -1, N2 + 2 + k, 5 + k, -1, N2 + 2 + k, 'polished_andesite');
  for (const x of [-5, 5]) { F(x, 0, N2 + 1, x, 9, N2 + 1, 'stone_bricks'); S(x, 10, N2 + 1, 'stone_brick_wall'); S(x, 11, N2 + 1, 'lantern[hanging=false]'); }
  // bandeaux et contreforts de la facade
  F(-8, H, N2 + 1, 8, H, N2 + 1, 'stone_brick_slab[type=top]');
  for (const x of [-7, 7]) F(x, 0, N2 + 1, x, H - 4, N2 + 1, 'stone_bricks 70%, mossy_stone_bricks 30%');
  for (const x of [-12, 12]) { F(x - 3, 0, N2 - 3, x + 3, H + 10, N2 + 3, wall); F(x - 2, 0, N2 - 2, x + 2, H + 9, N2 + 2, 'air'); for (let y = 6; y < H + 9; y += 6) archWindow(x, y, N2 + 3, 'south', 1, 3, 'glass_pane'); hip(x - 3, N2 - 3, x + 3, N2 + 3, H + 11, ROOF.slate, { overhang: 1 }); }
  // fleche de la croisee
  F(-4, H, -22, 4, H + 8, -14, wall); cone(0, -18, 5, H + 9, 26, ROOF.slate, { pow: 1.3, tipBlock: 'gold_block' });
  for (let z = N1 + 4; z <= N2 - 4; z += 6) hangLamp(0, H - 2, z, false);
  furnishRoom(W1 + 1, N1 + 6, W2 - 1, N2 - 3, 0, 'chapel', { wood: 'dark_oak' });
  F(-3, 0, N1 + 2, 3, 1, N1 + 4, 'polished_andesite'); S(0, 2, N1 + 3, 'gold_block');
}
function keep() {                // fort central des autres villes
  const s = 11, H = REGION === 'VOID' ? 30 : 24;
  F(-s - 3, -1, -s - 3, s + 3, -1, s + 3, T.street);
  F(-s, 0, -s, s, H, s, { grad: [T.base, T.wall], y0: 0, y1: 6 }); F(-s + 1, 0, -s + 1, s - 1, H - 1, s - 1, 'air');
  for (let y = 6; y < H; y += 6) { F(-s + 1, y, -s + 1, s - 1, y, s - 1, 'spruce_planks'); for (let k = -s + 3; k <= s - 3; k += 4) for (const [x, z, f] of [[k, s, 'south'], [k, -s, 'north'], [s, k, 'east'], [-s, k, 'west']]) archWindow(x, y + 2, z, f, 1, 3, T.glass); }
  archway(0, 0, s, 'x', 5, 7, 1, T.base);
  // interieurs : grande salle, chambrees, reserve, appartements ; echelle le long du mur ouest
  const rooms = ['hall', 'barracks', 'storage', 'bedroom', 'study'];
  for (let y = 0, k = 0; y < H - 1; y += 6, k++) furnishRoom(-s + 1, -s + 1, s - 1, s - 1, y + (y ? 1 : 0), rooms[k % rooms.length], { wood: T.frame, door: [0, s], hole: [-s + 1, -s + 2] });
  for (let y = 0; y < H - 1; y++) S(-s + 1, y, -s + 2, 'ladder[facing=east]');
  for (const [x, z] of [[-s, -s], [s, -s], [-s, s], [s, s]]) tower(x, z, 4, 0, H + 6, T.wall, { spire: 12, roof: roofOf(0), band: T.base, bandStep: 8 });
  hip(-s, -s, s, s, H + 1, roofOf(0), { overhang: 1 });
  for (const f of ['south', 'north']) { banners(-3, H - 4, f === 'south' ? s + 1 : -s - 1, f); banners(3, H - 4, f === 'south' ? s + 1 : -s - 1, f); }
  // touches propres a la region
  if (REGION === 'IGNIS') { for (let x = -s - 3; x <= s + 3; x++) for (const z of [-s - 3, s + 3]) if (Math.abs(x) > 3) { S(x, -1, z, 'lava'); S(z, -1, x, 'lava'); } }
  if (REGION === 'VOID') { for (let y = 0; y < 8; y++) S(0, H + 14 + y, 0, 'purpur_pillar[axis=y]'); sphere3(0, H + 26, 0, 3, 'amethyst_block'); S(0, H + 30, 0, 'end_rod[facing=up]'); }
  if (REGION === 'BONE') for (const [x, z] of [[-s - 2, s + 2], [s + 2, s + 2]]) { F(x, 0, z, x, 5, z, 'bone_block[axis=y]'); S(x, 6, z, 'wither_skeleton_skull[rotation=8]'); }
  if (REGION === 'ACID') for (const [x, z] of [[-s - 6, 0], [s + 6, 0]]) { cyl(x, z, 3, 0, 8, 'waxed_oxidized_copper 60%, waxed_weathered_copper 40%', true); disk(x, 8, z, 2, 'lime_stained_glass'); disk(x, 1, z, 2, 'slime_block'); }
  if (REGION === 'FROST') for (const [x, z] of [[-s - 4, -s - 4], [s + 4, -s - 4], [-s - 4, s + 4], [s + 4, s + 4]]) { for (let y = 0; y < 12; y++) disk(x, y, z, Math.max(0, 2 - y / 5), 'packed_ice 70%, blue_ice 30%'); }
  if (REGION === 'GOBLIN') for (const x of [-6, 6]) { F(x, 0, s + 4, x, 9, s + 4, 'stripped_dark_oak_log[axis=y]'); S(x, 10, s + 4, 'carved_pumpkin[facing=south]'); S(x, 7, s + 5, 'skeleton_skull[rotation=0]'); }
}
function sphere3(cx, cy, cz, r, m) { for (let dx = -r; dx <= r; dx++) for (let dy = -r; dy <= r; dy++) for (let dz = -r; dz <= r; dz++) if (dx * dx + dy * dy + dz * dz <= r * r + r) P(cx + dx, cy + dy, cz + dz, m); }
function goblinHall() {          // Goblin Hold : grande halle sur pilotis + totems
  F(-16, -1, -12, 16, -1, 12, 'coarse_dirt 50%, packed_mud 50%');
  for (let x = -14; x <= 14; x += 4) for (const z of [-10, 10]) F(x, 0, z, x, 3, z, 'stripped_spruce_log[axis=y]');
  F(-15, 4, -11, 15, 4, 11, 'spruce_planks 70%, dark_oak_planks 30%');
  W(-14, 5, -10, 14, 9, 10, 'spruce_log[axis=y] 70%, stripped_spruce_log[axis=y] 30%'); F(-13, 5, -9, 13, 8, 9, 'air');
  F(-2, 5, 10, 2, 8, 10, 'air');
  for (let k = 0; k < 5; k++) F(-2, 4 - k, 12 + k, 2, 4 - k, 12 + k, st('spruce', 'north'));
  F(-2, 4, 11, 2, 4, 11, 'spruce_planks');
  gable(-14, -10, 14, 10, 10, { full: 'hay_block[axis=y]', stairs: 'spruce', slab: 'spruce' }, { axis: 'x', overhang: 2, gable: 'spruce_planks' });
  for (const x of [-18, 18]) { F(x, 0, 14, x, 12, 14, 'stripped_dark_oak_log[axis=y]'); for (const y of [4, 8, 12]) S(x, y + 1, 14, ['carved_pumpkin[facing=south]', 'skeleton_skull[rotation=0]', 'jack_o_lantern[facing=south]'][y / 4 - 1]); }
  for (const [x, z] of [[-8, 16], [8, 16]]) S(x, 0, z, 'campfire[lit=true]');
  furnishRoom(-13, -9, 13, 9, 5, 'hall', { wood: 'spruce', door: [0, 10] });
  for (const x of [-10, 10]) { S(x, 5, 0, 'campfire[lit=true]'); }
}

// ------------------------------------------------------------------ ville
function town() {
  const rw = RAD - 10;
  F(-RAD, -1, -RAD, RAD, -1, RAD, { noise: [T.ground, T.ground, T.street], scale: 9 });
  // rues : croix principale, rues paralleles est-ouest
  for (let x = -rw; x <= rw; x++) for (let w = -3; w <= 3; w++) { P(x, -1, w, T.street); P(w, -1, x, T.street); }
  const lanes = [];
  for (let z = -rw + 16; z <= rw - 12; z += 30) if (Math.abs(z) > 16) lanes.push(z);   // 30 : deux rangees dos a dos sans chevauchement
  for (const z of lanes) { const half = Math.floor(Math.sqrt(Math.max(0, rw * rw - z * z))) - 4; for (let x = -half; x <= half; x++) for (let w = -1; w <= 1; w++) P(x, -1, z + w, T.street); }
  // place centrale
  disk(0, -1, 0, 26, T.street); disk(0, -1, 0, 27, T.base, 26);
  townWall(rw, REGION === 'GOBLIN' ? 7 : 9);
  // monument
  if (KEY === 'aetherfall') frame(0, -16, 0, cathedral);   // facade sur la place : l'arrivee (0, 0) est devant le portail
  else if (REGION === 'GOBLIN') goblinHall(); else keep();
  for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * Math.PI * 2, x = Math.round(Math.cos(a) * 22), z = Math.round(Math.sin(a) * 22); if (isAir(x, 0, z) && isAir(x, 2, z)) light(x, 0, z); }
  // maisons : au nord de chaque rue (porte au sud) et au sud (porte au nord)
  let i = 0;
  for (const z of lanes) for (const side of [-1, 1]) {
    const half = Math.floor(Math.sqrt(Math.max(0, rw * rw - (z + side * 8) * (z + side * 8)))) - 8;
    let x = -half;
    while (x < half - 6) {
      const w = 7 + Math.floor(sh(x, z * side) * 5), d = 7 + Math.floor(sh(x + 1, z * side) * 2);
      const cx = x + Math.floor(w / 2), cz = z + side * (Math.floor(d / 2) + 3);
      const clear = Math.abs(cx) > w / 2 + 5 && Math.hypot(cx, cz) > 34 && Math.hypot(cx, cz) < rw - 10
        && !(KEY === 'aetherfall' && Math.abs(cx) < 27 + w / 2 && cz > -60 - d && cz < 14);   // pas de maison contre la cathedrale
      if (clear) { if (sh(cx, cz + 5) < 0.12) planter(cx, cz); else styledHouse(cx, cz, w, d, side < 0 ? 0 : 2, i++); }
      x += w + 3;
    }
  }
  for (const z of lanes) for (const x of [-8, 8]) light(x, 0, z + 3);
}

// ------------------------------------------------------------------ village
function village() {
  F(-RAD, -1, -RAD, RAD, -1, RAD, { noise: [T.ground, T.ground, T.ground, T.street], scale: 7 });
  disk(0, -1, 0, 12, T.street);
  well(0, 0);
  const n = Math.max(7, Math.round(RAD / 7));
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2 + sh(i, 0) * 0.3, r = RAD * (0.48 + sh(i, 1) * 0.2);
    const cx = Math.round(Math.cos(a) * r), cz = Math.round(Math.sin(a) * r);
    // chemin vers la place
    for (let t = 12; t < r - 4; t++) for (let w = -1; w <= 1; w++) P(Math.round(Math.cos(a) * t - Math.sin(a) * w), -1, Math.round(Math.sin(a) * t + Math.cos(a) * w), T.street);
    // porte tournee vers le centre
    const rot = Math.abs(Math.cos(a)) > Math.abs(Math.sin(a)) ? (Math.cos(a) > 0 ? 1 : 3) : (Math.sin(a) > 0 ? 2 : 0);
    styledHouse(cx, cz, 7 + Math.floor(sh(i, 2) * 4), 7 + Math.floor(sh(i, 3) * 3), rot, i);
  }
  // champs et palissade
  for (let k = 0; k < 3; k++) {
    const a = (k * 2 + 0.5) / n * Math.PI * 2 + 0.15, cx = Math.round(Math.cos(a) * RAD * 0.8), cz = Math.round(Math.sin(a) * RAD * 0.8);   // entre deux maisons
    if (REGION === 'START' || REGION === 'GOBLIN' || REGION === 'FROST' || REGION === 'ACID') for (let x = -5; x <= 5; x++) for (let z = -4; z <= 4; z++) {
      if (Math.abs(x) === 5 || Math.abs(z) === 4) { S(cx + x, 0, cz + z, T.frame + '_fence'); continue; }
      if (z === 0) { S(cx + x, -1, cz + z, 'water'); continue; }
      S(cx + x, -1, cz + z, 'farmland[moisture=7]'); S(cx + x, 0, cz + z, REGION === 'FROST' ? 'sweet_berry_bush[age=3]' : ['wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]'][k]);
    }
  }
  for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2 + 0.4; planter(Math.round(Math.cos(a) * RAD * 0.3), Math.round(Math.sin(a) * RAD * 0.3)); }
  for (let k = 0; k < 4; k++) { const a = k / 4 * Math.PI * 2 + 0.8; light(Math.round(Math.cos(a) * 10), 0, Math.round(Math.sin(a) * 10)); }
  if (KEY === 'camp_militaire' || KEY === 'forteresse_osseuse' || KEY === 'forteresse_gelee' || KEY === 'raffinerie' || KEY === 'forge_demoniaque') {
    townWall(RAD - 6, 7);
  }
}

// ------------------------------------------------------------------ donjon : entree monumentale + salle souterraine
function dungeon() {
  F(-RAD, -1, -RAD, RAD, -1, RAD, { noise: [T.ground, T.ground, T.street, T.base], scale: 6 });
  const s = 9;
  // ruines autour
  for (let k = 0; k < 14; k++) {
    const a = sh(k, 4) * Math.PI * 2, r = RAD * (0.45 + sh(k, 5) * 0.45), x = Math.round(Math.cos(a) * r), z = Math.round(Math.sin(a) * r);
    const len = 3 + Math.floor(sh(k, 6) * 7), hh = 1 + Math.floor(sh(k, 7) * 5), ax = sh(k, 8) < 0.5;
    for (let i = 0; i < len; i++) for (let y = 0; y < hh - (i % 3 === 0 ? 1 : 0); y++) P(x + (ax ? i : 0), y, z + (ax ? 0 : i), T.wall);
    if (sh(k, 10) < 0.4) { F(x, 0, z, x, 4 + hh, z, REGION === 'VOID' ? 'purpur_pillar[axis=y]' : REGION === 'BONE' ? 'bone_block[axis=y]' : 'stone_brick_wall'); }
  }
  // temple d'entree
  F(-s - 2, -1, -s - 2, s + 2, -1, s + 2, T.base);
  for (let k = 0; k < 2; k++) F(-s - 1 + k, k, -s - 1 + k, s + 1 - k, k, s + 1 - k, T.base);
  for (const [x, z] of [[-s + 1, -s + 1], [s - 1, -s + 1], [-s + 1, s - 1], [s - 1, s - 1], [-s + 1, 0], [s - 1, 0]]) { F(x, 2, z, x, 10, z, T.wall); S(x, 11, z, T.accent); }
  F(-s + 1, 11, -s + 1, s - 1, 11, s - 1, T.wall); F(-s + 2, 11, -s + 2, s - 2, 11, s - 2, 'air');
  hip(-s + 1, -s + 1, s - 1, s - 1, 12, roofOf(0), { overhang: 1 });
  // escalier qui descend vers la salle
  for (let k = 0; k < 12; k++) { F(-2, 1 - k, -4 + k, 2, 1 - k, -4 + k, st(REGION === 'VOID' ? 'purpur' : REGION === 'IGNIS' ? 'nether_brick' : 'stone_brick', 'north')); F(-2, 2 - k, -4 + k, 2, 6 - k, -4 + k, 'air'); F(-3, 1 - k, -4 + k, -3, 6 - k, -4 + k, T.wall); F(3, 1 - k, -4 + k, 3, 6 - k, -4 + k, T.wall); F(-2, 7 - k, -4 + k, 2, 7 - k, -4 + k, T.wall); }
  // salle
  const HY = -16;
  F(-10, HY - 1, 8, 10, HY + 8, 30, T.wall); F(-9, HY, 9, 9, HY + 7, 29, 'air'); F(-9, HY - 1, 9, 9, HY - 1, 29, T.street);
  F(-2, HY + 4, 7, 2, HY + 6, 8, 'air'); F(-2, HY, 8, 2, HY + 4, 8, 'air');
  for (let z = 12; z <= 26; z += 7) for (const x of [-6, 6]) { F(x, HY, z, x, HY + 7, z, T.base); S(x, HY + 3, z + (x < 0 ? 0 : 0), 'air'); hangLamp(x === -6 ? -3 : 3, HY + 7, z, T.lamp); }
  F(-3, HY, 27, 3, HY + 1, 29, T.base); S(0, HY + 2, 28, 'chest[facing=south]');
  furnishRoom(-9, 10, 9, 26, HY, 'storage', { wood: T.frame });
  for (const [x, z] of [[-9, 9], [9, 9], [-9, 29], [9, 29], [-9, 19], [9, 19]]) { put(x, HY + 7, z, 'cobweb'); put(x, HY + 6, z, 'cobweb'); }
  for (const x of [-2, 2]) brazier(x, 2, s + 2);
  banners(-4, 8, s, 'south'); banners(4, 8, s, 'south');
}

// ------------------------------------------------------------------ arene
function arena() {
  const r = Math.max(22, RAD - 4);
  F(-r - 4, -1, -r - 4, r + 4, -1, r + 4, T.base);
  disk(0, -1, 0, r, { noise: [T.street, T.base, T.street], scale: 6 });
  disk(0, -1, 0, 6, T.accent.indexOf('lantern') >= 0 ? 'polished_blackstone' : T.accent);
  for (let x = -r - 4; x <= r + 4; x++) for (let z = -r - 4; z <= r + 4; z++) {
    const d = Math.hypot(x, z);
    if (d <= r + 0.5 || d > r + 4.5) continue;
    if (Math.abs(x) <= 2 && z > 0) continue;            // entree au sud
    const k = Math.floor(d - r);
    F(x, 0, z, x, k + 1, z, T.wall);
    if (d > r + 3.5) { F(x, k + 2, z, x, 7, z, T.wall); if ((x + z + 99) % 2) P(x, 8, z, T.wall); }
  }
  const np = Math.max(8, Math.round(r / 3));
  for (let i = 0; i < np; i++) { const a = i / np * Math.PI * 2, x = Math.round(Math.cos(a) * (r + 5)), z = Math.round(Math.sin(a) * (r + 5)); if (Math.abs(x) <= 3 && z > 0) continue; F(x, 0, z, x, 12, z, T.wall); brazier(x, 13, z); }
  for (let i = 0; i < 4; i++) { const a = (i + 0.5) / 4 * Math.PI * 2; brazier(Math.round(Math.cos(a) * (r - 4)), 0, Math.round(Math.sin(a) * (r - 4))); }
}

// ------------------------------------------------------------------ fort de passage, tour de guet, ruines, mine, grotte
function passFort() {
  F(-RAD, -1, -RAD, RAD, -1, RAD, { noise: [T.ground, T.street, T.ground], scale: 8 });
  for (let z = -RAD; z <= RAD; z++) for (let w = -3; w <= 3; w++) P(w, -1, z, T.street);
  // muraille est-ouest avec porte
  for (let x = -RAD + 6; x <= RAD - 6; x++) { if (Math.abs(x) <= 3) { F(x, 9, -2, x, 12, 2, T.wall); continue; } F(x, 0, -2, x, 12, 2, { grad: [T.base, T.wall], y0: 0, y1: 4 }); crenel(x, -2, x, -2, 13, T.wall); crenel(x, 2, x, 2, 13, T.wall); }
  for (const x of [-RAD + 6, RAD - 6, -7, 7]) tower(x, 0, 5, 0, Math.abs(x) < 10 ? 20 : 16, T.wall, { spire: 12, roof: roofOf(0), band: T.base, bandStep: 7 });
  F(-3, 8, -2, 3, 8, 2, 'iron_bars');
  // casernement derriere (nord)
  for (const x of [-22, 10]) styledHouse(x + 6, -18, 12, 9, 2, x > 0 ? 1 : 0);
  for (const [x, z] of [[-6, 8], [6, 8], [-6, -8], [6, -8]]) light(x, 0, z);
  banners(-5, 10, 3, 'south'); banners(5, 10, 3, 'south');
}
function watchtower() {
  disk(0, -1, 0, RAD - 2, T.base);
  tower(0, 0, 5, 0, 26, T.wall, { spire: 14, roof: roofOf(0), band: T.base, bandStep: 8 });
  F(-1, 0, 5, 1, 2, 5, 'air'); door(0, 0, 5, 'spruce', 'south');
  brazier(-4, 0, 7); brazier(4, 0, 7);
}
function ruins() {
  F(-RAD, -1, -RAD, RAD, -1, RAD, { noise: [T.ground, T.ground, 'moss_block', T.street], scale: 5 });
  for (let k = 0; k < 18; k++) {
    const a = sh(k, 14) * Math.PI * 2, r = RAD * sh(k, 15) * 0.85, x = Math.round(Math.cos(a) * r), z = Math.round(Math.sin(a) * r);
    const len = 4 + Math.floor(sh(k, 16) * 9), hh = 2 + Math.floor(sh(k, 17) * 6), ax = sh(k, 18) < 0.5;
    for (let i = 0; i < len; i++) { const top = hh - Math.floor(sh(k, i) * 3); for (let y = 0; y < top; y++) P(x + (ax ? i : 0), y, z + (ax ? 0 : i), T.wall + ', mossy_stone_bricks 20%'); if (sh(k + i, 19) < 0.3) S(x + (ax ? i : 0), top, z + (ax ? 0 : i), 'moss_carpet'); }
  }
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; F(Math.round(Math.cos(a) * 10), 0, Math.round(Math.sin(a) * 10), Math.round(Math.cos(a) * 10), 3 + (i * 7) % 6, Math.round(Math.sin(a) * 10), 'stone_brick_wall'); }
  disk(0, -1, 0, 5, 'chiseled_stone_bricks 30%, stone_bricks 70%'); S(0, 0, 0, 'lodestone');
  planter(-RAD + 8, RAD - 8); planter(RAD - 10, -RAD + 10);
}
function mineEntrance() {
  F(-RAD, -1, -RAD, RAD, -1, RAD, { noise: [T.ground, 'coarse_dirt', 'gravel'], scale: 6 });
  // colline rocheuse au nord avec la galerie
  for (let x = -RAD; x <= RAD; x++) for (let z = -RAD; z <= 0; z++) { const d = Math.hypot(x, z * 1.4); const hh = Math.round(Math.max(0, 16 - d * 0.55 + 3 * vnoise(x, z, 6, 4))); if (hh > 0) F(x, 0, z, x, hh - 1, z, 'stone 60%, andesite 20%, cobblestone 10%, tuff 10%'); if (hh > 0 && hh < 12) S(x, hh, z, 'grass_block'); }
  for (let z = -30; z <= 2; z++) { F(-2, 0, z, 2, 3, z, 'air'); S(0, 0, z, 'rail[shape=north_south]'); if (z % 4 === 0) { F(-2, 0, z, -2, 3, z, 'spruce_log[axis=y]'); F(2, 0, z, 2, 3, z, 'spruce_log[axis=y]'); F(-2, 4, z, 2, 4, z, 'spruce_planks'); S(1, 3, z, 'lantern[hanging=true]'); } }
  S(0, 0, 3, 'rail[shape=north_south]'); S(0, 0, 4, 'rail[shape=north_south]');
  for (const [x, z] of [[4, 6], [6, 8]]) { S(x, 0, z, 'chest[facing=north]'); S(x + 1, 0, z, 'barrel[facing=up]'); }
  styledHouse(-14, 12, 8, 7, 2, 0);
}
function cave() {
  F(-RAD, -1, -RAD, RAD, -1, RAD, { noise: [T.ground, 'moss_block', 'coarse_dirt', 'mossy_cobblestone'], scale: 6 });
  for (let x = -RAD; x <= RAD; x++) for (let z = -RAD; z <= RAD; z++) { const d = Math.hypot(x, z); const hh = Math.round(Math.max(0, 22 - d * 0.6 + 5 * vnoise(x, z, 7, 6))); if (hh > 0) { F(x, 0, z, x, hh - 1, z, 'stone 55%, andesite 15%, mossy_cobblestone 15%, tuff 15%'); S(x, hh, z, hh < 16 ? 'grass_block' : 'stone'); } }
  // bouche de grotte au sud et galerie qui descend
  for (let k = 0; k < 30; k++) { const z = RAD - 6 - k, y = -Math.floor(k / 3); for (let dx = -3; dx <= 3; dx++) for (let dy = 0; dy <= 4 - Math.abs(dx) / 2; dy++) S(dx, y + dy, z, 'air'); S(0, y - 1, z, 'gravel'); if (k % 6 === 0) S(-3, y + 1, z, 'glow_lichen[west=true]'); }
  for (let x = -4; x <= 4; x++) for (let z = RAD - 8; z <= RAD - 2; z++) if (Math.abs(x) >= 3) S(x, 5 - Math.abs(x) + 2, z, 'moss_block');
  tree(-10, 0, RAD - 4, 'oak', 0.5); tree(9, 0, RAD - 2, 'birch', 0.4);
  for (let k = 0; k < 6; k++) S(-6 + k * 2, 0, RAD - 1, ['fern', 'moss_carpet', 'azalea'][k % 3]);
}
function floatingTemple() {
  const B = 60;                 // altitude de l'ile au-dessus du sol
  for (let dx = -RAD / 2; dx <= RAD / 2; dx++) for (let dz = -RAD / 2; dz <= RAD / 2; dz++) {
    const d = Math.hypot(dx, dz) / (RAD / 2);
    if (d > 1) continue;
    const bottom = Math.round(30 * Math.pow(1 - d, 1.3) + 3 * vnoise(dx, dz, 5, 3));
    for (let k = -bottom; k <= 0; k++) P(dx, B + k, dz, k > -bottom + 2 ? 'end_stone' : 'obsidian 60%, end_stone 40%');
    S(dx, B, dz, d < 0.55 ? 'end_stone_bricks' : 'end_stone');
  }
  for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, x = Math.round(Math.cos(a) * 10), z = Math.round(Math.sin(a) * 10); F(x, B + 1, z, x, B + 9, z, 'purpur_pillar[axis=y]'); }
  disk(0, B + 10, 0, 11, 'purpur_block', 9);
  for (let y = 0; y <= 9; y++) { const r = Math.sqrt(Math.max(0, 100 - y * y * 1.2)); disk(0, B + 11 + y, 0, r, y % 3 ? 'purpur_block' : 'purple_stained_glass', Math.max(0, r - 1.2)); }
  S(0, B + 22, 0, 'end_rod[facing=up]'); S(0, B + 1, 0, 'amethyst_block'); S(0, B + 2, 0, 'amethyst_cluster[facing=up]');
  for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2 + 0.4, x = Math.round(Math.cos(a) * (RAD / 2 - 4)), z = Math.round(Math.sin(a) * (RAD / 2 - 4)); for (let y = 0; y < B - 30; y += 2) S(x, y, z, 'iron_chain[axis=y]'); }
  // escalier en spirale vers le sol
  for (let k = 0; k < B * 3; k++) { const a = k / 18, r = RAD / 2 + 3, y = Math.floor(k / 3); if (y > B) break; S(Math.round(Math.cos(a) * r), y, Math.round(Math.sin(a) * r), 'purpur_slab[type=top]'); }
}
function bridgeRavine() {
  for (let z = -RAD - 10; z <= RAD + 10; z++) {
    for (let x = -3; x <= 3; x++) P(x, 0, z, 'spruce_planks 60%, stripped_spruce_wood[axis=y] 40%');
    S(-4, 1, z, 'spruce_fence'); S(4, 1, z, 'spruce_fence');
    if (z % 8 === 0) { F(-4, -14, z, -4, 0, z, 'stone_bricks'); F(4, -14, z, 4, 0, z, 'stone_bricks'); light(-4, 1, z); }
  }
}

// ------------------------------------------------------------------ aiguillage
function poiBuild() {
  T = STY[REGION] || STY.START;
  SEED = 1 + Math.floor(hash(KEY.length, KEY.charCodeAt(0), KEY.charCodeAt(KEY.length - 1), 5) * 9999);
  sh = (a, b) => hash(a, b, KEY.length * 7, SEED);
  if (KIND === 'ville') town();
  else if (KIND === 'village') village();
  else if (KIND === 'donjon') dungeon();
  else if (KIND === 'arene') arena();
  else if (KIND === 'passage') passFort();
  else if (KIND === 'mine') mineEntrance();
  else if (KIND === 'grotte') cave();
  else if (KEY.startsWith('tour_')) watchtower();
  else if (KEY.startsWith('ruines')) ruins();
  else if (KEY === 'temple_flottant') floatingTemple();
  else if (KEY === 'pont_couronne') bridgeRavine();
}
if (typeof KEY !== 'undefined' && KEY) poiBuild();
