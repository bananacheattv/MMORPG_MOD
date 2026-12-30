// Sanctuaire Glace : arche de glace compacte et de glace bleue, fleches de givre, disque de lune, congeres.
const GLACE = 'packed_ice 65%, blue_ice 25%, snow_block 10%';
threshold('packed_ice', 'diorite');
for (let z = -1; z <= 1; z++) { for (let y = 1; y <= 5; y++) M(3, y, z, z === 0 ? 'blue_ice' : GLACE); ring(5, 3.6, 1.3, (x, y) => P(x, y, z, z === 0 ? 'blue_ice' : GLACE)); M(2, 7, z, GLACE); }
// fleches de givre effilees
const spire = (x, z, h, w) => { for (let y = 0; y <= h; y++) { const r = Math.max(0, Math.round(w * (1 - y / h))); for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) if (Math.abs(a) + Math.abs(b) <= r) M(x + a, y, z + b, GLACE); } };
spire(5, 0, 13, 1.6); spire(7, -1, 6, 0.45); spire(6, 2, 9, 1); spire(4, -3, 4, 0.6);
// disque de lune au sommet
for (let x = -2; x <= 2; x++) for (let y = 10; y <= 14; y++) { const d = Math.hypot(x, y - 12); if (d <= 2.3) P(x, y, 1, d < 1.3 ? 'sea_lantern' : 'pearlescent_froglight'); }
for (let x = -3; x <= 3; x++) for (let y = 9; y <= 15; y++) { const d = Math.hypot(x, y - 12); if (d > 2.3 && d <= 3.2) P(x, y, 1, 'packed_ice'); }
// congeres (couches de neige) et petits pics
for (const [x, z, n] of [[4, -2, 3], [5, -3, 2], [6, -2, 4], [3, -3, 1], [4, 2, 2], [7, 1, 3]]) M(x, 0, z, `snow[layers=${n}]`);
P(0, 0, -3, 'snow[layers=1]'.replace('snow[layers=1]', 'snow[layers=1]'));
M(2, 7, -2, 'iron_chain[axis=y]'.replace('iron_chain[axis=y]', 'packed_ice')); M(2, 6, -2, lantern(true, true));
voile(plein);
