# -*- coding: utf-8 -*-
"""Style des mobs des Catacombes : ossuaires sous la cathedrale, ou l'on chante encore pour les morts. Os ivoire jaunis
et murs de cranes, pierre grise suintante, soutanes noires, surplis de lin jauni a dentelle, etoles violettes brodees
d'argent terni, cuir sang-de-boeuf des antiphonaires, cire des cierges. Lueurs : spectrale bleu pale (ames, voix) et
flamme de cierge doree."""
import entity_kit as ek
from entity_kit import pal, Mat, tatter

P_OS = pal('#3a3226', '#5a4e3a', '#7c6e52', '#a0916e', '#c2b48e', '#ddd2b0', '#f2ecd6')         # os ivoire jauni
P_SOUTANE = pal('#060509', '#0e0c12', '#17141c', '#221e28', '#2e2936', '#3e3848', '#524a5e')    # soutane noire, violacee
P_SURPLIS = pal('#46402f', '#6a634c', '#918a70', '#b6af94', '#d4ceb4', '#ebe6d2', '#faf7ec')    # lin jauni
P_ETOLE = pal('#16081e', '#2a1038', '#401a56', '#5a2878', '#783c9a', '#9a5ebc', '#c090dc')      # violet de careme
P_ARGENT = pal('#1c2024', '#33393f', '#4f575e', '#727b83', '#99a3aa', '#c3cbd0', '#e8eef0')     # argent terni
P_SPECTRE = pal('#141a34', '#223058', '#344a80', '#4e6aa8', '#7290cc', '#a2bce8', '#dbe8ff')    # lueur d'ame, bleu pale
P_CUIR = pal('#1a0806', '#2e100c', '#461a12', '#60261a', '#7c3624', '#9a4a32')                   # cuir sang-de-boeuf
P_PARCHEMIN = pal('#56462c', '#7c6844', '#a08a60', '#c0ac82', '#dacaa2', '#eee2c2', '#faf4e2')
P_CIERGE = pal('#6e2c04', '#b05a0a', '#e89a26', '#ffc850', '#ffe89a', '#fffbe6')
P_PIERRE = pal('#16171a', '#24262a', '#34373c', '#464a50', '#5a5f66', '#72787f', '#8e949a')     # pierre des catacombes
P_ROUGE = pal('#2a0606', '#4c0c0a', '#741612', '#9e221a', '#c43426')                            # rubrique (portees)

C = {'k': P_SOUTANE[0], 'K': (2, 2, 4), 'o': P_OS[4], 'O': P_OS[6], 'd': P_OS[1], 'D': P_OS[0],
     'v': P_SPECTRE[4], 'V': P_SPECTRE[6], 'w': P_SPECTRE[5], 'a': P_ARGENT[5], 'r': P_ROUGE[3], 'n': P_SOUTANE[1]}
GLOW = 'vVw'


def plis(depth=2):
    """Plis verticaux d'une etoffe : creux sombres, aretes claires, legere ondulation."""
    def d(f):
        if not f.side:
            return
        r = f.rng
        step = 3 if f.w >= 6 else 2
        for x0 in range(1 + r.randrange(2), f.w - 1, step):
            wob = r.random() * 6.28
            for y in range(f.h):
                x = x0 + (1 if (y + int(wob)) % 7 < 2 else 0)
                c0 = f.get(x, y)
                if c0[3] == 0:
                    continue
                f.px(x, y, tuple(max(0, v - 14 * depth) for v in c0[:3]))
                if f.ok(x - 1, y) and f.get(x - 1, y)[3]:
                    c1 = f.get(x - 1, y)
                    f.px(x - 1, y, tuple(min(255, v + 8 * depth) for v in c1[:3]))
    return d


def dentelle(f):
    """Dentelle au bas du surplis : festons (3 texels), rangee de jours (trous) au-dessus, picots clairs."""
    if not f.side:
        return
    h = f.h
    for x in range(f.w):
        wx, wy, wz = f.world(x, h - 1)
        k = int(wx + wz + 64) % 3
        if k == 1:
            f.clear(x, h - 1)                                   # creux entre deux festons
        else:
            f.px(x, h - 1, P_SURPLIS[6])
        f.px(x, h - 2, P_SURPLIS[5] if k != 1 else P_SURPLIS[3])
        if h >= 5:
            if int(wx + wz + 64) % 2 == 0:
                f.clear(x, h - 3)                               # jours
            else:
                f.px(x, h - 3, P_SURPLIS[6])
            f.px(x, h - 4, P_SURPLIS[2])


def lin_use(f):
    """Lin jauni : taches de cire et de moisissure, fils tires."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 40)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        if f.get(x, y)[3]:
            f.px(x, y, P_SURPLIS[2] if r.random() < 0.6 else P_PARCHEMIN[3])
    for _ in range(max(0, f.w * f.h // 70)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        if f.get(x, y)[3]:
            f.px(x, y, P_SURPLIS[6])


def broderie(f):
    """Etole : galon d'argent sur les bords, croix pattees et losanges brodes au fil d'argent."""
    if f.name != 'north':
        return
    for y in range(2, f.h - 4, 5):                               # croix brodees au fil d'argent
        f.px(0, y, P_ARGENT[5])
        f.px(1, y + 1, P_ARGENT[6])
        f.px(0, y + 1, P_ARGENT[4])
        f.px(1, y, P_ETOLE[5])
    for x in range(f.w):                                         # galon puis franges d'argent
        f.px(x, f.h - 3, P_ARGENT[5])
        f.px(x, f.h - 2, P_ARGENT[3] if x % 2 else P_ETOLE[1])
        if x % 2:
            f.clear(x, f.h - 1)
        else:
            f.px(x, f.h - 1, P_ARGENT[4])


def os_use(f):
    """Os : fines fissures brunes, porosites, aretes polies."""
    r = f.rng
    for _ in range(max(1, (f.w * f.h) // 30)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for k in range(r.randrange(1, 4)):
            f.px(x + (k if r.random() < 0.5 else 0), y + k, P_OS[1])
    for _ in range(max(0, f.w * f.h // 25)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_OS[2])


def filets_ame(f):
    """Brume d'ame : filets clairs qui descendent, de plus en plus effiloches vers le bas (trous)."""
    r = f.rng
    for x in range(f.w):
        if r.random() < 0.4:
            for y in range(r.randrange(max(1, f.h))):
                f.px(x, y, P_SPECTRE[3 + (y == 0)], glow=True)
    if not f.side:
        if f.name == 'down':
            for x in range(f.w):
                for y in range(f.h):
                    if r.random() < 0.5:
                        f.clear(x, y)
        return
    for x in range(f.w):
        for y in range(f.h):
            if r.random() < 0.55 * (y + 1) / f.h:
                f.clear(x, y)


def neumes(f):
    """Pages d'antiphonaire : portee rouge a 4 lignes, neumes carres noirs, lettrine bleue."""
    if f.name != 'up':
        return
    r = f.rng
    for y in range(1, f.h - 1, 3):
        for x in range(f.w):
            f.px(x, y, P_ROUGE[2] if (x + y) % 2 else P_ROUGE[3])
        x = r.randrange(f.w)
        for k in range(r.randrange(1, 3)):
            if f.ok(x + k, y - 1):
                f.px(x + k, y - 1, P_SOUTANE[1])
    if f.w >= 3 and f.h >= 3:
        f.px(0, 0, P_SPECTRE[3])
        f.px(1, 0, P_SPECTRE[2])


def ferrures(f):
    """Reliure : coins de laiton terni, nervures du dos."""
    if f.w < 2 or f.h < 1:
        return
    for (x, y) in ((0, 0), (f.w - 1, 0), (0, f.h - 1), (f.w - 1, f.h - 1)):
        f.px(x, y, P_ARGENT[4])
    if f.name in ('up', 'down') and f.w >= 4:
        f.px(f.w // 2, f.h // 2, P_ARGENT[5])
        f.px(f.w // 2 - 1, f.h // 2, P_ARGENT[3])


# ---------------------------------------------------------------------------------------------- Chantre
SOUTANE = Mat(P_SOUTANE, level=0.5, noise=0.12, scale=(2, 4), grad=0.35, up=0.2, down=-0.3, rim=0.08, decos=[plis(2)])
SOUTANE_BAS = Mat(P_SOUTANE, level=0.48, noise=0.15, scale=(2, 4), grad=0.3, up=0.15, rim=0.06, decos=[plis(2), tatter(4, 3, 0.08)])
SURPLIS = Mat(P_SURPLIS, level=0.55, noise=0.1, scale=(2, 4), grad=0.3, up=0.2, down=-0.35, rim=0.1, decos=[plis(1), lin_use])
SURPLIS_DENTELLE = Mat(P_SURPLIS, level=0.55, noise=0.1, scale=(2, 4), grad=0.3, up=0.2, down=-0.35, rim=0.06, decos=[plis(1), lin_use, dentelle])
ETOLE = Mat(P_ETOLE, level=0.5, noise=0.12, scale=2.0, grad=0.25, up=0.2, rim=0.05, decos=[broderie])
CRANE = Mat(P_OS, level=0.62, noise=0.14, scale=1.5, grad=0.35, up=0.25, down=-0.3, rim=0.12, decos=[os_use])
OS = Mat(P_OS, level=0.6, noise=0.15, scale=1.5, grad=0.3, up=0.2, rim=0.1, decos=[os_use])
CAPUCHON = Mat(P_SOUTANE, level=0.55, noise=0.1, scale=(2, 3), grad=0.4, up=0.25, down=-0.4, rim=0.12, decos=[plis(1), tatter(2, 5, 0.03)])
ARGENT = Mat(P_ARGENT, level=0.55, noise=0.25, scale=1.0, grad=0.3, up=0.2, rim=0.2, speck=0.05)
AME = Mat(P_SPECTRE, level=0.22, noise=0.25, scale=1.5, grad=0.6, glow=True, decos=[filets_ame])
GORGE = Mat(P_SPECTRE, level=0.85, noise=0.1, scale=1.0, grad=0.1, glow=True)
CUIR = Mat(P_CUIR, level=0.5, noise=0.2, scale=1.5, grad=0.25, up=0.15, rim=0.15, decos=[ferrures])
PAGES = Mat(P_PARCHEMIN, level=0.65, noise=0.12, scale=1.5, grad=0.2, up=0.25, rim=0.08, decos=[neumes])
SIGNET = Mat(P_ETOLE, level=0.6, noise=0.1, scale=1.0, grad=0.2)


# ---------------------------------------------------------------------------------------------- Gargouillard
P_LICHEN = pal('#2a3316', '#3e4a1e', '#56642a', '#728238', '#90a04a', '#b0bc66')
P_PLOMB = pal('#10221e', '#1a3a32', '#28584a', '#3a7a66', '#56a088', '#86c8ae')                 # plomb vert-de-gris
P_ROCHE = pal('#1e1e22', '#302f34', '#454448', '#5c5b5e', '#757375', '#8f8c8b', '#aba7a2', '#c8c3ba')     # calcaire gris


def coulures(f):
    """Coulures d'eau de pluie : trainees verticales sombres qui partent du haut, un peu de vert au bout."""
    if not f.side:
        return
    r = f.rng
    for _ in range(max(1, f.w // 3)):
        x = r.randrange(f.w)
        n = r.randrange(f.h // 3 + 1, f.h + 1)
        for y in range(n):
            c0 = f.get(x, y)
            if c0[3] == 0:
                continue
            k = 0.86 if y < n - 2 else 0.92
            f.px(x, y, tuple(int(v * k) for v in c0[:3]))
        if n < f.h and r.random() < 0.5:
            f.px(x, n, P_LICHEN[2])


def lichen(f):
    """Lichen et mousse : amas jaune-vert plus denses sur le dessus et le haut des faces."""
    r = f.rng
    dens = 0.035 if f.name == 'up' else 0.01 if f.side else 0.0
    for _ in range(int(f.w * f.h * dens) + (1 if f.name == 'up' else 0)):
        x, y = r.randrange(f.w), r.randrange(max(1, f.h if f.name == 'up' else f.h // 2 + 1))
        for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0)):
            if r.random() < 0.7:
                f.px(x + dx, y + dy, P_LICHEN[r.randrange(2, 6)])


def eclats_pierre(f):
    """Pierre ebrechee : aretes claires usees, petits eclats sombres, quelques fissures."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 10)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_ROCHE[2])
        if r.random() < 0.5:
            f.px(x + 1, y, P_ROCHE[6])
    if f.side and f.w * f.h >= 30:
        x, y = r.randrange(f.w), r.randrange(f.h)
        for k in range(r.randrange(3, 7)):
            f.px(x, y, P_ROCHE[0])
            x += r.choice((-1, 0, 1))
            y += 1


def nervures(f):
    """Aile de chauve-souris sculptee : trois nervures saillantes en eventail depuis le coin avant-haut, membrane creusee
    entre elles, bord de fuite festonne (decoupe entre les nervures)."""
    if f.name in ('up', 'down'):
        return
    (x0, y0, z0), (w, h, d) = f.cube.frm, f.cube.size
    top, front, back = y0 + h, z0, z0 + d
    ribs = [front + d * k for k in (0.3, 0.62, 0.95)]
    for i in range(f.w):
        for j in range(f.h):
            _, wy, wz = f.world(i, j)
            u = (top - wy) / h                                   # 0 en haut, 1 en bas
            if u < 0.08:
                continue
            best = min(abs(wz - (front + (rz - front) * u)) for rz in ribs)
            if best < 0.55:
                f.px(i, j, P_ROCHE[6] if best < 0.3 else P_ROCHE[5])
            elif best < 1.3:
                c0 = f.get(i, j)
                if c0[3]:
                    f.px(i, j, tuple(int(v * 0.8) for v in c0[:3]))
            # feston : entre deux nervures, le bas est decoupe en arc
            rz_at = sorted([front + (rz - front) * u for rz in ribs])
            gaps = [(a, b) for a, b in zip([front] + rz_at, rz_at)]
            for a_, b_ in gaps:
                if a_ < wz < b_:
                    mid = 1 - abs((wz - (a_ + b_) / 2) / max(0.5, (b_ - a_) / 2))
                    if u > 1 - 0.32 * mid:
                        f.clear(i, j)


def plomb_use(f):
    """Plomb vert-de-gris : taches claires de vert-de-gris, coulures blanchatres."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 8)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_PLOMB[r.randrange(3, 6)])


PIERRE = Mat(P_ROCHE, level=0.6, noise=0.14, scale=2.5, grad=0.35, up=0.2, down=-0.3, rim=0.12, speck=0.015, decos=[eclats_pierre, coulures, lichen])
PIERRE_TETE = Mat(P_ROCHE, level=0.62, noise=0.12, scale=2.0, grad=0.4, up=0.25, down=-0.35, rim=0.15, speck=0.015, decos=[eclats_pierre, coulures, lichen])
PIERRE_SOMBRE = Mat(P_ROCHE, level=0.42, noise=0.12, scale=1.5, grad=0.3, up=0.15, rim=0.12, speck=0.01)
AILE_PIERRE = Mat(P_ROCHE, level=0.5, noise=0.1, scale=2.0, grad=0.3, up=0.2, rim=0.05, decos=[coulures, nervures])
PLOMB = Mat(P_PLOMB, level=0.45, noise=0.2, scale=1.0, grad=0.25, up=0.2, rim=0.2, decos=[plomb_use])
CROC = Mat(P_OS, level=0.55, noise=0.1, scale=1.0, grad=0.3, up=0.2, rim=0.1)
GRIFFE_P = Mat(P_ROCHE, level=0.3, noise=0.15, scale=1.0, grad=0.4, up=0.3, rim=0.2)


# ---------------------------------------------------------------------------------------------- Flagellant
P_SAC = pal('#1e140c', '#302014', '#46301e', '#5e4228', '#785636', '#946e48', '#b08a60')        # toile de sac
P_CHAIR = pal('#221a1a', '#3a2e2c', '#544442', '#6e5c56', '#8a766c', '#a69084', '#c2ac9c')       # chair morte, cendree
P_ROUILLE = pal('#160c08', '#2a1610', '#442418', '#603420', '#7e4a2a', '#9e6638', '#c08850')     # fer rouille
P_FER = pal('#121214', '#1e1f22', '#2e3034', '#43464b', '#5c6066', '#7a7f86', '#9ea3aa')
P_CORDE = pal('#2e2214', '#4a3820', '#685030', '#866a42', '#a48858', '#c2a876')
P_BOIS = pal('#1c120a', '#2e1e10', '#463018', '#5e4222', '#7a5830')
P_BRAISE = pal('#3a0804', '#6e1006', '#a8200a', '#e04410', '#ff7a2a', '#ffb070', '#ffe2c0')


def trame(f):
    """Toile de sac : trame croisee (fils sombres un sur deux), quelques fils tires plus clairs, reprises grossieres."""
    r = f.rng
    for y in range(f.h):
        for x in range(f.w):
            c0 = f.get(x, y)
            if c0[3] == 0:
                continue
            if (x + y) % 2 == 0 and (x % 3 == 0 or y % 3 == 0):
                f.px(x, y, tuple(int(v * 0.84) for v in c0[:3]))
    for _ in range(max(1, f.w * f.h // 45)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for k in range(r.randrange(2, 4)):
            if f.get(x + k, y)[3]:
                f.px(x + k, y, P_SAC[5])
    if f.side and f.w * f.h > 40 and r.random() < 0.7:          # reprise grossiere au gros fil
        x, y = r.randrange(1, max(2, f.w - 1)), r.randrange(1, max(2, f.h - 1))
        for k in range(3):
            f.px(x, y + k, P_CORDE[4])
            f.px(x - 1 + 2 * (k % 2), y + k, P_CORDE[2])


def cicatrices(f):
    """Chair morte : cicatrices de flagellation (estafilades sombres en diagonale, bourrelets clairs), taches violacees."""
    r = f.rng
    if f.w * f.h < 6:
        return
    n = (f.w * f.h) // 40
    for _ in range(n):
        x, y = r.randrange(f.w), r.randrange(f.h)
        dx = r.choice((-1, 1))
        for k in range(r.randrange(3, 7)):
            f.px(x, y, P_ROUGE[1])
            f.px(x, y - 1, P_CHAIR[5])
            x += dx
            y += 1 if r.random() < 0.4 else 0
    for _ in range(max(0, f.w * f.h // 40)):
        f.px(r.randrange(f.w), r.randrange(f.h), (92, 70, 86))


def dos_lacere(f):
    """Dos flagelle : estafilades en diagonale croisees (sang frais au milieu, croute sombre autour), gouttes qui coulent ;
    cotes saillantes sur les flancs, sternum et ventre creux devant."""
    r = f.rng
    if f.name == 'south':
        for k in range(3):
            dx = 1 if k % 2 == 0 else -1
            x = r.randrange(0, 3) if dx > 0 else f.w - 1 - r.randrange(0, 3)
            y = r.randrange(0, f.h - 5)
            for _ in range(r.randrange(5, 8)):
                f.px(x, y, P_ROUGE[4] if r.random() < 0.6 else P_ROUGE[3])
                f.px(x, y - 1, P_ROUGE[1])
                x += dx
                y += 1
            if r.random() < 0.8:
                for j in range(1, r.randrange(2, 4)):
                    f.px(x, y + j - 1, P_ROUGE[2])
    elif f.name in ('east', 'west') and f.h >= 8:
        for y in range(f.h // 4, f.h * 3 // 4, 2):
            for x in range(f.w):
                f.px(x, y, P_CHAIR[2])
    elif f.name == 'north' and f.h >= 8:
        cx = f.w // 2
        for y in range(1, f.h // 2):                                # sternum
            f.px(cx, y, P_CHAIR[5])
        for y in range(f.h // 4, f.h // 2 + 1, 2):                  # cotes qui saillent sous la peau
            for x in list(range(0, cx - 1)) + list(range(cx + 2, f.w)):
                if abs(x - cx) < 4 or y < f.h // 2:
                    f.px(x, y, P_CHAIR[2])
        for y in range(f.h // 2 + 1, f.h - 1):                      # ventre creux
            for x in range(1, f.w - 1):
                c = f.get(x, y)
                f.px(x, y, tuple(int(v * 0.82) for v in c[:3]))


def maillons(f):
    """Chaine : maillons alternes (anneau clair / tranche sombre) le long de la plus grande dimension, rouille aux jointures."""
    vertical = f.h >= f.w
    n = f.h if vertical else f.w
    for k in range(n):
        lit = (k // 2) % 2 == 0
        for j in range(f.w if vertical else f.h):
            x, y = (j, k) if vertical else (k, j)
            if lit:
                f.px(x, y, P_FER[5] if k % 2 == 0 else P_FER[3])
            else:
                f.px(x, y, P_FER[1] if j == 0 else P_ROUILLE[3])


def rouille(f):
    """Fer rouille : coulures et plaques de rouille, piqures sombres, aretes plus claires."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 5)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_ROUILLE[r.randrange(2, 6)])
    for _ in range(max(0, f.w * f.h // 12)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_FER[1])


SAC = Mat(P_SAC, level=0.5, noise=0.15, scale=(2, 3), grad=0.3, up=0.2, down=-0.3, rim=0.1, decos=[trame])
CHAIR_TORSE = Mat(P_CHAIR, level=0.48, noise=0.12, scale=1.5, grad=0.35, up=0.2, rim=0.1, decos=[dos_lacere])
MANTELET = Mat(P_SAC, level=0.5, noise=0.15, scale=(2, 3), grad=0.3, up=0.2, down=-0.3, rim=0.1, decos=[trame, tatter(2, 5, 0.04)])
SAC_BAS = Mat(P_SAC, level=0.46, noise=0.16, scale=(2, 3), grad=0.3, up=0.15, rim=0.08, decos=[trame, tatter(4, 7, 0.06)])
CAPUCHE_SAC = Mat(P_SAC, level=0.44, noise=0.12, scale=(2, 3), grad=0.4, up=0.25, down=-0.4, rim=0.12, decos=[trame, tatter(2, 9, 0.02)])
CHAIR = Mat(P_CHAIR, level=0.46, noise=0.15, scale=1.5, grad=0.3, up=0.2, rim=0.1, decos=[cicatrices])
CHAINE = Mat(P_FER, level=0.5, noise=0.1, scale=1.0, grad=0.2, up=0.2, rim=0.0, dither=False, decos=[maillons])
FER_ROUILLE = Mat(P_FER, level=0.5, noise=0.2, scale=1.0, grad=0.3, up=0.25, rim=0.2, decos=[rouille])
CORDE_C = Mat(P_CORDE, level=0.55, noise=0.2, scale=1.0, grad=0.2, up=0.2, rim=0.1, decos=[plis(1)])
BOIS_C = Mat(P_BOIS, level=0.55, noise=0.25, scale=(1, 3), grad=0.2, up=0.2, rim=0.15)


# ---------------------------------------------------------------------------------------------- Ossecolosse
CRANE_MINI = ['.ooo.', 'ooooo', 'oKoKo', 'ooKoo', '.dOd.']


def cranes(density=0.5, seed=0):
    """Amas de cranes : petits cranes (5 x 5) poses en quinconce sur la face, orbites noires, ombre dessous ; entre eux,
    os longs et poussiere sombre."""
    cols = {'o': P_OS[5], 'K': P_OS[0], 'd': P_OS[2], 'O': P_OS[4]}

    def d(f):
        if f.w < 5 or f.h < 5:
            return
        r = f.rng
        for y in range(f.h):                                            # fond : os enchevetres dans l'ombre
            for x in range(f.w):
                f.px(x, y, P_OS[1 + ((x * 3 + y * 5 + seed) % 9 == 0)])
        for gy in range(0, f.h - 4, 4):
            for gx in range((gy // 4) % 2 * 3 - 2, f.w - 3, 5 + r.randrange(2)):
                if r.random() > density or gx < 0:
                    continue
                lit, ame = r.random() < 0.5, r.random() < 0.3
                for j, row in enumerate(CRANE_MINI):
                    for i, ch in enumerate(row):
                        if ch != '.':
                            c = cols[ch]
                            if ch == 'o' and (j == 0 or (lit and i < 2)):
                                c = P_OS[6]
                            if ch == 'K' and ame and j == 2:
                                f.px(gx + i, gy + j, P_SPECTRE[5], glow=True)
                                continue
                            f.px(gx + i, gy + j, c)
                f.px(gx + 2, gy + 5, P_OS[1])
    return d


def cotes(f):
    """Cage thoracique ouverte : cotes horizontales (os clair, arete du dessus plus claire) separees par des jours (texture
    decoupee : on voit l'ame qui brule dedans), sternum devant, colonne vertebrale derriere."""
    if f.name in ('up', 'down'):
        return
    cx = f.w // 2
    for y in range(f.h):
        gap = y % 3 == 2 and 1 < y < f.h - 1
        for x in range(f.w):
            spine = f.name in ('north', 'south') and abs(x - cx + 0.5) < (1.5 if f.name == 'south' else 1.0)
            if gap and not spine:
                f.clear(x, y)
            elif y % 3 == 0 and not spine:
                f.px(x, y, P_OS[6] if (x + y) % 5 else P_OS[5])
            elif spine:
                f.px(x, y, P_OS[3] if y % 2 else P_OS[5])


def vertebres(f):
    """Vertebres : anneaux d'os empiles (bourrelet clair, joint sombre)."""
    for y in range(f.h):
        for x in range(f.w):
            if y % 3 == 2:
                f.px(x, y, P_OS[1])
            elif y % 3 == 0:
                f.px(x, y, P_OS[6])


TAS_CRANES = Mat(P_OS, level=0.34, noise=0.06, scale=1.5, grad=0.4, up=0.25, down=-0.4, rim=0.1, decos=[cranes(0.85)])
POING_CRANES = Mat(P_OS, level=0.38, noise=0.06, scale=1.5, grad=0.35, up=0.25, down=-0.3, rim=0.12, decos=[cranes(0.9, 3)])
CAGE = Mat(P_OS, level=0.55, noise=0.12, scale=1.5, grad=0.3, up=0.2, down=-0.3, rim=0.08, decos=[cotes])
VERTEBRE = Mat(P_OS, level=0.55, noise=0.1, scale=1.0, grad=0.3, up=0.2, rim=0.1, decos=[vertebres])
OS_LONG = Mat(P_OS, level=0.56, noise=0.1, scale=(1, 3), grad=0.45, up=0.25, rim=0.12, decos=[os_use])
AME_COEUR = Mat(P_SPECTRE, level=0.7, noise=0.25, scale=1.5, grad=0.4, glow=True, decos=[filets_ame])


# ---------------------------------------------------------------------------------------------- Encensier
P_POURPRE = pal('#1a0406', '#300810', '#4a0e18', '#661622', '#82202c', '#a03038', '#c04a46')      # pourpre de chape
P_OR = pal('#3a2608', '#5e400e', '#8a6216', '#b48a22', '#dab238', '#f4d868', '#fff2ac')           # or terni


def orfroi(f):
    """Orfroi : bande brodee d'or au bas et le long des bords de la chape (croix et points)."""
    if f.name in ('up', 'down') or f.w < 3 or f.h < 4:
        return
    for x in range(f.w):
        for y in (f.h - 3, f.h - 1):
            f.px(x, y, P_OR[4] if x % 2 else P_OR[3])
        f.px(x, f.h - 2, P_OR[5] if x % 4 == 1 else P_OR[2])
    if f.side:
        for y in range(f.h - 3):
            for x in (0, f.w - 1):
                f.px(x, y, P_OR[4] if y % 3 else P_OR[2])


def ajours(f):
    """Couvercle d'encensoir : ajours en losange ou rougeoient les braises."""
    if f.name in ('up', 'down'):
        return
    for y in range(f.h):
        for x in range(f.w):
            if (x + y) % 3 == 0 and 0 < y < f.h - 1 and 0 < x < f.w - 1:
                f.px(x, y, P_BRAISE[5 if (x * y) % 2 else 4], glow=True)


CHAPE = Mat(P_POURPRE, level=0.5, noise=0.1, scale=(2, 4), grad=0.35, up=0.2, down=-0.3, rim=0.1, decos=[plis(2), orfroi])
CHAPE_UNIE = Mat(P_POURPRE, level=0.52, noise=0.1, scale=(2, 4), grad=0.3, up=0.2, down=-0.3, rim=0.1, decos=[plis(1)])
OR = Mat(P_OR, level=0.55, noise=0.15, scale=1.0, grad=0.35, up=0.3, down=-0.3, rim=0.25, speck=0.05)
CUVE = Mat(P_OR, level=0.45, noise=0.12, scale=1.0, grad=0.3, up=0.2, rim=0.2, decos=[ajours])
BRAISES = Mat(P_BRAISE, level=0.75, noise=0.3, scale=1.0, grad=0.1, glow=True)
