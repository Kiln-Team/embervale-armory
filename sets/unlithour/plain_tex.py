"""plain_tex.py <folder> <piece ...>: one calm tone for each material, for judging the shapes before anything is painted. The gown alone goes from near black to violet"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
import layout
from paint3 import *  # noqa
T = dict(M1=((30, 26, 38), .62, 0), M2=((34, 29, 43), .74, 0), S1=((176, 174, 186), .30, 1), S2=((46, 44, 52), .42, 1), S3=((30, 25, 31), .50, 0), COP=((120, 118, 130), .36, 1), S5=((96, 40, 210), .4, 0), PEARL=((206, 200, 196), .2, 0), S4=((66, 38, 98), .70, 0), FACE=((206, 198, 188), .24, 0), WAX=((206, 194, 170), .5, 0), TORSO=((26, 23, 33), .8, 0), L_SOLE=((22, 20, 24), .8, 0))
for k in ("SLEEVE_L", "SLEEVE_R", "L_A"): T[k] = ((30, 26, 38), .72, 0)
T["L_B"] = ((30, 25, 31), .5, 0)
for w in sys.argv[2:]:
    A, E, _, OUT = start(sys.argv[1], w); p = layout.of(w); A.base[:] = .05; T_ = dict(T)
    if w == "staff": T_.update(M1=((52, 49, 58), .40, 1), M2=((40, 37, 45), .46, 1))
    if w in ("hands", "feet"): T_.update(L_A=((30, 25, 31), .5, 0))
    for k, r in p.items():
        c, ro, m = T_[k]; c = np.array(c) / 255.
        if w == "chest" and k == "M2": h, W, yy, xx, u, v = size(r); q = np.clip((.62 - v) / .62, 0, 1) ** 1.15; c = np.array([.105, .090, .135]) * (1 - q[..., None]) + np.array([.335, .185, .50]) * q[..., None]
        A.set(r, c, 0, ro, m)
    if "S5" in p: h = size(p["S5"]); emit(p["S5"], E, np.ones((h[0], h[1], 1)) * np.array([.50, .13, 1.6]))
    finish(A, E, OUT, w)
