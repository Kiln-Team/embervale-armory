"""Blender: Amberback, the foot: a tortoise's back: domed scutes of copper and amber metal, one great drop of amber over the instep, spurs at the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("amberback", ME); p = S.p
F_ = Foot([(-.214, -.208, .036, -.170, .030, .012), (-.204, -.194, .058, -.171, .052, .011), (-.170, -.158, .080, -.172, .067, .011), (-.128, -.116, .100, -.174, .075, .011), (-.086, -.076, .122, -.176, .081, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], arch=.74, front=-.211)
ground(F_, p.S3, p.L_SOLE, smooth=4); counter(p.M1, .013); lame(F_, -.95, 5.5, .0020, p.S3, None, rows=9, cols=21, thick=.0030)
B = Broken(F_, {"a": (5.6, -1), "b": (5.6, -.36), "c": (5.6, .36), "d": (5.6, 1), "e": (3.65, -1), "f": (4.05, -.40), "h": (4.05, .40), "i": (3.65, 1), "j": (1.95, -1), "k": (2.35, -.46), "l": (2.35, .46), "m": (1.95, 1), "n": (.55, -1), "o": (.85, -.42), "q": (.85, .42), "r": (.55, 1), "s": (-.95, -1), "t": (-.95, -.40), "u": (-.95, .40), "v": (-.95, 1)}, 0.0, 1, 8)
for i, (q, r) in enumerate((("abfe", p.M1), ("bchf", p.M2), ("cdih", p.M1), ("efkj", p.M2), ("fhlk", p.M1), ("himl", p.M2), ("jkon", p.M1), ("klqo", p.M2), ("lmrq", p.M1), ("nots", p.M2), ("oqut", p.M1), ("qrvu", p.M2))): B.sherd(*q, off=.0050, r=r, puff=.0090, thick=.0040, seed=i, part="scute")
B.seams(.0068, .0025, p.S1)
c, n = F_.at(4.75, 0, .0135); g["amber"](c, n, .0235, np.array(S.Y))
for sd in (1, -1):
    c, n = F_.at(3.0, sd * .74, .0125); g["amber"](c, n, .0105, Z_, 0)
    b, d = behind(.50 * sd, .095, .0150); q = np.linspace(0, 1, 9)[:, None]; tusk(b + d * .028 * q - Z_ * (.030 * q ** 1.6), .0115, p.S2, p.S1, 9)
quarter(p.M1)
close()
