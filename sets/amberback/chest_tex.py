"""Paints the Amberback cuirass. -> tex_src/chest/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amber_paint import *  # noqa
from amber_shape import *  # noqa
A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "chest")
for i, r in enumerate((TORSO, SLEEVE_L, SLEEVE_R)): quilt(A, r, 10 + i)
copper(A, SHELL, 20, (-.36, -.27, -.18, -.09, .09, .18, .27, .36)); copper(A, SHELL2, 30, (), .40, .085); rim(A, RIM); iron_(A, IRON); amber(A, AMBER, E); strap(A, STRAP)
A.set(BUG, np.array([.13, .060, .022]), 0, .35); finish(A, OUT, E); print("TEX amberback chest ok")
