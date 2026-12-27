"""Paints the Noon Lion's leggings: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); RED = [(56, 12, 12), (98, 22, 18), (134, 34, 26), (164, 54, 38)]
STEEL = [(38, 42, 50), (74, 82, 96), (112, 122, 138), (160, 168, 180)]
cloth(A, p.L_A, RED, 11, 4.6, dirt=.1); a, z, n = leg(p.L_A); u, v = a / TAU_ * 12, z / .0445; k = np.minimum(np.abs(np.mod(u + v + .5, 1) - .5), np.abs(np.mod(u - v + .5, 1) - .5)); times(A, p.L_A, 1 - .45 * smooth(k, .13, 0))
dash = smooth(np.abs(np.mod((v if True else u) * 5, 1) - .5), .36, .26) * smooth(k, .045, .020); over(A, p.L_A, dash, (206, 158, 78), .85, .2); worn(A, p.L_A, pale=(178, 78, 56), mud=(52, 30, 22), power=.30)
cloth(A, p.L_B, RED, 12, 4.6); cloth(A, p.L_SOLE, RED, 13, 4.6); metal(A, p.M1, 230, .26, .26, STEEL, patina=[(30, 30, 34), (50, 48, 48), (72, 66, 60), (96, 84, 70)], green=.45, dents=.6, rough=.34); metal(A, p.M2, 240, .2, .2, STEEL, green=.3)
rim(A, p.S1); hide(A, p.S2, 41); hide(A, p.S3, 43, stitch=True); cloth(A, p.S4, [(74, 46, 20), (128, 86, 36), (176, 128, 58), (212, 168, 90)], 42, 4.6, dirt=0)
finish(A, E, OUT, "noon lion leggings")
