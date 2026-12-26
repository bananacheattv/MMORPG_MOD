// Mine d'Amethyste : galeries etayees, puits de levage, ravin aux passerelles, puis une geode geante. Trace en lacets qui descend.
SEED = 8; grid(-70, -52, -14, 70, 30, 206);
const ROCK = 'stone 40%, andesite 18%, tuff 22%, cobblestone 12%, coal_ore 3%, copper_ore 3%, raw_copper_block 2%', DEEP = 'deepslate 45%, tuff 25%, cobbled_deepslate 22%, deepslate_copper_ore 4%, amethyst_block 4%';
STYLE = {
  main: ROCK, stair: 'spruce', recess: false, cornice: false, plinth: false, capital: false, step: 5, frame: 'spruce_planks', pil: 'stripped_spruce_log', pilStair: 'spruce', gate: 'spruce_fence', trap: 'spruce',
  floor: (dx, dz, r, x, z) => { const n = vnoise(x, z, 5, 3); return n < 0.35 ? 'coarse_dirt 60%, rooted_dirt 40%' : n < 0.6 ? 'gravel 70%, cobblestone 30%' : 'packed_mud 60%, coarse_dirt 40%'; },
  cave: caveDress({ dens: 0.035, stal: 'tuff 60%, stone 40%' }),
};
const D = { main: DEEP, floor: (dx, dz, r, x, z) => vnoise(x, z, 4, 5) < 0.5 ? 'tuff 60%, cobbled_deepslate 40%' : 'deepslate 60%, gravel 40%', cave: caveDress({ dens: 0.05, stal: 'deepslate 60%, amethyst_block 40%', tip: false }) };

// ---------------------------------------------------------------- volumes
const ent = room({ name: 'Bouche de la Mine', kind: 'entree', x: 0, z: 4, hx: 7, hz: 8, h: 6, roof: 'gable', rise: 3 });
hall(0, 13, 0, 22, 0, { hw: 2, h: 5, rise: 0, roof: 'flat' });
const hub = room({ name: 'Gare des Wagonnets', kind: 'nef', x: 0, z: 40, shape: 'cave', hx: 19, hz: 18, h: 9, roof: 'cave', rise: 6 });
tunnel([[-15, 0, 42], [-24, 0, 44], [-30, 0, 42]], 2.4, 5); tunnel([[15, 0, 42], [24, 0, 40], [30, 0, 42]], 2.4, 5);
const treuil = room({ name: 'Salle des Treuils', x: -39, z: 42, hx: 10, hz: 11, h: 9, roof: 'flat' });
const tri = room({ name: 'Quai de Triage', x: 39, z: 42, hx: 11, hz: 11, h: 7, roof: 'flat' });
tunnel([[0, 0, 56], [2, 0, 64], [0, 0, 70]], 2.6, 6);
const rav = room({ name: 'Le Grand Ravin', x: 0, z: 90, shape: 'cave', hx: 24, hz: 21, h: 11, roof: 'cave', rise: 7 });
const fosse = pit(-26, 74, 26, 106, 0, -20, 'water', 2, { where: (x, z) => footprint(rav, x, z - 90) && z > 74 + 2 * vnoise(x, 1, 3, 9) && z < 105 + 2 * vnoise(x, 2, 3, 9) });
// de l'autre cote : descente vers les galeries de cristal
tunnel([[0, 0, 109], [0, 0, 116], [10, -5, 124], [24, -10, 126]], 2.4, 6);
const chant = room({ name: 'Grotte des Cristaux Chantants', x: 34, y: -10, z: 126, shape: 'cave', hx: 14, hz: 13, h: 9, roof: 'cave', rise: 6, style: D });
tunnel([[24, -10, 130], [10, -12, 134], [-6, -14, 132], [-18, -16, 130]], 2.4, 6, { style: D });
const nid = room({ name: 'Nid des Pillards', x: -30, y: -16, z: 128, shape: 'cave', hx: 16, hz: 14, h: 8, roof: 'cave', rise: 5, style: D });
tunnel([[-30, -16, 139], [-28, -20, 148], [-14, -20, 154], [0, -20, 154]], 2.6, 7, { style: D });
const for_ = room({ name: 'Forge du Contremaître', x: -24, y: -20, z: 156, shape: 'cave', hx: 11, hz: 8, h: 7, roof: 'cave', rise: 4, style: D });
hall(0, 152, 0, 160, -20, { hw: 4, h: 9, rise: 2, style: D, name: 'Seuil de la Géode' });
const geo = room({ name: 'Cœur de la Géode', kind: 'boss', x: 0, y: -20, z: 178, shape: 'cyl', r: 20, h: 9, roof: 'dome', rise: 15, style: Object.assign({}, D, { recess: false, main: 'amethyst_block 62%, budding_amethyst 6%, calcite 16%, smooth_basalt 16%', floor: flRings(['smooth_basalt', 'calcite', 'amethyst_block 70%, calcite 30%', 'smooth_basalt'], 'smooth_basalt', 3) }) });
const loge = room({ name: 'Cache du Contremaître', kind: 'secret', x: -58, z: 42, hx: 4, hz: 4, h: 4 }); hall(-50, 42, -53, 42, 0, { hw: 1, h: 3, rise: 0, roof: 'flat' });
shell(); arena(geo, { deep: DEEP }); ambiance(5, 9); spawnAt(0, 1, -2, 0);
mood({ ambient: '#33303c', tint: '#ffd9a0', fog: '#1a1426', start: 24, end: 140, water: '#5a4ad0', particle: ['white_ash', 0.002], sound: 'cave' });

// ---------------------------------------------------------------- entree et galeries etayees
for (const z of [-2, 3, 8]) shoring(0, 1, z, 7, 6, 'x', 'spruce'); for (const z of [14, 18, 22]) shoring(0, 1, z, 2, 4, 'x', 'spruce');
track(0, 1, -3, 24); clutter(-5, 1, 0, 6, ['barrel[facing=up]', 'spruce_planks', 'raw_copper_block']); clutter(5, 1, 6, 7, ['coal_block', 'raw_iron_block', 'barrel[facing=up]']);
S(-6, 1, 9, 'crafting_table'); S(-6, 1, 10, 'stonecutter[facing=east]'); S(6, 1, -2, 'chest[facing=west]'); C(6, 1, -2, 6, 1, -2);
for (const [x, z] of [[-5, 5], [5, 1]]) { S(x, 1, z, 'spruce_fence'); S(x, 2, z, 'lantern[hanging=false]'); }
// gare : grue centrale, voies en etoile, wagonnet geant charge de cristaux
for (let q = 1; q <= 9; q++) S(-3, q, 36, log('spruce')); for (let a = -3; a <= 5; a++) S(a, 10, 36, log('spruce', 'x')); S(-2, 9, 36, st('spruce', 'west', 'top')); for (let q = 4; q <= 9; q++) S(4, q, 36, 'iron_chain[axis=y]');
F(3, 1, 35, 5, 1, 37, 'iron_block'); for (const [a, b] of [[2, 35], [2, 37], [6, 35], [6, 37]]) S(a, 1, b, 'polished_blackstone'); W(2, 2, 34, 6, 3, 38, 'spruce_planks'); F(3, 2, 35, 5, 3, 37, 'amethyst_block'); crystals(4, 4, 36, 4, 4, 'amethyst_block', { bud: null });
track(0, 1, 22, 56); for (let x = -18; x <= 18; x++) if (free(x, 1, 42) && Math.abs(x) > 1) S(x, 1, 42, hash(x, 1, 42, 78) < 0.15 ? 'gravel' : 'rail[shape=east_west]');
for (const [x, z] of [[-11, 30], [11, 30], [-12, 51], [12, 51]]) { for (let q = 1; q <= 8; q++) Pf(x, q, z, log('spruce')); for (const [vx, vz, f] of DIR4) Sf(x + vx, 7, z + vz, st('spruce', OPP[f], 'top')); hangLantern(x + 1, 6, z, {}); hangLantern(x - 1, 6, z, {}); }
crystals(-13, 1, 35, 5, 4, 'amethyst_block', { bud: 'amethyst_cluster' }); crystals(14, 1, 47, 6, 5, 'amethyst_block', { bud: 'amethyst_cluster' }); clutter(9, 1, 34, 8, ['raw_copper_block', 'barrel[facing=up]', 'cobblestone']);
for (const [x, z] of [[-14, 46], [14, 38], [-7, 28], [8, 55]]) S(x, 1, z, 'cobblestone');
eFlammes(hub, null, [[-14, 2, 46], [14, 2, 38], [-7, 2, 28], [8, 2, 55]], { time: 26, title: 'LES FEUX DE LA GARE' });
cEmbuscade([-14, -1, 34, 14, 8, 54], [[-6, 1, 46], [6, 1, 47], [0, 1, 50]], { title: 'PILLARDS DE GALERIE' });

// ---------------------------------------------------------------- treuils : quatre commandes, cinq lampes de mine
const gTre = gate(-51, 0, 42, 'z', { w: 1, h: 2, block: 'spruce_planks', trim: false });
for (const x of [-46, -32]) { gear(x, 5, 32, 3, 'z', 'waxed_cut_copper', { hub: 'iron_block', spoke: 'stripped_spruce_wood' }); } gear(-39, 6, 32, 2, 'z', 'waxed_copper_block', { hub: 'iron_block', ph: 0.2 });
for (const x of [-46, -39, -32]) for (let q = 1; q <= 8; q++) Pf(x, q, 31, 'spruce_planks');
eLeviers(treuil, gTre, [[-46, 2, 46], [-42, 2, 48], [-36, 2, 48], [-32, 2, 46]], [[-45, 4, 52], [-42, 5, 52], [-39, 6, 52], [-36, 5, 52], [-33, 4, 52]], { title: 'L\'AIGUILLAGE' });
for (const [x, z] of [[-46, 46], [-42, 48], [-36, 48], [-32, 46]]) { S(x, 1, z, 'stripped_spruce_log[axis=y]'); } F(-46, 3, 53, -32, 7, 53, 'spruce_planks');
for (const z of [35, 42, 49]) shoring(-39, 1, z, 10, 8, 'x', 'spruce'); chest(-59, 1, 42, 'east', 1); clutter(-57, 1, 45, 5, ['raw_gold_block', 'barrel[facing=up]']); S(-58, 3, 39, 'lantern[hanging=false]'); S(-58, 2, 39, 'spruce_planks'); S(-58, 1, 39, 'spruce_planks');

// ---------------------------------------------------------------- quai de triage : wagonnets a pousser
eCaisses(tri, null, 35, 0, 38, MAPS.caisses[0].map(l => [...l].join('')), { crate: 'raw_copper_block', goal: 'waxed_chiseled_copper', wall: 'spruce_planks', wallSlab: 'spruce', slab: 'smooth_stone', reset: [33, 2, 48], title: 'LE TRIAGE DU MINERAI' }); S(33, 1, 48, 'stripped_spruce_log[axis=y]');
for (const z of [33, 51]) shoring(39, 1, z, 11, 6, 'x', 'spruce'); for (let z = 33; z <= 51; z++) if (free(47, 1, z)) S(47, 1, z, 'rail[shape=north_south]'); clutter(31, 1, 34, 7, ['raw_iron_block', 'raw_copper_block', 'coal_block']); chest(48, 1, 34, 'west', 0);

// ---------------------------------------------------------------- ravin : passerelles, planches pourries, nacelles
const gRav = gate(0, 0, 112, 'x', { w: 3, h: 4 });
const WD = 'spruce_planks 70%, stripped_spruce_wood 30%'; const nac = (x, y, z, w, d) => { plat(x, y, z, w, d, WD, null); for (const [a, b] of [[0, 0], [w - 1, 0], [0, d - 1], [w - 1, d - 1]]) { const t = ceilY(x + a, y + 4, z + b); if (w > 1 && a !== b) for (let q = y + 1; q <= t; q++) Sf(x + a, q, z + b, 'iron_chain[axis=y]'); } };
F(-3, 0, 76, 3, 0, 77, WD); nac(-1, 0, 80, 2, 2); nac(-6, 0, 82, 2, 2); nac(-10, 1, 85, 3, 3);
const crum = [pads(-6, 1, 86, 2, 2), pads(-3, 1, 88, 2, 2), pads(1, 1, 87, 2, 2)]; crum.flat().forEach(p => S(...p, 'stripped_dark_oak_wood')); nac(5, 1, 86, 3, 3); nac(10, 1, 90, 2, 2); nac(12, 2, 94, 3, 3); nac(8, 2, 96, 1, 2); nac(4, 2, 98, 2, 1);
const bl1 = { a: pads(-1, 2, 98, 2, 2), b: pads(-2, 2, 101, 2, 2) }; bl1.a.concat(bl1.b).forEach(p => S(...p, 'purple_stained_glass')); F(-3, 1, 104, 3, 1, 107, WD); F(-3, 0, 105, 3, 0, 108, WD);
pCourse({ title: 'LA RAVINE AUX PASSERELLES', hint: 'Les planches sombres cèdent, les cristaux clignotent : un palier garde votre avance', box: [-25, -20, 69, 25, 18, 111], gate: gRav, start: [0, 1, 74, 0], fall: -4, points: [[-10, 2, 85, -8, 5, 87], [5, 2, 86, 7, 5, 88], [12, 3, 94, 14, 6, 96]], end: [-3, 2, 104, 3, 5, 109], crumble: crum, blink: [bl1], size: [1, 1, 1] });
crystals(-17, -19, 92, 7, 12, 'amethyst_block', { bud: 'amethyst_cluster' }); crystals(17, -19, 82, 7, 10, 'amethyst_block', { bud: 'amethyst_cluster' }); crystals(2, -19, 92, 5, 7, 'amethyst_block 80%, calcite 20%', {}); for (const [x, z] of [[-18, 80], [19, 98], [-12, 102], [14, 78]]) hangLantern(x, 5, z, {});
for (const z of [58, 63, 68]) shoring(z === 63 ? 2 : 1, 1, z, 3, 5, 'x', 'spruce');

// ---------------------------------------------------------------- cristaux chantants
const gCh = null; ring(34, 126, 9, 5, 0.6, (x, z, a, i) => { crystals(x + Math.round(Math.cos(a) * 3), -9, z + Math.round(Math.sin(a) * 3), 5, 6, 'amethyst_block', { bud: 'amethyst_cluster' }); });
const song = []; ring(34, 126, 6, 5, 0.6, (x, z) => song.push([x, -9, z])); eMelodie(chant, gCh, [34, -9, 126], song, { title: 'LE CHANT DES CRISTAUX', off: ['purple_terracotta', 'blue_terracotta', 'lime_terracotta', 'yellow_terracotta', 'pink_terracotta'], on: ['purple_concrete_powder', 'blue_concrete_powder', 'lime_concrete_powder', 'yellow_concrete_powder', 'pink_concrete_powder'] });
crystals(34, 4, 120, 6, 6, 'amethyst_block', { down: true }); chest(43, -9, 133, 'west', 0);

// ---------------------------------------------------------------- nid des pillards : totems puis barricade
const gNid = gate(-30, -16, 143, 'x', { w: 3, h: 4, block: 'spruce_planks', reach: 6 });
cTotems(nid, gNid, [[-38, -15, 122], [-22, -15, 122], [-30, -15, 134]], { block: 'stripped_spruce_wood', size: [1, 3, 1], title: 'LES MÂTS DE GUERRE' });
for (const [x, z, c] of [[-36, 130, 'red'], [-24, 130, 'green']]) { for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if (Math.abs(a) + Math.abs(b) < 4) { Sf(x + a, -13 - (Math.max(Math.abs(a), Math.abs(b)) > 1 ? 1 : 0), z + b, `${c}_wool`); } for (const [a, b] of [[2, 1], [-2, 1], [2, -1], [-2, -1]]) { Sf(x + a, -15, z + b, 'spruce_fence'); } }
brazier(-30, -15, 124, { big: true, base: 'cobblestone', stair: 'cobblestone' }); for (const x of [-41, -19]) skullPole(x, -15, 128); chest(-42, -15, 132, 'east', 0); clutter(-27, -15, 118, 6, ['bone_block', 'barrel[facing=up]', 'hay_block']);

cElite(for_, null, [[-24, -19, 156], [-29, -19, 153], [-19, -19, 158]], { title: 'LE CONTREMAÎTRE' }); brazier(-24, -19, 161, { big: true, base: 'cobbled_deepslate', stair: 'cobbled_deepslate' }); S(-28, -19, 160, 'anvil[facing=north]'); S(-20, -19, 161, 'blast_furnace[facing=north,lit=true]'); clutter(-31, -19, 158, 6, ['raw_iron_block', 'amethyst_block', 'barrel[facing=up]']); for (const x of [-28, -20]) hangLantern(x, -14, 155);
// ---------------------------------------------------------------- la geode
const PORTE = { w: 5, h: 6, block: 'amethyst_block', frame: 'smooth_basalt', stair: 'cobbled_deepslate', key: 'budding_amethyst', off: 'smooth_basalt', on: 'pearlescent_froglight', reach: 6, row: 1 }; bossDoor(0, -20, 157, 'x', PORTE);
ring(0, 178, 17, 9, 0.2, (x, z, a, i) => { if (z > 164) crystals(x, -19, z, 6, i % 2 ? 11 : 7, i % 3 === 2 ? 'calcite' : 'amethyst_block', { bud: 'amethyst_cluster' }); });
crystals(0, 3, 178, 14, 13, 'amethyst_block 85%, purple_stained_glass 15%', { down: true }); ring(0, 178, 11, 6, 0.5, (x, z, a, i) => crystals(x, ceilY(x, -10, z), z, 4, 6, 'amethyst_block', { down: true }));
chest(3, -19, 194, 'north', 2); chest(-3, -19, 194, 'north', 1); ring(0, 178, 14, 8, 0, (x, z) => Sf(x, -19, z, 'amethyst_cluster[facing=up]'));
done();
