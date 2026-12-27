"""Paints the Nightglass Headsman: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (.72, .14, 1.75); BASE = (.86, .62, 1.0); kind = places.of(w)
STEEL = [(40, 38, 46), (74, 70, 82), (116, 112, 124), (172, 168, 178)]; HIDE = [(20, 17, 22), (38, 33, 41), (60, 53, 63), (88, 79, 91)]; DUSK = [(28, 15, 43), (54, 29, 80), (84, 48, 122), (126, 82, 170)]; VIOLET = [(48, 20, 78), (84, 38, 126), (122, 62, 170), (164, 104, 210)]; UNDER = [(18, 16, 22), (32, 28, 38), (48, 43, 56), (70, 64, 80)]
B_ = [((150, 140, 168), .035, .055), ((150, 140, 168), .07, .078)]
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, UNDER, 10 + 9 * i, 4.6)
    obsidian(A, p.M1, E, 20); cloth(A, p.M2, VIOLET, 30, 4.8, dirt=.3, fold=.08); hem(A, p.M2, E, "teeth", (196, 184, 226), (26, 18, 42), LIGHT, False, 4, 31, 0.4, 1.0); rim(A, p.S1, STEEL, .34); cloth(A, p.S2, UNDER, 40, 4.6); hide(A, p.S3, 62, HIDE, stitch=True); hide(A, p.S4, 70, HIDE, 1.1); glow(A, p.S5, E, LIGHT, 1.6, BASE, True)
elif kind is places.HEAD:
    obsidian(A, p.M1, E, 120, cols=((9, 8, 14), (24, 20, 37), (58, 47, 88), (140, 120, 186)), veins=.40); cloth(A, p.M2, DUSK, 130, 4.8, dirt=.5, fold=.10); metal(A, p.S1, 135, .25, .12, STEEL, UNDER, .5, .4, (), .34); dark(A, p.S2); hide(A, p.S3, 145, [(14, 11, 16), (26, 21, 29), (42, 35, 46), (62, 54, 66)])
    glow(A, p.S4, E, (.60, .34, 1.10), .22, (.74, .66, .92)); A.rough[box(p.S4)] = .12; glow(A, p.S5, E, LIGHT, 2.2, BASE, True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, UNDER, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i, HIDE)
    obsidian(A, p.M1, E, 230); cloth(A, p.M2, VIOLET, 240, 4.8); rim(A, p.S1, STEEL, .34); cloth(A, p.S2, UNDER, 250, 4.6); hide(A, p.S3, 262, HIDE, stitch=True); hide(A, p.S4, 270, HIDE, 1.1); glow(A, p.S5, E, LIGHT, 1.6, BASE, True)
else: obsidian(A, p.M1, E, 320, power=1.2, veins=.75); cloth(A, p.M2, VIOLET, 330, 4.8); rim(A, p.S1, STEEL, .34); wood_(A, p.S2, ((24, 19, 26), (42, 34, 44), (62, 52, 64), (88, 76, 90))); hide(A, p.S3, 350, HIDE); hide(A, p.S4, 340, HIDE); glow(A, p.S5, E, LIGHT, 2.0, BASE, True)
finish(A, E, OUT, "nightglass " + w)
