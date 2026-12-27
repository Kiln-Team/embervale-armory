"""Paints the Copper Warden's trousers: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); BLUE = [(30, 42, 60), (50, 70, 96), (76, 100, 128), (112, 136, 158)]; COPPER = [(82, 36, 20), (150, 74, 40), (204, 114, 66), (240, 168, 116)]
cloth(A, p.L_A, BLUE, 11, 4.6, dirt=.1); worn(A, p.L_A, pale=(150, 170, 186), mud=(62, 50, 40)); cloth(A, p.L_B, BLUE, 12, 4.6); cloth(A, p.L_SOLE, BLUE, 13, 4.6)
hide(A, p.M1, 21, [(44, 28, 18), (80, 52, 33), (116, 78, 50), (152, 110, 74)]); hide(A, p.M2, 31, [(64, 40, 24), (106, 68, 42), (146, 98, 62), (180, 132, 90)])
rim(A, p.S1, COPPER, .38); hide(A, p.S2, 41, [(32, 22, 16), (58, 39, 27), (86, 58, 40), (114, 80, 56)], stitch=True); cloth(A, p.S4, [(24, 34, 54), (38, 54, 82), (58, 80, 110), (88, 112, 138)], 42, 4.6, dirt=0)
for i, r in enumerate((p.S3, p.S5)): c, n = streaks(r, [(120, 96, 60), (172, 142, 96), (208, 180, 132), (228, 206, 166)], 50 + i, 2, 7, .25); A.set(r, c, .5 * n, .85)
finish(A, E, OUT, "copper warden trousers")
