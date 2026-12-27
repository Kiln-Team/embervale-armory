"""Paints the Fen Stalker's weapons: weapon_tex.py bow|knife. -> tex_src/<weapon>/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fen_paint import *  # noqa
from fen_shape import *  # noqa
which = sys.argv[1]; A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", which)
h, w, yy, xx, u, v = size(W_LIMB); n = noise(h, w, 4, 90, 300); g = noise(h, w, 30, 60, 301); ring = np.sin(2 * np.pi * (v * 26 + .5 * g))                                     # layered horn and dark wood, polished
A.set(W_LIMB, ramp(.36 + .16 * n + .12 * g + .07 * ring, [(18, 20, 28), (34, 42, 58), (60, 76, 92), (120, 136, 134)]), .8 * n + .3 * ring, .40)
horn(A, W_SCALE, 310); reptile(A, W_GRIP, 320, .12, .16, .0085, [(28, 20, 18), (52, 38, 32), (80, 60, 48), (112, 88, 68)]); brass(A, W_BRASS); glow(A, W_GLOW, E, power=2.2); linen(A, W_CORD, [(70, 66, 54), (112, 106, 88), (150, 142, 120), (184, 176, 150)], 330, 3.0)
h, w, yy, xx, u, v = size(W_BLADE); s = noise(h, w, 60, 1.6, 340); b = noise(h, w, 40, 40, 341); edge = smooth(u, .16, .02); wave = np.sin(2 * np.pi * (v * 9 + .10 * np.sin(u * 40) + .25 * b))       # u 0 = the edge, 1 = the back; watered steel, bluish
A.set(W_BLADE, ramp(np.clip(.42 + .10 * s + .10 * b + .10 * wave * (1 - edge) + .42 * edge, 0, 1), [(58, 70, 86), (104, 122, 140), (156, 172, 184), (224, 232, 234)]), .35 * s + .3 * wave, np.clip(.36 - .12 * edge + .06 * b, .2, .6), .7)
finish(A, OUT, E); print("TEX fen", which, "ok")
