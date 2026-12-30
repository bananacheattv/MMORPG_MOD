// Galion des Brumes : proue d'un navire echoue dressee comme une arche, membrures, mat brise et voile dechiree.
const COQUE = 'dark_oak_planks 55%, spruce_planks 30%, stripped_dark_oak_wood 15%';
threshold('spruce_planks', 'spruce');
// membrures : arc en plein cintre
for (let z = -1; z <= 1; z++) {
  for (let y = 1; y <= 5; y++) M(3, y, z, z === 0 ? COQUE : log('dark_oak_log'));
  ring(5, 3.6, 1.2, (x, y) => P(x, y, z, z === 0 ? COQUE : log('stripped_dark_oak_log', Math.abs(x) > 2 ? 'y' : 'x')));
  M(2, 7, z, z === 0 ? COQUE : log('stripped_dark_oak_log', 'x'));
}
// coque bombee derriere (bordages)
for (let x = -5; x <= 5; x++) for (let y = 0; y <= 9; y++) { const w = 5 - Math.round(Math.max(0, y - 6) * 0.8); if (Math.abs(x) > w || (Math.abs(x) <= 3 && y <= 8)) continue; P(x, y, 2, COQUE); if (Math.abs(x) >= w - 1) P(x, y, 3, 'stripped_dark_oak_log[axis=y]'); }
for (let x = -4; x <= 4; x++) P(x, 9, 2, st('dark_oak', 'south'));
// mat brise et voile en lambeaux
for (let y = 9; y <= 15; y++) P(0, y, 2, log('spruce_log'));
for (let x = -3; x <= 3; x++) P(x, 13, 2, log('spruce_log', 'x'));
for (let x = -3; x <= 3; x++) for (let y = 9; y <= 12; y++) if (x !== 0 && hash(x, y, 2, 5) > 0.3 + Math.abs(x) * 0.08) P(x, y, 3, 'white_wool');
P(0, 15, 2, 'black_banner');
// figure de proue, cordages, lanternes de bord
P(0, 9, -2, 'oak_fence'); P(0, 10, -2, 'carved_pumpkin[facing=north]'); P(0, 9, -1, COQUE);
M(4, 6, -2, 'iron_chain[axis=y]'); M(4, 5, -2, lantern(true)); M(4, 7, -2, 'dark_oak_fence');
M(3, 7, -2, 'dark_oak_fence'); M(5, 1, -1, 'barrel[facing=up]'); M(5, 2, -1, 'barrel[facing=up]'); M(6, 1, -1, 'barrel[facing=east]');
// ancre couchee contre la coque
M(5, 1, 1, 'iron_block'); M(5, 2, 1, 'iron_bars'); M(5, 3, 1, 'iron_bars'); M(6, 1, 1, 'chain[axis=x]'.replace('chain', 'iron_chain'));
// eaux mortes : prismarine et algues sechees
M(4, 1, -2, 'prismarine'); M(4, 0, -2, 'dark_prismarine'); M(6, 1, -3, 'dried_kelp_block'); M(5, 1, -3, 'sea_lantern');
voile(plein);
