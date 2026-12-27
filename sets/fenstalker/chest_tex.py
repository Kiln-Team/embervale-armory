"""Paints the Fen Stalker's coat. -> tex_src/chest/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fen_paint import *  # noqa
from fen_shape import *  # noqa
A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "chest")
reptile(A, TORSO, 10, 1.05, .72, .016); reptile(A, SLEEVE_L, 20, .44, .56, .012); reptile(A, SLEEVE_R, 30, .44, .56, .012); linen(A, COAT, INDIGO, 40, 4.0); horn(A, SCALE); strap(A, STRAP); brass(A, BRASS); glow(A, GLOW, E); glow(A, VIAL, E, power=2.2); finish(A, OUT, E); print("TEX fen chest ok")
