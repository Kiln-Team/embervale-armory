"""Paints the Wolfskin's trousers: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); HIDE = [(34, 30, 27), (58, 51, 45), (84, 74, 64), (114, 101, 86)]
hide(A, p.L_A, 11, HIDE); worn(A, p.L_A, pale=(146, 128, 106), mud=(34, 28, 24)); a, z, n = leg(p.L_A); s_ = np.mod(a + .9 + np.pi, TAU_) - np.pi
under = smooth(np.abs(np.mod(a - (-np.pi / 2 - .60) + np.pi, TAU_) - np.pi) + .10 * n(.012, 8), 1.75, 1.45) * smooth(z, .58, .61) * smooth(z, .90, .84); over(A, p.L_A, under, (58, 52, 48), .85, .5)          # under the fur the skin is dark
for i, (a0, z0, t0) in enumerate(((.55, .74, .5), (.62, .725, .5), (.70, .71, .5), (-.2, .82, -.4), (.35, .63, .2))): x, y = (a - a0) * .08, z - z0; u_, v_ = x * np.cos(t0) + y * np.sin(t0), -x * np.sin(t0) + y * np.cos(t0); k = np.exp(-(v_ / .0011) ** 2) * smooth(np.abs(u_), .030, .012); over(A, p.L_A, np.exp(-(v_ / .0030) ** 2) * smooth(np.abs(u_), .032, .012), (36, 29, 25), .5, .6); over(A, p.L_A, k, (156, 140, 120), .6, .4)      # old claw marks
hide(A, p.L_B, 12, HIDE); hide(A, p.L_SOLE, 13, HIDE); hide(A, p.M1, 21, [(48, 31, 21), (82, 55, 37), (116, 80, 55), (152, 110, 78)])
pelt(A, p.M2, 240, ((58, 52, 48), (92, 85, 78), (130, 121, 111), (170, 160, 146))); pelt(A, p.S5, 250, ((40, 35, 32), (68, 60, 54), (98, 88, 79), (134, 122, 108)))
rim(A, p.S1); bone(A, p.S2, 252); hide(A, p.S4, 43, [(40, 27, 19), (72, 48, 33), (104, 72, 50), (138, 100, 72)]); c, n2 = streaks(p.S3, [(92, 74, 52), (138, 114, 82), (178, 152, 114), (208, 186, 148)], 50, 2, 7, .25); A.set(p.S3, c, .5 * n2, .7)
finish(A, E, OUT, "wolfskin trousers")
