"""Paints the Amberback Bulwark: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (1.70, .72, .10); BASE = (1, .60, .14); kind = places.of(w)
COP = [(74, 34, 22), (138, 68, 42), (190, 104, 66), (232, 156, 108)]; VERD = [(30, 68, 62), (56, 110, 98), (96, 150, 132), (142, 186, 166)]; SHINE = [(98, 36, 20), (172, 76, 38), (222, 122, 66), (252, 186, 128)]
INDIGO = [(24, 30, 64), (38, 48, 98), (58, 72, 132), (92, 110, 170)]; HORN = ((150, 84, 46), (92, 46, 28), (48, 25, 18), (26, 15, 12)); TRIM = ((214, 142, 58), .06, .10), ((214, 142, 58), .13, .15)
def copper(r, s, wd, tl): metal(A, r, s, wd, tl, COP, VERD, .60, .9, rough=.36)
def case(r, s, wd, tl): metal(A, r, s, wd, tl, SHINE, VERD, .22, .25, rough=.20)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, INDIGO, 10 + 9 * i, 4.6)
    copper(p.M1, 20, .44, .44); case(p.M2, 30, .30, .36); rim(A, p.S1); bone(A, p.S2, 40, HORN); hide(A, p.S3, 62, stitch=True); cloth(A, p.S4, INDIGO, 70, 4.6, fold=.08); hem(A, p.S4, E, "cells", (226, 172, 84), (196, 140, 66), LIGHT, True, 3, 71, 0.36, 0.55); glow(A, p.S5, E, LIGHT, 1.5, BASE)
elif kind is places.HEAD: copper(p.M1, 120, .36, .30); case(p.M2, 130, .30, .24); rim(A, p.S1); bone(A, p.S2, 140, HORN); dark(A, p.S3); cloth(A, p.S4, INDIGO, 150, 4.6); glow(A, p.S5, E, LIGHT, 1.7, BASE)
else:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, INDIGO, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i)
    copper(p.M1, 230, .26, .26); case(p.M2, 240, .26, .26); rim(A, p.S1); bone(A, p.S2, 250, HORN); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, INDIGO, 270, 4.6); glow(A, p.S5, E, LIGHT, 1.5, BASE)
finish(A, E, OUT, "amberback " + w)
