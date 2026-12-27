"""Blender: Mothoracle, the foot: a moth at rest: two wings with lit eyes folded over the instep, a plain leather cap for its head, combed feelers laid back"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("mothoracle", ME, lambda t: t.replace("p.S3, 200,", "p.S3, 130,")); p = S.p
F_ = Foot([(-.214, -.208, .036, -.170, .030, .012), (-.204, -.194, .058, -.171, .052, .011), (-.170, -.158, .080, -.172, .067, .011), (-.128, -.116, .100, -.174, .075, .011), (-.086, -.076, .122, -.176, .081, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], arch=.76, front=-.208)
ground(F_, p.S3, p.L_SOLE, smooth=4); counter(p.S3, .012); lame(F_, -.95, 5.5, .0030, p.M1, None, rows=11, cols=21, thick=.0035)
for sd in (1, -1):
    blade(F_, 5.5, 2.35, sd * .30, sd * .80, .30, .0060, p.S4, p.S1, seed=1 + sd, lift=.005, rows=8, cols=7, blunt=.40)
    G, D = blade(F_, 5.6, 1.75, sd * .12, sd * .46, .36, .0110, p.M2, p.S1, .0024, seed=4 + sd, lift=.007, rows=11, cols=9, blunt=.42, start=.10, part="wing"); tube(np.concatenate([G[:, 0], G[::-1, -1]]), .0024, p.S1, "rim", 5, 8)
    g["lamp"](G[7, 4] + D[7, 4] * .0030, D[7, 4], .0110)
    a, n = F_.at(1.25, sd * .16, .0110); q = np.linspace(0, 1, 11); C = a + n * (.030 * np.sin(q * 1.9))[:, None] + np.stack([-sd * (.052 * q ** 1.4), .046 * q ** 1.6, 0 * q], -1); tube(C, .0030 * (1 - .5 * q), p.S1, "stem", 6, 7); T = unit(np.gradient(C, axis=0)); s_ = unit(np.cross(T, n))
    for j in range(2, 11): [feather(C[j], T[j] * .7 + s_[j] * e, n, .017 * math.sin(math.pi * min(.15 + .075 * j, 1)) ** .7, .0036, p.S2, j, .1, 0, 0, 4) for e in (1, -1)]
lame(F_, -.95, 1.35, .0062, p.S3, p.S1, .0028, rows=8, cols=21, seed=6, puff=.0020, thick=.0040, rim_at=0, back=lambda u: .75 * max(1 - abs(u) * 1.25, 0))      # the head: a plain cap of wine-red leather, its point between the wings
quarter(p.S3)
close()
