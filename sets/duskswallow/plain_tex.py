"""plain_tex.py <folder> <piece ...>: one calm tone for each material, for judging the shapes before anything is painted"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
import layout
from paint3 import *  # noqa
T = dict(M1=((44, 44, 50), .30, 1), M2=((44, 48, 66), .33, 1), S1=((196, 118, 78), .30, 1), S2=((26, 27, 34), .42, 1), S3=((44, 36, 34), .55, 0), COP=((176, 98, 62), .34, 1), S5=((255, 170, 70), .4, 0), PEARL=((214, 200, 186), .22, 0), S4=((26, 27, 36), .85, 0), BEAK=((44, 40, 44), .28, 1), TORSO=((30, 30, 38), .85, 0), L_SOLE=((24, 22, 24), .8, 0), BLADE=((168, 176, 188), .22, 1))
for k in ("SLEEVE_L", "SLEEVE_R", "L_A"): T[k] = T["TORSO"]
T["L_B"] = ((36, 31, 32), .55, 0); T["SLEEVE_L"] = T["SLEEVE_R"] = ((36, 36, 46), .8, 0)
for w in sys.argv[2:]:
    A, E, _, OUT = start(sys.argv[1], w); p = layout.of(w); A.base[:] = .05
    for k, r in p.items(): c, ro, m = T[k]; A.set(r, np.array(c) / 255., 0, ro, m)
    if "S5" in p: h = size(p["S5"]); emit(p["S5"], E, np.ones((h[0], h[1], 1)) * np.array([2.0, .75, .16]))
    finish(A, E, OUT, w)
