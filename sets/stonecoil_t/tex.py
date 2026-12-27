"""Paints the Stonecoil Sentinel: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (.20, 1.30, .80); BRICK = [(78, 24, 16), (134, 46, 29), (178, 74, 48), (210, 112, 78)]; kind = places.of(w)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, BRICK, 10 + 9 * i, 4.6)
    metal(A, p.M1, 20, .44, .44, dents=.7); shell(A, p.M2, E, 30, 1.6, LIGHT); rim(A, p.S1); bone(A, p.S2, 40); hide(A, p.S3, 62, stitch=True); cloth(A, p.S4, BRICK, 70, 4.6, fold=.08); hem(A, p.S4, E, "spirals", (226, 184, 108), (168, 92, 60), LIGHT, False, 3, 71, 0.4, 0.9); glow(A, p.S5, E, LIGHT, 1.7)
elif kind is places.HEAD: metal(A, p.M1, 120, .36, .30, dents=.7); shell(A, p.M2, E, 130, 1.8, LIGHT); rim(A, p.S1); bone(A, p.S2, 140); dark(A, p.S3); cloth(A, p.S4, BRICK, 150, 4.6); glow(A, p.S5, E, LIGHT, 1.9)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, BRICK, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i)
    metal(A, p.M1, 230, .26, .26, dents=.7); shell(A, p.M2, E, 240, 1.7, LIGHT); rim(A, p.S1); bone(A, p.S2, 250); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, BRICK, 270, 4.6); glow(A, p.S5, E, LIGHT, 1.7)
elif w == "shield": metal(A, p.M1, 320, 1.0, 1.0, dents=.6); shell(A, p.M2, E, 330, 1.6, LIGHT); rim(A, p.S1); bone(A, p.S2, 340); hide(A, p.S3, 350); wood_(A, p.S4, ((38, 25, 16), (68, 45, 28), (96, 66, 42), (120, 88, 58))); glow(A, p.S5, E, LIGHT, 1.7)
else: metal(A, p.M1, 420, .14, .16, dents=.6); bone(A, p.M2, 430); rim(A, p.S1); wood_(A, p.S2, ((38, 25, 16), (68, 45, 28), (96, 66, 42), (120, 88, 58))); hide(A, p.S3, 450); shell(A, p.S4, E, 460, 1.6, LIGHT); glow(A, p.S5, E, LIGHT, 2.0, even=True)
finish(A, E, OUT, "stonecoil " + w)
