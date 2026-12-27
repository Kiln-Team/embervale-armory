"""Paints the Tuskreaver's bracers, boots or trousers: limb_tex.py hands|feet|legs. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tusk_paint import *  # noqa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tusk_shape import *  # noqa
which = sys.argv[1]; A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", which); DARK = [(22, 14, 11), (42, 28, 21), (66, 46, 34), (94, 68, 50)]
for i, r in enumerate((L_A, L_B)):
    if which == "legs": wrapcloth(A, r, 210 + i, 4.2)
    else: A.set(r, *leather(r, DARK, 220 + i, .9))
A.set(L_SOLE, *leather(L_SOLE, DARK, 240, .8)); copper(A, L_COPPER, 250, (), .22, .24)
hide(A, L_WRAP, 260, .05, .24, .026) if which != "legs" else hide(A, L_WRAP, 260, .16, .30, .030)
bandstrap(A, L_STRAP); rim(A, L_RIM); tusk(A, L_TUSK, E, 270); bristle(A, L_BRISTLE); finish(A, OUT, E); print("TEX tusk", which, "ok")
