"""Blender: Stonecoil, the foot: an ammonite drawn over the toes: its ribs run round the foot, on both sides they roll up into a coil"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("stonecoil", ME); p = S.p
F_ = Foot([(-.214, -.208, .036, -.170, .030, .012), (-.204, -.194, .058, -.171, .052, .011), (-.170, -.158, .080, -.172, .067, .011), (-.128, -.116, .100, -.174, .075, .011), (-.086, -.076, .122, -.176, .081, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], arch=.74, front=-.213)
P, M, up = ground(F_, p.S3, p.L_SOLE, out=.0060, smooth=5); counter(p.M1, .0135)
def ribbed(k0, k1, off, n, r, cols=17, amp=.0068):
    rows = n * 4 + 1; X = np.linspace(0, 1, rows); G, D = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 3))
    for j, u in enumerate(np.linspace(-1, 1, cols)):
        for i, x in enumerate(X): G[i, j], D[i, j] = F_.at(k1 + (k0 - k1) * x ** .85, u, off + amp * abs(math.sin(math.pi * n * x)) ** 1.4)
    G[..., 2] = np.maximum(G[..., 2], .0090); slab(G, .0040, r, "shell", np.stack(np.broadcast_arrays(.5 + .46 * np.linspace(-1, 1, cols)[None], .97 - .94 * X[:, None]), -1), D)
ribbed(-.95, 4.3, .0045, 8, p.S2); lame(F_, 4.1, 5.55, .0105, p.M1, p.S1, .0038, rows=6, cols=25, seed=4)
for sd in (1, -1):
    c, n = F_.at(2.05, sd * .80, .0105); n = unit(n * np.array([1, .3, .3])); ammonite(c + Z_ * .008, n, unit(np.array(S.Y) * .6 + Z_), .0470, p.M2, turns=2.5, deep=.55, ribs=11, hand=int(sd), rim=p.S1, glow=p.S5, bulge=.22, sides=7)
    q = np.linspace(0, 1, 9); tusk(np.array([F_.at(4.75, sd * (.98 - .72 * x), .0150)[0] for x in q]), .0088, p.S2, p.S1, 9)          # ribs clasp the instep, as on the shin
c, n = F_.at(4.75, 0, .0125); stud(c, n, .0085, p.S5, 12)
quarter(p.M1)
close()
