"""Paints the Steppe Warden's trousers: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); WOOL = [(58, 56, 55), (92, 89, 86), (126, 122, 116), (160, 155, 146)]; RED = [(70, 22, 14), (118, 42, 24), (158, 66, 38), (192, 100, 62)]; TAN = [(48, 30, 20), (82, 55, 36), (118, 84, 56), (154, 116, 82)]; cream = (214, 196, 156)
cloth(A, p.L_A, WOOL, 11, 5.6, dirt=.1); a, z, n = leg(p.L_A); f = n(.0022, 21, 1.6); times(A, p.L_A, 1 + .06 * f); 
worn(A, p.L_A, pale=(176, 168, 152), mud=(66, 50, 36)); cloth(A, p.L_B, WOOL, 12, 5.6); cloth(A, p.L_SOLE, WOOL, 13, 5.6)
cloth(A, p.M1, RED, 21, 4.4, dirt=.12, stripes=[(cream, .08, .12), (cream, .88, .92)]); h, w, yy, xx, u, v = size(p.M1); t = np.abs(np.mod(v * 9, 1) - .5) * 2; d = np.abs(u - .5) * 2; dia = np.abs(d / .62 + t - .62); over(A, p.M1, smooth(dia, .13, .06) + smooth(np.hypot(d / .62, t), .20, .12), cream, .9, .3)      # woven lozenges
hide(A, p.M2, 31, TAN); hide(A, p.S2, 41, [(66, 42, 26), (108, 74, 47), (148, 108, 72), (182, 142, 100)]); rim(A, p.S1); cloth(A, p.S4, [(44, 42, 42), (72, 69, 67), (102, 98, 94), (134, 129, 122)], 42, 5.6, dirt=0)
c, n2 = streaks(p.S3, [(140, 118, 82), (182, 160, 120), (212, 194, 154), (232, 218, 182)], 50, 2, 7, .25); A.set(p.S3, c, .5 * n2, .85); c, n2 = streaks(p.S5, RED, 51, 2, 7, .25); A.set(p.S5, c, .6 * n2, .85)
finish(A, E, OUT, "steppe warden trousers")
