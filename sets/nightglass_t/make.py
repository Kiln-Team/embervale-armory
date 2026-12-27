"""Blender: Nightglass, the foot: knapped from one block of black glass: flat facets to a point, violet light in two of the breaks, splinters behind the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("nightglass", ME); p = S.p
F_ = Foot([(-.262, -.261, .026, -.166, .004, .014), (-.232, -.224, .050, -.169, .030, .013), (-.188, -.174, .076, -.172, .055, .012), (-.140, -.126, .098, -.174, .071, .011), (-.092, -.080, .121, -.176, .080, .011), (-.042, -.046, .151, -.176, .080, .011), (.012, -.030, .183, -.172, .077, .011)], front=-0.216, keel=.0060, arch=.95, box=1.0)
ground(F_, p.S4, p.L_SOLE, lift=.006, smooth=1); lame(F_, -.95, 5.5, .0015, p.S4, None, rows=8, cols=19, thick=.0025)
def glass_(k0, k1, off, rows, cols, seed, place=p.M1, jit=.0032, shift=.22):
    U = np.linspace(-1, 1, cols); K_ = np.linspace(k1, k0, rows); q = np.random.default_rng(seed); G, D = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 3))
    for i, k in enumerate(K_):
        for j, u in enumerate(U):
            e = 0 < i < rows - 1; w = 0 < j < cols - 1; G[i, j], D[i, j] = F_.at(k + (q.normal() * shift if (e or i == rows - 1 and k0 > 0) and w else 0), u + (q.normal() * shift * .35 if w and e else 0), off + (abs(q.normal()) * jit if e else 0))
    G[..., 2] = np.maximum(G[..., 2], .010); uv = np.stack(np.meshgrid(np.linspace(.04, .96, cols), np.linspace(.96, .04, rows)), -1); facets(G, uv, D, place, 0, seed); B_ = G - D * .004; slab(B_, .0030, place, "back", uv, D); return G, D
glass_(-.9, 3.1, .0080, 7, 9, 3); G, D = glass_(2.6, 4.5, .0130, 4, 8, 5); tube(G[-1] - D[-1] * .0030, .0030, p.S5, "glow", 4, 6); G, D = glass_(4.1, 5.6, .0175, 4, 7, 8); tube(G[-1] - D[-1] * .0030, .0030, p.S5, "glow", 4, 6)
counter(p.S4, .0100, rimr=.0036)
for i, (a, z, L) in enumerate(((0, .020, .150), (-.62, .018, .115), (.62, .018, .115), (-1.12, .016, .080), (1.12, .016, .080))): b, d = behind(a, z, .0170); g["shard"](b, unit(Z_ + d * .12), L, .040, 120 + i, d)
quarter(p.S4, strap=p.S3)
close()
