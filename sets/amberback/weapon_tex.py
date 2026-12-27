"""Paints the Amberback weapons: weapon_tex.py shield|hammer. -> tex_src/<weapon>/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amber_paint import *  # noqa
from amber_shape import *  # noqa
which = sys.argv[1]; A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", which); s = which == "shield"
copper(A, W_SHELL, 320, (-.36, -.24, -.12, 0, .12, .24, .36) if s else (), .34 if s else .12, .95 if s else .14); copper(A, W_LAME, 330, (), .34 if s else .12, .20 if s else .10); rim(A, W_RIM); copper(A, W_HORN, 340, (), .10, .25)
amber(A, W_AMBER, E, 1.0 if s else 1.25); wood_(A, W_WOOD, ((38, 24, 16), (66, 42, 27), (92, 61, 39), (114, 80, 52)))
c, ht, ro = leather(W_GRIP, [(26, 30, 48), (40, 48, 74), (58, 68, 98), (78, 88, 120)], 362); v = size(W_GRIP)[5]; band = np.abs(np.sin(np.pi * v * 15)) ** .4; A.set(W_GRIP, c * (.45 + .55 * band)[..., None], ht + 2.0 * band, ro)
A.set(W_DARK, np.array([.03, .022, .018]), 0, .9); finish(A, OUT, E); print("TEX amberback", which, "ok")
