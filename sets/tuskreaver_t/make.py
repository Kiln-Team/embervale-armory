"""Blender: Tuskreaver, the foot: a boar's head: snout with its nostrils, small eyes under iron brows, tusks that curl up at the sides, a ridge of bristles"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("tuskreaver", ME); p = S.p
F_ = Foot([(-.224, -.220, .046, -.170, .030, .014), (-.210, -.202, .062, -.171, .044, .012), (-.172, -.160, .080, -.172, .063, .011), (-.130, -.116, .102, -.174, .076, .011), (-.086, -.076, .124, -.176, .082, .011), (-.040, -.044, .152, -.176, .080, .011), (.014, -.030, .184, -.172, .077, .011)], arch=.72, box=.76, front=-.214)
ground(F_, p.S3, p.L_SOLE, smooth=4); counter(p.S3, .012); lame(F_, -.95, 5.5, .0025, p.S3, None, rows=8, cols=19, thick=.0035)
c, n = F_.at(-.10, 0, .0040); c = np.array([c[0], c[1], .036]); lathe([(.0270, -.010), (.0275, .0010), (.0255, .0050), (.0200, .0058), (0, .0050)], p.S3, c, (0, -1, .14), 20, "snout"); ring(c + np.array(S.Y) * .0042, (0, -1, .14), .0262, .0026, p.S3, .0230)
for sd in (1, -1): lathe([(.0062, .0060), (.0050, .0085), (.0030, .0078), (0, .0066)], p.S5, c + X_ * sd * .0105, (sd * .15, -1, .14), 10, "stud"); ring(c + X_ * sd * .0105 + np.array(S.Y) * .0068, (0, -1, .14), .0066, .0016, p.S3, .0080, n=15, sides=5)
lame(F_, 1.35, 3.5, .0075, p.M1, p.S1, .0032, rows=7, cols=23, seed=2, front=lambda u: -.75 * max(1 - abs(u) * 1.6, 0) + .5 * math.exp(-((abs(u) - .62) / .16) ** 2), puff=.0030)      # the iron brow, cut out over the eyes
lame(F_, 3.25, 5.55, .0105, p.M1, p.S1, .0036, rows=7, cols=23, seed=3, front=lambda u: -.45 * max(1 - abs(u) * 1.3, 0))
for sd in (1, -1):
    c, n = F_.at(1.45, sd * .62, .0045); lathe([(.0085, -.003), (.0080, .0020), (.0048, .0050), (0, .0060)], p.S5, c, n, 12, "stone")
    a, n = F_.at(.75, sd * .84, .0010); w = np.linspace(0, 1, 13); o = np.array([-sd, 0., 0.]); H_ = np.array([a, a + o * .024 + np.array(S.Y) * .010 - Z_ * .002, a + o * .034 + np.array(S.Y) * .014 + Z_ * .028, a + o * .018 + np.array(S.Y) * .012 + Z_ * .054]); tusk(np.stack([(1 - w) ** 3, 3 * w * (1 - w) ** 2, 3 * w * w * (1 - w), w ** 3], -1) @ H_, .0120, p.S2, p.S1, 12)
R = [(k, u) for k, m in ((1.9, 1), (2.6, 2), (3.4, 2), (4.2, 2), (5.0, 2)) for u in np.linspace(-.13, .13, m)]; B_, N_ = (np.array(x) for x in zip(*[F_.at(k, u, .0125) for k, u in R])); A_ = np.array([F_.at(min(k + .7, 5.9), u, .0125)[0] for k, u in R]); fur(B_, N_, unit(A_ - B_), .046, .0085, p.S4, 41, .95)      # bristles
quarter(p.S3)
close()
