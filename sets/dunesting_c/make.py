"""Blender: Dunesting, the back: the scorpion's tail climbs from the heel up the calf, light in its joints, the lit bulb and the sting on top"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("dunesting", ME, drop=("Q = [behind(0, z, o)",)); p = S.p
calf(p.M1); B = Back(); K_ = np.linspace(.9, 7.0, 7)
for i in range(6):
    a, b, w = K_[i], K_[i + 1], .40 - .035 * i; lame(B, a - .10, b + .22, lambda x: .0035 + .0025 * (1 - x), p.M2, p.S1, .0016, rows=4, cols=7, u0=-w, u1=w, front=lambda u: .22 * (u / w) ** 2, back=lambda u: -.34 * (u / w) ** 2, puff=.002, thick=.0040, seed=i, part="joint")
    x = np.linspace(-w * .80, w * .80, 5); line_on(B, b + .14 - .30 * (x / w) ** 2, x, .0058, .0026, p.S5, 4)
C, D = B.path([(7.05, 0), (7.6, 0), (8.1, .02), (8.45, .06)], .0060, 9); T = unit(np.gradient(C, axis=0)); q = np.linspace(0, 1, 9); r = .0235 * np.sin(np.pi * (.12 + .80 * q)) ** .7; loft(C, unit(np.cross(T, D)), D, r, r * .55, p.S5, "bulb", 3, 12, 1.0)
C, D = B.path([(8.35, .05), (8.75, .20), (8.62, .42), (8.05, .56), (7.35, .55)], .0095, 11); tusk(C, .0125, p.S1, None, 8)
done()
