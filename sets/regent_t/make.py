"""Blender: the Drowned Regent, the foot: a scallop of mother-of-pearl closes over the toes, two smaller ones over the instep; coral grows at the ankle, barnacles sit on the sole's edge"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("regent", ME, lambda t: t.replace(", p.S2, i, 2, .6)", ", p.S2, i, 2, .6, rows=5, sides=6)")); p = S.p
F_ = Foot([(-.214, -.208, .034, -.170, .030, .012), (-.204, -.194, .056, -.171, .052, .011), (-.170, -.158, .078, -.172, .067, .011), (-.128, -.116, .099, -.174, .075, .011), (-.086, -.076, .122, -.176, .081, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], arch=.76)
P, M, up = ground(F_, p.S1, p.L_SOLE, out=.0075, smooth=4); counter(p.M1, .013, rimr=.0042)
lame(F_, -.95, 5.5, .0040, p.M1, p.S1, .0040, rows=11, cols=21, thick=.0040, rim_at=0)
shell(F_, 3.25, 0, p.M2, p.S1, off=.0085, ribs=11, rib=.0038, flare=.0060, rimr=.0028, scal=.10, fine=4, w0=.16, way=((2.35, -.97), (1.0, -.97), (0, -.90), (-.62, -.55), (-.70, 0), (-.62, .55), (0, .90), (1.0, .97), (2.35, .97)))
shell(F_, 4.45, 2.45, p.M2, p.S1, off=.0165, ribs=7, rib=.0030, back=1.0, wide=.90, rimr=.0026, rows=6, fine=4, seed=1)
shell(F_, 5.55, 3.95, p.M2, p.S1, off=.0205, ribs=5, rib=.0028, back=.8, wide=.72, rimr=.0026, rows=5, fine=4, seed=2)
c, n = F_.at(5.25, 0, .0270); g["pearl"](c, .0125, p.S5); c, n = F_.at(4.35, 0, .0225); g["pearl"](c, .0080, p.S5, 10)
for i, (k, u, L) in enumerate(((4.6, .80, .058), (3.45, .88, .036))): c, n = F_.at(k, u, .008); g["coral"](c, n * .8 + Z_ * .7 - np.array(S.Y) * .2, L, .0098, p.S2, i + 4, 2, .62, rows=5, sides=6)
G, m = round_toe(P, up)
for i, x in enumerate((.18, .44, .80)): j = int(x * len(G)); barnacles(G[j] + m[j] * .006 - Z_ * .003, unit(m[j] + Z_ * .5), .0062, p.S4, 4, 2.4, i + 3)
quarter(p.M1)                  # closes the side between the counter and the toe
close()
