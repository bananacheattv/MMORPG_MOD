# -*- coding: utf-8 -*-
"""Style des mobs du Tombeau des Sables : necropole d'un roi oublie sous les dunes. Or bruni des sarcophages, lapis-lazuli
profond incruste, faience turquoise, cornaline rouge, gres ocre des colonnes, argile cuite des serviteurs, lin jauni des
bandelettes, noir de bitume. Lueurs : or solaire (yeux, disques) et turquoise (faience, hieroglyphes)."""
import entity_kit as ek
from entity_kit import pal, Mat, cracks

P_OR = pal('#2e1c04', '#5a3808', '#8c5a10', '#bf8418', '#e2aa2c', '#f6cc58', '#fff0a8')        # or bruni
P_LAPIS = pal('#060a24', '#0c1640', '#14245e', '#1e367e', '#2c4ea0', '#4a70c4', '#7c9ae0')      # lapis-lazuli
P_FAIENCE = pal('#06302c', '#0c5048', '#16766a', '#26a08c', '#48c8b0', '#8ae8d4', '#d0fff4')    # faience turquoise
P_CORNALINE = pal('#2a0604', '#520e08', '#7e1a0e', '#ac2c16', '#d4482a', '#f07a4e', '#ffb490')
P_GRES = pal('#3a2614', '#5c3e22', '#7e5a34', '#a07a4a', '#c09a64', '#dcbc84', '#f2dcaa')       # gres ocre
P_ARGILE = pal('#2c1408', '#4a2210', '#6c3418', '#8e4a22', '#ae6430', '#c88048', '#e0a26a')     # argile cuite
P_LIN = pal('#3a3222', '#5c5038', '#807252', '#a49470', '#c4b490', '#ded0ae', '#f2e8cc')         # lin jauni
P_BITUME = pal('#050404', '#0e0c0a', '#1a1612', '#28221c', '#3a3228')
P_SABLE = pal('#6c5030', '#8e6c42', '#ae8a56', '#cca86e', '#e4c68a', '#f6e2ae')
P_SOLEIL = pal('#6e3a04', '#b06a0a', '#e8a018', '#ffcc3c', '#ffe88a', '#fffbe0')

C = {'k': P_BITUME[1], 'K': (2, 2, 2), 'S': P_SOLEIL[5], 's': P_SOLEIL[4], 'o': P_SOLEIL[3], 't': P_FAIENCE[5], 'T': P_FAIENCE[6], 'r': P_CORNALINE[5]}
GLOW = 'SsotT'


def poli_or(f):
    """Or bruni : reflets clairs en biais, aretes usees plus claires, petites rayures sombres."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 5)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for k in range(r.randrange(2, 5)):
            f.px(x + k, y - k, P_OR[6] if k == 0 else P_OR[5])
    for _ in range(max(0, f.w * f.h // 50)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_OR[2])


def incrustes(stripes=2, dots=True):
    """Incrustations : bandes de lapis serties d'or (filet clair), points de faience turquoise qui luisent."""
    def d(f):
        r = f.rng
        if f.name == 'down':
            return
        if f.name == 'up':
            n = stripes
            for k in range(n):
                x = (k + 1) * f.w // (n + 1)
                for y in range(1, f.h - 1):
                    f.px(x, y, P_LAPIS[3 + (y % 3 == 0)])
                    f.px(x - 1, y, P_OR[6])
                    f.px(x + 1, y, P_OR[1])
            if dots:
                for y in range(2, f.h - 2, 4):
                    f.px(f.w // 2, y, P_FAIENCE[5], glow=True)
        elif f.h >= 3:
            y = f.h // 2
            for x in range(f.w):
                f.px(x, y, P_LAPIS[3] if (x // 2) % 2 else P_LAPIS[4])
                f.px(x, y - 1, P_OR[6])
                if dots and x % 4 == 2:
                    f.px(x, y, P_FAIENCE[5], glow=True)
    return d


def hieroglyphes(color=None, glow=True):
    """Colonne de petits signes graves (ibis, oeil, ankh, vagues) sur les faces laterales."""
    signs = [((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)),                 # ankh
             ((0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (2, 2)),         # oeil stylise
             ((0, 0), (1, 1), (2, 0), (0, 2), (2, 2)),                 # vagues
             ((0, 0), (0, 1), (1, 1), (2, 1), (2, 2))]                 # ibis
    def d(f):
        if not f.side or f.w < 4 or f.h < 4:
            return
        r = f.rng
        c = color or P_FAIENCE[4]
        for y0 in range(1, f.h - 3, 4):
            for x0 in range(1, f.w - 3, 4):
                if r.random() < 0.55:
                    for dx, dy in r.choice(signs):
                        f.px(x0 + dx, y0 + dy, c, glow=glow)
    return d


def chitine_reflets(f):
    """Chitine noire bleutee : reflets lapis sur le dessus, joints sombres."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 18)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_LAPIS[r.choice((2, 3))])


def grains(n=0.06):
    def d(f):
        r = f.rng
        for _ in range(int(f.w * f.h * n)):
            f.px(r.randrange(f.w), r.randrange(f.h), P_SABLE[r.choice((0, 1, 4))])
    return d


# ------------------------------------------------------------------------------------------------ Scarabor
# Scarabee sacre geant, carapace d'or bruni incrustee de lapis comme un pectoral royal ; dessous de chitine noire,
# pattes dentees noires et or, yeux de cornaline qui luisent, chaperon en eventail dentele qui fouille le sable.
OR = Mat(P_OR, level=0.6, noise=0.15, scale=2, grad=0.35, up=0.25, down=-0.35, rim=0.22, decos=[poli_or])
ELYTRE = Mat(P_OR, level=0.62, noise=0.12, scale=2, grad=0.35, up=0.22, down=-0.4, rim=0.25, decos=[poli_or, incrustes(2, True)])
PRONOTUM = Mat(P_OR, level=0.56, noise=0.15, scale=2, grad=0.3, up=0.2, down=-0.4, rim=0.25, decos=[poli_or, incrustes(1, True)])
CHITINE = Mat(P_BITUME, level=0.5, noise=0.2, scale=1, grad=0.2, up=0.2, rim=0.15, decos=[chitine_reflets])
PATTE = Mat(P_BITUME, level=0.55, noise=0.2, scale=1, grad=0.25, up=0.2, rim=0.2)
LAPIS = Mat(P_LAPIS, level=0.55, noise=0.2, scale=1, grad=0.2, up=0.2, rim=0.15)
CORNALINE = Mat(P_CORNALINE, level=0.75, noise=0.1, glow=True)
AILE = Mat(pal('#3a2a10', '#6a5228', '#9a8250', '#c8b484', '#e8dcb8'), level=0.6, noise=0.08, scale=1, grad=0.0, up=0.0, down=0.0,
           )


# ------------------------------------------------------------------------------------------------ Sphinxet
# Petit sphinx de gres ocre anime par la priere des pretres : corps de lion fissure ou luisent des hieroglyphes
# turquoise, tete humaine coiffee du nemes raye or et lapis, barbe postiche tressee de lapis, uraeus d'or au front,
# grand collier pectoral (or, lapis, cornaline), griffes d'or ; yeux fardes de khol qui brulent d'or.

def nemes(f):
    """Nemes : rayures horizontales alternees or et lapis, liseres plus fins sur le dessus."""
    if f.name == 'down':
        return
    for y in range(f.h):
        for x in range(f.w):
            k = (y if f.side else x) % 3
            f.px(x, y, P_LAPIS[3] if k == 0 else (P_OR[4] if k == 1 else P_OR[5]))


def visage_sphinx(f):
    """Visage de gres : sourcils et yeux fardes de khol, iris d'or lumineux, nez droit, levres pleines."""
    if f.name != 'north':
        return
    cx = f.w // 2
    ey = max(1, f.h // 3)
    for dx in (-3, -2, 1, 2):
        f.px(cx + dx, ey - 1, P_BITUME[2])
    for dx, c in ((-3, P_BITUME[1]), (-2, P_SOLEIL[5]), (1, P_SOLEIL[5]), (2, P_BITUME[1])):
        f.px(cx + dx, ey, c, glow=c == P_SOLEIL[5])
    f.px(cx - 4, ey, P_BITUME[1])
    f.px(cx + 3, ey, P_BITUME[1])
    for y in range(ey + 1, ey + 3):
        f.px(cx - 1, y, P_GRES[5])
        f.px(cx, y, P_GRES[3])
    f.px(cx - 1, ey + 4, P_CORNALINE[2])
    f.px(cx, ey + 4, P_CORNALINE[2])


def bandes(cols):
    """Bandes horizontales de couleurs (collier, barbe tressee)."""
    def d(f):
        for y in range(f.h):
            for x in range(f.w):
                c = cols[(y if f.side else x) % len(cols)]
                f.px(x, y, c, glow=c in (P_FAIENCE[5],))
    return d


def fissures_gres(f):
    """Gres fissure : fines lezardes sombres, eclats clairs aux aretes."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 8)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for _ in range(r.randrange(2, 6)):
            f.px(x, y, P_GRES[1])
            x += r.choice((-1, 0, 1))
            y += r.choice((0, 1, 1))
    for _ in range(max(0, f.w * f.h // 40)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_GRES[6])


GRES = Mat(P_GRES, level=0.66, noise=0.18, scale=2, grad=0.3, up=0.2, down=-0.35, rim=0.15, decos=[fissures_gres])
GRES_GRAVE = Mat(P_GRES, level=0.66, noise=0.18, scale=2, grad=0.3, up=0.2, down=-0.35, rim=0.15, decos=[fissures_gres, hieroglyphes()])
VISAGE = Mat(P_GRES, level=0.62, noise=0.1, scale=2, grad=0.15, up=0.15, down=-0.3, rim=0.1, decos=[visage_sphinx])
NEMES = Mat(P_OR, level=0.6, noise=0.0, decos=[nemes])
COLLIER = Mat(P_OR, level=0.6, noise=0.0, decos=[bandes([P_OR[5], P_LAPIS[3], P_OR[4], P_CORNALINE[4], P_OR[5], P_FAIENCE[5]])])
BARBE = Mat(P_LAPIS, level=0.5, noise=0.0, decos=[bandes([P_LAPIS[3], P_LAPIS[4], P_OR[4]])])
GRIFFE = Mat(P_OR, level=0.7, noise=0.1, scale=1, grad=0.3, up=0.2, rim=0.2)


# ------------------------------------------------------------------------------------------------ Ushabti
# Serviteur funeraire de faience turquoise glacee, reveille pour travailler a la place du mort : corps momiforme, bras
# croises tenant deux houes de bronze, panier de corde dans le dos, perruque tripartite noire bleutee, collier peint ;
# une colonne de hieroglyphes noirs (la formule « Me voici ») court sur ses jambes. Glacure craquelee, reflets laiteux.

def glacure(f):
    """Faience glacee : craquelures fines sombres, reflets laiteux en biais, coulures plus claires vers le haut."""
    r = f.rng
    for _ in range(max(1, (f.w + f.h) // 6)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for _ in range(r.randrange(2, 5)):
            f.px(x, y, P_FAIENCE[2])
            x += r.choice((-1, 1))
            y += r.choice((0, 1))
    for _ in range(max(1, (f.w + f.h) // 7)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_FAIENCE[6])
        f.px(x + 1, y - 1, P_FAIENCE[5])


def formule(f):
    """Colonne de hieroglyphes noirs peints sur l'avant (la formule du chapitre VI), cadre de deux filets."""
    if f.name != 'north' or f.w < 3:
        return
    signs = [((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)), ((0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (2, 2)),
             ((0, 0), (1, 1), (2, 0), (0, 2), (2, 2)), ((0, 0), (0, 1), (1, 1), (2, 1), (2, 2)), ((0, 1), (1, 0), (2, 1), (1, 2))]
    cx = f.w // 2
    for y in range(f.h):
        f.px(cx - 2, y, P_BITUME[2])
        f.px(cx + 2, y, P_BITUME[2])
    r = f.rng
    for y0 in range(1, f.h - 2, 4):
        for dx, dy in r.choice(signs):
            f.px(cx - 1 + dx, y0 + dy, P_BITUME[1])


def collier_peint(f):
    """Collier ousekh peint en noir et turquoise sombre sur la glacure (rangs concentriques, gouttes)."""
    if f.name == 'down':
        return
    for y in range(f.h):
        for x in range(f.w):
            k = (y if f.side else x) % 3
            if k == 0:
                f.px(x, y, P_BITUME[2])
            elif k == 2 and x % 2 == 0:
                f.px(x, y, P_LAPIS[4])
    if f.name == 'north':
        for x in range(1, f.w - 1, 2):
            f.px(x, f.h - 1, P_BITUME[1])


def perruque(f):
    """Perruque tripartite : meches verticales noires bleutees, bandeau peint."""
    for y in range(f.h):
        for x in range(f.w):
            k = x % 2 if f.side or f.name in ('up', 'down') else x % 2
            f.px(x, y, P_LAPIS[3] if k else P_BITUME[3])
    if f.name == 'up':
        for x in range(f.w):
            f.px(x, f.h // 2, P_LAPIS[3])


def visage_ushabti(f):
    """Visage de faience : grands yeux fardes (blanc qui luit, trait de khol qui s'etire vers la tempe), sourcils peints,
    ombre du nez, levres turquoise sombre."""
    if f.name != 'north':
        return
    w = f.w
    ey = max(1, f.h // 3)
    for x in (0, 1, w - 2, w - 1):
        f.px(x, ey - 1, P_BITUME[2])
    f.px(0, ey, P_BITUME[1])
    f.px(w - 1, ey, P_BITUME[1])
    f.px(1, ey, P_FAIENCE[6], glow=True)
    f.px(w - 2, ey, P_FAIENCE[6], glow=True)
    f.px(0, ey + 1, P_BITUME[2])
    f.px(w - 1, ey + 1, P_BITUME[2])
    for y in (ey + 1, ey + 2):
        f.px(w // 2 - 1, y, P_FAIENCE[3])
    f.px(w // 2 - 1, ey + 3, P_FAIENCE[1])
    f.px(w // 2, ey + 3, P_FAIENCE[1])


def tressage(f):
    """Panier de corde tressee : chevrons alternes, liens plus sombres."""
    for y in range(f.h):
        for x in range(f.w):
            k = ((x + (y // 2) * 2) // 2) % 2
            f.px(x, y, P_LIN[3] if k else P_LIN[2])
        if y % 4 == 3:
            for x in range(f.w):
                f.px(x, y, P_LIN[1])


FAIENCE = Mat(P_FAIENCE, level=0.6, noise=0.12, scale=2, grad=0.35, up=0.3, down=-0.35, rim=0.25, decos=[glacure])
FAIENCE_INSCRITE = Mat(P_FAIENCE, level=0.6, noise=0.12, scale=2, grad=0.35, up=0.3, down=-0.35, rim=0.25, decos=[glacure, formule])
VISAGE_USH = Mat(P_FAIENCE, level=0.62, noise=0.08, scale=2, grad=0.2, up=0.2, down=-0.3, rim=0.15, decos=[visage_ushabti])
COLLIER_USH = Mat(P_FAIENCE, level=0.6, noise=0.05, scale=1, grad=0.2, up=0.2, down=-0.3, rim=0.15, decos=[collier_peint])
PERRUQUE = Mat(P_LAPIS, level=0.4, noise=0.05, decos=[perruque])
BRONZE = Mat(pal('#1c1006', '#3a220c', '#5e3a16', '#86562a', '#a87440', '#c89660', '#e8c08a'), level=0.55, noise=0.15, scale=1,
             grad=0.3, up=0.25, rim=0.25)
MANCHE = Mat(P_ARGILE, level=0.5, noise=0.2, scale=1, grad=0.25, up=0.2, rim=0.15)
PANIER = Mat(P_LIN, level=0.5, noise=0.05, decos=[tressage])


# ------------------------------------------------------------------------------------------------ Uraeus
# Cobra royal dresse, gardien du front du roi : ecailles de lapis serties d'or en ecailles de poisson, ventre de plaques
# d'or et de cornaline, grand capuchon cloisonne (lapis, faience, cornaline, filets d'or), tete d'or aux yeux de
# cornaline qui brulent ; il crache le feu du soleil.

def ecailles(f):
    """Ecailles en ecusson : lapis profond, chaque ecaille marquee d'un filet d'or en bas et d'un reflet clair en haut,
    rangs decales de trois pixels."""
    for y in range(f.h):
        for x in range(f.w):
            xx = (x + (y // 3) * 2) % 4
            yy = y % 3
            if yy == 2 and xx in (1, 2):
                f.px(x, y, P_OR[4])
            elif yy == 2 and xx == 0:
                f.px(x, y, P_OR[2])
            elif yy == 0 and xx == 1:
                f.px(x, y, P_LAPIS[5])


def plaques(f):
    """Plaques ventrales : bandes d'or, une sur quatre de cornaline, joints sombres."""
    for y in range(f.h):
        for x in range(f.w):
            k = (x if f.name in ('up', 'down') else y) % 4
            f.px(x, y, P_OR[1] if k == 0 else (P_CORNALINE[4] if (x if f.name in ('up', 'down') else y) % 8 == 2 else P_OR[4 + (k == 2)]))


def cloisonne(f):
    """Capuchon cloisonne : rangs de cellules lapis / faience / cornaline sertis d'or, comme un pectoral royal."""
    if f.name != 'north':
        for y in range(f.h):
            for x in range(f.w):
                if (x + y) % 5 == 0:
                    f.px(x, y, P_OR[5])
        if f.name == 'south' and f.w >= 3:
            cx, cy = f.w // 2, f.h // 3
            for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                f.px(cx + dx, cy + dy, P_LAPIS[2])
            f.px(cx, cy, P_FAIENCE[5], glow=True)
        return
    cols = [P_LAPIS[4], P_FAIENCE[4], P_LAPIS[3], P_CORNALINE[4]]
    for y in range(f.h):
        for x in range(f.w):
            if y % 3 == 0 or x % 2 == 0 and y % 3 != 1:
                f.px(x, y, P_OR[5])
            else:
                c = cols[(y // 3 + x // 2) % 4]
                f.px(x, y, c, glow=c is P_FAIENCE[4])


def yeux_cobra(f):
    """Tete de cobra d'or : yeux de cornaline qui brulent sur les cotes, narines, ecailles de la tete en lapis."""
    if f.side and f.name in ('east', 'west'):
        x = 1 if f.name == 'west' else f.w - 2
        f.px(x, 0, P_CORNALINE[6], glow=True)
        f.px(x + (1 if f.name == 'west' else -1), 0, P_CORNALINE[5], glow=True)
        f.px(x, 1, P_BITUME[1])
    if f.name == 'up':
        for y in range(1, f.h - 1, 2):
            for x in range(1, f.w - 1, 2):
                f.px(x, y, P_LAPIS[4])
    if f.name == 'north':
        f.px(1, 1, P_BITUME[1])
        f.px(f.w - 2, 1, P_BITUME[1])


ECAILLES = Mat(P_LAPIS, level=0.55, noise=0.1, scale=1, grad=0.3, up=0.25, down=-0.4, rim=0.2, decos=[ecailles])
PLAQUES = Mat(P_OR, level=0.6, noise=0.05, decos=[plaques])
CAPUCHON = Mat(P_OR, level=0.6, noise=0.05, decos=[cloisonne])
TETE_CO = Mat(P_OR, level=0.6, noise=0.12, scale=1, grad=0.3, up=0.25, down=-0.35, rim=0.22, decos=[poli_or, yeux_cobra])
CROC = Mat(pal('#8a8070', '#c8c0b0', '#f4f0e6', '#ffffff'), level=0.7, noise=0.0)
LANGUE = Mat(P_CORNALINE, level=0.5, noise=0.0)


# ------------------------------------------------------------------------------------------------ Horakhet
# Faucon solaire d'Horus, comme sorti d'un pectoral royal : plumage d'or cisele, ailes cloisonnees (couvertures de lapis,
# bandes de faience et de cornaline, grandes remiges alternees or et lapis serties d'or), masque de l'oeil oudjat sous
# l'oeil, disque solaire de cornaline au-dessus de la tete, serres d'or.
import math as _m


def plumetis_or(f):
    """Plumes d'or ciselees : petites ecailles en V, filets sombres, reflets clairs."""
    for y in range(f.h):
        for x in range(f.w):
            xx = (x + (y // 2) % 2) % 3
            if y % 2 == 1 and xx == 1:
                f.px(x, y, P_OR[2])
            elif y % 2 == 0 and xx == 0:
                f.px(x, y, P_OR[5])


def aile_faucon(shape, prim):
    """Aile cloisonnee (plaque d'un texel) : dessus = couvertures de lapis piquees d'or pres du bord d'attaque, bande de
    faience puis de cornaline, grandes remiges alternees or et lapis separees d'un filet d'or ; dessous d'or. Tranches
    transparentes."""
    def d(f):
        if f.side:
            for y in range(f.h):
                for x in range(f.w):
                    f.clear(x, y)
            return
        top = f.name == 'up'
        for j in range(f.h):
            for i in range(f.w):
                x, _, z = f.world(i, j)
                ax = abs(x)
                inside, edge, trail = shape(ax, z)
                if not inside:
                    f.clear(i, j)
                    continue
                w = 3.0 if ax < prim else 3.5
                u = ((ax - 4) / w) if ax < prim else ((ax - prim) / w)
                fi, fr = int(u), u % 1.0
                seam = fr < 0.2
                if top:
                    if edge < 1.0:
                        col = P_OR[5]
                    elif trail > 8.5:
                        col = P_OR[5] if (int(ax) + int(z)) % 3 == 0 else P_LAPIS[3 + (int(ax) % 2)]
                    elif trail > 7.0:
                        col = P_FAIENCE[4] if not seam else P_OR[4]
                    elif trail > 5.6:
                        col = P_CORNALINE[4] if not seam else P_OR[4]
                    else:
                        col = P_OR[5] if seam else (P_LAPIS[3] if fi % 2 else P_OR[4])
                        if trail < 1.2:
                            col = P_OR[6] if fi % 2 == 0 else P_LAPIS[5]
                else:
                    col = P_OR[2] if seam and trail < 7 else P_OR[3 + (fi % 2)]
                f.px(i, j, col, glow=top and col is P_FAIENCE[4])
    return d


def masque_faucon(f):
    """Tete de faucon : calotte de lapis, oeil d'or cerne de noir, trait de l'oeil oudjat qui descend en larme."""
    if f.name == 'up':
        for y in range(f.h):
            for x in range(f.w):
                f.px(x, y, P_LAPIS[3] if (x + y) % 2 else P_LAPIS[4])
        return
    if f.name in ('east', 'west'):
        ex = 2 if f.name == 'west' else f.w - 3
        ey = 2
        for dx in (-1, 0, 1):
            f.px(ex + dx, ey - 1, P_BITUME[1])
            f.px(ex + dx, ey + 1, P_BITUME[1])
        f.px(ex - 1, ey, P_BITUME[1])
        f.px(ex + 1, ey, P_BITUME[1])
        f.px(ex, ey, P_SOLEIL[5], glow=True)
        sx = 1 if f.name == 'east' else -1
        for k in range(1, 4):
            f.px(ex, ey + 1 + k, P_LAPIS[2])                          # larme (moustache du faucon)
        f.px(ex + 2 * sx, ey, P_BITUME[1])
        f.px(ex + 3 * sx, ey, P_BITUME[1])
        for y in range(0, 1):
            for x in range(f.w):
                f.px(x, y, P_LAPIS[3])


def disque_solaire(f):
    """Disque solaire : cornaline incandescente au coeur, couronne d'or qui luit, rebord sombre."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    R = min(f.w, f.h) / 2
    for y in range(f.h):
        for x in range(f.w):
            r = _m.hypot(x - cx, y - cy) / R
            if r > 1.05:
                f.clear(x, y)
            elif r > 0.82:
                f.px(x, y, P_OR[5], glow=True)
            elif r > 0.45:
                f.px(x, y, P_CORNALINE[4], glow=True)
            else:
                f.px(x, y, P_CORNALINE[6], glow=True)


PLUME_OR = Mat(P_OR, level=0.58, noise=0.1, scale=2, grad=0.3, up=0.2, down=-0.35, rim=0.15, decos=[plumetis_or])
TETE_F = Mat(P_OR, level=0.6, noise=0.08, scale=2, grad=0.3, up=0.2, down=-0.3, rim=0.15, decos=[masque_faucon])
BEC_F = Mat(P_LAPIS, level=0.35, noise=0.05, scale=1, grad=0.3, up=0.2, rim=0.2)
CIRE = Mat(P_OR, level=0.75, noise=0.0)
DISQUE = Mat(P_CORNALINE, level=0.7, noise=0.0, decos=[disque_solaire])
SERRE = Mat(P_OR, level=0.65, noise=0.1, scale=1, grad=0.3, up=0.2, rim=0.2)
QUEUE_F = Mat(P_OR, level=0.6, noise=0.05, decos=[bandes([P_OR[5], P_LAPIS[3], P_OR[4], P_LAPIS[4], P_FAIENCE[4]])])
