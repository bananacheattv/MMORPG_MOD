"""Implantation des constructions ajoutées à la carte 1600 : une table unique, lue par le terrain (aplanissement),
les routes, les constructeurs et le contrôle de cohérence. Coordonnées en blocs réels (X/Z de -800 à 799).

Règles d'implantation, vérifiées par validate_map.py :
 - le site est au cœur de la région dont il porte le thème (>= 85 % du mélange de régions sur tout son rayon) ;
 - il repose sur un socle plat (terrain nivelé sur `r`) hors de l'eau, sauf l'îlot du marais qui est un socle voulu ;
 - il est relié par un sentier au lieu habité ou au monument le plus proche (`link`) ;
 - il porte un panneau lisible, un point d'intérêt (poi) et aucun autre site ne le recouvre.
"""

# id, nom, région (0 forêt/marais, 1 cryptes, 2 neige, 3 désert, 4 astral), x, z, rayon du socle, relié à (x, z), type de repère
NEW_SITES = [
    # Sylveronce et Brumevert
    dict(id='treehouse',name='Haut-Perchoir',rid=0,x=-660,z=170,r=34,link=(-460,90),kind='village'),
    dict(id='witch',name='Cabane de la Sorcière des Brumes',rid=0,x=-640,z=500,r=12,link=(-490,440),kind='monument',island=True),
    dict(id='cromlech',name='Cromlech des Anciens',rid=0,x=-400,z=200,r=26,link=(-460,90),kind='monument'),
    # Val des Cryptes
    dict(id='cemetery',name='Cimetière des Brumes',rid=1,x=200,z=590,r=30,link=(140,490),kind='monument'),
    dict(id='manor',name='Manoir de Valmort',rid=1,x=-50,z=530,r=34,link=(140,490),kind='monument'),
    # Hauts de Boréalis
    dict(id='icecastle',name='Château de glace d’Aelwyn',rid=2,x=-100,z=-680,r=38,link=(-400,-370),kind='monument'),
    dict(id='igloos',name='Village d’igloos de Givrebord',rid=2,x=-640,z=-500,r=26,link=(-400,-370),kind='village'),
    dict(id='mammoth',name='Cimetière du Mammouth gelé',rid=2,x=-120,z=-210,r=24,link=(0,0),kind='site naturel'),
    # Dunes d'Ignis
    dict(id='dino',name='Squelette du Léviathan des sables',rid=3,x=260,z=-520,r=44,link=(420,-350),kind='monument'),
    dict(id='oasis',name='Oasis du Mirage',rid=3,x=240,z=-310,r=28,link=(420,-350),kind='village'),
    dict(id='tomb',name='Tombeau du Pharaon doré',rid=3,x=600,z=-340,r=40,link=(420,-350),kind='monument'),
    dict(id='obelisks',name='Allée des obélisques',rid=3,x=470,z=-150,r=24,link=(600,-110),kind='monument'),
    # Éclats d'Astréon
    dict(id='starring',name='Anneau stellaire',rid=4,x=370,z=330,r=24,link=(520,290),kind='monument'),
    dict(id='crater',name='Cratère de la Comète',rid=4,x=700,z=260,r=34,link=(520,290),kind='site naturel'),
    dict(id='garden',name='Jardin des Éclats',rid=4,x=660,z=500,r=26,link=(560,570),kind='site naturel'),
]
SITE_BY_ID = {s['id']: s for s in NEW_SITES}

def extra_routes():
    """Sentiers (en blocs réels) vers chaque nouveau site : courbe douce à partir du lien, sans ligne droite."""
    routes = []
    for s in NEW_SITES:
        (ax, az), (bx, bz) = s['link'], (s['x'], s['z'])
        mx, mz = (ax + bx) / 2, (az + bz) / 2
        dx, dz = bx - ax, bz - az
        n = max(1.0, (dx * dx + dz * dz) ** .5)
        off = .09 * n * (1 if len(routes) % 2 else -1)
        routes.append([(ax, az), (mx - dz / n * off, mz + dx / n * off), (bx, bz)])
    return routes
