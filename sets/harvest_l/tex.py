"""Paints the Harvest Warden's trousers: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); CANVAS = [(70, 56, 40), (106, 88, 64), (138, 118, 88), (166, 146, 114)]; TWINE = [(92, 68, 40), (142, 110, 68), (186, 152, 102), (210, 182, 134)]
cloth(A, p.L_A, CANVAS, 11, 4.6, dirt=.1); worn(A, p.L_A); cloth(A, p.L_B, CANVAS, 12, 4.6); cloth(A, p.L_SOLE, CANVAS, 13, 4.6)
cloth(A, p.M1, [(74, 26, 18), (118, 46, 30), (150, 70, 46), (176, 104, 74)], 21, 4.6, dirt=.2, stripes=[((206, 178, 134), x, x + .035) for x in (.10, .28, .46, .64, .82)], border=[((206, 178, 134), x, x + .035) for x in (.10, .28, .46, .64, .82)])
cloth(A, p.M2, [(44, 50, 52), (66, 76, 78), (92, 104, 104), (124, 134, 128)], 31, 4.6, dirt=.3); rim(A, p.S1); hide(A, p.S2, 41); cloth(A, p.S4, [(60, 47, 33), (92, 75, 54), (122, 103, 76), (150, 131, 100)], 42, 4.6, dirt=0)
for i, r in enumerate((p.S3, p.S5)): c, n = streaks(r, TWINE, 50 + i, 2, 7, .25); A.set(r, c, .5 * n, .85)
finish(A, E, OUT, "harvest trousers")
