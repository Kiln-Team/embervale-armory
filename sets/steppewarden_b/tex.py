"""Paints the Steppe Warden's gloves and boots: tex.py feet|hands -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
BUCK = [(96, 66, 40), (142, 102, 66), (178, 136, 94), (206, 168, 124)]; PALM = [(52, 33, 21), (82, 54, 35), (110, 76, 50), (138, 100, 70)]; TIP = [(40, 26, 17), (62, 42, 28), (84, 58, 39), (110, 80, 55)]; RED = [(84, 26, 18), (128, 44, 28), (164, 66, 42), (194, 98, 66)]; cream = (222, 208, 176)
hide(A, p.L_A, 511, BUCK); hide(A, p.L_B, 512, PALM); hide(A, p.L_SOLE, 513, TIP); hide(A, p.M1, 514, PALM); cloth(A, p.M2, RED, 515, 6.0, .15); metal(A, p.S1, 516, .1, .1, GOLD, dents=.5)
cloth(A, p.S2, RED, 517, 6.0, .15); x0, y0, x1, y1 = p.S3; TW, OR = (x0, y0, x0 + .17, y1), (x0 + .19, y0, x1, y1)
c, n = streaks(TW, [(150, 130, 96), (190, 170, 132), (216, 198, 162), (234, 220, 188)], 41, 1.2, 6, .24); yy = size(TW)[2]; A.set(TW, c, .3 * n + .5 * np.sin(yy * .9 + n), .88)
cloth(A, OR, [(150, 130, 96), (190, 170, 132), (216, 198, 162), (234, 220, 188)], 518, 6.0, .1)
hide(A, p.S4, 519, TIP); hide(A, p.S5, 520, PALM)
finish(A, E, OUT, "steppewarden " + w)
