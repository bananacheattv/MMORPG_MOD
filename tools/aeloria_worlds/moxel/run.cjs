// Execute un script de construction Aeloria hors de Moxel (memes fonctions set/get) et ecrit les blocs en JSON.
// node run.cjs ZONE.js SORTIE.json [GLOBALS_JSON]   ->  {"palette": [...], "xyzp": [x, y, z, indice, ...]}  (repere local de la zone)
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const [zoneFile, outFile, globalsJson] = process.argv.slice(2);
const blocks = new Map();
const key = (x, y, z) => `${x},${y},${z}`;
const norm = (b) => (b.includes(':') ? b : 'minecraft:' + b);
const ctx = {
  set: (x, y, z, b) => { blocks.set(key(x, y, z), norm(String(b))); },
  get: (x, y, z) => { const v = blocks.get(key(x, y, z)); return v === undefined ? null : v.replace('minecraft:', ''); },
  Math, JSON, console,
};
vm.createContext(ctx);
const lib = fs.readFileSync(path.join(__dirname, 'lib.js'), 'utf8');
const zone = fs.readFileSync(zoneFile, 'utf8');
const pre = Object.entries(JSON.parse(globalsJson || '{}')).map(([k, v]) => `var ${k} = ${JSON.stringify(v)};`).join('\n');
vm.runInContext(lib + '\n' + pre + '\n' + zone, ctx, { filename: path.basename(zoneFile) });
const pal = [], idx = new Map(), out = [];
for (const [k, b] of blocks) {
  if (!idx.has(b)) { idx.set(b, pal.length); pal.push(b); }
  const [x, y, z] = k.split(',').map(Number);
  out.push(x, y, z, idx.get(b));
}
fs.writeFileSync(outFile, JSON.stringify({ palette: pal, xyzp: out }));
console.log(`${path.basename(zoneFile)} : ${blocks.size} blocs, ${pal.length} etats`);
