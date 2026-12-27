"""Blender: Fenstalker, the foot: a marsh bird's: long toes spread under a web of skin, claws at their ends, scales over the instep"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("fenstalker", ME, lambda t: t.replace("p.S2, 280,", "p.S2, 170,")); p = S.p
F_ = Foot([(-.196, -.192, .024, -.170, .034, .011), (-.186, -.176, .042, -.171, .054, .011), (-.156, -.146, .064, -.172, .068, .011), (-.120, -.110, .088, -.174, .076, .011), (-.082, -.074, .115, -.176, .081, .011), (-.038, -.044, .149, -.176, .080, .011), (.014, -.030, .182, -.172, .077, .011)], front=-.200)
ground(F_, p.S3, p.L_SOLE, smooth=4); counter(p.M1, .0125, rimr=.0036); lame(F_, -.95, 5.5, .0025, p.S3, None, rows=10, cols=21, thick=.0030)
# the web: from the ankle to a rim that swings in between the five toes and lies just over the ground
v = np.linspace(-1, 1, 41); f = np.cos(v * 4 * math.pi); X = np.linspace(0, 1, 11); q = np.array([-.172, -.030, 0]); O = v * 1.18; G = np.zeros((11, 41, 3))
Lt = .185 * (1 - .16 * np.abs(v) ** 1.6) * (.90 + .10 * f); R_ = np.stack([q[0] - np.sin(O) * Lt * .62, q[1] - np.cos(O) * Lt * .98, np.full(41, .012) + .006 * (f + 1)], -1)
for j, a in enumerate(v):
    for i, x in enumerate(X):
        s0, n0 = F_.at(3.6 - 3.4 * x * (1 - .55 * a * a), a * (.55 + .35 * x), .0060 + .0022 * f[j]); y = np.clip((x - .45) / .55, 0, 1) ** 1.5; G[i, j] = s0 * (1 - y) + R_[j] * y; G[i, j, 2] = max(G[i, j, 2] + .013 * math.sin(math.pi * y), .011)
D = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); D = unit(D); D = np.where(D[..., 2:] < 0, -D, D); slab(G, .0026, p.S4, "web", np.stack(np.broadcast_arrays(.5 + .47 * v[None], .97 - .94 * X[:, None]), -1), D); tube(G[-1], .0018, p.S1, "rim", 4, 8)
for j in (0, 10, 20, 30, 40):
    C = G[:, j] + D[:, j] * .0020; tube(C, .0080 * np.interp(X, [0, .3, .8, 1], [.5, 1, .85, .75]) * (1 + .10 * np.sin(X * 34)), p.M1, "toe", 8, 7); d = unit((C[-1] - C[-3]) * np.array([1, 1, 0])); w = np.linspace(0, 1, 9)[:, None]; tusk(C[-1] - d * .004 + d * .020 * w + Z_ * (.010 * np.sin(w * 2.6) - .012 * w ** 2), .0088, p.S4, p.S1, 9)
for r_, (k, us) in enumerate(((3.9, (-.72, -.36, 0, .36, .72)), (4.7, (-.55, -.18, .18, .55)), (5.45, (-.36, 0, .36)))):
    for i, u in enumerate(us): blade(F_, k, k - 1.35, u, u * 1.04, .21, .0085 + .0035 * r_, p.S4, None, rows=6, cols=5, lift=.004, seed=i + 5 * r_, start=.30, part="scale")
quarter(p.M1)
close()
