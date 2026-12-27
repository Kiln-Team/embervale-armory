"""Blender: Glacierheart, the foot: a sabaton with a ridge like a ship's bow; ice grows along the ridge and hangs in a fringe from the edge of the sole"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("glacierheart", ME); p = S.p
F_ = Foot([(-.252, -.252, .040, -.168, .005, .012), (-.226, -.218, .062, -.170, .032, .012), (-.184, -.170, .082, -.172, .056, .011), (-.138, -.124, .102, -.174, .072, .011), (-.090, -.078, .124, -.176, .080, .011), (-.041, -.045, .152, -.176, .080, .011), (.013, -.030, .184, -.172, .077, .011)], front=-0.212, keel=.0085, arch=.90)
P, M, up = ground(F_, p.S1, p.L_SOLE, out=.0060, smooth=1); counter(p.M1, .014, rimr=.0042)
V = lambda d: (lambda u: -d * max(1 - abs(u) * 1.2, 0))
lame(F_, -.95, 2.6, .0035, p.M1, None, rows=10, cols=25, thick=.0045); lame(F_, 2.2, 3.9, .0070, p.M1, p.S1, .0032, rows=6, cols=25, seed=2, front=V(.9)); lame(F_, 3.6, 5.55, .0105, p.M1, p.S1, .0036, rows=7, cols=25, seed=3, front=V(.9))
U, K_, q = np.linspace(-1, 1, 11), np.linspace(1.55, -.95, 6), np.random.default_rng(4); G, D = np.zeros((6, 11, 3)), np.zeros((6, 11, 3))      # the toe frozen over: a cap of ice, its edge runs up the steel in points
for a, k in enumerate(K_):
    for b, u in enumerate(U): e = 0 < a < 5 and 0 < b < 10; G[a, b], D[a, b] = F_.at(k + (.55 * (b % 2) - .15 if a == 0 else q.normal() * .12 * e), u + q.normal() * .06 * e, .0060 + (.0025 + abs(q.normal()) * .0030) * (a > 0))
G[..., 2] = np.maximum(G[..., 2], .010); uv = np.stack(np.meshgrid(np.linspace(.04, .96, 11), np.linspace(.96, .04, 6)), -1); facets(G, uv, D, p.M2, 0, 4); slab(G - D * .0040, .0030, p.M2, "back", uv, D)
for i, (k, u, L, r_, way) in enumerate(((3.05, 0, .078, .0185, 0), (2.25, .10, .060, .0160, .15), (1.50, -.04, .046, .0135, -.1), (2.65, -.30, .050, .0125, -.6), (2.55, .36, .044, .0120, .7), (1.75, -.36, .036, .0105, -.7), (1.65, .34, .032, .0100, .7))): c, n = F_.at(k, u, .0050); crystal(c, unit(n + np.array(S.Y) * .55 - X_ * way * .7), L, r_, p.M2, i + 3, 6, .60, flat=.80)      # a ridge of it over the foot
for i, a in enumerate((-.42, 0, .42)): b, d = behind(a, .030, .0150); crystal(b, unit(d * .45 + Z_), (.060, .085, .060)[i], .0140, p.M2, 90 + i, 5, .60, flat=.7)
quarter(p.M1)
close()
