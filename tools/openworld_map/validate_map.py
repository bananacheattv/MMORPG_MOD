"""Contrôle de cohérence de la carte 1600 : « rien n'est posé au hasard ».
Usage : python validate_map.py --out <dossier de génération> [--report fichier.md]
Lit blocks.npy, terrain.npz, map.json et world_npcs.json ; échoue (code 1) au moindre écart."""
import argparse, json, math
from pathlib import Path
import numpy as np
from world import HALF, SIZE, YMIN, REGIONS, BIOME_NAMES
from layout import NEW_SITES

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True); ap.add_argument('--report', type=Path)
    args = ap.parse_args(); out = args.out
    a = np.load(out / 'blocks.npy', mmap_mode='r'); t = np.load(out / 'terrain.npz'); m = json.loads((out / 'map.json').read_text(encoding='utf-8'))
    pal = m['palette']; air = pal.index('minecraft:air')
    water_ids = {i for i, n in enumerate(pal) if n.startswith('minecraft:water') or n.startswith('minecraft:lava')}
    soft = {i for i, n in enumerate(pal) if any(k in n for k in ['short_grass', 'fern', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'dead_bush', 'snow[', '_bud', 'end_rod', 'brown_mushroom', 'red_mushroom'])} | {air}
    regions, mix, water, roads, padh = t['regions'], t['mix'], t['water'], t['roads'], t['pad_height']
    def B(x, y, z): return int(a[y - YMIN, z + HALF, x + HALF])
    def disk(x, z, r):
        zz, xx = np.ogrid[-r:r + 1, -r:r + 1]; msk = xx * xx + zz * zz <= r * r
        return (slice(z + HALF - r, z + HALF + r + 1), slice(x + HALF - r, x + HALF + r + 1)), msk
    errors, lines = [], []
    def check(ok, msg):
        lines.append(('✅ ' if ok else '❌ ') + msg)
        if not ok: errors.append(msg)
    # 1. Les 15 constructions de biome
    footprints = []
    for s in NEW_SITES:
        x, z, r, rid = s['x'], s['z'], s['r'], s['rid']; y = m['site_y'][s['id']]
        sl, msk = disk(x, z, r)
        core = mix[rid][sl][msk]
        check(regions[z + HALF, x + HALF] == rid and core.min() >= 85, f"{s['name']} : au cœur de « {REGIONS[rid]} » (mélange minimal {core.min()} %)")
        flat = (padh[sl][msk] == y).mean()
        check(flat >= .97, f"{s['name']} : socle nivelé à y={y} sur {flat*100:.0f} % du rayon {r}")
        if not s.get('island'):
            check(not (water[sl][msk] > -200).any(), f"{s['name']} : hors de l'eau")
        else:
            check((water[disk(x, z, r + 24)[0]] > -200).any(), f"{s['name']} : îlot voulu, entouré d'eau du marais")
        rs, rm = disk(x, z, r + 8)
        check(roads[rs][rm].any(), f"{s['name']} : relié par un sentier ({s['link']})")
        sg = [g for g in m['signs'] if math.hypot(g['x'] - x, g['z'] - z) <= r + 26 and g['lines'][0]]
        check(bool(sg), f"{s['name']} : panneau d'entrée « {sg[0]['lines'][0] if sg else '—'} »")
        footprints.append((s['name'], x, z, r))
    # 1 bis. Les lieux d'origine (villages, monuments, haltes, mines, jardins) restent dans la région de leur thème
    for p in m['pois']:
        if p['kind'] in ('village', 'monument', 'halte d’exploration', 'grotte', 'jardin', 'site naturel') and not p.get('site') and p['region'] in REGIONS:
            rid = REGIONS.index(p['region']); x, z = p['x'], p['z']
            ok = regions[z + HALF, x + HALF] == rid and mix[rid, z + HALF, x + HALF] >= 70
            if not ok: check(False, f"{p['name']} hors de sa région ({REGIONS[regions[z + HALF, x + HALF]]})")
    check(True, "Lieux d'origine : chacun dans la région de son thème (mélange ≥ 70 % au centre)")
    # 2. Aucun recouvrement entre constructions, villages, monuments et haltes
    for p in m['pois']:
        if p['kind'] in ('village', 'monument', 'halte d’exploration', 'grotte', 'jardin', 'site naturel') and not p.get('site'):
            footprints.append((p['name'], p['x'], p['z'], 30 if p['kind'] in ('village', 'monument') else 12))
    seen = set()
    for i, (n1, x1, z1, r1) in enumerate(footprints[:len(NEW_SITES)]):
        for n2, x2, z2, r2 in footprints:
            if n1 == n2 or (n1, n2) in seen: continue
            seen.add((n2, n1)); d = math.hypot(x1 - x2, z1 - z2)
            if d < r1 + r2 + 8: check(False, f"{n1} trop proche de {n2} ({d:.0f} blocs)")
    check(True, f"{len(NEW_SITES)} constructions de biome sans recouvrement avec {len(footprints) - len(NEW_SITES)} autres lieux")
    # 3. Chaque bâtiment et monument repose sur un sol plein (pas de construction flottante ni enterrée)
    bad = []
    def solid(x, y, z): v = B(x, y, z); return v != air and v not in water_ids and v not in soft
    for p in m['pois']:
        x, y, z = int(p['x']), int(p['y']), int(p['z'])
        if not (-HALF < x < HALF - 1 and -HALF < z < HALF - 1): bad.append(p['name']); continue
        if p.get('site') or p['kind'] in ('site naturel',):
            # bassin, cratère ou caldeira au centre : on contrôle le sol du parvis, à 4 points du bord du socle
            rr = p.get('radius', 20) - 3
            pts = [(x + dx, z + dz) for dx, dz in ((rr, 0), (-rr, 0), (0, rr), (0, -rr))]
            ok = sum(solid(px, int(t['height'][pz + HALF, px + HALF]), pz) for px, pz in pts) >= 3
        elif p['kind'] == 'jardin':
            ok = solid(x + 2, y - 1, z)          # le centre d'un champ est une rigole d'irrigation
        else:
            ok = solid(x, y - 1, z) or p['kind'] == 'pont'
        if not ok: bad.append(f"{p['name']} ({x},{y},{z})")
    check(not bad, f"{len(m['pois'])} repères posés sur un sol plein" + (f" — en défaut : {bad[:6]}" if bad else ''))
    # 4. Arrivée et bordure
    check(B(0, 83, 0) not in soft and B(0, 84, 0) == air and B(0, 85, 0) == air, "Arrivée 0 / 84 / 0 libre sur sol plein")
    # 5. Biomes : chaque région garde son biome majoritaire, les bandes de transition existent
    bio = t['biomes']; pairs_ok = []
    from world import TRANSITION_BIOME
    for (ra, rb), name in TRANSITION_BIOME.items():
        touching = ((mix[ra] > 25) & (mix[rb] > 25)).sum()
        if touching < 2000: continue
        n = int((bio == BIOME_NAMES.index(name)).sum()); pairs_ok.append(n > 0)
        check(n > 0, f"Lisière {REGIONS[ra].split(' ')[0]} / {REGIONS[rb].split(' ')[0]} : biome de transition {name.split(':')[1]} ({n} cases)")
    # 6. PNJ de quêtes : sol plein, deux blocs d'air, hors eau, hors bâtiment
    npcs = json.loads((Path(__file__).resolve().parents[2] / 'src/main/resources/data/mmorpg/lore/world_npcs.json').read_text(encoding='utf-8'))
    badn, nn = [], 0
    houses = [(p['x'], p['z'], p.get('size', [5, 0, 5])) for p in m['pois'] if p['kind'] in ('bâtiment',)]
    for n in npcs['npcs']:
        if n.get('dim') != 'openworld': continue
        nn += 1; ax, az = npcs['regions'][n['region']]; x, z = ax + n['dx'], az + n['dz']
        if not (-HALF < x < HALF - 1 and -HALF < z < HALF - 1): badn.append(n['quest']); continue
        col = a[:, z + HALF, x + HALF]; top = int(np.max(np.nonzero((col != air) & ~np.isin(col, list(soft)))[0])) + YMIN
        ok = B(x, top, z) not in water_ids and B(x, top + 1, z) in soft and B(x, top + 2, z) in soft
        ok &= not any(abs(x - hx) <= sx // 2 + 1 and abs(z - hz) <= sz // 2 + 1 for hx, hz, (sx, _, sz) in houses)
        if not ok: badn.append(f"{n['quest']} ({x},{top},{z})")
    check(not badn, f"{nn} PNJ de quêtes posés sur sol libre, hors eau et hors bâtiment" + (f" — en défaut : {badn[:6]}" if badn else ''))
    rep = '# Contrôle de cohérence de la carte 1600\n\n' + '\n'.join('- ' + l for l in lines) + f"\n\n**Résultat : {'PASS' if not errors else 'ÉCHEC'}** ({len(errors)} écart(s)).\n"
    print(rep)
    if args.report: args.report.write_text(rep, encoding='utf-8')
    raise SystemExit(1 if errors else 0)

if __name__ == '__main__': main()
