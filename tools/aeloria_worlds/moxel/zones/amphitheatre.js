// Amphitheatre de rassemblement (101 x 101, centre (-160, -155)) : gradins au nord, scene au sud. Orateur (0, 1, 42).
SEED = 109;
const STN = 'stone_bricks 40%, polished_andesite 25%, andesite 15%, mossy_stone_bricks 10%, cracked_stone_bricks 10%';
F(-50, -1, -50, 50, -1, 50, { noise: ['grass_block', 'grass_block', 'moss_block', 'grass_block', 'coarse_dirt'], scale: 7 });
const CX = 0, CZ = 34;
// gradins : demi-anneaux de rayon 12 a 44, monte de 1 tous les 2 blocs
for (let x = -46; x <= 46; x++) for (let z = -50; z <= CZ; z++) {
  const r = Math.hypot(x - CX, z - CZ);
  if (r < 12 || r > 45) continue;
  const h = Math.floor((r - 12) / 2);
  F(x, 0, z, x, h - 1, z, STN);
  const step = Math.floor(r - 12) % 2 === 0;
  const f = Math.abs(x - CX) > Math.abs(z - CZ) ? (x > CX ? 'east' : 'west') : 'north';
  S(x, h, z, step ? st('stone_brick', f) : (hash(x, 0, z, 3) < 0.5 ? 'polished_andesite' : 'stone_bricks'));
  if (r > 44) { F(x, h + 1, z, x, h + 2, z, STN); if ((x + z) % 6 === 0) S(x, h + 3, z, lantern(false)); }
}
// escaliers d'acces (vomitoires) tous les 30 degres
for (let a = 15; a < 180; a += 30) {
  const ca = Math.cos(a * Math.PI / 180), sa = -Math.sin(a * Math.PI / 180);
  for (let r = 12; r <= 45; r += 0.5) { const x = Math.round(CX + ca * r), z = Math.round(CZ + sa * r); const h = Math.floor((r - 12) / 2); S(x, h, z, 'polished_andesite_slab[type=top]'); }
}
// orchestre (sable) et scene
disk(CX, -1, CZ, 11, 'smooth_sandstone 50%, sand 30%, sandstone 20%');
F(-14, 0, CZ + 2, 14, 1, CZ + 10, STN); F(-13, 2, CZ + 3, 13, 2, CZ + 9, 'dark_oak_planks 60%, spruce_planks 40%');
F(-12, 1, CZ + 1, 12, 1, CZ + 1, st('stone_brick', 'south'));
// mur de scene a colonnes
F(-16, 0, CZ + 11, 16, 14, CZ + 13, STN);
for (let x = -14; x <= 14; x += 4) { F(x, 3, CZ + 10, x, 12, CZ + 10, 'quartz_pillar[axis=y]'); S(x, 13, CZ + 10, 'chiseled_quartz_block'); archway(x + 2, 3, CZ + 11, 'x', 3, 6, 1); }
crenel(-16, CZ + 13, 16, CZ + 13, 15, STN);
for (const x of [-10, -2, 6]) { wallBanner(x, 12, CZ + 10, 'blue', 'north'); wallBanner(x + 4, 12, CZ + 10, 'yellow', 'north'); }
gable(-16, CZ + 11, 16, CZ + 13, 15, ROOF.slate, { axis: 'x', overhang: 0, eaves: false, gable: STN });
for (const x of [-12, 12]) { S(x, 3, CZ + 4, 'campfire[lit=true]'); }
// colonnade en haut des gradins (torches et arbres a l'exterieur)
for (let i = 0; i <= 12; i++) { const a = Math.PI + i / 12 * Math.PI, x = Math.round(CX + Math.cos(a) * 47), z = Math.round(CZ + Math.sin(a) * 47); if (z < CZ) tree(x + (x > 0 ? 2 : -2), 0, z - 2, i % 2 ? 'oak' : 'birch', 0.5); }
