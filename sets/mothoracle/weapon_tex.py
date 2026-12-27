"""Paints the Oracle's weapons: weapon_tex.py staff|wand. -> tex_src/<weapon>/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moth_paint import *  # noqa
from moth_shape import *  # noqa
which = sys.argv[1]; A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", which)
h, w, yy, xx, u, v = size(W_WOOD); n = noise(h, w, 90, 2.2, 400); g = noise(h, w, 50, 14, 401); A.set(W_WOOD, ramp(.44 + .16 * n + .16 * g, [(56, 42, 32), (96, 74, 56), (138, 112, 86), (178, 152, 122)]), 1.0 * n + .4 * g, .66)
wing(A, W_WING, E, 410, ((.5, .40, .18),), power=1.2); brass(A, W_BRASS); lamp(A, W_GLOW, E, 2.4); cord(A, W_CORD); fluff(A, W_FLUFF); linen(A, W_DARK, 420, SAGE, 4.2); finish(A, OUT, E); print("TEX moth", which, "ok")
