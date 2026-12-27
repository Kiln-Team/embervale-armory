"""Paints what make.py lays under zone 1: tex.py feet|hands. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
BARK = ((34, 25, 17), (66, 50, 34), (100, 78, 54), (138, 114, 82)); LEAF = [(24, 42, 16), (46, 78, 28), (78, 112, 42), (124, 150, 70)]; FALL = [(62, 32, 14), (112, 60, 26), (156, 92, 42), (190, 130, 70)]; MOSS = [(38, 36, 22), (62, 58, 34), (88, 82, 50), (118, 110, 72)]
for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, [(38, 27, 18), (64, 47, 31), (92, 69, 46), (122, 96, 66)])
wood_(A, p.M1, BARK); plume(A, p.M2, 240, LEAF); wood_(A, p.S1, ((58, 66, 30), (92, 100, 48), (130, 134, 70), (166, 164, 98))); bone(A, p.S2, 250); wood_(A, p.S3, ((44, 32, 21), (80, 60, 40), (118, 92, 62), (152, 124, 88))); plume(A, p.S4, 270, FALL); glow(A, p.S5, E, (.35, 1.5, .25), 1.2, (.7, .95, .5), True)
finish(A, E, OUT, "greenwood " + w)
