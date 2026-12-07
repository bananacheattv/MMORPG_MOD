# -*- coding: utf-8 -*-
"""Musique de la grande bande-annonce (84 s, 120 bpm, re mineur) : reprend les instruments de musique_bande_annonce.py.
usage : python musique_grande_bande_annonce.py sortie.wav"""
import sys, re
src = open(__file__.replace('musique_grande_bande_annonce.py', 'musique_bande_annonce.py'), encoding='utf-8').read()
head = src.split('# ---------------------------------------------------------------- partition')[0]
head = head.replace('DUR = 29.6', 'DUR = 84.0').replace('BEAT = 0.4875', 'BEAT = 0.5').replace('T0 = 0.38 - BEAT', 'T0 = 0.0')
exec(compile(head, 'compose.py', 'exec'))

CH = {'Dm': [50, 53, 57], 'Bb': [46, 50, 53], 'F': [41, 45, 48], 'C': [48, 52, 55], 'Gm': [43, 46, 50], 'A': [45, 49, 52], 'Eb': [51, 55, 58]}
PROG = ['Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'Gm', 'A']
PROG_DARK = ['Dm', 'Dm', 'Bb', 'A']
# sections (debut en secondes)
SEC = [(0, 'intro'), (12, 'rise'), (14, 'drop1'), (26, 'build'), (38, 'drop2'), (52, 'lift'), (62, 'rise2'), (64, 'drop3'), (74, 'gap'), (75, 'end')]
HITS = [(0, .7), (14, 1.0), (26, .6), (38, 1.0), (52, .55), (64, 1.0), (75, 1.0)]
def sec_at(t):
    s = SEC[0][1]
    for a, n in SEC:
        if t >= a: s = n
    return s
def chord(b, t):
    p = PROG_DARK if sec_at(t) in ('intro', 'build', 'rise') else PROG
    return CH[p[(b // 4) % len(p)]]
NB = int(DUR / BEAT)
for b in range(NB):
    t = t_of(b); s = sec_at(t); ch = chord(b, t)
    nxt = min([a for a, _ in SEC if a > t] + [DUR])
    # cordes (ostinato)
    if s in ('intro', 'build', 'drop1', 'drop2', 'drop3', 'rise', 'rise2', 'lift'):
        sub = 2 if s == 'intro' else 4
        pat = [0, 2, 1, 2]
        for k in range(sub):
            tt = t + k * BEAT / sub
            if s in ('rise', 'rise2') and tt > nxt - .3: break
            m = ch[pat[k % 4]] + 12
            vel = {'intro': .32, 'build': .26, 'lift': .18, 'rise': .28, 'rise2': .3}.get(s, .3) * (1.15 if k == 0 else 1)
            put(string_note(m, BEAT / sub * .95, vel, 1800 if s == 'intro' else 3200), tt, pan=-.35)
            put(string_note(m + 12, BEAT / sub * .9, vel * .45, 3800), tt + .004, pan=.35)
    # basse
    if s in ('build', 'drop1', 'drop2', 'drop3') and b % 2 == 0:
        put(lp(supersaw(hz(ch[0] - 12), int(BEAT * 1.9 * SR), 3, .008), 260) * env(int(BEAT * 1.9 * SR), .01, .9), t, .55)
    # percussions
    if s == 'intro' and b % 4 == 0: put(tom(70, .7, 3), t, .9)
    if s == 'intro' and t > 8 and b % 2 == 1: put(tom(95, .4, 4), t, .6, .2)
    if s in ('rise', 'rise2') and t < nxt - .3:
        for k in range(4): put(snare(.35 + .5 * (t - (nxt - 2)) / 2), t + k * BEAT / 4, .5)
    if s == 'build':
        put(tom(80, .55), t, .8, -.2)
        if b % 2: put(tom(110, .45), t + BEAT / 2, .7, .2)
        if t > 33: put(tom(130, .35), t + BEAT * .25, .6, .3); put(tom(130, .35), t + BEAT * .75, .6, -.3)
        if t > 36: put(snare(.5), t + BEAT * .5, .5)
    if s in ('drop1', 'drop2', 'drop3'):
        put(kick(1.0), t, .9)
        if b % 2 == 1: put(snare(.8), t, .55)
        put(tom(75, .6), t + BEAT * .5, .6, -.25)
        if b % 4 == 3: put(tom(120, .5), t + BEAT * .75, .5, .25)
        for k in range(2): put(hat(.25), t + k * BEAT / 2 + BEAT / 4, .5, .4)
        if s == 'drop3': put(hat(.2), t + BEAT * .125, .4, -.4); put(hat(.2), t + BEAT * .625, .4, -.4)
    if s == 'lift':
        if b % 4 == 0: put(kick(.7), t, .7)
        if b % 8 == 4: put(snare(.5), t, .4)
# nappes, cuivres, choeur par mesure
for bar in range(NB // 4 + 1):
    t = t_of(bar * 4); s = sec_at(t); ch = chord(bar * 4, t); d = BEAT * 4
    if t >= DUR: break
    if s == 'intro':
        put(pad([n - 12 for n in ch], d + .6, .7), t); put(choir(ch, d + .6, .3 + .2 * (t / 12)), t)
    if s in ('drop1', 'drop2', 'drop3'):
        put(brass([n - 12 for n in ch] + [ch[0]], d * .95, .42), t)
    if s == 'drop2' or s == 'drop3':
        put(choir([n + 12 for n in ch], d + .3, .3), t)
    if s == 'build':
        put(pad([n - 12 for n in ch], d + .4, .45), t)
    if s == 'lift':
        put(choir([n + 12 for n in ch], d + .4, .55), t); put(pad([n - 12 for n in ch], d + .4, .45), t)
        put(string_note(ch[0] + 24, d * .9, .12, 2600), t, pan=.2)
# drone grave de l'intro
put(lp(supersaw(hz(38), int(14 * SR), 5, .01), 180) * env(int(14 * SR), 2.0, None, rel=.2), 0, .35)
for t, v in HITS:
    put(impact(v), t, .95); put(brass([26, 38, 45], 2.4, .7 * v, (200, 1800)), t, .9); put(crash(.5), t, .5)
for a, d, v in ((14, 2.2, .35), (38, 3.0, .4), (64, 2.2, .35), (75, 3.5, .4), (26, 1.2, .2), (52, 1.2, .2)):
    put(riser(d, v), a - d - .05)
# fin : accord de re majeur tenu
E = 75
put(choir([62, 66, 69, 74], DUR - E, .7), E); put(pad([38, 50, 54, 57], DUR - E, 1.0), E)
put(brass([38, 50, 54, 57], DUR - E, .35, (300, 1200)), E + .1)
for k in range(6): put(tom(70, .6, 3), E + 1.0 * (k + 1), .55)
def reverb(x, secs=2.4, mix=.24):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = lp(rng.standard_normal(n) * np.exp(-t * 3.0), 6000); ir /= np.sqrt(np.sum(ir ** 2))
    return x + fftconvolve(x, ir)[:len(x)] * mix
mx = np.stack([reverb(L), reverb(R)], 1)
mx = hp(mx.T, 28).T; mx /= np.max(np.abs(mx)) + 1e-9
mx = np.tanh(mx * 1.6) / np.tanh(1.6)
fade = int(2.0 * SR); mx[-fade:] *= np.linspace(1, 0, fade)[:, None]
sf.write(sys.argv[1], (mx * .95).astype(np.float32), SR)
print('ok', sys.argv[1])
