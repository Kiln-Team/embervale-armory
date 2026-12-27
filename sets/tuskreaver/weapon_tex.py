"""Paints the Tuskreaver's weapons: weapon_tex.py greataxe|cleaver. -> tex_src/<weapon>/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tusk_paint import *  # noqa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tusk_shape import *  # noqa
which = sys.argv[1]; A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", which)
h, w, yy, xx, u, v = size(W_WOOD); n = noise(h, w, 90, 2.2, 400); g = noise(h, w, 50, 14, 401); A.set(W_WOOD, ramp(.36 + .16 * n + .16 * g, [(22, 14, 10), (48, 31, 21), (82, 55, 37), (120, 86, 60)]), 1.2 * n + .4 * g, .70)
tusk(A, W_TUSK, E, 410, 1.15); copper(A, W_COPPER, 420, (), .24, .26); A.set(W_GRIP, *leather(W_GRIP, [(20, 13, 10), (40, 26, 19), (64, 43, 31), (94, 67, 48)], 430, .9)); rim(A, W_RIM); bristle(A, W_BRISTLE)
h, w, yy, xx, u, v = size(W_BLADE); s = noise(h, w, 40, 1.8, 440); b = noise(h, w, 34, 34, 441); p = noise(h, w, 5, 5, 442); edge = smooth(u + .05 * b, .30, .08); rust = smooth(b + .4 * p, .5, 1.3) * (1 - edge)      # u 0 = the edge: black iron, a raw bright edge, a little rust
c = ramp(np.clip(.26 + .10 * s + .12 * b + .08 * p + .55 * edge, 0, 1), [(52, 52, 56), (98, 98, 102), (150, 150, 152), (218, 220, 220)]); c = c * (1 - .7 * rust)[..., None] + np.array([.23, .10, .045]) * (.7 * rust)[..., None]
A.set(W_BLADE, c, .16 * s + .10 * p + .25 * b, np.clip(.50 - .20 * edge + .30 * rust, .2, .9), .85 - .7 * rust); finish(A, OUT, E); print("TEX tusk", which, "ok")
