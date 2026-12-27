"""Blender: Amberback, the back: a beetle's closed wing cases, a drop of amber where they meet"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("amberback", ME); p = S.p
calf(p.M1, rows=5, cols=9); B = Back()
for sd in (1, -1):
    lame(B, 1.75, 8.55, lambda x: .0050 + .0085 * math.sin(math.pi * min(x * .85 + .10, 1)), p.M2, p.S1, .0028, rows=8, cols=5, u0=.045 * sd, u1=.90 * sd, seed=3 + sd, thick=.0040, front=lambda u: 3.1 * abs(u / .9) ** 2.4, back=lambda u: -.9 * abs(u / .9) ** 2.2, part="wing case")
    for i, k in enumerate((6.4, 4.9)): c, n = B.at(k, sd * (.46 - .07 * i), .0120); pearl(c, .0125 - .0025 * i, p.S5, 8)
Q = [(8.5, -.22), (7.75, 0), (8.5, .22)]; G, D = B.grid(7.70, 8.65, .0135, u0=-.24, u1=.24, rows=3, cols=5, front=lambda u: .95 * abs(u / .24)); slab(G, .004, p.M1, "shield", uv_true(G, seed=9), D); tube(hoop(G), .0020, p.S1, "rim", 4, 8)
c, n = B.at(8.35, 0, .0150); lathe([(.0165, -.004), (.0165, .0030), (.0125, .0040)], p.S1, c, n, 9, "rim"); lathe([(.0125, .0010), (.0110, .0055), (.0060, .0085), (0, .0095)], p.S5, c, n, 9, "amber")
lame(B, 1.75, 7.9, .0055, p.S5, None, rows=7, cols=2, u0=-.05, u1=.05, thick=.0020, part="glow")      # light where the wings close
done()
