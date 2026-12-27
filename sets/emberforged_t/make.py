"""Blender: Emberforged, the foot: a founder's clog of riveted iron, a fire door in its toe, vents that glow over the instep, a thick cleated sole"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("emberforged", ME); p = S.p
F_ = Foot([(-.222, -.220, .056, -.170, .046, .013), (-.213, -.207, .080, -.171, .062, .012), (-.176, -.164, .092, -.172, .071, .011), (-.132, -.118, .105, -.174, .077, .011), (-.086, -.076, .125, -.176, .082, .011), (-.040, -.044, .152, -.176, .080, .011), (.014, -.030, .184, -.172, .077, .011)], front=-0.211, arch=.58, box=.62)
P, M, up = ground(F_, p.S1, p.L_SOLE, out=.0080, z0=-.0070, top=.0180, smooth=6); counter(p.M1, .013)
lame(F_, -.95, 2.5, .0050, p.M1, p.S1, .0038, rows=11, cols=27, thick=.0050, rim_at=0); lame(F_, 2.35, 4.1, .0030, p.M1, p.S1, .0032, rows=7, cols=25, thick=.0045, seed=3, rim_at=0); lame(F_, 3.85, 5.55, .0080, p.M1, p.S1, .0040, rows=6, cols=25, seed=4)
for k, m in ((2.22, 9), (.92, 7)):
    for u in np.linspace(-.88, .88, m): c, n = F_.at(k, u, .0100 if k > 2 else .0055); stud(c, n, .0046, p.S1, 7)
g["door"](np.array([-.1705, F_.at(-.30, 0, .0065)[0][1], .043]), (0, -1, .10), Z_, .0215, .0225, .0042, 3, 1, .006, True)
for i, k in enumerate((1.75, 2.75, 3.35)): c, n = F_.at(k, 0, (.0118, .0102, .0100)[i]); g["vent"](c, n, X_, .032 - .003 * i, .0075, .0036)
for sd in (1, -1):
    for i, k in enumerate((1.45, 2.95)): c, n = F_.at(k, sd * .84, .0098 if k < 2 else .0084); g["vent"](c, n, Z_, .0150, .0048, .0028)
    c, n = F_.at(4.75, sd * .80, .0120); lathe([(.0125, -.004), (.0125, .0030), (.0100, .0050), (.0060, .0050), (.0050, .0085), (0, .0095)], p.S1, c, n, 6, "bolt")
quarter(p.M1)
close()
