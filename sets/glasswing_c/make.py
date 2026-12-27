"""Blender: Glasswing, the back: two pairs of wings folded over the calf, lit from within, their tips cross above the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("glasswing", ME, bands=True, calf=False); p = S.p
calf(p.M1, off=.013); B = Back()
for sd in (1, -1):
    leaf(B, 7.6, 1.55, sd * .20, sd * .34, .25, .0030 + .0010 * sd, p.S2, None, rim=p.S1, rimr=.0018, rows=8, cols=5, blunt=.50, bend=sd * .10)
    leaf(B, 8.65, 2.75, sd * .14, sd * .36, .33, .0085 + .0012 * sd, p.S2, p.S1, .0024, rim=p.S1, rimr=.0022, rows=10, cols=7, blunt=.50, bend=sd * .14)
    for a, b in ((.10, .52), (-.16, .10)): C, D = B.path([(8.2, sd * .16), (6.4, sd * (.34 + a)), (4.4, sd * (.36 + b * .55))], .0135, 9); tube(C, .0013, p.S1, "vein", 4, 7)
for i, k in enumerate((8.55, 7.95, 7.4)): c, n = B.at(k, 0, .0120); pearl(c, .0092 - .0016 * i, p.S5, 9)
done()
