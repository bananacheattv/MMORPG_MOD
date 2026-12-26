// Grotte Mycelienne : descente en spirale dans un gouffre de champignons geants et de spores. Un puits central, quatre terrasses.
SEED = 22; grid(-66, -62, -12, 66, 26, 190);
const M1 = 'mud_bricks 20%, packed_mud 34%, dirt 12%, mycelium 14%, rooted_dirt 20%', M2 = 'packed_mud 40%, tuff 25%, moss_block 20%, rooted_dirt 15%', GLOWS = ['shroomlight', 'verdant_froglight', 'ochre_froglight', 'pearlescent_froglight'];
const soil = (dx, dz, r, x, z) => { const n = vnoise(x, z, 5, 3); return n < 0.38 ? 'mycelium' : n < 0.62 ? 'moss_block 70%, podzol 30%' : 'packed_mud 55%, rooted_dirt 45%'; };
const PL = [['red_mushroom', 0.02], ['brown_mushroom', 0.03], ['moss_carpet', 0.06], ['warped_fungus', 0.012], ['crimson_fungus', 0.01], ['short_grass', 0.03], ['firefly_bush', 0.006]];
STYLE = { main: M2, stair: 'mud_brick', recess: false, cornice: false, plinth: false, capital: false, step: 5, frame: 'mud_bricks', pil: 'mushroom_stem', pilStair: 'mud_brick', gate: 'mangrove_roots', trap: 'warped', floor: soil, cave: caveDress({ dens: 0.03, stal: 'packed_mud 60%, muddy_mangrove_roots 40%', tip: false, drape: glowVine, drapeDens: 0.05, drapeLen: 6, plants: PL }) };
const VIO = { main: 'warped_wart_block 18%, tuff 40%, packed_mud 22%, warped_nylium 20%', floor: (dx, dz, r, x, z) => vnoise(x, z, 5, 4) < 0.5 ? 'warped_nylium' : 'mycelium', cave: caveDress({ dens: 0.03, stal: 'tuff', tip: false, drape: glowVine, drapeDens: 0.04, drapeLen: 5, plants: [['warped_roots', 0.08], ['nether_sprouts', 0.06], ['warped_fungus', 0.02]] }) };
const G = { block: 'mangrove_roots', frame: 'mushroom_stem', stair: 'mud_brick' };
// ---------------------------------------------------------------- volumes
const ent = room({ name: 'Orée des Spores', kind: 'entree', x: 0, z: 4, shape: 'cave', hx: 12, hz: 11, h: 6, roof: 'cave', rise: 4 });
tunnel([[0, 0, 13], [3, -2, 20], [0, -4, 27]], 2.6, 5);
// le gouffre : grand volume vertical, terrasses a -4, -14, -24, -34
const gou = room({ name: 'Le Gouffre aux Géants', kind: 'nef', x: 0, y: -34, z: 58, shape: 'cave', hx: 31, hz: 30, h: 36, roof: 'cave', rise: 12 });
// salles rayonnantes
tunnel([[-27, -14, 58], [-38, -14, 56]], 2.4, 5); const cho = room({ name: 'Chœur des Chapeaux', x: -48, y: -14, z: 56, shape: 'cave', hx: 13, hz: 13, h: 8, roof: 'cave', rise: 5 });
tunnel([[27, -14, 58], [38, -14, 60]], 2.4, 5); const cul = room({ name: 'Culture Interdite', x: 48, y: -14, z: 62, shape: 'cave', hx: 13, hz: 13, h: 8, roof: 'cave', rise: 5, style: VIO });
tunnel([[-24, -34, 74], [-34, -34, 86], [-36, -34, 92]], 2.4, 5); const nid = room({ name: 'Poches à Spores', x: -36, y: -34, z: 106, shape: 'cave', hx: 15, hz: 14, h: 9, roof: 'cave', rise: 5 });
tunnel([[24, -34, 74], [34, -34, 86], [36, -34, 92]], 2.4, 5); const ann = room({ name: 'Ronds de Sorcières', x: 36, y: -34, z: 107, shape: 'cave', hx: 16, hz: 14, h: 8, roof: 'cave', rise: 4, style: VIO });
tunnel([[-22, -34, 108], [-12, -36, 114], [0, -36, 116]], 2.4, 5); tunnel([[21, -34, 108], [12, -36, 114], [0, -36, 116]], 2.4, 5);
const vei = room({ name: 'Veine Mère', x: 0, y: -36, z: 122, shape: 'cave', hx: 13, hz: 10, h: 9, roof: 'cave', rise: 4 });
hall(0, 131, 0, 140, -36, { hw: 4, h: 9, rise: 3, name: 'Voile de Mycélium' });
const coeur = room({ name: 'Cœur du Mycélium', kind: 'boss', x: 0, y: -36, z: 162, shape: 'cyl', r: 21, h: 10, roof: 'dome', rise: 15, style: Object.assign({}, VIO, { main: 'warped_wart_block 30%, tuff 26%, packed_mud 24%, moss_block 20%' }), floor: flStar('warped_wart_block', 'mycelium', flRings(['warped_nylium', 'mycelium', 'moss_block'], 'packed_mud', 3), 7, 9) });
// terrasses en anneau, taillees dans la masse : on les ajoute apres la coque
shell(); arena(coeur, { deep: 'packed_mud' }); ambiance(5, 9); spawnAt(0, 1, 0, 0);
mood({ ambient: '#26343c', tint: '#d8ffc8', fog: '#12302c', start: 14, end: 110, water: '#3fae7a', particle: ['spore_blossom_air', 0.006], sound: 'warped_forest' });

const inG = (x, z) => footprint(gou, x, z - 58);
const terrace = (y, rin, a0, a1, m) => { for (let x = -40; x <= 40; x++) for (let z = 18; z <= 98; z++) { if (!inG(x, z)) continue; const d = Math.hypot(x, (z - 58) * 1.03), a = Math.atan2(z - 58, x); const n = rin + 3 * vnoise(x, z, 5, y + 40); let t = ((a - a0) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2); if (d < n || t > a1) continue; for (let q = 0; q < 3; q++) if (q === 0 || d > n + q) P(x, y - q, z, q === 0 ? soil(0, 0, gou, x, z) : m || M1); } };
terrace(-4, 20, -Math.PI * 0.85, Math.PI * 0.75); terrace(-14, 21, -Math.PI * 0.95, Math.PI * 1.95); terrace(-24, 22, Math.PI * 0.1, Math.PI * 0.8);
// rampe en colimacon de -4 a -14 (est) puis de -24 a -34 (ouest) ; entre -14 et -24 : le parcours sur les chapeaux
const ramp = (y0, y1, a0, a1, r, w) => { const n = 90; for (let k = 0; k <= n; k++) { const t = k / n, a = a0 + (a1 - a0) * t, y = Math.round(y0 + (y1 - y0) * t); for (let d = r; d < r + w; d += 0.6) { const x = Math.round(Math.cos(a) * d), z = 58 + Math.round(Math.sin(a) * d); if (!inG(x, z)) continue; for (let q = 1; q <= 4; q++) if (solid(x, y + q, z) && y + q < y0 + 0) S(x, y + q, z, 'air'); P(x, y, z, k % 9 < 2 ? 'mushroom_stem' : 'mud_bricks 70%, packed_mud 30%'); if (at(x, y - 1, z) === AIR) P(x, y - 1, z, 'packed_mud'); } } };
ramp(-4, -14, -Math.PI * 0.12, Math.PI * 0.32, 17, 4); ramp(-24, -34, Math.PI * 0.88, Math.PI * 1.3, 17, 4);
// champignons geants du gouffre
shroom(-4, -33, 56, 26, 9, { cap: 'red_mushroom_block', under: 'shroomlight' }); shroom(12, -33, 68, 13, 6, { cap: 'brown_mushroom_block', spots: 'ochre_froglight', under: 'ochre_froglight', lean: [2, 1] }); shroom(-14, -33, 68, 9, 5, { cap: 'warped_wart_block', spots: 'verdant_froglight', under: 'verdant_froglight' }); shroom(12, -33, 44, 17, 6, { cap: 'nether_wart_block', spots: 'shroomlight', lean: [-1, 2] }); shroom(-15, -33, 45, 15, 5, { cap: 'brown_mushroom_block', under: 'shroomlight' });
for (const [x, z, h] of [[4, 72, 4], [-4, 78, 5], [18, 58, 4], [-20, 58, 3]]) shroom(x, -33, z, h, 2, { cap: 'red_mushroom_block' }); pool(4, 54, 4, -34, 'water', 'moss_block', { bed: 'verdant_froglight' });

// ---------------------------------------------------------------- oree
shroom(-6, 1, 6, 4, 3, {}); shroom(6, 1, 2, 5, 3, { cap: 'brown_mushroom_block' }); sprinkle(ent, PL);
// terrasse haute : quatre bourgeons a frapper pour ouvrir la rampe
const bou = [[-22, -1, 44], [-10, -1, 34], [12, 0, 36], [24, 1, 50]]; bou.forEach(([x, y, z], i) => { for (let q = -3; q < y; q++) Pf(x, q, z, 'mushroom_stem'); });
eCibles(Object.assign({}, gou, { y: -4, h: 10 }), null, bou, { off: 'red_mushroom_block', on: 'shroomlight', title: 'LES BOURGEONS DORMANTS' }).p = [0, -3, 33];
// ---------------------------------------------------------------- choeur : melodie sur chapeaux
const cp = []; ring(-48, 56, 6, 5, 0.5, (x, z) => cp.push([x, -13, z])); eMelodie(cho, null, [-48, -13, 56], cp, { title: 'LE CHŒUR DES CHAPEAUX', off: ['red_mushroom_block', 'brown_mushroom_block', 'warped_wart_block', 'nether_wart_block', 'mushroom_stem'], on: ['redstone_block', 'ochre_froglight', 'verdant_froglight', 'shroomlight', 'pearlescent_froglight'], face: 'east' });
ring(-48, 56, 10, 7, 0.2, (x, z, a, i) => { if (Math.abs(a) > 0.5) shroom(x, -13, z, 4 + i % 3, 2 + i % 2, { cap: ['red_mushroom_block', 'brown_mushroom_block', 'nether_wart_block'][i % 3] }); }); chest(-57, -13, 62, 'east', 0);
// ---------------------------------------------------------------- culture : paires de cultures
const cu = []; for (const z of [57, 60, 63, 66]) for (const y of [-12, -10, -8]) cu.push([57, y, z]); for (let z = 55; z <= 68; z++) for (let q = -13; q <= -6; q++) P(57, q, z, 'packed_mud 60%, mud_bricks 40%'); for (let x = 58; x < 62; x++) for (let z = 55; z <= 68; z++) for (let q = -13; q <= -6; q++) if (free(x, q, z)) P(x, q, z, 'packed_mud');
ePaires(cul, null, cu, { hidden: 'moss_block', symbols: ['red_mushroom_block', 'brown_mushroom_block', 'warped_wart_block', 'melon', 'pumpkin', 'honeycomb_block'], title: 'LA CULTURE INTERDITE' }); for (const [x, z] of [[42, 54], [44, 71], [50, 73]]) tank(x, -13, z, 2, 6, { glass: 'magenta_stained_glass', fill: 'mycelium', base: 'mud_bricks', glow: 'ochre_froglight' }); chest(46, -13, 52, 'south', 0);
// ---------------------------------------------------------------- parcours : de chapeau en chapeau, de la terrasse -14 a -24
const cap = (x, y, z, r, c, h) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) if (Math.hypot(a, b) <= r + 0.3) { P(x + a, y, z + b, c); if (Math.hypot(a, b) > r - 0.8 && r > 0) Pf(x + a, y - 1, z + b, c); } for (let q = y - 1; q > Math.max(-34, y - (h || 40)); q--) if (!Pf(x, q, z, 'mushroom_stem') && solid(x, q - 1, z)) break; };
const RE = 'red_mushroom_block', BR = 'brown_mushroom_block', WA = 'warped_wart_block'; cap(0, -15, 78, 1, RE); cap(4, -16, 74, 1, BR); cap(9, -17, 75, 1, WA); cap(13, -17, 71, 1, RE, 1);
const spo = { a: pads(16, -18, 66, 2, 2), b: pads(13, -18, 65, 2, 2) }; spo.a.concat(spo.b).forEach(p => S(...p, 'magenta_stained_glass')); cap(16, -19, 62, 1, RE, 12); const fr = [pads(13, -20, 57, 2, 2), pads(10, -21, 54, 2, 2)]; fr.flat().forEach(p => S(...p, 'mushroom_stem')); cap(8, -21, 50, 1, BR); cap(3, -22, 47, 1, RE); cap(-2, -22, 44, 1, WA); cap(-7, -23, 42, 1, BR);
for (let x = -14; x <= -10; x++) for (let z = 39; z <= 43; z++) P(x, -24, z, 'mushroom_stem 70%, mycelium 30%'); for (let k = 0; k <= 9; k++) for (let w = 0; w < 3; w++) { const x = -14 - k, z = 41 + w + (k >> 1); if (inG(x, z)) { P(x, -24, z, 'mud_bricks'); for (let q = 1; q < 4; q++) if (solid(x, -24 + q, z)) S(x, -24 + q, z, 'air'); } }
pCourse({ title: 'LES CHAPEAUX DU GOUFFRE', hint: 'Descendez de chapeau en chapeau ; les pieds pâles s\'affaissent', box: [-15, -33, 38, 22, -8, 80], start: [-1, -13, 84, 180], fall: -29, points: [[12, -16, 70, 14, -14, 72], [15, -18, 61, 17, -16, 63], [2, -21, 46, 4, -19, 48]], end: [-14, -23, 39, -10, -21, 43], blink: [spo], crumble: fr, size: [1, 1, 1] });
// ---------------------------------------------------------------- fond du gouffre
// liane de remontee entre les terrasses
for (let q = -23; q <= -13; q++) { P(-10, q, 82, 'mushroom_stem'); S(-10, q, 81, 'ladder[facing=north]'); } for (const q of [-12, -11]) S(-10, q, 81, 'air');
cTotems(nid, null, [[-43, -33, 101], [-29, -33, 101], [-43, -33, 112], [-29, -33, 113]], { block: 'crimson_hyphae', size: [1, 3, 1], title: 'LES POCHES À SPORES' }); for (const [x, z] of [[-36, 116], [-47, 107]]) shroom(x, -33, z, 6, 4, { cap: 'nether_wart_block' }); pool(-36, 107, 3, -34, 'slime_block', 'mud_bricks', {}); chest(-48, -33, 103, 'east', 0);
cCercles(ann, null, [[28, -33, 106], [44, -33, 106], [36, -33, 116]], [[33, -33, 109], [30, -33, 114], [42, -33, 114], [36, -33, 98], [47, -33, 110]], { title: 'LES RONDS DE SORCIÈRES' }); for (const [x, z] of [[28, 106], [44, 106], [36, 116]]) ring(x, z, 4, 10, 0, (a, b, t, i) => Sf(a, -33, b, i % 2 ? 'red_mushroom' : 'brown_mushroom')); shroom(36, -33, 107, 6, 4, { cap: 'warped_wart_block', spots: 'verdant_froglight', under: 'verdant_froglight' });
// ---------------------------------------------------------------- veine mere : l'ordre des spores
const ov = [[-6, -35, 126], [-2, -35, 127], [2, -35, 127], [6, -35, 126]];
const cl = [[-3, -29, 131], [-1, -29, 131], [1, -29, 131], [3, -29, 131]]; F(-5, -31, 131, 5, -27, 131, 'packed_mud'); eOrdre(vei, null, ov, cl, { title: 'LA RESPIRATION DU MYCÉLIUM', hint: 'Les nodules au-dessus du voile donnent l\'ordre, de gauche à droite' });
for (const x of [-10, 10]) shroom(x, -35, 118, 5, 3, { cap: 'warped_wart_block', under: 'verdant_froglight' });
bossDoor(0, -36, 136, 'x', { w: 5, h: 6, block: 'warped_hyphae', frame: 'mushroom_stem', stair: 'mud_brick', key: 'shroomlight', off: 'brown_mushroom_block', on: 'verdant_froglight', reach: 6 });
// ---------------------------------------------------------------- coeur
ring(0, 162, 17, 7, 0.45, (x, z, a, i) => { if (z > 147) shroom(x, -35, z, 9 + (i * 5) % 7, 4 + i % 2, { cap: ['red_mushroom_block', 'warped_wart_block', 'brown_mushroom_block', 'nether_wart_block'][i % 4], spots: GLOWS[i % 4], under: GLOWS[i % 4] }); });
orb(0, -14, 162, 4, 'warped_wart_block 60%, shroomlight 40%'); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; for (let t = 4; t < 19; t++) Pf(Math.round(Math.cos(a) * t), -14 - Math.round(Math.sin(t / 19 * Math.PI) * 3), 162 + Math.round(Math.sin(a) * t), 'mushroom_stem'); } drapes(coeur, 0.05, glowVine, 7);
chest(-3, -35, 179, 'north', 2); chest(3, -35, 179, 'north', 1);
done();
