"""Paints the Amberback gauntlets, sabatons or legs: limb_tex.py hands|feet|legs. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amber_paint import *  # noqa
from amber_shape import *  # noqa
which = sys.argv[1]; A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", which)
for i, r in enumerate((L_A, L_B, L_SOLE)):
    if which == "legs" and i < 2: quilt(A, r, 210 + i, 84)
    else: A.set(r, *leather(r, [(24, 17, 13), (44, 31, 23), (66, 46, 33), (92, 66, 46)], 200 + 7 * i, .8))
copper(A, L_SHELL, 220, (-.34, -.17, 0, .17, .34), .24, .26); copper(A, L_LAME, 230, (), .24, .08); rim(A, L_RIM); amber(A, L_AMBER, E); finish(A, OUT, E); print("TEX amberback", which, "ok")
