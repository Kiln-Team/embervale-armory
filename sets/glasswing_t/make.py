"""Blender: Glasswing, the foot: a beetle: two wing cases that part over the instep, a pronotum before them, a horned head over the toes"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("glasswing", ME, lambda t: t.replace("p.S3, 240,", "p.S3, 150,")); p = S.p
F_ = Foot([(-.214, -.208, .036, -.170, .030, .012), (-.204, -.194, .058, -.171, .052, .011), (-.170, -.158, .080, -.172, .067, .011), (-.128, -.116, .100, -.174, .075, .011), (-.086, -.076, .122, -.176, .081, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], arch=.74)
ground(F_, p.S3, p.L_SOLE, smooth=4); counter(p.M1, .013)
lame(F_, -.95, 5.5, .0025, p.S3, None, rows=6, cols=15, thick=.0030)
for sd in (1, -1): lame(F_, 2.15, 5.65, lambda x: .0065 + .0125 * math.sin(math.pi * min(x * .86 + .10, 1)) ** .8, p.M2, p.S1, .0030, rows=10, cols=11, seed=2 + sd, u0=.030 * sd, u1=.99 * sd, front=lambda u: .55 * abs(u) ** 2, thick=.0042)      # the wing cases
for sd in (1, -1):
    for u in (.34, .66): line_on(F_, np.linspace(5.2, 2.75, 11), np.full(11, sd * u), .0195, .0016, p.S1, 4)      # their furrows
lame(F_, 1.05, 2.65, .0085, p.M1, p.S1, .0032, rows=7, cols=25, seed=5, puff=.0065, front=lambda u: .25 * math.cos(u * math.pi * 1.5) * .6)      # the pronotum
lame(F_, -.95, 1.35, .0060, p.M1, p.S1, .0026, rows=8, cols=21, seed=6, puff=.0020, rim_at=-1)                    # the head
a, n = F_.at(.75, 0, .0070); w = np.linspace(0, 1, 13); H_ = np.array([a - n * .004, a + np.array(S.Y) * .014 + Z_ * .010, a + np.array(S.Y) * .026 + Z_ * .034, a + np.array(S.Y) * .010 + Z_ * .066]); tusk(np.stack([(1 - w) ** 3, 3 * w * (1 - w) ** 2, 3 * w * w * (1 - w), w ** 3], -1) @ H_, .0120, p.M1, p.S1, 12, side=X_)
for sd in (1, -1):
    c, n = F_.at(.95, sd * .62, .0075); lathe([(.0090, -.004), (.0085, .0020), (.0050, .0058), (0, .0070)], p.S5, c, n, 14, "stone")
    a, n = F_.at(.35, sd * .45, .0070); q = np.linspace(0, 1, 11); C = a + np.stack([-sd * (.022 * q + .010 * q ** 2), -.012 * np.sin(q * 2.2), .020 * q ** 1.5], -1); tube(C, .0032 * (1 - .4 * q), p.S1, "feeler", 5, 7); stud(C[-1], C[-1] - C[-2], .0042, p.S1, 6)
quarter(p.M1)
close()
