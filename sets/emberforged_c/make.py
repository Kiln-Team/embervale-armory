"""Blender: Emberforged, the back: a riveted boiler plate, its seam stands open and glows"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("emberforged", ME); p = S.p
calf(p.M1, rows=5, cols=9); B = Back()
for sd in (1, -1):
    lame(B, 1.05, 8.55, .0060, p.M1, p.S1, .0030, rows=5, cols=5, u0=.060 * sd, u1=.62 * sd, seed=4 + sd, thick=.0050, front=lambda u: .9 * max(abs(u) - .30, 0), back=lambda u: -.9 * max(abs(u) - .30, 0))
    for k in np.linspace(1.75, 8.05, 5): c, n = B.at(k, sd * .20, .0062); stud(c, n, .0062, p.S1, 6)
lame(B, 1.05, 8.55, .0024, p.S5, None, rows=6, cols=2, u0=-.075, u1=.075, thick=.0020, part="glow")
for k in (2.55, 4.05, 5.55, 7.05): lame(B, k - .16, k + .16, .0092, p.S1, None, rows=2, cols=4, u0=-.27, u1=.27, thick=.0040, seed=int(k * 9), part="clamp")
done()
