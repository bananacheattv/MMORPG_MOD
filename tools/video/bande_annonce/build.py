# build.py [h|v] : timeline de la grande bande-annonce (84 s) en 16:9 (h) ou 9:16 (v)
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
fmt = sys.argv[1] if len(sys.argv) > 1 else 'h'
H = fmt == 'h'; P = 'w_' if H else ''          # plans 16:9 dans frames/w_<plan>
W, Hh = (1920, 1080) if H else (1080, 1920)
TY = 470 if H else 860          # titres Cinzel
CY = 800 if H else 1180         # gros sous-titres
TS = 92 if H else 84
CS = 120 if H else 110
seg = []; cap = []; sfx = []
t = 0.0
def S(clip, dur, i=0, **o):
    global t
    s = {'dur': dur, 'in': i, 'zoom': o.pop('zoom', [1.0, 1.06])}
    if clip == 'black': s['black'] = True; s['flash'] = False
    elif clip.startswith('ui:'): s['ui'] = 'ui/' + clip[3:] + '.png'; s['tilt'] = o.pop('tilt', 8)
    else: s['clip'] = P + clip
    s.update(o); seg.append(s); t0 = t; t += dur; return t0
def T(text, a, b, cz=True, y=None, size=None, **o):
    c = {'t0': a, 't1': b, 'text': text, 'y': y or (TY if cz else CY), 'size': size or (TS if cz else CS)}
    if cz: c['cz'] = True; c['per'] = .12
    c.update(o); cap.append(c)
# ---- intro (sombre)
a = S('black', 3.0); T('Il existe un monde', a + .5, a + 2.9)
a = S('drone', 3.0, 0, speed=.6, punch=0, flash=False, zoom=[1.08, 1.0]); T('une cité légendaire', a + .3, a + 2.9)
a = S('sp_chateau', 3.0, .5, speed=.6, punch=0, flash=False); T('où naissent les héros', a + .3, a + 2.9)
a = S('heros', 3.0, .3, speed=.6, punch=0, flash=False, zoom=[1.12, 1.02])
a = S('black', 2.0); T('Prépare-toi', a + .4, a + 1.95, size=(110 if H else 100))
# ---- drop 1 (14 s) : le monde
a = S('drone', 2.0, 2.0, shake=[0]); T('Un *vrai *MMORPG', a + .05, a + 1.95, cz=False); sfx.append(('boom', a, .7))
a = S('dragon', 2.0, .2)
a = S('sp_marche', 1.5, 1.5)
a = S('sp_port', 2.0, 1.0)
a = S('dragon', 1.5, 2.5); T('dans *Minecraft', a + .05, a + 1.5, cz=False)
a = S('heros', 1.5, 1.5)
a = S('sp_moulin', 1.5, 1.0)
# ---- classes (26 s)
a = S('black', 1.5); T('Choisis ta voie', a + .2, a + 1.48)
for k, (c, n) in enumerate((('classe_guerrier', 'Guerrier'), ('classe_mage', 'Mage'), ('classe_archer', 'Archer'), ('classe_tank', 'Paladin'))):
    a = S(c, 2.0, .6); T('*' + n, a + .1, a + 1.95, cz=False); sfx.append(('whoosh', a - .1, .3))
a = S('armures', 2.5, 0, speed=2.4); T('*36 panoplies', a + .1, a + 2.45, cz=False)
# ---- boss (38 s)
a = S('boss', 2.5, .5, shake=[0, 1.2]); T('Affronte', a + .1, a + 2.45); sfx.append(('boom', a, .8))
a = S('boss_titan', 2.0, 1.0); T('des boss', a + .1, a + 1.95)
a = S('boss_neant', 2.0, 1.0); T('légendaires', a + .1, a + 1.95)
a = S('bestiaire', 2.0, .5)
a = S('bestiaire2', 2.0, .5); T('*+40 monstres', a + .1, a + 1.95, cz=False)
a = S('mage', 2.0, 1.5)
a = S('boss', 1.5, 3.5, shake=[.2, .9])
# ---- collection (52 s)
a = S('black', 1.5); T('Collectionne', a + .2, a + 1.48)
a = S('montures', 2.5, .8); T('*27 montures', a + .1, a + 2.45, cz=False)
a = S('familiers', 2.0, 1.0); T('_Familiers', a + .1, a + 1.95, cz=False)
a = S('ailes', 2.0, 2.0); T('Ailes & _auras', a + .1, a + 1.95, cz=False)
a = S('caisses', 4.0, 0, speed=.9); T('Caisses *mythiques', a + .2, a + 2.2, cz=False)
# ---- tout le reste (64 s)
uis = [('forge', 'Forge'), ('alchimie', 'Alchimie'), ('metiers', 'Métiers'), ('donjons', 'Donjons'), ('cosmetiques', 'Cosmétiques'), ('bestiaire', 'Bestiaire'), ('talents', 'Talents'), ('classes', 'Classes')]
for u, n in uis:
    a = S('ui:' + u, .75); T('*' + n, a + .02, a + .74, cz=False, y=(900 if H else 1500), size=(90 if H else 100), all=True); sfx.append(('chime', a, .3))
a = S('drone', 2.0, 3.0); T('Guildes · Hôtel des ventes · Arène', a + .1, a + 1.95, cz=False, size=(64 if H else 58))
a = S('dragon', 2.0, 1.0)
a = S('black', 1.0)
# ---- logo (75 s)
a = S('final', 84.0 - t, .5, speed=.5, punch=0, zoom=[1.0, 1.1]); sfx += [('boom', a, .9), ('levelup', a + .2, .4)]
acc = 0
for s_ in seg[:-1]:
    acc += s_['dur']
    if not s_.get('black'): sfx.append(('whoosh', round(acc - .12, 3), .25))
for h in (14, 38, 64): sfx.append(('boom', h, .8))
tl = {'w': W, 'h': Hh, 'segments': seg, 'captions': cap, 'outro': {'t0': a, 'sub': 'Rejoins l\'aventure<br><span style="font-size:.6em;color:#ffcf4a">Lien en bio · Discord</span>'},
      'audio': {'music': None, 'sfx': sfx}}
if H: tl.update({'wmTop': 40, 'wmH': 60, 'cardLeft': 330, 'cardW': 1260, 'outroW': 900, 'outroPad': 120, 'subSize': 50})
for s in seg:
    if 'ui' in s: s['cardY'] = 150 if H else 620
print(fmt, round(t, 2), 's', len(seg), 'plans')
json.dump(tl, open(HERE + f'/tl_{fmt}.json', 'w'), ensure_ascii=False, indent=1)
