"""Paints the Tuskreaver's jerkin. -> tex_src/chest/*.png, emissive_linear.npy"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tusk_paint import *  # noqa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tusk_shape import *  # noqa
A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "chest")
hide(A, TORSO, 10, 1.05, .72); wrapcloth(A, SLEEVE_L, 20); wrapcloth(A, SLEEVE_R, 30); hide(A, FLAP, 40, .40, .46); copper(A, COPPER, 50, (), .24, .30); bandstrap(A, STRAP); rim(A, RIM); tusk(A, TUSK, E); bristle(A, BRISTLE); finish(A, OUT, E); print("TEX tusk chest ok")
