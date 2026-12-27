"""Paints the Fen Stalker's hood. -> tex_src/hood/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fen_paint import *  # noqa
from fen_shape import *  # noqa
A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "hood")
linen(A, HOOD, INDIGO, 140, 4.2); linen(A, COWL, INDIGO, 150, 4.2); linen(A, VEIL, [(44, 50, 54), (74, 82, 84), (108, 116, 114), (144, 150, 142)], 160, 4.6); glow(A, H_GLOW, E); horn(A, H_SCALE); brass(A, H_BRASS); A.set(H_DARK, np.array([.012, .014, .02]), 0, .95); finish(A, OUT, E); print("TEX fen hood ok")
