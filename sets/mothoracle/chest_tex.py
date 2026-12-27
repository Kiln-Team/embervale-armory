"""Paints the Oracle's robe. -> tex_src/chest/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moth_paint import *  # noqa
from moth_shape import *  # noqa
A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "chest")
linen(A, TORSO, 10); linen(A, SLEEVE_L, 20); linen(A, SLEEVE_R, 30); wing(A, WING, E, 40, ((.5, .36, .17),)); dark(A, SASH); brass(A, BRASS); fluff(A, FLUFF); lamp(A, GLOW, E); linen(A, DARKW, 60, SAGE, 4.2, .30, 9); cord(A, CORD); finish(A, OUT, E); print("TEX moth chest ok")
