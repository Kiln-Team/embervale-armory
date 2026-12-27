"""Paints the Silverhart Strider: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (.22, .95, 1.45); BASE = (.70, .95, 1.0); kind = places.of(w)
PINE = [(18, 50, 42), (34, 86, 70), (56, 122, 100), (96, 164, 138)]; SILVER = [(104, 110, 114), (156, 163, 167), (202, 208, 211), (240, 244, 246)]; TARN = [(44, 56, 54), (74, 90, 86), (112, 128, 122), (152, 166, 160)]; HIDE = [(38, 28, 22), (66, 50, 39), (96, 75, 58), (130, 104, 82)]; HORN = ((92, 80, 66), (146, 132, 112), (196, 184, 164), (232, 226, 212))
B_ = [((186, 196, 192), .040, .062), ((186, 196, 192), .078, .086)]
def silver(r, s, wd, tl): metal(A, r, s, wd, tl, SILVER, TARN, .55, .25, rough=.30); A.metal[box(r)] *= .7
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, [(28, 38, 36), (46, 60, 56), (68, 86, 80), (98, 118, 110)], 10 + 9 * i, 4.8)
    cloth(A, p.TORSO, PINE, 12, 4.8, dirt=.2, fold=.08); hem(A, p.TORSO, E, "spears", (214, 222, 222), (120, 186, 166), LIGHT, False, 4, 13, .34, .8)
    cloth(A, p.M1, PINE, 20, 4.8, dirt=.4, fold=.08, border=B_); silver(p.M2, 30, .07, .12); rim(A, p.S1, SILVER, .28); bone(A, p.S2, 40, HORN); hide(A, p.S3, 62, HIDE, stitch=True); pelt(A, p.S4, 70); glow(A, p.S5, E, LIGHT, 1.8, BASE, True)
elif kind is places.HEAD: cloth(A, p.M1, PINE, 120, 4.8, dirt=.3, fold=.08, border=B_); silver(p.M2, 130, .22, .24); metal(A, p.S1, 135, .25, .12, SILVER, TARN, .45, .2, rough=.26); bone(A, p.S2, 140, HORN); hide(A, p.S3, 145, [(24, 18, 15), (42, 32, 26), (62, 48, 39), (86, 68, 56)]); pelt(A, p.S4, 150, ((104, 112, 118), (176, 184, 186), (226, 229, 227), (250, 250, 246)), .42); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, [(28, 38, 36), (46, 60, 56), (68, 86, 80), (98, 118, 110)], 210 + i, 4.8) if w == "legs" and i < 2 else hide(A, r, 220 + i, HIDE)
    cloth(A, p.M1, PINE, 230, 4.8); silver(p.M2, 240, .07, .12); rim(A, p.S1, SILVER, .28); bone(A, p.S2, 250, HORN); hide(A, p.S3, 262, HIDE, stitch=True); pelt(A, p.S4, 270); glow(A, p.S5, E, LIGHT, 1.3, BASE, True)
else: metal(A, p.M1, 320, .06, .34, SILVER, TARN, .5, .25, rough=.26); silver(p.M2, 330, .07, .12); rim(A, p.S1, SILVER, .28); bone(A, p.S2, 340, HORN); hide(A, p.S3, 350, HIDE); pelt(A, p.S4, 360); glow(A, p.S5, E, LIGHT, 1.6, BASE, True)
finish(A, E, OUT, "silverhart " + w)
