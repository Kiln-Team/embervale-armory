"""Blender: Dunewalker, the foot: wrapped in linen against the sand, crossed by thongs, a hawk's beak of bronze over the toes and its feathers at the ankle"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("dunewalker", ME, lambda t: t.replace("p.S4, 330,", "p.S4, 190,")); p = S.p
F_ = Foot([(-.214, -.208, .036, -.170, .030, .012), (-.204, -.194, .058, -.171, .052, .011), (-.170, -.158, .080, -.172, .067, .011), (-.128, -.116, .100, -.174, .075, .011), (-.086, -.076, .122, -.176, .081, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], arch=.80, front=-.203)
ground(F_, p.S3, p.L_SOLE, smooth=4); counter(p.S3, .012, rimr=.0036); lame(F_, -.95, 5.5, .0015, p.S4, None, rows=9, cols=21, thick=.0030)
for i in range(6): a = 5.2 - .78 * i; t = (.32, .12)[i % 2]; G, D = F_.grid(a - .52, a + .50, .0050 + .0012 * (i % 2), rows=4, cols=23, puff=.0022, front=lambda u: t * u, back=lambda u: t * u); slab(G, .0030, p.S4 if i % 3 else p.S2, "wrap", uv_true(G, seed=i), D)
for t in (1, -1): u = np.linspace(-.97, .97, 17); C, N_ = (np.array(x) for x in zip(*[F_.at(3.35 + 1.45 * t * a, a, .0110) for a in u])); band(C, N_, .0085, p.S3, thick=.0035)
c, n = F_.at(3.35, 0, .0145); lathe([(.0170, -.004), (.0170, .0020), (.0140, .0045), (.0120, .0030), (.0060, .0050), (0, .0065)], p.M1, c, n, 18, "disc"); stud(c + n * .005, n, .0052, p.S5, 9)
lame(F_, -.95, 1.15, .0112, p.M1, p.S1, .0030, rows=9, cols=23, seed=9, back=lambda u: 1.15 * max(1 - abs(u) * 1.35, 0) ** 1.2, thick=.0045, rim_at=0)      # the beak, its root runs up the ridge
a, n = F_.at(.30, 0, .0097); w = np.linspace(0, 1, 11); H_ = np.array([a - n * .004 - np.array(S.Y) * .012, a + n * .004 + np.array(S.Y) * .008, a + np.array(S.Y) * .015 - Z_ * .010, a + np.array(S.Y) * .010 - Z_ * .030]); H_[-1][2] = max(H_[-1][2], .016); tusk(np.stack([(1 - w) ** 3, 3 * w * (1 - w) ** 2, 3 * w * w * (1 - w), w ** 3], -1) @ H_, .0105, p.M1, None, 12, side=X_)
for sd in (1, -1): c, n = F_.at(.95, sd * .40, .0122); stud(c, n, .0030, p.S3, 6)
for i, (y, z, L) in enumerate(((.030, .118, .115), (.040, .100, .105), (.048, .082, .090), (.054, .064, .072))): d = np.array([-1., 0, 0]); x = reach(Vector((-.170, y, z)), Vector(d), .16) or .07; feather(np.array([-.170 - x - .0180, y, z]), unit(np.array([-.22, .85, .52 - .12 * i])), d, L, .0165, p.M2, 70 + i, .08, 0, .06)
c = np.array([-.170 - (reach(Vector((-.170, .030, .092)), Vector((-1, 0, 0)), .16) or .07) - .0190, .030, .092]); lathe([(.0125, -.006), (.0125, .0030), (.0095, .0060), (0, .0072)], p.M1, c, (-1, 0, 0), 14, "disc")
quarter(p.S4, strap=p.S3)
close()
