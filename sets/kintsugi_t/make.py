"""Blender: Kintsugi, the foot: a rounded shoe of painted porcelain that was broken and mended; gold stands in the breaks, one sherd is gold altogether"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("kintsugi", ME); p = S.p
F_ = Foot([(-.222, -.214, .036, -.170, .026, .012), (-.210, -.198, .060, -.171, .050, .011), (-.174, -.160, .083, -.172, .066, .011), (-.130, -.116, .103, -.174, .075, .011), (-.086, -.076, .124, -.176, .081, .011), (-.040, -.044, .152, -.176, .080, .011), (.014, -.030, .184, -.172, .077, .011)], front=-0.208, arch=.72, box=.80)
ground(F_, p.S1, p.L_SOLE, out=.0060, smooth=4); counter(p.M2, .013)
lame(F_, -.95, 5.4, .0030, p.S3, rows=13, cols=21, thick=.0030)                 # the leather under it
B = Broken(F_, dict(a=(5.6, -1), b=(5.6, -.10), c=(5.6, 1), d=(3.9, -1), e=(3.55, -.36), f=(4.05, .30), h=(3.6, 1), i=(2.2, -1), j=(1.95, -.12), k=(2.45, .55), l=(2.0, 1), m=(-.95, -1), n=(-.95, -.05), o=(-.95, 1), q=(3.0, .12)), .13, 5, 10)
for i, (q, r) in enumerate((("abed", p.M2), ("bcfe", p.M1), ("fchh", p.M2), ("deji", p.M1), ("efkq", p.S5), ("eqkj", p.M2), ("fhlk", p.M1), ("ijnm", p.M2), ("jknn", p.M1), ("klon", p.M2))): B.sherd(*q, off=.0085, r=r, seed=i)
B.seams(.0106, .0025, p.S5)
c, n = F_.at(4.9, .62, .012); g["rose"](c, n, .017, 7, 2)
quarter(p.M1)                  # closes the side between the counter and the toe
close()
