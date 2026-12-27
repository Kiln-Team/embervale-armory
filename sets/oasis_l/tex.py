"""Paints the Oasis Warden's trousers: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); WHITE = [(142, 134, 116), (186, 178, 158), (216, 210, 192), (236, 232, 218)]; SAFF = [(118, 62, 14), (172, 104, 28), (212, 144, 52), (236, 182, 92)]; PALM = [(28, 46, 24), (50, 78, 40), (80, 114, 58), (120, 150, 84)]; green, saff = (58, 100, 52), (200, 132, 44)
c0 = lambda i, n: .04 + .92 * (i + .5) / n; STR = [(green, c0(i, 11) - .0125, c0(i, 11) + .0125) for i in range(11)] + [(saff, c0(i, 11) + d - .0022, c0(i, 11) + d + .0022) for i in range(11) for d in (-.0215, .0215)]
cloth(A, p.L_A, WHITE, 11, 4.4, dirt=.1, stripes=STR); worn(A, p.L_A, pale=(226, 218, 198), mud=(134, 108, 72), power=.75, hem=.53); cloth(A, p.L_B, WHITE, 12, 4.4); cloth(A, p.L_SOLE, WHITE, 13, 4.4)
cloth(A, p.M1, WHITE, 20, 4.4, dirt=.2); cloth(A, p.M2, PALM, 30, 4.6, dirt=.2, border=((saff, .06, .09),)); rim(A, p.S1); cloth(A, p.S2, SAFF, 50, 4.4, dirt=.15, stripes=(((226, 218, 198), .10, .15), ((226, 218, 198), .85, .90)))
cloth(A, p.S4, [(126, 118, 100), (168, 160, 140), (200, 194, 174), (222, 218, 202)], 42, 4.4, dirt=0); c, n2 = streaks(p.S3, [(120, 84, 34), (170, 122, 56), (208, 160, 88), (230, 192, 126)], 51, 2, 7, .25); A.set(p.S3, c, .5 * n2, .85); c, n2 = streaks(p.S5, [(104, 54, 14), (160, 94, 28), (204, 136, 50), (232, 178, 92)], 52, 2, 7, .25); A.set(p.S5, c, .6 * n2, .85)
finish(A, E, OUT, "oasis trousers")
