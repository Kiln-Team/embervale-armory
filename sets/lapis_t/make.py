"""Blender: Lapis, the foot: a stargazer's shoe: a gold crescent for its toe, a star over the instep, stars joined by lines on the blue, a ring with planets round the ankle"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("lapis", ME, lambda t: t.replace("p.S4, 300,", "p.S4, 170,")); p = S.p
F_ = Foot([(-.246, -.243, .034, -.167, .014, .017), (-.226, -.218, .052, -.169, .036, .014), (-.186, -.174, .074, -.172, .057, .011), (-.140, -.126, .095, -.174, .070, .011), (-.092, -.080, .118, -.176, .079, .011), (-.042, -.046, .150, -.176, .079, .011), (.012, -.030, .182, -.172, .076, .011)], front=-.206)
ground(F_, p.S1, p.L_SOLE, lift=.012, smooth=3); counter(p.M1, .0110, rimr=.0032); lame(F_, -.95, 5.5, .0035, p.M1, None, rows=13, cols=23, thick=.0040)
lame(F_, -.95, .35, .0060, p.S1, p.S1, .0024, rows=8, cols=23, seed=2, back=lambda u: 1.75 * abs(u) ** 1.7, thick=.0040, rim_at=0)      # the crescent: its horns run back along the sole
c, n = F_.at(3.75, 0, .0100); up_ = F_.at(3.2, 0)[0] - F_.at(4.3, 0)[0]; ring(c - n * .0015, n, .0265, .0024, p.S1, n=33, sides=6); g["star"](c, n, up_, .0400, p.S1, 8, deep=.16, glow=p.S5, long=1.45)
Q = [(4.9, .62), (4.1, .80), (3.2, .62), (2.6, .82), (1.9, .55), (1.35, .72)]
for sd in (1, -1):
    for i, (k, u) in enumerate(Q):
        c, n = F_.at(k, sd * u, .0050); stud(c, n, .0044 if i % 2 else .0032, p.S5, 8)
        if i: a = Q[i - 1]; line_on(F_, np.linspace(a[0], k, 7), sd * np.linspace(a[1], u, 7), .0046, .0011, p.S1, 4)
g["orbit"](np.array([-.160, .055, .108]), unit(np.array([.22, .20, 1.0])), .1010, .0026, [(.6, .0125, p.M1), (2.55, .0090, p.S5), (4.3, .0105, p.M1)], 0)
quarter(p.M1)
close()
