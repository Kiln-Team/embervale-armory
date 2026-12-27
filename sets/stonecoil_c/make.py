"""Blender: Stonecoil, the back: one large fossil coil lies in the calf, a row of vertebrae runs from it to the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("stonecoil", ME); p = S.p
calf(p.M1, rows=5, cols=9); B = Back(); k0, R_, W_ = 6.45, .088, 2.15; a_ = (W_ - 1) / (W_ + 1); on = lambda x, y, o: B.at(k0 + y / STEP, np.clip((x - .010) / .132, -1, 1), o)
n = 46; t = np.linspace(0, 2.75, n); rc = R_ / (1 + a_) * W_ ** -t; h = rc * a_ * 1.12 * (1 + .18 * np.abs(np.sin(np.pi * t * 6)) ** 1.5); th = t * TAU + 2.6; C, D = (np.array(x) for x in zip(*[on(r * math.cos(b), r * math.sin(b), .0045 + .0035 * (1 - r / rc[0])) for r, b in zip(rc, th)])); T = unit(np.gradient(C, axis=0)); loft(C, unit(np.cross(T, D)), D, h, .0085 * (h / h[0]) ** .5, p.S2, "shell", 1.0, 6, 1.0)
t = np.linspace(.0, 1.9, 25); rr = rc[0] * W_ ** -t * (1 - a_); C = np.array([on(r * math.cos(b), r * math.sin(b), .0105)[0] for r, b in zip(rr, t * TAU + 2.6)]); tube(C, .0034 * W_ ** (-t * .35), p.S5, "glow", 3, 6)      # light in the seam
for i in range(4):
    k, w = .95 + .95 * (3 - i), .24 - .024 * i; lame(B, k - .34, k + .34, .0050, p.S2, None, rows=3, cols=5, u0=-w, u1=w, puff=.0045, thick=.0045, seed=i, part="bone", front=lambda u: .12 * (u / w) ** 2, back=lambda u: -.12 * (u / w) ** 2)
    for sd in (1, -1): Q = B.path([(k, sd * w * .7), (k + .20, sd * (w + .20 - .02 * i)), (k + .05, sd * (w + .38 - .05 * i))], .0050, 5)[0]; tusk(Q, .0062 - .0004 * i, p.S2, None, 4)      # ribs
done()
