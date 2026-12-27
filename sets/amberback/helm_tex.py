"""Paints the Amberback helm. -> tex_src/helm/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amber_paint import *  # noqa
from amber_shape import *  # noqa
A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "helm")
copper(A, H_SHELL, 120, (-.38, -.26, -.13, .13, .26, .38), .30, .26); copper(A, H_LAME, 130, (), .30, .09); rim(A, H_RIM); copper(A, H_HORN, 140, (), .10, .20); amber(A, H_AMBER, E, 1.2)
h, w, yy, xx, u, v = size(H_DARK); A.set(H_DARK, np.broadcast_to(np.array([.018, .014, .012]), (h, w, 3)), 0, .95); finish(A, OUT, E); print("TEX amberback helm ok")
