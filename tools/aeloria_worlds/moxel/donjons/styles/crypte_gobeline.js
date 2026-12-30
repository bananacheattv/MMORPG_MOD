// Crypte Gobeline : vieille crypte moussue envahie par un bazar gobelin de planches et de toiles. Anneau autour du bazar, trois chemins.
SEED = 15; grid(-62, -28, -10, 60, 26, 170);
const MOSSY = 'mossy_stone_bricks 42%, stone_bricks 26%, cracked_stone_bricks 14%, mossy_cobblestone 18%', WOODS = 'spruce_planks 50%, dark_oak_planks 25%, stripped_spruce_wood 25%', RAGS = ['red', 'green', 'orange', 'lime', 'brown'];
STYLE = {
  main: MOSSY, stair: 'mossy_stone_brick', base: 'mossy_cobblestone', band: 'chiseled_stone_bricks', panel: 'mossy_cobblestone 50%, cobblestone 30%, moss_block 20%', pil: 'stone_bricks', pilStair: 'stone_brick', rib: 'stone_bricks', ceil: 'mossy_stone_bricks 60%, cobblestone 40%', step: 6, frame: 'stone_bricks', gate: 'spruce_fence', trap: 'spruce',
  floor: (dx, dz, r, x, z) => { const n = vnoise(x, z, 5, 3); return n < 0.33 ? 'moss_block 60%, coarse_dirt 40%' : n < 0.6 ? 'mossy_cobblestone 60%, cobblestone 40%' : 'stone_bricks 50%, mossy_stone_bricks 50%'; },
  sconce: (x, y, z, f) => { if (hash(x, y, z, 3) < 0.6) S(x, y, z, `wall_torch[facing=${OPP[f]}]`); },
  niche: (x, y, z, f) => { const h = hash(x, y, z, 9); if (h < 0.2) S(x, y, z, 'skeleton_skull[rotation=4]'); else if (h < 0.4) P(x, y, z, 'moss_block'); else if (h < 0.5) candles(x, y, z, 'green'); else if (h < 0.6) S(x, y, z, 'cobweb'); },
  cave: caveDress({ dens: 0.03, stal: 'mossy_cobblestone', drape: glowVine, drapeDens: 0.03, drapeLen: 4 }),
};
const G = { block: 'spruce_planks', frame: 'stone_bricks' };
// ---------------------------------------------------------------- volumes
const ent = room({ name: 'Caveau d\'Entrée', kind: 'entree', x: 0, z: 2, hx: 7, hz: 8, h: 6, roof: 'barrelz', rise: 4 });
stairs(0, 0, 11, 'south', -10, { hw: 2, h: 7 });
const hub = room({ name: 'Bazar Gobelin', kind: 'nef', x: 0, y: -10, z: 37, hx: 16, hz: 16, h: 13, roof: 'groin', rise: 8 });
hall(-17, 37, -23, 37, -10); hall(17, 37, 23, 37, -10);
const mar = room({ name: 'Cuisines du Bouillon', x: -37, y: -10, z: 39, hx: 13, hz: 18, h: 11, roof: 'barrelz', rise: 6 });
const bouil = pit(-49, 27, -25, 51, -10, -17, 'slime_block', 0); hall(-37, 58, -37, 64, -10);
const pri = room({ name: 'Geôles', x: -37, y: -10, z: 75, hx: 12, hz: 10, h: 7, roof: 'step', rise: 2 }); hall(-24, 77, -14, 77, -10);
const dal = room({ name: 'Chapelle Profanée', x: 36, y: -10, z: 37, shape: 'oct', r: 12, h: 9, roof: 'dome', rise: 7, floor: flTiles('stone_bricks', 'mossy_stone_bricks', 'mossy_cobblestone', 2) }); hall(36, 50, 36, 55, -10);
const pie = room({ name: 'Plancher aux Pièges', x: 36, y: -10, z: 73, hx: 9, hz: 17, h: 8, roof: 'barrelz', rise: 5 }); const trou = pit(28, 62, 44, 84, -10, -20, 'pointed_dripstone[vertical_direction=up,thickness=tip]', 1);
tunnel([[36, -10, 89], [35, -10, 96], [26, -10, 97], [12, -10, 90]], 2.2, 5);
const cas = room({ name: 'Caserne des Coupe-Jarrets', x: 0, y: -10, z: 80, hx: 13, hz: 12, h: 9, roof: 'gable', rise: 6 }); hall(0, 54, 0, 67, -10, { hw: 2, h: 5 });
hall(0, 93, 0, 104, -10, { hw: 5, h: 10, rise: 3, name: 'Porte du Chef' });
const roi = room({ name: 'Salle du Trône de Ferraille', kind: 'boss', x: 0, y: -10, z: 126, shape: 'oct', r: 22, h: 12, roof: 'dome', rise: 12, pilasters: 12, floor: flStar('moss_block 70%, green_terracotta 30%', 'mossy_cobblestone', flRings(['stone_bricks', 'mossy_stone_bricks', 'mossy_cobblestone 60%, coarse_dirt 40%'], 'cobblestone', 3), 6, 9) });
const tre = room({ name: 'Tas de Butin', kind: 'tresor', x: 0, y: -10, z: 156, shape: 'cave', hx: 10, hz: 7, h: 6, roof: 'cave', rise: 3 }); hall(0, 147, 0, 151, -10, { hw: 1 });
shell(); arena(roi); ambiance(5, 10); spawnAt(0, 1, -3, 0);
mood({ ambient: '#2b3324', tint: '#ffcf8a', fog: '#121a0c', start: 20, end: 120, water: '#4c7a2a', particle: ['spore_blossom_air', 0.0012], sound: 'cave' });

// ---------------------------------------------------------------- caveau
for (const z of [-3, 3, 8]) mirror([5], (x) => sarcophagus(x, 1, z, 0, { m: 'mossy_stone_bricks', stair: 'stone_brick', open: hash(x, 0, z, 3) < 0.5 })); hangLantern(0, 7, 2); skullPole(-2, 1, 9); skullPole(2, 1, 9);
eCibles(ent, gate(0, 0, 11, 'x', { w: 3, h: 4, ...G }), [[-8, 4, -1], [8, 4, -1], [-8, 4, 5], [8, 4, 5], [0, 6, -7]], { title: 'LES YEUX DU GUET' });
// ---------------------------------------------------------------- bazar : marmite centrale, passerelles, echoppes
dais(0, -9, 37, 4, 1, 'cobblestone', 'cobblestone'); for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) { const d = Math.hypot(a, b); if (d <= 2.4) { P(a, -8, 37 + b, d > 1.6 ? 'polished_blackstone' : 'magma_block'); P(a, -7, 37 + b, d > 1.6 ? 'polished_blackstone' : 'slime_block'); if (d > 1.6) S(a, -6, 37 + b, sl('polished_blackstone')); } }
for (const [x, z] of [[-4, 33], [4, 33], [-4, 41], [4, 41]]) for (let q = -9; q <= -2; q++) Pf(x, q, z, log('spruce')); for (let a = -4; a <= 4; a++) { Pf(a, -1, 33, log('spruce', 'x')); Pf(a, -1, 41, log('spruce', 'x')); Pf(-4, -1, 37 + a, log('spruce', 'z')); Pf(4, -1, 37 + a, log('spruce', 'z')); } chandelier(0, 1, 37, 3, { ring: 'spruce_fence', hub: 'spruce_planks' });
const stall2 = (x, z, f, c, goods) => frame(x, z, { south: 0, west: 1, north: 2, east: 3 }[f], () => { for (const a of [-2, 2]) for (let q = -9; q <= -6; q++) { Sf(a, q, 1, 'spruce_fence'); Sf(a, q, -1, 'spruce_fence'); } for (let a = -2; a <= 2; a++) { Sf(a, -9, 1, a % 2 ? 'barrel[facing=up]' : 'spruce_planks'); if (a % 2) Sf(a, -8, 1, goods[Math.abs(a + z) % goods.length]); for (let b = -1; b <= 1; b++) Sf(a, -5, b, `${(a + 9) % 2 ? c : 'white'}_wool`); Sf(a, -5, 2, `${(a + 9) % 2 ? c : 'white'}_carpet`); } });
stall2(-9, 24, 'south', 'red', ['melon', 'hay_block']); stall2(9, 24, 'south', 'green', ['raw_gold_block', 'skeleton_skull[rotation=0]']); stall2(-13, 48, 'east', 'orange', ['pumpkin', 'slime_block']); stall2(13, 48, 'west', 'lime', ['potted_red_mushroom', 'potted_brown_mushroom']);
for (const e of [-1, 1]) { for (let z = 23; z <= 51; z++) for (let a = 0; a < 3; a++) { Pf(e * (15 - a), -3, z, WOODS); if (a === 2 && z % 2) Sf(e * 13, -2, z, 'spruce_fence'); } for (let q = -9; q <= -3; q++) S(e * 14, q, 32, 'ladder[facing=south]'); for (let q = -9; q <= -4; q++) for (const z of [26, 31, 45]) Pf(e * 13, q, z, log('spruce')); P(e * 14, -3, 32, 'air'); S(e * 14, -3, 32, 'ladder[facing=south]'); for (let q = -9; q <= -3; q++) Pf(e * 14, q, 31, log('spruce')); }
for (let k = 0; k < 7; k++) { const z = 24 + k * 4; for (let a = -12; a <= 12; a++) { const y = 1 - Math.round((1 - Math.pow(a / 12, 2)) * 2); if (a % 3 === 0) Sf(a, y, z, `${RAGS[(k + a + 30) % 5]}_wool`); else Sf(a, y, z, 'iron_chain[axis=x]'); } }
chest(-14, -2, 24, 'east', 0); chest(14, -2, 50, 'west', 0);
// l'ordre des tambours : dalles devant la porte de la caserne, ordre peint dans les geoles et la chapelle
const gCas = gate(0, -10, 56, 'x', { w: 3, h: 4, ...G }); const tam = [[-5, -9, 50], [-2, -9, 51], [2, -9, 51], [5, -9, 50]]; tam.forEach(([x, y, z]) => { P(x, y - 1, z, 'spruce_planks'); });
eOrdre(hub, gCas, tam, [[-6, -4, 53], [-4, -4, 53], [-2, -4, 53], [0, -4, 53]].map(([x, y]) => [x * 1 + 3, y + 1, 21]).map((p, i) => [-3 + i * 2, -2, 20]), { title: 'LES TAMBOURS DU CHEF', hint: 'La fresque au-dessus de l\'escalier donne l\'ordre des couleurs, de gauche à droite en regardant l\'entrée' });
F(-5, -3, 20, 5, -3, 20, 'spruce_planks'); F(-5, -1, 20, 5, -1, 20, 'spruce_planks');

// ---------------------------------------------------------------- cuisines : parcours au-dessus du bouillon qui monte
const gMar = gate(-37, -10, 60, 'x', { w: 3, h: 4, ...G }); F(-41, -10, 27, -33, -10, 29, WOODS); F(-49, -10, 27, -25, -10, 27, WOODS); F(-41, -10, 50, -33, -10, 51, WOODS); for (let a = -49; a <= -25; a++) for (let z = 27; z <= 51; z++) if (at(a, -16, z) === AIR) S(a, -16, z, 'water');
const pot = (x, y, z, r) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) if (Math.hypot(a, b) <= r + 0.3) { P(x + a, y, z + b, Math.hypot(a, b) > r - 0.8 ? 'polished_blackstone' : 'lime_terracotta'); Pf(x + a, y - 1, z + b, 'blackstone'); } for (let q = y - 2; q >= -15; q--) Pf(x, q, z, 'spruce_log[axis=y]'); };
pot(-37, -10, 32, 1); pot(-41, -9, 35, 1); plat(-46, -9, 35, 2, 3, WOODS, null); plat(-47, -8, 40, 2, 1, WOODS, null); pot(-43, -8, 43, 1); plat(-39, -8, 41, 1, 1, 'spruce_log[axis=y]', null); pot(-35, -8, 40, 1); plat(-31, -8, 38, 2, 2, WOODS, null); plat(-28, -8, 42, 3, 2, WOODS, null); plat(-30, -8, 46, 2, 1, WOODS, null);
const crG = [pads(-34, -8, 46, 2, 2), pads(-37, -9, 47, 2, 1)]; crG.flat().forEach(p => S(...p, 'stripped_dark_oak_wood'));
pCourse({ title: 'LE BOUILLON MONTE', hint: 'De marmite en marmite avant que la soupe ne déborde', box: [-51, -18, 20, -23, 8, 58], gate: gMar, start: [-37, -9, 24, 0], fall: -13, points: [[-46, -8, 35, -45, -5, 37], [-36, -7, 39, -34, -4, 41], [-28, -7, 42, -26, -4, 43]], end: [-41, -9, 50, -33, -5, 56], crumble: crG, rise: { fluid: 'water', box: [-49, 28, -25, 49], y0: -16, y1: -11, every: 90 }, size: [1, 1, 1] });
for (const [x, z] of [[-45, 30], [-29, 34], [-37, 46], [-29, 50]]) hangLantern(x, -3, z); for (const z of [23, 24]) mirror([10], (a) => Pf(-37 + a, -9, z, 'barrel[facing=up]')); for (const x of [-46, -44, -30, -28]) { Sf(x, 0, 39, 'iron_chain[axis=y]'); Sf(x, -1, 39, 'hay_block'); }

// ---------------------------------------------------------------- geoles : trois prisonniers, un seul dit ou est le passage
const gPri = gate(-22, -10, 77, 'z', { w: 3, h: 4, ...G }); const cel = [-45, -37, -29];
for (const x of cel) { for (let a = -3; a <= 3; a++) for (let q = -9; q <= -6; q++) if (Math.abs(a) === 3) Pf(x + a, q, 83, MOSSY); for (let a = -3; a <= 3; a++) for (let q = -9; q <= -5; q++) S(x + a, q, 82, Math.abs(a) === 3 ? 'stone_bricks' : 'iron_bars'); S(x, -7, 84, 'skeleton_skull[rotation=0]'); P(x, -9, 84, 'spruce_planks'); P(x, -8, 84, 'hay_block'); hangLantern(x + 1, -6, 84); }
eMenteurs(pri, gPri, cel.map(x => [x, -8, 81]), [[-45, -8, 65], [-37, -8, 64], [-29, -8, 65]].map(([x], i) => [x + (i === 1 ? 4 : 0), -8, 64]), { title: 'LES TROIS PRISONNIERS', eye: 'pumpkin', hatch: 'chiseled_stone_bricks', ok: 'gold_block', spawn: [[-42, -9, 74], [-32, -9, 74]] }); cel.forEach(x => P(x, -9, 81, 'stone_bricks'));
for (const [x, z] of [[-47, 74], [-27, 70]]) clutter(x, -9, z, 6, ['bone_block', 'cobweb', 'barrel[facing=up]']); hangLantern(-37, -5, 74); chest(-48, -9, 78, 'east', 0);

// ---------------------------------------------------------------- chapelle profanee
eLumieres(dal, gate(36, -10, 53, 'x', { w: 3, h: 4, ...G }), { off: 'green_terracotta', on: 'verdant_froglight', rim: 'mossy_cobblestone', title: 'LES DALLES MOUSSUES' });
ring(36, 37, 9, 6, 0, (x, z, a, i) => { if (Math.abs(a - Math.PI) > 0.3) (i % 2 ? brokenColumn(x, -9, z, 4, 'stone_bricks', 'stone_brick') : column(x, -9, z, { m: 'stone_bricks', stair: 'stone_brick' })); }); for (const e of [-1, 1]) window(36 + e * 0 + 0, -5, 24, 'north', 2, 5, ['green', 'lime', 'yellow'], { glow: 'verdant_froglight', frame: 'stone_bricks' }); hangLantern(36, 0, 37);
for (const [x, z] of [[45, 31], [28, 44]]) stallTent(x, -9, z, 'green');
// ---------------------------------------------------------------- plancher aux pieges
F(28, -10, 57, 44, -10, 61, WOODS); eSentier(pie, gate(36, -10, 88, 'x', { w: 3, h: 4, ...G }), 31, -10, 63, 5, 10, [32, -9, 60], [36, -9, 59], { tile: 'spruce_planks', lit: 'shroomlight', title: 'LE PLANCHER VERMOULU', face: 'west' }); F(28, -10, 83, 44, -10, 85, WOODS);
for (const z of [64, 72, 80]) mirror([8], (a) => { for (let q = -19; q <= -3; q++) Pf(36 + a, q, z, log('spruce')); hangLantern(36 + a + (a > 0 ? -1 : 1), -4, z); }); chest(43, -9, 60, 'west', 0);
// ---------------------------------------------------------------- caserne
cVagues(cas, gate(0, -10, 94, 'x', { w: 3, h: 4, ...G, reach: 6 }), [[-7, -9, 82], [7, -9, 82], [0, -9, 88], [-9, -9, 74], [9, -9, 74], [-4, -9, 86], [4, -9, 86]], { title: 'LA RELÈVE DE LA GARDE' });
for (const e of [-1, 1]) for (const z of [71, 75, 83, 88]) { S(e * 12, -9, z, st('spruce', e > 0 ? 'west' : 'east')); P(e * 12, -9, z + 1, 'spruce_planks'); S(e * 12, -8, z + 1, 'green_carpet'); S(e * 12, -8, z, 'white_carpet'); } brazier(0, -9, 79, { big: true, base: 'cobblestone', stair: 'cobblestone' }); for (const x of [-6, 6]) skullPole(x, -9, 91); for (const z of [73, 80, 87]) for (let a = -12; a <= 12; a++) Sf(a, -1, z, log('spruce', 'x')); chest(12, -9, 91, 'west', 0);
for (const x of [-9, 9]) for (const z of [73, 87]) hangLantern(x, -3, z);

// ---------------------------------------------------------------- trone
bossDoor(0, -10, 100, 'x', { w: 5, h: 6, block: 'dark_oak_planks', frame: 'mossy_stone_bricks', stair: 'stone_brick', key: 'skeleton_skull[rotation=8]', off: 'waxed_oxidized_cut_copper', on: 'verdant_froglight', reach: 6 });
for (const e of [-1, 1]) { skullPole(e * 4, -9, 97); for (let q = -9; q <= -3; q++) Pf(e * 5, q, 98, log('spruce')); wallBanner(e * 4, -5, 98, 'green', e > 0 ? 'west' : 'east'); }
throne(0, -9, 144, 'north', { m: 'mossy_stone_bricks', stair: 'mossy_stone_brick', gem: 'emerald_block', cloth: 'green' }); clutter(5, -9, 142, 9, ['raw_gold_block', 'gold_block', 'raw_copper_block']); clutter(-5, -9, 142, 9, ['raw_gold_block', 'barrel[facing=up]', 'copper_block']);
ring(0, 126, 18, 10, Math.PI / 10, (x, z, a, i) => { if (z > 110) (i % 3 === 1 ? brokenColumn(x, -9, z, 7, 'stone_bricks', 'stone_brick') : column(x, -9, z, { r: 1, m: 'stone_bricks', stair: 'stone_brick', h: 12, band: 6, trap: 'spruce' })); });
ring(0, 126, 13, 6, 0.3, (x, z, a, i) => brazier(x, -9, z, { big: i % 2 === 0, base: 'cobblestone', stair: 'cobblestone', wall: 'cobblestone_wall' })); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; for (let t = 3; t < 19; t++) { const y = 6 - Math.round(Math.sin(t / 19 * Math.PI) * 4); Sf(Math.round(Math.cos(a) * t), y, 126 + Math.round(Math.sin(a) * t), t % 3 === 0 ? `${RAGS[(k + t) % 5]}_wool` : 'spruce_fence'); } } chandelier(0, 6, 126, 4, { ring: 'spruce_fence', hub: 'spruce_planks' });
for (const e of [-1, 1]) for (let a = 0; a < 7; a++) for (let b = 0; b < 3; b++) { Pf(e * (17 + b - (a > 3 ? 1 : 0)), -4, 123 + a, WOODS); }
clutter(-4, -9, 156, 14, ['gold_block', 'raw_gold_block', 'emerald_block']); clutter(4, -9, 157, 14, ['gold_block', 'raw_gold_block', 'barrel[facing=up]']); chest(0, -9, 160, 'north', 2); hangLantern(0, -5, 155);
done();
