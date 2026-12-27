"""Paints the Bonepicker: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (1.5, .26, .05); kind = places.of(w)
SOOT = [(12, 11, 13), (25, 23, 25), (42, 38, 39), (64, 58, 56)]; RUST = [(66, 26, 14), (116, 50, 24), (160, 80, 40), (192, 114, 62)]; HIDE = [(26, 19, 15), (48, 35, 27), (74, 54, 40), (104, 79, 58)]; RAG = [(52, 42, 34), (84, 70, 56), (116, 99, 80), (146, 128, 104)]
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): hide(A, r, 10 + 9 * i, HIDE)
    plume(A, p.M1, 20, SOOT, RUST); plume(A, p.M2, 30, SOOT); rim(A, p.S1); bone(A, p.S2, 40); hide(A, p.S3, 62, stitch=True); cloth(A, p.S4, RAG, 70, 4.6); glow(A, p.S5, E, LIGHT, 1.6, (1, .55, .3))
elif kind is places.HEAD: metal(A, p.M1, 120, .30, .30, dents=.6); plume(A, p.M2, 130, SOOT, RUST); rim(A, p.S1); bone(A, p.S2, 140); dark(A, p.S3); plume(A, p.S4, 150, SOOT); glow(A, p.S5, E, LIGHT, 2.4, (1, .55, .3), even=True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, RAG, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i, HIDE)
    metal(A, p.M1, 230, .26, .26, dents=.6); plume(A, p.M2, 240, SOOT, RUST); rim(A, p.S1); bone(A, p.S2, 250); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, RAG, 270, 4.6); glow(A, p.S5, E, LIGHT, 1.6, (1, .55, .3))
else:
    metal(A, p.M1, 320, .16, .80 if w == "glaive" else .55, dents=.45, green=.5, cols=[(52, 38, 24), (104, 78, 46), (156, 122, 76), (206, 172, 116)]); plume(A, p.M2, 330, SOOT, RUST); rim(A, p.S1); wood_(A, p.S2, ((26, 20, 17), (46, 35, 28), (68, 52, 41), (92, 72, 57))); hide(A, p.S3, 350, HIDE); bone(A, p.S4, 340); glow(A, p.S5, E, LIGHT, 1.9, (1, .55, .3))
finish(A, E, OUT, "bonepicker " + w)
