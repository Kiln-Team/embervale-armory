"""Blender: Dunesting, the foot: a scorpion: jointed plates, a pincer on each side of the toes, the tail stands up behind the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("dunesting", ME); p = S.p
F_ = Foot([(-.204, -.200, .034, -.170, .022, .012), (-.194, -.186, .054, -.171, .042, .011), (-.164, -.154, .076, -.172, .060, .011), (-.126, -.114, .098, -.174, .073, .011), (-.085, -.075, .121, -.176, .081, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], keel=.0050)
ground(F_, p.S3, p.L_SOLE, smooth=2); counter(p.M1, .012); V = lambda d: (lambda u: -d * math.cos(u * math.pi * .5))
lame(F_, -.95, 1.5, .0045, p.M2, None, rows=8, cols=21, seed=1, thick=.0045)
for i, (a, b, o) in enumerate(((1.25, 2.4, .0065), (2.1, 3.3, .0080), (3.0, 4.35, .0095), (4.05, 5.55, .0115))): lame(F_, a, b, o, p.M2 if i % 2 else p.M1, None, rows=6, cols=23, seed=3 + i, front=V(.35), puff=.0045, thick=.0045); line_on(F_, a - .35 * np.cos(np.linspace(-.92, .92, 19) * math.pi * .5) - .02, np.linspace(-.92, .92, 19), o - .0015, .0022, p.S5, 5)      # light in the joints
for sd in (1, -1):
    b, n = F_.at(2.75, sd * .86, .0170); b[2] = .036; g["claw"](b, np.array([sd * .16, -1, .0]), unit(np.array([-sd * .55, 0, 1])), .088, .0190, p.M1, .16, 3, True)
    for i, u in enumerate((.30, .56)): c, n = F_.at(.75, sd * u, .0062); stud(c, n, .0042 - .0010 * i, p.S5, 9)          # eyes
Q = [behind(0, z, o)[0] for z, o in ((.060, .012), (.066, .032), (.092, .052), (.128, .058), (.160, .048))]; g["tail"](np.array(Q), 4, .0130, .0090, (1, 0, 0), .050, 1.15, (0, 0, -1), p.M2, False)
quarter(p.M1)
close()
