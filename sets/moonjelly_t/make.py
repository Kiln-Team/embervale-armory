"""Blender: Moonjelly, the foot: a soft slipper whose toe curls up into a small lit bell; the rim of a jellyfish spreads round the ankle, its arms trail along the foot"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("moonjelly", ME, lambda t: t.replace("p.S4, 300,", "p.S4, 150,")); p = S.p
F_ = Foot([(-.262, -.262, .066, -.166, .0050, .036), (-.244, -.236, .066, -.168, .024, .023), (-.202, -.190, .073, -.171, .049, .016), (-.152, -.138, .089, -.173, .067, .011), (-.100, -.088, .113, -.175, .078, .011), (-.045, -.048, .147, -.176, .079, .011), (.012, -.030, .181, -.172, .076, .011)], front=-0.203, arch=.85, box=.92)
bell, arm = g["bell"], g["arm"]
ground(F_, p.S3, p.S4, out=.0025, lift=.018, top=.0130, z0=-.0070, smooth=4); counter(p.M1, .009, rimr=.0026)
lame(F_, -.9, 5.5, .0035, p.M1, None, rows=13, cols=19, thick=.0035)
for sd in (1, -1): line_on(F_, np.linspace(.35, 4.6, 19), sd * np.interp(np.linspace(0, 1, 19), [0, .4, 1], [.25, .62, .55]), .0050, .0017, p.S1, 4)      # braid along the vamp
# the rim: three lobed skirts of jelly, one over another, round the instep
def skirt(k0, k1, off, lobes, r, seed, amp=.18, wide=1.0):
    v = np.linspace(-1, 1, lobes * 6 + 1); f = np.abs(np.cos(v * lobes * math.pi / 2)); rows = 5; G, D = np.zeros((rows, len(v), 3)), np.zeros((rows, len(v), 3))
    for i, x in enumerate(np.linspace(0, 1, rows)):
        for j, a in enumerate(v): G[i, j], D[i, j] = F_.at(k1 + (k0 - k1) * x - amp * f[j] * x ** 2 * 1.6, a * wide, off + .010 * x ** 2.2 + .0032 * (f[j] - .5) * x)
    G[..., 2] = np.maximum(G[..., 2], .010); slab(G, .0028, r, "skirt", np.stack(np.broadcast_arrays(.5 + .47 * v[None], .97 - .94 * np.linspace(0, 1, rows)[:, None]), -1), D); tube(G[-1], .0019, p.S5, "edge", 4, 8)
skirt(2.75, 4.6, .0060, 9, p.M2, 1); skirt(3.75, 5.2, .0115, 7, p.S2, 2, .16, .92); skirt(4.6, 5.65, .0160, 5, p.M2, 3, .14, .80)
for i, u in enumerate((-.80, -.48, -.16, .16, .48, .80)): k = np.linspace(3.0, 1.55 - .35 * (i % 2), 13); line_on(F_, k, u * (1 - .10 * np.linspace(0, 1, 13)) + .035 * np.sin(np.linspace(0, 9, 13) + i), .0062, .0024 * np.linspace(1, .25, 13), p.S5 if i % 2 else p.S2, 4)
b = np.array(F_.at(0, 0, 0)[0]) + np.array([0, -.004, .002]); q = np.linspace(0, 1, 9); C = b + Z_ * (.026 * q)[:, None] + np.array(S.Y) * (.006 * np.sin(q * 3) - .020 * q ** 2)[:, None]; tube(C, .0050 * (1 - .5 * q), p.M1, "curl", 7, 7); bell(C[-1] + Z_ * .010, Z_ + np.array(S.Y) * .10, .0170, .0190, p.M2, 25, 6, 6, .16, 1.0, p.S5, .0024)
quarter(p.M1)                  # closes the side between the counter and the toe
close()
