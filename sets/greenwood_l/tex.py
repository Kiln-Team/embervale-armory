"""Paints the Greenwood's leggings: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); HIDE = [(40, 36, 22), (70, 62, 38), (100, 88, 56), (134, 118, 80)]
hide(A, p.L_A, 11, HIDE); worn(A, p.L_A, pale=(168, 148, 104), mud=(38, 44, 24)); a, z, n = leg(p.L_A); over(A, p.L_A, smooth(n(.022, 6) + .5 * n(.006, 7), .7, 1.9) * smooth(z, .95, .60), (66, 88, 38), .6, .7)          # moss green rubbed into it
hide(A, p.L_B, 12, HIDE); hide(A, p.L_SOLE, 13, HIDE)


def cut(r, seed, cols):
    """a leaf of dyed hide: veins pressed into it, darker at the edge"""
    hide(A, r, seed, cols); h, w, yy, xx, u, v = size(r); s = np.abs(u - .5) * 2; t = (1 - v) * 7.5 - s * 1.5; vein = np.exp(-((np.mod(t, 1) - .5) / .07) ** 2) * smooth(s, 1.0, .75); times(A, r, 1 - .30 * vein - .28 * smooth(s, .72, 1.0) + .12 * smooth(np.abs(np.mod(t, 1) - .5), .10, .30))


cut(p.M2, 31, [(30, 44, 20), (52, 74, 32), (80, 104, 48), (116, 136, 74)]); cut(p.M1, 21, [(58, 40, 20), (94, 66, 34), (130, 94, 52), (164, 126, 78)])
rim(A, p.S1, [(66, 42, 20), (120, 84, 42), (168, 126, 70), (208, 170, 108)], .5); hide(A, p.S2, 41, [(24, 22, 14), (44, 39, 25), (66, 58, 38), (90, 80, 54)]); hide(A, p.S4, 43, [(48, 34, 20), (80, 58, 35), (112, 84, 53), (146, 114, 76)], stitch=True)
c, n2 = streaks(p.S3, [(84, 62, 38), (128, 98, 62), (168, 134, 90), (200, 168, 120)], 50, 2, 7, .25); A.set(p.S3, c, .5 * n2, .8); plume(A, p.S5, 270, [(40, 52, 18), (92, 96, 32), (148, 116, 44), (190, 140, 64)])
finish(A, E, OUT, "greenwood leggings")
