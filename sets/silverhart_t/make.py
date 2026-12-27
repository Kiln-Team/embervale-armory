"""Blender: Silverhart, the foot: a stag's cloven hoof of silver, long hair falls over it from the fetlock; silver leaves on the instep, dew claws behind"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("silverhart", ME, lambda t: t.replace("p.M1, 200,", "p.M1, 130,")); p = S.p
F_ = Foot([(-.228, -.222, .030, -.170, .034, .012), (-.214, -.200, .056, -.171, .054, .011), (-.176, -.160, .081, -.172, .068, .011), (-.132, -.118, .102, -.174, .076, .011), (-.088, -.076, .123, -.176, .081, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], front=-0.213, arch=.80)
ground(F_, p.S3, p.L_SOLE, smooth=3); counter(p.S3, .012)
lame(F_, -.95, 5.5, .0020, p.S3, None, rows=7, cols=17, thick=.0030)
for sd in (1, -1):                                                                              # the two halves of the hoof: high walls, a cleft between them
    G, D = lame(F_, -.95, 2.55, lambda x: .0085 + .0060 * x, p.M2, None, rows=12, cols=15, seed=2 + sd, u0=.085 * sd, u1=1.0 * sd, front=lambda u: .10 + 1.5 * max(.34 - abs(u), 0) * 1.6, thick=.0060); tube(hoop(G), .0028, p.M2, "rim", 5, 8)
    for k in (1.75, 1.05): line_on(F_, np.full(11, k), np.linspace(.12, .97, 11) * sd, .0125 + .0016 * (2 - k), .0013, p.S1, 4)      # rings of growth
    b, d = behind(.42 * sd, .070, .0100); q = np.linspace(0, 1, 9); tusk(b + d * (.015 * np.sin(q * 2.2))[:, None] - Z_ * (.030 * q)[:, None], .0115, p.M2, p.S1, 9)      # dew claws
for i, (ka, kb, u, w) in enumerate(((5.3, 3.1, .62, .27), (5.3, 3.1, -.62, .27), (5.5, 2.65, 0, .30))): blade(F_, ka, kb, u, u * .80, w, .0115 + .0030 * (i == 2), p.M2, p.S1, .0022, lift=.006, seed=i)
quarter(p.S3)
close()
