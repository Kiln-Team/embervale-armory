"""Blender: Lanternjaw, the back: a fish's forked tail lies spread on the calf, small lamps run down from it to the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("lanternjaw", ME); p = S.p
calf(p.M1); B = Back()
fan(B, [(3.5, -.10), (3.9, -.05), (4.1, 0), (3.9, .05), (3.5, .10)], [(5.0, -.80), (8.0, -.86), (8.7, -.52), (6.9, 0), (8.7, .52), (8.0, .86), (5.0, .80)], 11, p.S2, p.M2, lift=.006, fine=2, rows=5)
for i, (a, b) in enumerate(((3.2, 4.3), (2.5, 3.5), (1.8, 2.8))): w = .20 - .02 * i; lame(B, a, b, .0060 - .0015 * i, p.M1, p.S1, .0018, rows=4, cols=7, u0=-w, u1=w, front=lambda u: -.25 * (1 - (u / w) ** 2), puff=.003, seed=i, rim_at=-1)
for i, k in enumerate((3.65, 2.95, 2.25, 1.55, .95)): c, n = B.at(k, 0, .0070 - .0008 * i); pearl(c, .0085 - .0008 * i, p.S5, 8)
done()
