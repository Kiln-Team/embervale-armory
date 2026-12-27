"""Paints what make.py lays under zone 1: tex.py feet|hands. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
LINEN = [(98, 90, 74), (146, 136, 114), (184, 174, 150), (214, 206, 184)]; GREY = [(82, 78, 68), (124, 118, 104), (160, 154, 138), (194, 188, 172)]
for i, r in enumerate((p.L_A, p.L_B)): cloth(A, r, GREY, 210 + i, 5.0, dirt=.5)
hide(A, p.L_SOLE, 215); cloth(A, p.M1, LINEN, 230, 5.0, dirt=.35); cloth(A, p.M2, GREY, 240, 5.0); rim(A, p.S1); bone(A, p.S2, 250, ((150, 146, 128), (190, 186, 166), (220, 216, 198), (240, 238, 224))); hide(A, p.S3, 262); cloth(A, p.S4, GREY, 270, 5.0, dirt=.3); glow(A, p.S5, E, (.12, 1.05, 1.25), 1.0, (.55, .88, .88), True)
finish(A, E, OUT, "sporecap " + w)
