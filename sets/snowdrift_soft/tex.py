"""Paints the Snowdrift Warden: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w); LIGHT = (1.55, .72, .20); BASE = (1.0, .80, .46)
RED, CREAM, BLUE = (158, 44, 38), (232, 222, 200), (58, 92, 128); Y1 = (RED, CREAM, BLUE); Y2 = (BLUE, CREAM, RED); SKIN = [(74, 48, 30), (118, 80, 50), (156, 114, 76), (188, 148, 106)]; FELT = [(66, 64, 62), (98, 96, 92), (128, 124, 118), (160, 156, 148)]; HIDE = [(52, 32, 20), (86, 56, 36), (122, 84, 56), (156, 114, 80)]; BR = [(80, 56, 26), (138, 102, 48), (190, 150, 78), (226, 194, 124)]; CH = knit_chart()
def suede(r, s, cols=SKIN): c, ht, ro = leather(r, cols, s, .55); h, W, yy, xx, u, v = size(r); A.set(r, c * (1 + .07 * noise(h, W, 24, 24, s))[..., None], .35 * ht + .3 * noise(h, W, 1.5, 1.5, s + 1), .95)
if kind is places.CHEST:
    knit(A, p.TORSO, Y1, 10, 100, 78, CH, shift=6); knit(A, p.SLEEVE_L, Y1, 19, 60, 72, CH); knit(A, p.SLEEVE_R, Y1, 28, 60, 72, CH)
    knit(A, p.M1, Y1, 20, 60, 36, CH, dirt=.35, shift=14); suede(p.M2, 30); rim(A, p.S1, BR); knit(A, p.S2, (CREAM, BLUE, BLUE), 50, 12, 24); hide(A, p.S3, 62, HIDE, stitch=True); pelt(A, p.S4, 70, ((168, 158, 140), (208, 200, 184), (234, 228, 214), (250, 246, 236))); glow(A, p.S5, E, LIGHT, 1.6, BASE, True)
elif kind is places.HEAD: knit(A, p.M1, Y1, 120, 80, 46, CH, dirt=.1, shift=3); suede(p.M2, 130); rim(A, p.S1, BR); knit(A, p.S2, (CREAM, BLUE, BLUE), 140, 8, 12); hide(A, p.S3, 160, HIDE); pelt(A, p.S4, 150, ((168, 158, 140), (208, 200, 184), (234, 228, 214), (250, 246, 236))); glow(A, p.S5, E, LIGHT, 1.6, BASE, True)
else:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)):
        if w == "hands" and i < 2: knit(A, r, Y1, 210 + i, 30, 64)
        elif w == "legs" and i < 2: cloth(A, r, [(38, 44, 54), (60, 68, 80), (86, 94, 106), (116, 124, 134)], 215 + i, 6.0, dirt=.4)
        else: suede(r, 220 + i, FELT if i < 2 else HIDE)
    knit(A, p.M1, Y1, 230, 40, 18, CH, shift=0); suede(p.M2, 240, FELT if w == "feet" else SKIN); rim(A, p.S1, BR); knit(A, p.S2, (CREAM, RED, BLUE), 250, 14, 10); hide(A, p.S3, 262, HIDE, stitch=True); pelt(A, p.S4, 270, ((168, 158, 140), (208, 200, 184), (234, 228, 214), (250, 246, 236))); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
finish(A, E, OUT, "snowdrift " + w)
