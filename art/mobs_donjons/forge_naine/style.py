# -*- coding: utf-8 -*-
"""Style des mobs de la Forge des Profondeurs : fer noir martele, bronze nain grave de runes, cuir brule, basalte et
braise. Les nains sont partis, les machines battent toujours : tout est suie, rivets et lueur de fournaise."""
import entity_kit as ek
from entity_kit import pal, Mat, rivets, scratches, cracks, blotches

P_FER = pal('#0e0e11', '#191a1e', '#27292e', '#393c42', '#4f535a', '#6b7078', '#8f959c')           # fer forge noir
P_ACIER = pal('#23262b', '#3a3f46', '#545a63', '#727a83', '#949ca4', '#b9c0c6', '#dfe4e7')         # acier poli (tables, marteaux)
P_BRONZE = pal('#241206', '#3f220b', '#623812', '#8a541c', '#b0742a', '#d29a44', '#f0c878')        # bronze nain
P_CUIR = pal('#140b06', '#24150b', '#382213', '#4e311c', '#664328', '#7f5836')                     # tablier de cuir
P_BASALTE = pal('#121011', '#1d1a1b', '#2b2728', '#3b3636', '#4e4846', '#645c58')                  # basalte suie
P_BRAISE = pal('#3a0804', '#6e1006', '#a8200a', '#e04410', '#ff7a2a', '#ffb050', '#ffe6b0')        # braise / fonte

BRAISES = (P_BRAISE[2], P_BRAISE[3], P_BRAISE[4])
SUIE = blotches(2.0, (P_BASALTE[0], P_BASALTE[1]), (1, 1.6))
ROUILLE = blotches(1.2, (pal('#4a2410')[0], pal('#6a3816')[0]), (0.8, 1.4))

FER = Mat(P_FER, level=0.55, noise=0.18, scale=2.0, grad=0.35, up=0.25, down=-0.3, rim=0.16, decos=[scratches(2, P_FER[5]), SUIE])
FER_RIVE = Mat(P_FER, level=0.6, noise=0.12, scale=2.0, grad=0.3, up=0.2, rim=0.18, decos=[rivets(P_BRONZE[5], P_FER[0], 1, 4), ROUILLE])
ACIER = Mat(P_ACIER, level=0.5, noise=0.14, scale=(4, 2), grad=0.3, up=0.3, down=-0.3, rim=0.2, decos=[scratches(4, P_ACIER[6], (2, 5)), SUIE])
BRONZE = Mat(P_BRONZE, level=0.52, noise=0.16, scale=2.0, grad=0.35, up=0.25, down=-0.3, rim=0.2, decos=[rivets(P_BRONZE[6], P_BRONZE[0]), SUIE])
CUIR = Mat(P_CUIR, level=0.5, noise=0.2, scale=(2, 4), grad=0.3, up=0.2, rim=0.14, decos=[scratches(3, P_CUIR[5]), SUIE])
BASALTE = Mat(P_BASALTE, level=0.55, noise=0.25, scale=2.0, grad=0.3, up=0.2, rim=0.12,
              decos=[cracks(BRAISES, 0.6, (3, 7), True, P_BRAISE[5])])
BRAISE = Mat(P_BRAISE, level=0.62, noise=0.5, scale=1.5, grad=0.3, glow=True)
