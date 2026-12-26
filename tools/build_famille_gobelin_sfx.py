# -*- coding: utf-8 -*-
"""Sons de la famille des gobelins, entierement synthetises (aucune source externe, aucun droit).
Briques communes : voix de gobelin (grognement nasillard aigu, ricanement), souffle d'arme, choc sourd, eboulis.

usage : python tools/build_famille_gobelin_sfx.py [mob ...]      (sans argument : tous)
Sorties : OGG Vorbis mono dans assets/mmorpg/sounds/<mob>/. Dependances : numpy, scipy, soundfile."""
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_pallastre_sfx import SR, t_, bp, lp, hp, env, mix, growl, norm, fade, reverb  # noqa: E402

SOUNDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'sounds')


def save(mob, name, x, rng, wet=0.15, peak=0.9):
    d = os.path.join(SOUNDS, mob)
    os.makedirs(d, exist_ok=True)
    x = norm(fade(reverb(x, rng, wet=wet)), peak)
    sf.write(os.path.join(d, name + '.ogg'), x.astype(np.float32), SR, format='OGG', subtype='VORBIS')


def voice(rng, dur, f0, f1, gain=1.0, rough=0.6, nasal=1.0):
    """Voix de gobelin : grognement aigu et nasillard (formants hauts)."""
    v = growl(rng, dur, f0, f1, formants=((600, 1000), (1500 * nasal, 2400 * nasal)), gain=gain, rough=rough)
    n = len(v)
    return v * env(n, min(0.03, dur * 0.2), dur * 0.5)


def cackle(rng, dur, f0=320, rate=9.0, gain=1.0):
    """Ricanement : syllabes rapides qui montent et descendent."""
    n = int(dur * SR)
    out = np.zeros(n)
    k, t = 0, 0.0
    while t < dur - 0.06:
        d = 1.0 / rate * rng.uniform(0.8, 1.2)
        f = f0 * (1.25 if k % 2 == 0 else 1.0) * rng.uniform(0.95, 1.08) * (1 - 0.25 * t / dur)
        out += mix(n, (t, voice(rng, d * 0.85, f, f * 0.85, gain=1.0, rough=0.8)))
        t += d
        k += 1
    return out * gain


def whoosh(rng, dur, lo=300, hi=2400, gain=1.0, peak_at=0.5):
    """Souffle d'arme qui fend l'air (bruit filtre, enveloppe en cloche)."""
    n = int(dur * SR)
    t = np.arange(n) / n
    e = np.exp(-((t - peak_at) / 0.22) ** 2)
    sweep = bp(rng.standard_normal(n), lo, hi) * e
    return (sweep + 0.4 * lp(rng.standard_normal(n), lo) * e) * gain


def thud(rng, f0=70, dur=0.5, gain=1.0):
    """Choc sourd au sol : coup grave qui descend + claquement."""
    n = int(dur * SR)
    f = np.geomspace(f0 * 1.8, f0 * 0.6, n)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, dur * 0.25)
    crack = hp(rng.standard_normal(n), 1500) * env(n, 0.001, 0.02) * 0.8
    dust = lp(rng.standard_normal(n), 1200) * env(n, 0.005, dur * 0.3) * 0.5
    return (body * 1.4 + crack + dust) * gain


def rubble(rng, dur, count=14, gain=1.0):
    """Eboulis : petits cailloux qui retombent."""
    n = int(dur * SR)
    out = np.zeros(n)
    for _ in range(count):
        st = rng.uniform(0.0, dur * 0.85) ** 1.3
        m = int(0.03 * SR)
        c = bp(rng.standard_normal(m), rng.uniform(1500, 4500), 7000) * env(m, 0.0005, 0.008) * rng.uniform(0.3, 1.0)
        out += mix(n, (st, c))
    return out * gain


def wood_knock(rng, gain=1.0):
    """Bois creux qui cogne (massue)."""
    n = int(0.25 * SR)
    f = rng.uniform(180, 240)
    tone = (np.sin(2 * np.pi * f * t_(0.25)) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t_(0.25))) * env(n, 0.001, 0.05)
    return (tone + bp(rng.standard_normal(n), 400, 2000) * env(n, 0.001, 0.02)) * gain


def gobelin_cogneur():
    rng = np.random.default_rng(11)
    m = 'gobelin_cogneur'
    # coup : grognement d'effort + souffle lourd de la massue
    d = 0.7
    n = int(d * SR)
    save(m, 'coup', mix(n, (0, voice(rng, 0.35, 230, 170, 0.8)), (0.1, whoosh(rng, 0.45, 150, 1400, 1.0, 0.75))), rng)
    # impact : choc de bois et de terre + cailloux (2 variantes)
    for v in range(2):
        d = 0.6
        n = int(d * SR)
        save(m, f'impact{v + 1}', mix(n, (0, thud(rng, rng.uniform(60, 80), 0.55)), (0, wood_knock(rng, 0.6)), (0.02, rubble(rng, 0.5, 10, 0.5))), rng, wet=0.12)
    # tourbillon : deux souffles circulaires + cri de guerre
    d = 1.0
    n = int(d * SR)
    save(m, 'tourbillon', mix(n, (0, whoosh(rng, 0.45, 250, 2200, 1.0)), (0.38, whoosh(rng, 0.45, 280, 2400, 1.0)),
                              (0.0, voice(rng, 0.7, 300, 380, 0.5, nasal=1.1))), rng)
    # bond : cri aigu qui monte + appel d'air
    d = 0.7
    n = int(d * SR)
    save(m, 'bond', mix(n, (0, voice(rng, 0.6, 260, 420, 1.0, rough=0.9)), (0.15, whoosh(rng, 0.5, 400, 3000, 0.5, 0.3))), rng)
    # atterrissage : gros boum + eboulis long + grondement
    d = 1.3
    n = int(d * SR)
    rumble = lp(rng.standard_normal(n), 120) * env(n, 0.01, 0.5) * 2.5
    save(m, 'atterrissage', mix(n, (0, thud(rng, 50, 0.9, 1.4)), (0, rumble), (0.03, rubble(rng, 1.2, 30, 0.8))), rng, wet=0.25)
    # cri (degats, 2 variantes), mort, ambiance (ricanements, grognements)
    for v in range(2):
        d = 0.35
        save(m, f'cri{v + 1}', voice(rng, d, rng.uniform(320, 380), rng.uniform(220, 260), 1.0, rough=0.9), rng)
    d = 1.2
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, voice(rng, 0.9, 300, 120, 1.0, rough=1.0)), (0.75, thud(rng, 55, 0.45, 0.6))), rng)
    for v in range(2):
        d = 0.9
        n = int(d * SR)
        x = cackle(rng, 0.7, rng.uniform(260, 300), 8.5) if v == 0 else voice(rng, 0.8, 190, 150, 0.9, rough=0.7)
        save(m, f'ambiance{v + 1}', mix(n, (0, x)), rng)


def gobelin_surineur():
    rng = np.random.default_rng(23)
    m = 'gobelin_surineur'
    # lancer : 5 sifflements rapides de dagues + souffle d'effort
    d = 0.6
    n = int(d * SR)
    parts = [(0.02 + k * 0.025 + rng.uniform(0, 0.01), whoosh(rng, 0.25, 1800, 6500, rng.uniform(0.5, 0.9), 0.3)) for k in range(5)]
    save(m, 'lancer', mix(n, *parts, (0, voice(rng, 0.2, 380, 300, 0.4))), rng)
    # impact : lame qui se plante (claquement metallique + vibration) (2 variantes)
    for v in range(2):
        d = 0.4
        n = int(d * SR)
        f = rng.uniform(1800, 2600)
        ring = np.sin(2 * np.pi * f * t_(d)) * env(n, 0.001, 0.08) * 0.4 + np.sin(2 * np.pi * f * 1.5 * t_(d)) * env(n, 0.001, 0.05) * 0.2
        tick = hp(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.01)
        save(m, f'impact{v + 1}', ring + tick + 0.4 * thud(rng, 120, d, 0.4), rng, wet=0.1)
    # ruee : souffle aigu et rapide
    d = 0.5
    n = int(d * SR)
    save(m, 'ruee', mix(n, (0, whoosh(rng, 0.45, 900, 5000, 1.0, 0.35)), (0, voice(rng, 0.25, 420, 520, 0.4, nasal=1.2))), rng)
    # entaille : deux lames qui tranchent (zing metallique)
    d = 0.45
    n = int(d * SR)
    zing = lambda f: np.sin(2 * np.pi * np.cumsum(np.geomspace(f, f * 1.6, int(0.25 * SR))) / SR) * env(int(0.25 * SR), 0.002, 0.06)  # noqa: E731
    save(m, 'entaille', mix(n, (0, whoosh(rng, 0.18, 2000, 7000, 0.8, 0.4)), (0.04, zing(2400) * 0.5), (0.08, zing(3100) * 0.4)), rng, wet=0.12)
    # fumee : pouf sourd + chuintement qui s'etale
    d = 1.6
    n = int(d * SR)
    puff = lp(rng.standard_normal(n), 600) * env(n, 0.003, 0.08) * 1.8
    hiss = bp(rng.standard_normal(n), 1500, 7000) * env(n, 0.05, 0.6) * 0.6
    save(m, 'fumee', puff + hiss + 0.6 * thud(rng, 90, d, 0.6), rng, wet=0.3)
    # surprise : ricanement court et proche
    d = 0.6
    n = int(d * SR)
    save(m, 'surprise', mix(n, (0, cackle(rng, 0.45, 360, 12.0, 1.0)), (0, whoosh(rng, 0.2, 800, 3000, 0.4, 0.2))), rng)
    for v in range(2):
        save(m, f'cri{v + 1}', voice(rng, 0.3, rng.uniform(400, 460), rng.uniform(280, 320), 1.0, rough=0.9, nasal=1.15), rng)
    d = 1.1
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, voice(rng, 0.8, 420, 160, 1.0, rough=1.0, nasal=1.15)), (0.7, thud(rng, 70, 0.4, 0.4))), rng)
    for v in range(2):
        d = 0.8
        n = int(d * SR)
        x = cackle(rng, 0.5, 340, 10.0, 0.6) if v == 0 else voice(rng, 0.6, 300, 260, 0.5, rough=0.5, nasal=1.2)
        save(m, f'ambiance{v + 1}', mix(n, (0, x)), rng, wet=0.25)


def gobelin_archer():
    rng = np.random.default_rng(31)
    m = 'gobelin_archer'
    # bander : corde qui grince en se tendant (bois qui craque + friction montante)
    d = 0.7
    n = int(d * SR)
    t = t_(d)
    creak = np.sin(2 * np.pi * np.cumsum(np.linspace(140, 260, n)) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * t)))
    fric = bp(rng.standard_normal(n), 900, 3500) * np.linspace(0.1, 0.6, n)
    save(m, 'bander', (lp(creak, 1200) * 0.4 + fric) * env(n, 0.1, 0.5), rng, wet=0.08)
    # tir : claquement de corde + sifflement aigu de fleche (2 variantes)
    for v in range(2):
        d = 0.6
        n = int(d * SR)
        f = rng.uniform(95, 120)
        twang = np.sin(2 * np.pi * f * t_(d)) * env(n, 0.001, 0.12) + 0.5 * np.sin(2 * np.pi * f * 2.02 * t_(d)) * env(n, 0.001, 0.07)
        save(m, f'tir{v + 1}', mix(n, (0, twang * 0.9), (0.02, whoosh(rng, 0.4, 2500, 8000, 0.7, 0.2))), rng, wet=0.12)
    # impact : fleche qui se plante + tintement de cristal (2 variantes)
    for v in range(2):
        d = 0.5
        n = int(d * SR)
        f = rng.uniform(2600, 3400)
        chime = (np.sin(2 * np.pi * f * t_(d)) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t_(d))) * env(n, 0.001, 0.15) * 0.35
        thunk = lp(rng.standard_normal(n), 900) * env(n, 0.0005, 0.02) * 1.5
        save(m, f'impact{v + 1}', chime + thunk + 0.3 * thud(rng, 140, d, 0.4), rng, wet=0.15)
    # pluie : nuee de sifflements qui tombent
    d = 0.9
    n = int(d * SR)
    parts = [(rng.uniform(0, 0.45), whoosh(rng, 0.35, 1500, 6000, rng.uniform(0.3, 0.7), 0.6)) for _ in range(7)]
    save(m, 'pluie', mix(n, *parts), rng, wet=0.2)
    # saut : souffle + petit cri d'effort
    d = 0.5
    n = int(d * SR)
    save(m, 'saut', mix(n, (0, whoosh(rng, 0.35, 500, 2500, 0.8, 0.3)), (0, voice(rng, 0.2, 460, 560, 0.6, nasal=1.2))), rng)
    # entrave : cristal qui se fige (accord glace qui monte) + claquement
    d = 1.0
    n = int(d * SR)
    t = t_(d)
    ice = sum(np.sin(2 * np.pi * f * t * (1 + 0.05 * t)) for f in (1320, 1760, 2210)) * env(n, 0.005, 0.5) * 0.3
    crack = hp(rng.standard_normal(n), 3000) * env(n, 0.0005, 0.03)
    save(m, 'entrave', ice + crack + 0.4 * thud(rng, 110, d, 0.4), rng, wet=0.3)
    for v in range(2):
        save(m, f'cri{v + 1}', voice(rng, 0.3, rng.uniform(440, 500), rng.uniform(300, 340), 1.0, rough=0.8, nasal=1.2), rng)
    d = 1.1
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, voice(rng, 0.8, 460, 170, 1.0, rough=1.0, nasal=1.2)), (0.7, wood_knock(rng, 0.5))), rng)
    for v in range(2):
        d = 0.8
        n = int(d * SR)
        x = cackle(rng, 0.5, 380, 9.0, 0.6) if v == 0 else voice(rng, 0.5, 340, 300, 0.5, rough=0.5, nasal=1.25)
        save(m, f'ambiance{v + 1}', mix(n, (0, x)), rng, wet=0.25)


def zap(rng, dur, gain=1.0):
    """Crepitement electrique : salves de bruit aigu hachees."""
    n = int(dur * SR)
    gate = (rng.random(n // 200 + 1) < 0.45).repeat(200)[:n]
    return hp(rng.standard_normal(n), 2500) * gate * env(n, 0.002, dur * 0.6) * gain


def thunder(rng, dur, gain=1.0):
    """Coup de tonnerre : craquement sec puis grondement grave qui roule."""
    n = int(dur * SR)
    crack = hp(rng.standard_normal(n), 1800) * env(n, 0.0005, 0.05) * 1.6
    rumble = lp(rng.standard_normal(n), 160) * env(n, 0.01, dur * 0.6) * 2.5
    return (crack + rumble + 0.6 * thud(rng, 55, dur, 0.6)) * gain


def gobelin_chaman():
    rng = np.random.default_rng(47)
    m = 'gobelin_chaman'
    # incantation : psalmodie grave et nasillarde, chevrotante (2 variantes)
    for v in range(2):
        d = 0.9
        n = int(d * SR)
        f = rng.uniform(170, 200)
        x = mix(n, (0, voice(rng, 0.4, f, f * 1.1, 0.9, rough=0.4, nasal=1.3)), (0.42, voice(rng, 0.45, f * 1.2, f * 0.9, 0.8, rough=0.4, nasal=1.3)))
        save(m, f'incantation{v + 1}', x + zap(rng, d, 0.15), rng, wet=0.35)
    d = 1.6
    save(m, 'eclair', thunder(rng, d, 1.0), rng, wet=0.35)
    # totem : bois plante + bourdonnement electrique qui monte
    d = 1.0
    n = int(d * SR)
    t = t_(d)
    hum = (np.sign(np.sin(2 * np.pi * np.linspace(60, 120, n) * t)) * 0.3 + np.sin(2 * np.pi * 240 * t) * 0.2) * env(n, 0.05, 0.6)
    save(m, 'totem', mix(n, (0, wood_knock(rng, 1.0)), (0, 0.7 * thud(rng, 80, 0.5, 0.7)), (0.05, lp(hum, 2000))), rng, wet=0.25)
    for v in range(2):
        d = 0.35
        save(m, f'decharge{v + 1}', zap(rng, d, 1.0) + 0.3 * hp(rng.standard_normal(int(d * SR)), 5000) * env(int(d * SR), 0.0005, 0.02), rng, wet=0.1)
    # orbe : vrombissement qui part (sinus qui monte + crepitement)
    d = 0.6
    n = int(d * SR)
    whirr = np.sin(2 * np.pi * np.cumsum(np.geomspace(300, 900, n)) / SR) * env(n, 0.01, 0.4) * 0.6
    save(m, 'orbe', whirr + zap(rng, d, 0.5), rng, wet=0.2)
    d = 0.7
    n = int(d * SR)
    save(m, 'explosion', mix(n, (0, zap(rng, 0.5, 1.0)), (0, lp(rng.standard_normal(n), 900) * env(n, 0.001, 0.12) * 1.4)), rng, wet=0.2)
    for v in range(2):
        save(m, f'cri{v + 1}', voice(rng, 0.35, rng.uniform(300, 340), rng.uniform(200, 230), 1.0, rough=1.0, nasal=1.3), rng)
    d = 1.3
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, voice(rng, 1.0, 320, 120, 1.0, rough=1.1, nasal=1.3)), (0.9, wood_knock(rng, 0.6)), (0.2, zap(rng, 0.5, 0.3))), rng)
    for v in range(2):
        d = 1.0
        n = int(d * SR)
        x = voice(rng, 0.7, 210, 190, 0.6, rough=0.4, nasal=1.35) if v == 0 else cackle(rng, 0.6, 260, 7.0, 0.6)
        save(m, f'ambiance{v + 1}', mix(n, (0, x)), rng, wet=0.3)


def boom(rng, dur, big=True):
    """Explosion : claquement, souffle grave, debris qui retombent."""
    n = int(dur * SR)
    crack = bp(rng.standard_normal(n), 300, 6000) * env(n, 0.0005, 0.06) * (2.0 if big else 1.2)
    body = lp(rng.standard_normal(n), 220 if big else 500) * env(n, 0.002, dur * (0.45 if big else 0.25)) * (3.0 if big else 1.5)
    x = crack + body + thud(rng, 45 if big else 90, dur, 1.0 if big else 0.5)
    if big:
        x = x + mix(n, (0.25, rubble(rng, dur - 0.3, 18, 0.35)))
    return x


def gobelin_artificier():
    rng = np.random.default_rng(59)
    m = 'gobelin_artificier'
    # meche : gresillement continu
    d = 0.9
    n = int(d * SR)
    sizzle = hp(rng.standard_normal(n), 3500) * (0.6 + 0.4 * (rng.random(n // 300 + 1) < 0.6).repeat(300)[:n]) * env(n, 0.03, 0.6) * 0.5
    save(m, 'meche', sizzle, rng, wet=0.08)
    for v in range(2):
        d = 0.5
        n = int(d * SR)
        save(m, f'lancer{v + 1}', mix(n, (0, whoosh(rng, 0.4, 400, 2200, 0.9, 0.35)), (0, voice(rng, 0.2, rng.uniform(400, 460), 520, 0.5, nasal=1.2))), rng)
    for v in range(2):
        save(m, f'explosion{v + 1}', boom(rng, 1.6, True), rng, wet=0.35)
    for v in range(2):
        save(m, f'petard{v + 1}', boom(rng, 0.6, False), rng, wet=0.2)
    # fiole : verre qui se brise (tintements aigus) + eclaboussure
    d = 0.7
    n = int(d * SR)
    glass = sum(np.sin(2 * np.pi * rng.uniform(2500, 6000) * t_(d)) * env(n, 0.0005, rng.uniform(0.03, 0.12)) for _ in range(6)) * 0.25
    splash = bp(rng.standard_normal(n), 500, 3000) * env(n, 0.002, 0.15) * 0.8
    save(m, 'fiole', glass + splash, rng, wet=0.2)
    # gaz : sifflement qui s'etale + bulles
    d = 1.6
    n = int(d * SR)
    hiss = bp(rng.standard_normal(n), 2000, 8000) * env(n, 0.05, 1.0) * 0.6
    bubbles = sum(mix(n, (rng.uniform(0, 1.3), np.sin(2 * np.pi * np.geomspace(rng.uniform(300, 600), 900, int(0.06 * SR)) * t_(0.06)) * env(int(0.06 * SR), 0.002, 0.02)))
                  for _ in range(10)) * 0.4
    save(m, 'gaz', hiss + bubbles, rng, wet=0.25)
    for v in range(2):
        save(m, f'cri{v + 1}', voice(rng, 0.3, rng.uniform(420, 480), rng.uniform(280, 320), 1.0, rough=0.9, nasal=1.15), rng)
    d = 1.3
    n = int(d * SR)
    save(m, 'mort', mix(n, (0, voice(rng, 0.8, 440, 160, 1.0, rough=1.0, nasal=1.15)), (0.85, boom(rng, 0.45, False) * 0.5)), rng)
    for v in range(2):
        d = 0.9
        n = int(d * SR)
        x = cackle(rng, 0.7, 400, 11.0, 0.7) if v == 0 else cackle(rng, 0.5, 340, 8.0, 0.6)
        save(m, f'ambiance{v + 1}', mix(n, (0, x)), rng, wet=0.25)


MOBS = {'gobelin_cogneur': gobelin_cogneur, 'gobelin_surineur': gobelin_surineur, 'gobelin_archer': gobelin_archer, 'gobelin_chaman': gobelin_chaman, 'gobelin_artificier': gobelin_artificier}

if __name__ == '__main__':
    for k in (sys.argv[1:] or MOBS):
        MOBS[k]()
        print('sons', k)
