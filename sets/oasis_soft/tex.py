"""Paints the Oasis Warden: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w); LIGHT = (.12, .62, 1.10); BASE = (.35, .80, .95)
WHITE = [(142, 134, 116), (186, 178, 158), (216, 210, 192), (236, 232, 218)]; SAFF = [(118, 62, 14), (172, 104, 28), (212, 144, 52), (236, 182, 92)]; PALM = [(28, 46, 24), (50, 78, 40), (80, 114, 58), (120, 150, 84)]; TAN = [(66, 42, 25), (106, 72, 44), (146, 106, 68), (180, 140, 98)]; TEAL = (44, 104, 108); saff = (206, 136, 44); white = (226, 218, 198)
STR = tuple((TEAL, x, x + .022) for x in np.arange(.04, 1, .125)) + tuple((saff, x, x + .008) for x in np.arange(.085, 1, .125))
def leafp(r, s): c, n = streaks(r, PALM, 60, 3, s, .25); A.set(r, c, .6 * n, .6)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, WHITE, 10 + 9 * i, 4.6, dirt=.35, stripes=STR if i == 0 else STR[::2])
    cloth(A, p.M1, WHITE, 20, 4.6, dirt=.5, fold=.05, stripes=STR, border=((saff, .04, .07),)); cloth(A, p.M2, PALM, 30, 4.8, dirt=.35, fold=.05, border=((saff, .05, .07), (white, .085, .095), (saff, .11, .13))); rim(A, p.S1); cloth(A, p.S2, SAFF, 50, 4.6, stripes=((white, .08, .12), (white, .88, .92))); hide(A, p.S3, 62, TAN, stitch=True); cloth(A, p.S4, WHITE, 70, 7, dirt=.3); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
elif kind is places.HEAD: cloth(A, p.M1, WHITE, 120, 4.4, dirt=.1, fold=.06); leafp(p.M2, 130); rim(A, p.S1); cloth(A, p.S2, SAFF, 140, 4.4, dirt=.1, stripes=((white, .10, .15), (white, .85, .90))); hide(A, p.S3, 160, TAN); cloth(A, p.S4, WHITE, 150, 4.6, dirt=.1, border=((saff, .05, .09), (TEAL, .11, .13), (saff, .15, .16))); glow(A, p.S5, E, LIGHT, 1.7, BASE, True)
else:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, WHITE, 210 + i, 4.6, dirt=.5, stripes=STR[:16:4] if i == 0 else ()) if w == "legs" and i < 2 else hide(A, r, 220 + i, TAN)
    hide(A, p.M1, 230, TAN, stitch=True); cloth(A, p.M2, PALM, 240, 4.8); rim(A, p.S1); cloth(A, p.S2, SAFF, 250, 4.6, stripes=((white, .10, .15), (white, .85, .90))); hide(A, p.S3, 262, TAN, stitch=True); cloth(A, p.S4, WHITE, 270, 4.6, dirt=.3); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
finish(A, E, OUT, "oasis " + w)
