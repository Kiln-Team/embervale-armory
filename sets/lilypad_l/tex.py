"""Paints the Lilypad's trousers: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "legs_l")]
from paint_legs import *  # noqa
from tarline import tar
A, E, p, OUT = start(ME, "legs"); BLUE = [(24, 40, 76), (40, 64, 112), (66, 96, 146), (108, 138, 178)]
cloth(A, p.L_A, BLUE, 11, 4.2, dirt=.05); a, z, n = leg(p.L_A); ys, xs = box(p.L_A); worn(A, p.L_A, pale=(128, 156, 186), mud=(40, 44, 48), power=.7, hem=.50)
crack = np.exp(-(n(.020, 31) / .05) ** 2) * smooth(n(.05, 32), -.4, .8) * smooth(z, .60, .66); over(A, p.L_A, crack, (150, 172, 196), .45, .7); A.rough[ys, xs] = np.clip(.52 + .10 * n(.02, 33) + .25 * crack, .3, .9)          # wax goes white where it is bent
t = tar(a) - z + .0025 * n(.006, 34); k = smooth(t, -.0012, .0012); over(A, p.L_A, smooth(t, -.022, 0) * (1 - k), (28, 34, 50), .55, .7); over(A, p.L_A, k, (26, 22, 19), .94, .55); over(A, p.L_A, k * smooth(n(.014, 35), .7, 1.8), (74, 58, 42), .35, .6)          # a dark halo, the tar, brown where it wore thin
A.rough[ys, xs] = A.rough[ys, xs] * (1 - k) + k * np.clip(.44 + .10 * n(.016, 36), .34, .7)
cloth(A, p.L_B, BLUE, 12, 4.2); cloth(A, p.L_SOLE, BLUE, 13, 4.2); h, w = size(p.M1)[:2]; A.set(p.M1, ramp(.5 + .2 * noise(h, w, 20, 20, 20), [(16, 13, 11), (26, 21, 18), (38, 31, 26), (58, 48, 40)]), .4 * noise(h, w, 8, 8, 21), .30)
cloth(A, p.M2, [(120, 104, 76), (164, 146, 110), (200, 184, 146), (228, 216, 184)], 31, 4.4, dirt=.35); wood_(A, p.S1, ((104, 66, 36), (150, 102, 58), (190, 140, 88), (218, 176, 124))); hide(A, p.S2, 41, [(40, 27, 19), (70, 48, 33), (102, 74, 50), (138, 106, 74)]); cloth(A, p.S4, [(20, 32, 62), (32, 52, 94), (52, 78, 124), (86, 114, 156)], 42, 4.2, dirt=0)
c, n2 = streaks(p.S3, [(150, 130, 88), (190, 170, 126), (216, 200, 160), (234, 222, 188)], 50, 2, 7, .25); A.set(p.S3, c, .5 * n2, .8); c, n2 = streaks(p.S5, [(96, 82, 42), (142, 124, 68), (182, 164, 100), (208, 194, 134)], 51, 2, 7, .25); A.set(p.S5, c, .6 * n2, .8)
finish(A, E, OUT, "lilypad trousers")
