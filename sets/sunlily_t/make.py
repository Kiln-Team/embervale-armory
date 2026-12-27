"""Blender: Sunlily, the foot: a closed lily: gold petals lie over the instep and close in a point over the toes, a calyx of petals stands up round the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("sunlily", ME, lambda t: t.replace("p.S4, 300,", "p.S4, 170,")); p = S.p
F_ = Foot([(-.246, -.243, .030, -.167, .010, .015), (-.226, -.218, .050, -.169, .034, .013), (-.186, -.174, .074, -.172, .056, .011), (-.140, -.126, .095, -.174, .070, .011), (-.092, -.080, .118, -.176, .079, .011), (-.042, -.046, .150, -.176, .079, .011), (.012, -.030, .182, -.172, .076, .011)], front=-0.198)
ground(F_, p.S3, p.L_SOLE, lift=.006, smooth=3); counter(p.S4, .0105, rimr=.0032)
lame(F_, -.95, 5.5, .0030, p.S4, None, rows=10, cols=21, thick=.0035)                         # the cloth shoe under the flower
for sd in (1, -1): blade(F_, 5.3, .9, sd * .86, sd * .52, .30, .0070, p.M1, p.S1, seed=1 + sd, lift=.003)
for sd in (1, -1): blade(F_, 5.4, .30, sd * .52, sd * .20, .30, .0105, p.M1, p.S1, seed=4 + sd, lift=.004)
blade(F_, 5.5, -.10, 0, 0, .27, .0150, p.M1, p.S1, .0026, seed=7, lift=.006, rows=12, cols=9)
for i, u in enumerate((-.34, -.12, .12, .34)): a, n = F_.at(5.35, u, .016); q = np.linspace(0, 1, 9); C = a + n * (.024 * np.sin(q * 2.2))[:, None] + (np.array(S.Y) - Z_ * .35) * (.026 * q)[:, None]; tube(C, .0024, p.S1, "stamen", 5, 7); lathe([(0, -.006), (.0040, -.003), (.0044, .002), (0, .0065)], p.S5, C[-1], n + np.array(S.Y), 8, "stone")
for i, a in enumerate(np.linspace(-1.05, 1.05, 5)):                                           # the calyx: stands on the sole, the tips bend out
    b, d = behind(a, .020, .0165); petal(b, Z_ + d * .10, d, (.105, .125, .140)[2 - abs(i - 2)], .030, p.M1, curl=-.10, cup=-.30, thick=.0032, rib=p.S1, ribr=.0022, rows=10, cols=7)
quarter(p.S4)
close()
