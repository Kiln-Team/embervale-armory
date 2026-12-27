"""Paints the Snowdrift's trousers: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); RED, CREAM, BLUE = (158, 44, 38), (226, 216, 194), (50, 78, 110); CH = knit_chart()
knit(A, p.L_A, (BLUE, CREAM, RED), 11, 100 / .92, 150, CH, dirt=0, shift=9); worn(A, p.L_A, pale=(170, 176, 180), mud=(62, 56, 52), power=.45)
knit(A, p.L_B, (BLUE, CREAM, RED), 12, 40, 60); knit(A, p.L_SOLE, (BLUE, CREAM, RED), 13, 24, 40); knit(A, p.M1, (RED, CREAM, BLUE), 21, 20, 18, CH, dirt=.1, shift=0)
c, ht, ro = leather(p.M2, [(74, 48, 30), (118, 80, 50), (156, 114, 76), (188, 148, 106)], 31, .55); h, w = size(p.M2)[:2]; A.set(p.M2, c * (1 + .07 * noise(h, w, 24, 24, 32))[..., None], .35 * ht + .3 * noise(h, w, 1.5, 1.5, 33), .95)
rim(A, p.S1); knit(A, p.S2, (CREAM, RED, BLUE), 41, 14, 6, dirt=.1); knit(A, p.S4, ((42, 66, 94), CREAM, RED), 42, 4, 40, dirt=0)
c, n2 = streaks(p.S3, [(172, 160, 134), (206, 196, 172), (230, 222, 202), (244, 240, 226)], 50, 2, 7, .25); A.set(p.S3, c, .5 * n2, .9); c, n2 = streaks(p.S5, [(96, 24, 20), (142, 38, 32), (176, 58, 48), (204, 92, 78)], 51, 2, 7, .25); A.set(p.S5, c, .6 * n2, .9)
finish(A, E, OUT, "snowdrift trousers")
