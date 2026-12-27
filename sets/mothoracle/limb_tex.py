"""Paints the Oracle's bracers, boots or trousers: limb_tex.py hands|feet|legs. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moth_paint import *  # noqa
from moth_shape import *  # noqa
which = sys.argv[1]; A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", which); SOFT = [(48, 38, 32), (78, 62, 52), (110, 90, 74), (142, 120, 98)]
for i, r in enumerate((L_A, L_B)):
    if which == "legs": linen(A, r, 210 + i, SAGE, 4.2)
    else: A.set(r, *leather(r, SOFT, 220 + i, .7))
A.set(L_SOLE, *leather(L_SOLE, SOFT, 240, .7)); wing(A, L_WING, E, 250, ((.5, .38, .17),)); linen(A, L_WRAP, 260, pitch=4.2); cord(A, L_CORD); brass(A, L_BRASS); lamp(A, L_GLOW, E); fluff(A, L_FLUFF); finish(A, OUT, E); print("TEX moth", which, "ok")
