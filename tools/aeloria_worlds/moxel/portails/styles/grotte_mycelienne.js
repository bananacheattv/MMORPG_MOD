// Grotte Myceliennne : deux pieds de champignon geant penches l'un vers l'autre, un chapeau lumineux, des spores.
threshold('mycelium', 'mud_brick');
// pieds
for (let y = 1; y <= 9; y++) { const x = 3 + (y > 6 ? 0 : y > 3 ? 1 : 1); for (let z = -1; z <= 1; z++) M(3, y, z, 'mushroom_stem'); if (y <= 5) M(4, y, 0, 'mushroom_stem'); }
M(4, 1, -1, 'mushroom_stem'); M(4, 1, 1, 'mushroom_stem'); M(5, 1, 0, 'mushroom_stem');
for (let z = -1; z <= 1; z++) box(-2, 8, z, 2, 8, z, 'mushroom_stem');
// chapeau en dome, picots de lumiere
for (let x = -7; x <= 7; x++) for (let z = -3; z <= 3; z++) { const d = Math.hypot(x / 7.2, z / 3.6); if (d > 1) continue; const top = 9 + Math.round(3.2 * Math.sqrt(1 - d * d)); for (let y = 9; y <= top; y++) if (y === top || d > 0.82 || y === 9) P(x, y, z, hash(x, y, z, 9) < 0.12 ? 'shroomlight' : 'warped_wart_block 15%, brown_mushroom_block 85%'); }
for (let x = -7; x <= 7; x++) for (let z = -3; z <= 3; z++) { const d = Math.hypot(x / 7.2, z / 3.6); if (d > 0.82 && d <= 1) P(x, 8, z, 'brown_mushroom_block'); }
// petits champignons rouges sur les flancs
const cap = (cx, cy, cz, r) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) if (a * a + b * b <= r * r + 1) M(cx + a, cy, cz + b, 'red_mushroom_block'); M(cx, cy + 1, cz, 'red_mushroom_block'); };
for (let y = 1; y <= 3; y++) M(6, y, -1, 'mushroom_stem'); cap(6, 4, -1, 1);
M(5, 1, -3, 'mushroom_stem'); M(5, 2, -3, 'red_mushroom_block'); M(6, 1, 2, 'mushroom_stem'); M(6, 2, 2, 'mushroom_stem'); M(6, 3, 2, 'shroomlight');
// lichen et champignons au sol
for (const [x, z] of [[4, -2], [3, -3], [5, -2], [7, 0], [4, 2]]) M(x, 0, z, 'mycelium');
M(4, 1, -2, 'brown_mushroom'); M(3, 1, -3, 'red_mushroom'); M(7, 1, 0, 'brown_mushroom'); M(5, 1, 0, 'mushroom_stem');
for (let y = 2; y <= 7; y += 2) M(3, y, -2, 'glow_lichen[north=false,south=true]');
// filaments qui pendent du chapeau
for (const [x, z, n] of [[-5, -2, 2], [5, -2, 3], [-6, 1, 2], [0, -3, 1]]) for (let k = 0; k < n; k++) P(x, 8 - k, z, k === n - 1 ? 'weeping_vines' : 'weeping_vines_plant');
voile();
