"""Paints the Oracle's hood. -> tex_src/hood/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moth_paint import *  # noqa
from moth_shape import *  # noqa
A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "hood")
linen(A, H_CLOTH, 110, border=.09); wing(A, H_WING, E, 120, ((.5, .40, .17),)); brass(A, H_BRASS); fluff(A, H_FEATH, 130, ((92, 62, 48), (140, 102, 74), (188, 154, 112), (222, 200, 160))); lamp(A, H_GLOW, E, 1.9); linen(A, H_VEIL, 140, SAGE, 4.2, .26, 7); fluff(A, H_FLUFF); finish(A, OUT, E); print("TEX moth hood ok")
