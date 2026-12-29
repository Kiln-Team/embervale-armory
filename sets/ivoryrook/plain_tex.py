"""plain_tex.py <folder> <piece ...>: one calm tone for each material, for judging the shapes before anything is painted"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
import layout
from paint3 import *  # noqa
T = dict(M1=((196, 166, 116), .28, 0), M2=((86, 58, 30), .60, 0), S1=((186, 134, 62), .28, 1), S2=((40, 40, 44), .42, 1), S3=((58, 36, 21), .52, 0), COP=((170, 118, 52), .34, 1), S5=((255, 176, 80), .4, 0), PEARL=((20, 66, 46), .22, 0), S4=((22, 60, 42), .85, 0), TORSO=((26, 40, 33), .85, 0), L_SOLE=((26, 21, 17), .8, 0), BLADE=((170, 176, 184), .24, 1))
T["SLEEVE_L"] = T["SLEEVE_R"] = ((30, 46, 38), .8, 0); T["L_A"] = ((27, 36, 31), .85, 0); T["L_B"] = ((46, 32, 22), .55, 0)
for w in sys.argv[2:]:
    A, E, _, OUT = start(sys.argv[1], w); p = layout.of(w); A.base[:] = .05; T_ = dict(T)
    if w in ("shield", "sword"): T_.update(S4=((18, 62, 42), .5, 0))
    if w in ("hands", "feet"): T_.update(L_A=((46, 32, 22), .55, 0))
    for k, r in p.items():
        c, ro, m = T_[k]; c = np.array(c) / 255.
        if w == "chest" and k == "S4": h, W, yy, xx, u, v = size(r); g = ((v > .045) & (v < .085)) | ((v > .115) & (v < .128)); c = np.where(g[..., None], np.array([.62, .45, .20]), c)      # the gilt hem
        A.set(r, c, 0, ro, m)
    if "S5" in p: h = size(p["S5"]); emit(p["S5"], E, np.ones((h[0], h[1], 1)) * np.array([2.2, .95, .24]))
    finish(A, E, OUT, w)
