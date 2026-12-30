// Portails de donjon : un script par style (styles/<id>.js, memes primitives que Moxel : set). Controle puis ecrit la ressource du mod.
// node build.cjs [id ...]              -> src/main/resources/data/mmorpg/portails/<id>.json
// node build.cjs [id ...] --rendu DIR  -> aussi la scene du rendu local (voir apercu.sh)
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.join(__dirname, '../../../..'), OUT = path.join(ROOT, 'src/main/resources/data/mmorpg/portails');
const args = process.argv.slice(2), ri = args.indexOf('--rendu'), rendu = ri >= 0 ? args.splice(ri, 2)[1] : null;
const ORDER = ['mine_amethyste', 'crypte_gobeline', 'galion_brumes', 'grotte_mycelienne', 'jardins_suspendus', 'tombeau_sables', 'catacombes', 'forge_naine', 'manoir_hante', 'temple_jade',
  'laboratoire_acide', 'forteresse_infernale', 'temple_englouti', 'bibliotheque_arcanique', 'colisee_marbre', 'sanctuaire_glace', 'tour_horloge', 'temple_tempetes', 'cite_silence', 'citadelle_neant'];
const ids = args.length ? args : ORDER.filter(id => fs.existsSync(path.join(__dirname, 'styles', id + '.js')));
const LIB = fs.readFileSync(path.join(__dirname, 'lib.js'), 'utf8');
const LIMIT = { x: 7, y: 19, z: 4 };   // empreinte maximale : 15 x 20 x 9
let bad = 0;
for (const id of ids) {
  const cells = new Map();
  const ctx = { set: (x, y, z, b) => { if (b === 'air') cells.delete(`${x},${y},${z}`); else cells.set(`${x},${y},${z}`, b.replace(/^minecraft:/, '')); }, Math, console };
  vm.createContext(ctx);
  vm.runInContext(LIB + '\n' + fs.readFileSync(path.join(__dirname, 'styles', id + '.js'), 'utf8'), ctx, { filename: id + '.js' });
  const err = [], get = (x, y, z) => cells.get(`${x},${y},${z}`);
  // ancrage : y 0 est la premiere case d'air au-dessus du terrain ; une colonne qui commence a y 1-2 descend jusqu'au sol
  // (bloc plein : prolonge vers le bas ; objet pose : descend)
  const OBJ = /candle|lantern|torch|_sapling|azalea|fern|petals|carpet|mushroom$|fungus|roots|bush|tulip|potted_|grindstone|bell|lectern|_bud|cluster|sea_pickle|coral_fan|campfire|skull|decorated_pot|brewing_stand|cauldron|slab\[type=bottom|_wall$|fence$|rod/;
  { const low = new Map(); for (const k of cells.keys()) { const [x, y, z] = k.split(',').map(Number), c = x + ',' + z; if (!low.has(c) || y < low.get(c)) low.set(c, y); }
    for (const [c, y0] of low) { if (y0 < 1 || y0 > 2) continue; const [x, z] = c.split(',').map(Number), b = cells.get(`${x},${y0},${z}`);
      if (b === 'VOILE' || /hanging=true|vines|hanging_moss|hanging_roots|lichen/.test(b)) continue;
      if (OBJ.test(b) && !/_wall$|fence$/.test(b)) { const col = []; for (let y = y0; y <= LIMIT.y && cells.has(`${x},${y},${z}`); y++) col.push(cells.get(`${x},${y},${z}`)); col.forEach((v, i) => cells.delete(`${x},${y0 + i},${z}`)); col.forEach((v, i) => cells.set(`${x},${i},${z}`, v)); }
      else for (let y = 0; y < y0; y++) cells.set(`${x},${y},${z}`, /stairs/.test(b) ? b.replace(/_stairs\[.*$/, '').replace(/brick$/, 'bricks').replace(/(dark_oak|spruce|oak)$/, '$1_planks') : b);
    } }
  for (const [k, b] of cells) {
    const [x, y, z] = k.split(',').map(Number);
    if (Math.abs(x) > LIMIT.x || y < 0 || y > LIMIT.y || Math.abs(z) > LIMIT.z) err.push(`hors limites ${k} ${b}`);
    if (b === 'VOILE' && (z !== 0 || Math.abs(x) > 2 || y < 1 || y > 7)) err.push(`voile hors ouverture ${k}`);
    if (/water|lava\b|^lava$|fire$|_shrieker|tnt|sand$|gravel|concrete_powder|anvil|scaffolding/.test(b) && !/sandstone|soul_fire|campfire|lava_cauldron/.test(b)) err.push(`bloc instable ou dangereux ${k} ${b}`);
  }
  const SUPPORT = /candle|lantern\[hanging=false|torch|_sapling|azalea$|flowering_azalea$|fern|petals|carpet|mushroom$|fungus|roots$|bush|tulip|potted_|grindstone|bell|lectern|_bud|cluster|sea_pickle|coral_fan|lichen|vines|hanging_moss|hanging_roots|lightning_rod|end_rod|decorated_pot|brewing_stand|cauldron/;
  const low = new Map();
  for (const k of cells.keys()) { const [x, y, z] = k.split(',').map(Number), c = x + ',' + z; if (!low.has(c) || y < low.get(c)) low.set(c, y); }
  for (const [c, y] of low) if (y >= 1 && y <= 2 && !/lichen|hanging|vines/.test(cells.get(c.split(',')[0] + ',' + y + ',' + c.split(',')[1]))) err.push(`colonne qui decolle du sol ${c} (y ${y})`);
  for (const [k, b] of cells) { const [x, y, z] = k.split(',').map(Number); if (!SUPPORT.test(b) || /hanging=true|hanging_moss|hanging_roots|vines|lichen|bell/.test(b) || y === 0) continue; if (!get(x, y - 1, z) && !/_bud|cluster|lightning_rod|end_rod/.test(b)) err.push(`objet sans appui ${k} ${b}`); }
  for (const [k, b] of cells) { const [x, y, z] = k.split(',').map(Number); if (/hanging=true|hanging_moss|hanging_roots|weeping_vines/.test(b) && !get(x, y + 1, z)) err.push(`suspendu dans le vide ${k} ${b}`); }
  for (let x = -2; x <= 2; x++) {
    if (!get(x, 0, 0) || get(x, 0, 0) === 'VOILE') err.push(`seuil manquant x=${x}`);
    for (let y = 1; y <= 7; y++) if (!get(x, y, 0)) err.push(`trou dans l'ouverture ${x},${y}`);
    let v = 0; for (let y = 1; y <= 7; y++) if (get(x, y, 0) === 'VOILE') v++;
    if (Math.abs(x) <= 1 && v < 6) err.push(`ouverture trop basse en x=${x}`);
    for (const z of [-3, -2, -1, 1, 2, 3]) for (let y = 1; y <= 3; y++) if (get(x, y, z)) err.push(`passage encombre ${x},${y},${z} ${get(x, y, z)}`);
  }
  const pal = [], idx = new Map(), blocks = [];
  for (const [k, b] of [...cells].sort()) { if (!idx.has(b)) { idx.set(b, pal.length); pal.push(b); } blocks.push([...k.split(',').map(Number), idx.get(b)]); }
  let ext = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (const [x, y, z] of blocks) ext = [Math.min(ext[0], x), Math.min(ext[1], y), Math.min(ext[2], z), Math.max(ext[3], x), Math.max(ext[4], y), Math.max(ext[5], z)];
  bad += err.length ? 1 : 0;
  console.log(`${id} : ${blocks.length} blocs, ${pal.length} etats, ${ext[3] - ext[0] + 1}x${ext[4] - ext[1] + 1}x${ext[5] - ext[2] + 1}${err.length ? ' ; ERREURS' : ''}`);
  [...new Set(err)].slice(0, 12).forEach(e => console.log('   ✗ ' + e));
  if (err.length) continue;
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, id + '.json'), JSON.stringify({ id, palette: pal, blocks }) + '\n');
  if (rendu) {
    // scene : sol d'herbe, portail centre en (0, 0, 0) ; marge pour la camera
    const GX0 = -24, GY0 = -3, GZ0 = -30, GW = 49, GH = 24, GD = 61, g = new Uint16Array(GW * GH * GD), rp = ['void', 'air', 'grass_block', 'dirt', 'stone'];
    const t = ORDER.indexOf(id), rid = new Map(rp.map((b, i) => [b, i]));
    const put = (x, y, z, b) => { const k = b === 'VOILE' ? `mmorpg:voile_donjon[axis=x,teinte=${t}]` : (b.includes(':') ? b : 'minecraft:' + b); if (!rid.has(k)) { rid.set(k, rp.length); rp.push(k); } g[((y - GY0) * GD + (z - GZ0)) * GW + (x - GX0)] = rid.get(k); };
    for (let x = GX0; x < GX0 + GW; x++) for (let z = GZ0; z < GZ0 + GD; z++) { g[((0) * GD + (z - GZ0)) * GW + (x - GX0)] = 4; g[((1) * GD + (z - GZ0)) * GW + (x - GX0)] = 3; g[((2) * GD + (z - GZ0)) * GW + (x - GX0)] = 2; for (let y = 3; y < GH; y++) g[(y * GD + (z - GZ0)) * GW + (x - GX0)] = 1; }
    for (const [x, y, z, i] of blocks) put(x, y, z, pal[i]);
    fs.mkdirSync(rendu, { recursive: true });
    fs.writeFileSync(path.join(rendu, id + '.ids'), Buffer.from(g.buffer));
    fs.writeFileSync(path.join(rendu, id + '.json'), JSON.stringify({ dim: [GX0, GY0, GZ0, GW, GH, GD], ids: path.join(rendu, id + '.ids'), palette: rp }));
  }
}
process.exit(bad ? 1 : 0);
