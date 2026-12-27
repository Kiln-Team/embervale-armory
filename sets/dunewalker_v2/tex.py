"""Paints the Dunewalker: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (1.7, .72, .12); BASE = (1, .75, .35); kind = places.of(w)
SAND = [(122, 98, 66), (172, 142, 98), (208, 180, 132), (232, 210, 168)]; OCHRE = [(104, 54, 20), (158, 88, 34), (200, 126, 56), (228, 164, 92)]; TEAL = [(16, 40, 44), (28, 64, 68), (46, 92, 94), (80, 126, 122)]; TAN = [(50, 33, 21), (84, 58, 37), (118, 84, 55), (152, 114, 78)]; HAWK = [(92, 60, 34), (146, 100, 58), (194, 146, 92), (230, 194, 142)]
cream = (214, 194, 152); band_ = ((cream, .05, .065), ((40, 86, 88), .075, .115), (cream, .125, .14))
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, SAND, 10 + 9 * i, 4.6)
    cloth(A, p.M1, OCHRE, 20, 4.8, fold=.06, border=band_); cloth(A, p.M2, SAND, 30, 4.6, fold=.06, border=band_); rim(A, p.S1); plume(A, p.S2, 40, HAWK, bars=5, barcol=(44, 28, 18)); hide(A, p.S3, 62, TAN, stitch=True); cloth(A, p.S4, TEAL, 70, 4.6, stripes=((cream, .08, .13), (cream, .87, .92))); metal(A, p.S5, 80, .2, .2, dents=.7)
elif kind is places.HEAD: cloth(A, p.M1, SAND, 120, 4.4, fold=.08); metal(A, p.M2, 130, .26, .2, dents=.6, lines=(-.32, -.24, .24, .32)); rim(A, p.S1); cloth(A, p.S2, TEAL, 140, 4.4, stripes=((cream, .08, .13), (cream, .87, .92))); dark(A, p.S3); plume(A, p.S4, 150, HAWK, bars=5, barcol=(44, 28, 18)); glow(A, p.S5, E, LIGHT, 2.2, BASE)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, SAND, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i, TAN)
    metal(A, p.M1, 230, .22, .24, dents=.7, lines=(-.3, .3)); plume(A, p.M2, 240, HAWK, bars=5, barcol=(44, 28, 18)); rim(A, p.S1); cloth(A, p.S2, OCHRE, 250, 4.6); hide(A, p.S3, 262, TAN, stitch=True); cloth(A, p.S4, SAND, 270, 4.6); glow(A, p.S5, E, LIGHT, 1.7, BASE)
else:
    metal(A, p.M1, 320, .10, .5, dents=.45, green=.5, cols=[(58, 42, 26), (112, 84, 50), (166, 130, 82), (214, 180, 122)]); plume(A, p.M2, 330, HAWK, bars=5, barcol=(44, 28, 18)); rim(A, p.S1); wood_(A, p.S2, ((52, 32, 18), (86, 55, 32), (118, 80, 48), (146, 106, 68))); hide(A, p.S3, 350, TAN); cloth(A, p.S4, TEAL, 340, 4.0); glow(A, p.S5, E, LIGHT, 1.9, BASE)
finish(A, E, OUT, "dunewalker " + w)
