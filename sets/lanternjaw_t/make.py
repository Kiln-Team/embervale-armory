"""Blender: Lanternjaw, the foot: the head of a deep-sea angler has the toes in its mouth; long teeth from above and below, a lamp on a stalk before the brow"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("lanternjaw", ME); p = S.p
F_ = Foot([(-.220, -.214, .040, -.170, .034, .012), (-.208, -.196, .066, -.171, .055, .011), (-.172, -.158, .088, -.172, .069, .011), (-.130, -.114, .107, -.174, .076, .011), (-.086, -.074, .126, -.176, .081, .011), (-.040, -.044, .152, -.176, .080, .011), (.014, -.030, .184, -.172, .077, .011)], front=-0.212, arch=.70, box=.78)
spike, fin, pearl_ = g["spike"], g["fin"], g["pearl"]
P, M, up = ground(F_, p.S3, p.L_SOLE, out=.0070, smooth=6); counter(p.M1, .012)
lame(F_, -.95, 3.0, .0010, p.S3, rows=7, cols=21, thick=.0030)                  # the dark mouth
lip = lambda u: 2.05 * min(abs(u) / .97, 1) ** 2.6                             # the corners of the mouth lie far back
G, D = lame(F_, .62, 3.9, lambda x: .0085 + .0060 * math.sin(math.pi * min(x, 1) ** 1.6) + .0050 * x ** 6, p.M1, None, rows=9, cols=33, front=lip, thick=.0050)
tube(G[-1] + D[-1] * .001, .0048 * np.interp(np.linspace(0, 1, 33), [0, .1, .9, 1], [.6, 1, 1, .6]), p.M1, "lip", 7, 8)
for i, (a, b, o) in enumerate(((3.45, 4.75, .0115), (4.45, 5.6, .0130))): lame(F_, a, b, o, p.M1, p.S1, .0034, rows=5, cols=23, seed=i + 3, puff=.0025, front=lambda u: -.30 * max(1 - abs(u) * 1.4, 0))
for i, j in enumerate(np.linspace(3, 29, 11).round().astype(int)): x = (j - 16) / 16; L = (.030, .043)[i % 2] * (1 - .42 * abs(x) ** 2); d = unit(-Z_ * 1.0 + D[-1][j] * np.array([1, 1, 0]) * .28); spike(G[-1][j] - Z_ * .001, d, L, .0052, p.M2, (0, 0, 0), 5, 5)
E, m = round_toe(P, up, .0140, -.075); K_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; K_ /= K_[-1]; X = np.linspace(0, 1, 33); E, m = (np.stack([np.interp(X, K_, a[:, i]) for i in range(3)], -1) for a in (E, m)); m = unit(m); h = .0150 * np.sin(np.pi * np.clip(X, .04, .96)) ** .5
slab(np.stack([E + m * .0045 - Z_ * .004, E + m * .0095 + Z_ * (h * .5)[:, None], E + m * .0085 + Z_ * h[:, None]]), .0045, p.M1, "jaw", uv_true(np.stack([E, E + Z_ * .01, E + Z_ * .02])), np.stack([m, m, m])); tube(E + m * .0080 + Z_ * h[:, None], .0036, p.M1, "lip", 6, 8)
for i, x in enumerate(np.linspace(.10, .90, 10)): a = np.array([np.interp(x, X, E[:, c]) for c in range(3)]); b = unit(np.array([np.interp(x, X, m[:, c]) for c in range(3)])); spike(a + b * .0075 + Z_ * (np.interp(x, X, h) - .001), Z_ + b * .18, (.026, .036)[i % 2] * (1 - .35 * abs(2 * x - 1)), .0048, p.M2, (0, 0, 0), 5, 5)
for u in (-.56, .56): c, n = F_.at(2.55, u, .0125); lathe([(.0165, -.004), (.0160, .002), (.0130, .0055), (.0118, .0035)], p.M1, c, n, 18, "disc"); pearl_(c + n * .0010, .0112, p.S5, 12)
c, n = F_.at(3.15, 0, .012); q = np.linspace(0, 1, 15); C = c + Z_ * (.062 * np.sin(q * 2.35))[:, None] + np.array(S.Y) * (.094 * q ** 1.15)[:, None]; tube(C, .0044 * (1 - .55 * q), p.M1, "stalk", 7, 7); pearl_(C[-1] - Z_ * .008, .0125, p.S5, 12); tusk(np.stack([C[-1] + Z_ * .006, C[-1] + Z_ * .0005, C[-1] - Z_ * .004]), .0060, p.M1)
for sd in (1, -1): k = np.linspace(3.2, 4.9, 9); B = np.array([F_.at(x, sd * (.72 - .10 * (x - 3.2)), .014)[0] for x in k]); n = np.array([F_.at(x, sd * .72, 0)[1] for x in k]).mean(0); fin(B, unit(n * .7 - np.array(S.Y) * .8 + Z_ * .25), .052 * np.sin(np.pi * np.linspace(.2, .92, 9)) ** .7, np.cross(n, Z_), p.S2, p.M2, 5, .0034, Z_ * .1)
quarter(p.M1)                  # closes the side between the counter and the toe
close()
