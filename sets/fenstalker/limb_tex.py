"""Paints the Fen Stalker's bracers, boots or trousers: limb_tex.py hands|feet|legs. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fen_paint import *  # noqa
from fen_shape import *  # noqa
which = sys.argv[1]; A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", which); DARK = [(20, 16, 16), (38, 31, 29), (58, 48, 43), (84, 70, 60)]
for i, r in enumerate((L_A, L_B)):
    if which == "legs": linen(A, r, [(18, 24, 30), (32, 42, 50), (50, 64, 72), (76, 92, 96)], 210 + i, 4.2)
    elif which == "hands": reptile(A, r, 220 + 9 * i, .24, .47, .010)
    else: A.set(r, *leather(r, DARK, 230 + i, .8))
A.set(L_SOLE, *leather(L_SOLE, DARK, 240, .8)); horn(A, L_SCALE, 250); linen(A, L_WRAP, [(44, 50, 54), (74, 82, 84), (108, 116, 114), (144, 150, 142)], 260, 4.6); strap(A, L_STRAP); brass(A, L_RIM); glow(A, L_GLOW, E); finish(A, OUT, E); print("TEX fen", which, "ok")
