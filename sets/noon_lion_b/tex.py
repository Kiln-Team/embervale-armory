"""Paints what make.py lays under zone 1: tex.py feet|hands. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
STEEL = [(40, 46, 56), (78, 88, 102), (122, 132, 146), (178, 186, 196)]; RED = [(62, 12, 12), (112, 24, 20), (156, 40, 32), (190, 70, 56)]
for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i)
metal(A, p.M1, 230, .26, .26, STEEL, [(24, 28, 34), (44, 50, 58), (70, 78, 88), (104, 112, 122)], .5, .5, (), .32); metal(A, p.M2, 240, .1, .1, GOLD); rim(A, p.S1); bone(A, p.S2, 250); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, RED, 270, 4.8); glow(A, p.S5, E, (2.0, 1.15, .28), 1.4, (.98, .90, .60), True)
finish(A, E, OUT, "noon lion " + w)
