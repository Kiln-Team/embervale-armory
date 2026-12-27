"""Paints what make.py lays under zone 1: tex.py feet|hands. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
HIDE = [(36, 24, 17), (66, 44, 30), (98, 68, 46), (132, 98, 68)]
for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, HIDE)
hide(A, p.M1, 230, [(52, 30, 18), (92, 56, 34), (130, 84, 52), (164, 116, 78)], stitch=True); pelt(A, p.M2, 240, ((62, 52, 44), (96, 84, 72), (134, 120, 104), (172, 158, 140))); rim(A, p.S1); bone(A, p.S2, 250); hide(A, p.S3, 262, HIDE); pelt(A, p.S4, 270, ((44, 40, 37), (72, 66, 61), (104, 97, 90), (142, 134, 125))); glow(A, p.S5, E, (2.0, 1.1, .3), 1.0)
finish(A, E, OUT, "wolfskin " + w)
