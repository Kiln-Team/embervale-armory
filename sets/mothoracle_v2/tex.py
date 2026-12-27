"""Paints the Lantern-Moth Oracle: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import importlib.util, os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
_s = importlib.util.spec_from_file_location("moth_paint", os.path.join(ME, "..", "mothoracle", "moth_paint.py")); moth = importlib.util.module_from_spec(_s); _s.loader.exec_module(moth)
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (2.4, 1.55, .42); BASE = (1, .80, .42); kind = places.of(w)
JADE = ((50, 116, 96), (86, 162, 132), (138, 204, 166), (198, 234, 194)); IVORY = [(120, 102, 76), (176, 156, 120), (214, 196, 160), (238, 226, 198)]; FERN = [(22, 52, 44), (38, 82, 68), (60, 114, 94), (98, 156, 128)]; MAROON = [(44, 18, 20), (78, 34, 34), (112, 54, 50), (148, 84, 72)]
FLUFF = ((168, 150, 122), (214, 200, 174), (240, 232, 214), (253, 249, 240)); TRIM = ((64, 134, 110), .05, .10), ((214, 172, 92), .115, .135)
def wings(wide, spots=((.5, .30, .22),)): moth.wing(A, p.M2, E, 130, spots, wide, .9, JADE)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, FERN, 10 + 9 * i, 4.6)
    cloth(A, p.M1, IVORY, 20, 4.6, dirt=.3, fold=.06, border=list(TRIM)); wings(1.65); rim(A, p.S1); pelt(A, p.S2, 40, FLUFF); hide(A, p.S3, 62, MAROON, stitch=True); cloth(A, p.S4, FERN, 70, 4.6); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
elif kind is places.HEAD: cloth(A, p.M1, IVORY, 120, 4.6, dirt=.3, fold=.06, border=list(TRIM)); wings(.62); rim(A, p.S1); plume(A, p.S2, 140, [(120, 66, 44), (176, 110, 70), (222, 168, 112), (246, 214, 160)]); dark(A, p.S3); pelt(A, p.S4, 150, FLUFF); glow(A, p.S5, E, LIGHT, 1.7, BASE, True)
else:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, FERN, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i, MAROON)
    cloth(A, p.M1, IVORY, 230, 4.6, dirt=.4); wings(1.30); rim(A, p.S1); pelt(A, p.S2, 250, FLUFF); hide(A, p.S3, 262, MAROON, stitch=True); cloth(A, p.S4, FERN, 270, 4.6); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
finish(A, E, OUT, "mothoracle " + w)
