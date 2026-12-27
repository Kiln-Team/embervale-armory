"""Blender: Fenstalker, the back: a pike's back fin, folded open to both sides of a spine that runs down to the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("fenstalker", ME, bands=True, calf=False); p = S.p
calf(p.M1, off=.0155, rows=6, cols=11); B = Back()
for sd in (1, -1): fan(B, [(2.9, sd * .03), (8.0, sd * .03)], [(3.6, sd * .40), (5.2, sd * .66), (6.8, sd * .82), (8.0, sd * .84), (8.95, sd * .62)], 7, p.M2, p.S4, off=.0040, fine=2, rows=5, scal=.13, boner=.0034, lift=.003, over=1.02)
C, D = B.path([(8.75, 0), (6, 0), (3, 0), (1.0, 0)], .0060, 21); q = np.linspace(0, 1, 21); tube(C, .0082 * (1 - .55 * q) * (1 + .16 * np.sin(q * 62)), p.M1, "spine", 7, 7)
for i, k in enumerate((2.45, 1.85, 1.3)): w = .24 - .04 * i; leaf(B, k + .55, k - .45, 0, 0, w, .0065 + .0010 * (3 - i), p.S4, None, rows=5, cols=5, start=.30, lift=.002, part="scale")
done()
