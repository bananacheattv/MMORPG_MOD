// Galion des Brumes : un vaisseau fantome echoue dans une immense grotte marine. Quais, cale, greement, chateau arriere, puis la fosse.
SEED = 20; grid(-64, -30, -12, 64, 44, 214);
const ROCK = 'stone 34%, andesite 24%, tuff 18%, mossy_cobblestone 12%, deepslate 12%', HULL = 'dark_oak_planks 62%, spruce_planks 20%, stripped_dark_oak_wood 18%', DECK = 'spruce_planks 62%, stripped_spruce_wood 24%, oak_planks 14%';
const sand = (dx, dz, r, x, z) => { const n = vnoise(x, z, 6, 3); return n < 0.45 ? 'sand 75%, sandstone 10%, gravel 15%' : n < 0.62 ? 'gravel' : 'stone 50%, andesite 50%'; };
STYLE = {
  main: ROCK, stair: 'dark_oak', recess: false, cornice: false, plinth: false, capital: false, step: 5, frame: 'dark_oak_planks', pil: 'dark_oak_log[axis=y]', pilStair: 'dark_oak', gate: 'dark_oak_fence', trap: 'dark_oak', floor: sand,
  cave: caveDress({ dens: 0.02, stal: 'stone 50%, tuff 50%', plants: [['dead_bush', 0.006], ['short_grass', 0.01]] }),
};
const G = { block: 'dark_oak_fence', frame: 'dark_oak_planks' };
// ---------------------------------------------------------------- volumes : la grotte, son bassin et ses annexes
const ent = room({ name: 'Plage aux Naufragés', kind: 'entree', x: 0, z: 6, shape: 'cave', hx: 14, hz: 12, h: 7, roof: 'cave', rise: 4 });
tunnel([[0, 0, 15], [-4, 0, 22], [-10, 0, 30]], 3, 6);
const mer = room({ name: 'Rade des Brumes', kind: 'nef', x: 0, z: 76, shape: 'cave', hx: 44, hz: 50, h: 20, roof: 'cave', rise: 16 });
const eau = pit(-46, 34, 46, 116, 0, -12, 'water', 12, { where: (x, z) => { const e = Math.hypot((x - 2) / 33, (z - 76) / 38); return footprint(mer, x, z - 76) && e < 0.93 + 0.14 * vnoise(x, z, 6, 8); } });
tunnel([[-38, 0, 76], [-46, 0, 78]], 2.6, 5); const con = room({ name: 'Cache des Contrebandiers', x: -52, z: 78, shape: 'cave', hx: 10, hz: 13, h: 6, roof: 'cave', rise: 3 });
tunnel([[38, 0, 70], [46, 0, 68]], 2.6, 5); const nac = room({ name: 'Grotte aux Coquilles', x: 53, z: 68, shape: 'cave', hx: 9, hz: 11, h: 6, roof: 'cave', rise: 4 });
tunnel([[0, 0, 122], [0, 0, 128]], 4, 7); const pha = room({ name: 'Phare Englouti', x: 0, z: 140, shape: 'cyl', r: 12, h: 9, roof: 'dome', rise: 8, floor: flRings(['prismarine_bricks', 'dark_prismarine', 'stone_bricks'], 'dark_prismarine', 2), style: { main: 'mossy_stone_bricks 50%, stone_bricks 30%, prismarine 20%', stair: 'mossy_stone_brick' } });
hall(0, 153, 0, 164, 0, { hw: 5, h: 10, rise: 3, name: 'Vannes de la Fosse', style: { main: 'dark_prismarine 60%, prismarine_bricks 40%' } });
const fos = room({ name: 'Fosse du Capitaine Noyé', kind: 'boss', x: 0, z: 186, shape: 'cyl', r: 21, h: 11, roof: 'dome', rise: 13, style: { main: 'dark_prismarine 40%, prismarine_bricks 25%, stone 20%, tuff 15%', stair: 'dark_prismarine', rib: 'dark_oak_log[axis=y]', cornice: true }, floor: flRings(['dark_prismarine', 'prismarine_bricks', 'sand 60%, gravel 40%', 'dark_prismarine'], 'prismarine_bricks', 3) });
shell(); arena(fos, { deep: 'dark_prismarine' }); ambiance(5, 9); spawnAt(0, 1, 0, 0);
mood({ ambient: '#40546a', tint: '#ffdca8', fog: '#3a5262', start: 10, end: 95, sky: '#3a5262', water: '#2f6f7a', particle: ['white_ash', 0.006], sound: 'cave' });

// ---------------------------------------------------------------- le galion : coque de z = 46 a z = 108, proue au nord (vers l'entree)
const SX = 4, Z1 = 46, Z2 = 108, KEEL = -7, POOP = 11, BD = 5;       // pont principal a y = 5
const halfW = (z) => { const t = (z - Z1) / (Z2 - Z1); return t < 0.28 ? Math.round(9 * Math.sqrt(t / 0.28)) : t > 0.85 ? 9 - Math.round((t - 0.85) * 14) : 9; };
for (let z = Z1; z <= Z2; z++) { const w = halfW(z), rail = z > 92 ? POOP + 1 : z < 56 ? BD + 3 : BD + 1;
  for (let y = KEEL; y <= rail; y++) { const c = Math.max(0, Math.round(w * Math.min(1, 0.45 + 0.55 * Math.sqrt((y - KEEL) / 9)))) + (y >= BD && y <= BD + 1 ? 0 : 0);
    for (let a = -c; a <= c; a++) { const wall = Math.abs(a) === c || y === KEEL || z === Z1 || (z === Z2) || Math.abs(a) > halfW(z - 1) || (Math.abs(a) === c - 1 && y < -2); const X = SX + a;
      if (wall) P(X, y, z, y === BD || y === rail ? 'stripped_dark_oak_wood[axis=z]' : hash(X, y, z, 5) < 0.03 && y > 0 ? 'air' : HULL); else if (y < rail) { if (y === BD || y === -1) P(X, y, z, DECK); else S(X, y, z, 'air'); } } } }
// chateau arriere (cabine) et gaillard d'avant
for (let z = 93; z <= Z2; z++) { const w = halfW(z); for (let a = -w; a <= w; a++) P(SX + a, POOP, z, DECK); } for (let a = -8; a <= 8; a++) for (let y = BD + 1; y <= POOP; y++) P(SX + a, y, 93, y === POOP ? 'stripped_dark_oak_wood[axis=x]' : a % 4 === 0 ? 'dark_oak_log[axis=y]' : HULL);
for (let a = -7; a <= 7; a++) for (let y = 7; y <= 9; y++) if (a % 3 !== 0) S(SX + a, y, Z2, 'yellow_stained_glass'); for (let z = Z1 + 2; z < 56; z++) { const w = halfW(z); for (let a = -w; a <= w; a++) P(SX + a, BD + 2, z, DECK); } for (let a = -7; a <= 7; a++) if (Math.abs(a) <= halfW(56)) S(SX + a, BD + 1, 56, st('dark_oak', 'north')), S(SX + a, BD + 2, 55, st('dark_oak', 'north'));
for (let k = 1; k < 14; k++) for (const w of [0, 1]) P(SX, BD + 2 + Math.round(k * 0.6), Z1 - k, w ? 'stripped_dark_oak_wood[axis=z]' : 'dark_oak_log[axis=z]'); for (let q = 0; q < 6; q++) S(SX, BD + 8 - q, Z1 - 12, q ? 'iron_chain[axis=y]' : 'dark_oak_log[axis=z]'); S(SX, BD + 2, Z1 - 12, lantern(true, true));
// echelle vers le chateau, ecoutille, mats et vergues, voiles dechirees
for (let y = BD + 1; y <= POOP; y++) for (const e of [-1, 1]) S(SX + e * 6, y, 92, 'ladder[facing=north]');
const MASTS = [[62, 26], [82, 29]]; for (const [z, h] of MASTS) { for (let y = KEEL + 1; y <= h; y++) for (const [a, b] of y < 14 ? [[0, 0], [1, 0], [0, 1], [1, 1]] : [[0, 0]]) P(SX + a, y, z + b, 'stripped_dark_oak_log[axis=y]');
  for (const [y, w] of [[13, 11], [21, 8]]) { for (let a = -w; a <= w; a++) P(SX + a, y, z - 1, 'dark_oak_log[axis=x]'); for (let a = -w + 1; a < w; a++) for (let q = 1; q <= (y === 13 ? 5 : 6); q++) { const n = vnoise(a * 1.3 + z, q * 1.7 + y, 2.6, 6); if (n > 0.44) Pf(SX + a, y - q, z - 2 + (q > 1 && q < 5 ? -1 : 0), n > 0.8 ? 'light_gray_wool' : 'white_wool'); } } }
for (const y of [22]) { plat(SX - 2, y, 80, 5, 5, DECK, 'dark_oak_planks'); for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if (Math.max(Math.abs(a), Math.abs(b)) === 2) S(SX + a, y + 1, 82 + b, 'dark_oak_fence'); S(SX, 23, 80, 'air'); }
for (let y = BD + 1; y <= 13; y++) S(SX, y, 61, 'ladder[facing=north]'); S(SX, 13, 61, 'ladder[facing=north]'); wallBanner(SX, 27, 81, 'black', 'north');
for (const [x, z] of [[SX - 8, 70], [SX + 8, 70], [SX - 8, 88], [SX + 8, 88], [SX - 8, 60], [SX + 8, 60]]) { S(x, BD + 2, z, 'dark_oak_fence'); S(x, BD + 3, z, 'soul_lantern[hanging=false]'); }
for (const e of [-1, 1]) for (const z of [66, 72, 78]) { S(SX + e * 9, 2, z, 'air'); P(SX + e * 7, 1, z, 'polished_blackstone'); P(SX + e * 8, 1, z, 'blackstone'); S(SX + e * 9, 1, z, 'polished_blackstone_wall'); S(SX + e * 6, 0, z, sl('dark_oak')); }
// quai ouest, passerelle vers le pont
for (let z = 30; z <= 84; z++) for (let x = -28; x <= -24; x++) { if (at(x, 0, z) === AIR || !solid(x, 0, z)) P(x, 0, z, DECK); if ((x === -28 || x === -24) && z % 6 === 0) for (let q = -11; q <= 1; q++) if (!solid(x, q, z) || at(x, q, z) === pid('water')) S(x, q, z, log('dark_oak')); }
for (let z = 30; z <= 84; z += 12) { S(-24, 2, z, 'lantern[hanging=false]'); } for (const z of [36, 48, 73]) clutter(-27, 1, z, 6, ['barrel[facing=up]', 'spruce_planks', 'hay_block']);
for (let x = -23; x <= SX - 9; x++) { const y = Math.min(BD, Math.max(0, Math.floor((x + 23) * 0.36))); for (const z of [69, 70, 71]) P(x, y, z, 'spruce_planks'); if (x % 3 === 0) { S(x, y + 1, 68, 'spruce_fence'); S(x, y + 1, 72, 'spruce_fence'); } } C(SX - 9, BD + 1, 69, SX - 9, BD + 2, 71);
F(-38, 0, 66, -23, 0, 72, 'sand 60%, gravel 40%');

// ---------------------------------------------------------------- plage : barque, tonneaux
ribs(8, 1, 8, 4, 4, 0, 'stripped_oak_wood'); clutter(-7, 1, 3, 7, ['barrel[facing=up]', 'spruce_planks', 'cobweb']); for (const [x, z] of [[-3, 3], [3, 10]]) { S(x, 1, z, 'dark_oak_fence'); S(x, 2, z, 'lantern[hanging=false]'); }
// 1. flammes du quai
const feux = [[-26, 1, 40], [-26, 1, 60], [-36, 1, 70], [-26, 1, 82]]; feux.forEach(([x, y, z]) => P(x, y, z, 'polished_blackstone')); eFlammes(mer, null, feux.map(([x, y, z]) => [x, y + 1, z]), { off: 'soul_campfire[lit=false]', on: 'soul_campfire[lit=true]', time: 30, title: 'LES FEUX DU PORT' });
// 2. contrebandiers
cVagues(con, null, [[-54, 1, 72], [-54, 1, 84], [-57, 1, 78], [-50, 1, 74], [-50, 1, 83]], { title: 'LA BANDE DES BRUMES' }); clutter(-58, 1, 74, 7, ['barrel[facing=up]', 'gold_block', 'spruce_planks']); brazier(-52, 1, 78, { base: 'cobblestone', wall: 'cobblestone_wall' }); chest(-59, 1, 80, 'east', 0); for (const z of [70, 86]) hangLantern(-52, 5, z);
// 3. coquilles jumelles
const coq = []; for (let k = 0; k < 6; k++) for (const q of [2, 4]) coq.push([60 - (k === 0 || k === 5 ? 1 : 0), q, 63 + k * 2]); for (let z = 61; z <= 75; z++) for (let q = 1; q <= 6; q++) P(60, q, z, 'dark_prismarine 60%, prismarine 40%'); coq.forEach(p => { p[0] = 60; });
ePaires(nac, null, coq, { hidden: 'prismarine_bricks', title: 'LES COQUILLES JUMELLES', symbols: ['tube_coral_block', 'brain_coral_block', 'bubble_coral_block', 'fire_coral_block', 'horn_coral_block', 'sponge'] }); for (const [x, z, c] of [[48, 61, 'fire'], [50, 75, 'tube'], [57, 78, 'horn']]) { P(x, 1, z, `${c}_coral_block`); Pf(x, 2, z, `${c}_coral_block`); } hangLantern(53, 5, 68, { soul: true });
// 4. cale : cargaison a pousser ; descente par l'ecoutille
for (const [z, y] of [[88, 5], [87, 4], [86, 3], [85, 2], [84, 1], [83, 0]].map((v, i) => v)) { for (const a of [-4, -3]) { for (let q = y + 1; q <= BD; q++) S(SX + a, q, z, 'air'); S(SX + a, y, z, st('spruce', 'south')); } }
eCaisses({ x: SX, y: 0, z: 74, hx: 8, hz: 26, h: 5, roof: 'flat' }, null, SX - 4, -1, 68, flipZ(MAPS.caisses[2]).slice(0), { crate: 'barrel[facing=up]', goal: 'gold_block', wall: 'spruce_planks', wallSlab: 'spruce', slab: 'stripped_spruce_wood', cap: true, reset: [SX - 6, 1, 78], title: 'LA CARGAISON' }); S(SX - 6, 0, 78, 'barrel[facing=up]');
for (const z of [58, 64, 80, 90]) for (const e of [-1, 1]) hangLantern(SX + e * 5, 4, z); clutter(SX, 0, 97, 9, ['barrel[facing=up]', 'gold_block', 'spruce_planks']); chest(SX, 0, 102, 'north', 1);
// 5. greement : du pont a la grande hune, puis au chateau
const pl = (x, y, z, w, d) => plat(x, y, z, w, d, DECK, null); const bg = { a: pads(SX + 5, 15, 65, 2, 2), b: pads(SX + 7, 15, 68, 2, 2) };
C(SX - 1, 14, 58, SX + 3, 16, 60); pl(SX - 1, 13, 59, 4, 2); pl(SX + 4, 14, 61, 2, 3); bg.a.concat(bg.b).forEach(p => S(...p, 'light_blue_stained_glass')); pl(SX + 5, 16, 71, 3, 3); pl(SX + 1, 17, 72, 2, 2); pl(SX - 3, 18, 73, 2, 2); pl(SX - 6, 19, 76, 2, 3); pl(SX - 5, 20, 80, 1, 2); for (let b = 80; b <= 84; b++) S(SX - 2, 23, b, 'air'); pl(SX - 3, 21, 81, 1, 2);
const crg = [pads(SX - 1, 20, 87, 2, 2), pads(SX - 1, 17, 90, 2, 2), pads(SX - 1, 14, 93, 2, 2)]; crg.flat().forEach(p => S(...p, 'white_wool')); for (let a = -2; a <= 2; a++) S(SX + a, 23, 84, 'air');
pCourse({ title: 'DANS LES HAUBANS', hint: 'Grimpez au mât de misaine, gagnez la hune, puis laissez-vous porter de voile en voile jusqu\'à la poupe', box: [SX - 13, 11, 56, SX + 13, 34, 109], start: [SX, 14, 60, 0], fall: 10, points: [[SX + 5, 17, 71, SX + 7, 20, 73], [SX - 2, 23, 80, SX + 2, 26, 84]], end: [SX - 7, 12, 97, SX + 7, 15, 107], blink: [bg], crumble: crg, size: [1, 1, 1] });
chest(SX, 12, 106, 'north', 1); S(SX, 12, 98, 'dark_oak_fence'); S(SX, 13, 98, 'dark_oak_trapdoor[facing=north,half=bottom,open=true]');
// 6. cabine du capitaine : cadran du sextant, indices sur l'eau
F(SX - 1, BD + 1, 93, SX + 1, BD + 3, 93, 'air');
const cab = { x: SX, y: BD, z: 100, hx: 7, hz: 7, h: 4 }; F(SX - 3, BD + 1, 104, SX + 3, BD + 1, 104, 'spruce_planks'); rug(SX - 3, BD + 1, 96, SX + 3, 101, 'red', 'yellow'); hangLantern(SX - 4, 9, 98); hangLantern(SX + 4, 9, 98); shelf(SX - 8, BD + 1, 101, 'east', 1, 3); throne(SX, BD + 1, 106, 'north', { m: 'dark_oak_planks', stair: 'dark_oak', cloth: 'black' }); C(SX - 2, POOP + 1, 104, SX + 2, POOP + 3, 106); chest(SX, 12, 104, 'north', 1); META.chests.splice(META.chests.findIndex(c => c[2] === 106 && c[1] === 12), 1); P(SX, 12, 106, 'air');
const INDICES = [[60, 7, 68], [-60, 3, 76], [-6, 3, 134], [SX + 3, 2, 57]]; eCadrans(cab, null, [[SX - 3, 7, 104], [SX - 1, 7, 104], [SX + 1, 7, 104], [SX + 3, 7, 104]], INDICES, { title: 'LE SEXTANT MAUDIT' });
// 7. phare : defense du cristal
cDefense(pha, gate(0, 0, 155, 'x', { w: 5, h: 5, ...G, reach: 6 }), [0, 5, 140], [[-8, 1, 140], [8, 1, 140], [0, 1, 148], [-6, 1, 134], [6, 1, 134], [-6, 1, 146], [6, 1, 146]], { title: 'LA LANTERNE DU PHARE', time: 50 }); dais(0, 1, 140, 3, 2, 'prismarine_bricks', 'prismarine_brick'); for (const q of [3, 4]) P(0, q, 140, 'dark_prismarine'); ring(0, 140, 9, 6, 0.5, (x, z, a, i) => i % 2 ? brokenColumn(x, 1, z, 5, 'prismarine_bricks', 'prismarine_brick') : column(x, 1, z, { m: 'prismarine_bricks', stair: 'prismarine_brick', light: true, soul: true }));
P(-6, 1, 133, 'prismarine_bricks'); P(-6, 2, 133, 'prismarine_bricks'); P(-6, 3, 133, 'prismarine_bricks'); INDICES[2][2] = 133; S(-6, 3, 133, 'gold_block');
// 8. fosse
bossDoor(0, 0, 161, 'x', { w: 5, h: 6, block: 'waxed_oxidized_cut_copper', frame: 'dark_prismarine', stair: 'dark_prismarine', key: 'sea_lantern', off: 'black_concrete', on: 'sea_lantern', reach: 6 });
ribs(-9, 1, 186, 7, 8, 0, 'stripped_dark_oak_wood'); C(-3, 1, 168, 3, 12, 204); S(0, 1, 186, 'mmorpg:autel_invocation'); for (const [x, z] of [[-12, 174], [12, 174], [-15, 190], [15, 190], [-6, 201], [6, 201]]) S(x, 0, z, 'sea_lantern'); ring(0, 186, 17, 8, 0.4, (x, z, a, i) => { if (z > 170) (i % 2 ? column(x, 1, z, { r: 1, m: 'dark_prismarine', stair: 'prismarine_brick', h: 10 }) : brokenColumn(x, 1, z, 5, 'dark_prismarine', 'prismarine_brick')); }); ring(0, 186, 14, 6, 0, (x, z) => brazier(x, 1, z, { soul: true, base: 'dark_prismarine', wall: 'prismarine_wall' }));
for (const e of [-1, 1]) { P(e * 16, 1, 196, 'gold_block'); clutter(e * 14, 1, 198, 10, ['gold_block', 'raw_gold_block', 'barrel[facing=up]']); } chandelier(0, 15, 186, 5, { soul: true, ring: 'dark_oak_fence', hub: 'dark_oak_planks' }); chest(-3, 1, 204, 'north', 2); chest(3, 1, 204, 'north', 1);
drapes(fos, 0.03, chainFn, 6);
done();
