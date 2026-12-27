"""Paints the Tuskreaver's helm. -> tex_src/helm/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tusk_paint import *  # noqa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tusk_shape import *  # noqa
A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "helm")
hide(A, H_HIDE, 110, .60, .46, .028); copper(A, H_COPPER, 120, (), .30, .10); rim(A, H_RIM); bandstrap(A, H_STRAP); tusk(A, H_TUSK, E, 130); bristle(A, H_BRISTLE); A.set(H_DARK, np.array([.016, .012, .012]), 0, .95); finish(A, OUT, E); print("TEX tusk helm ok")
