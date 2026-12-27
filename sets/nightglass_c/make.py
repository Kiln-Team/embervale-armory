"""Blender: Nightglass, the back: a plate of black glass, cracked like a star from one blow, light in the cracks, standing on the splinters at the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("nightglass", ME, calf=False); p = S.p
B = Back()
O_ = [(8.95, -.24), (8.35, .66), (5.30, .92), (3.05, .22), (3.55, -.58), (6.70, -.93)]
N_ = {**{"a%d" % i: q for i, q in enumerate([(6.75, -.03), (6.50, .13), (6.10, .13), (5.90, 0), (6.05, -.14), (6.50, -.16)])}, **{"b%d" % i: q for i, q in enumerate(O_)}}
N_.update({"m%d" % i: tuple(np.array(N_["a%d" % i]) * (1 - t) + np.array(N_["b%d" % i]) * t) for i, t in enumerate((.50, .42, .55, .40, .52, .45))})
K_ = Broken(B, N_, .07, 8, 5); K_.N = N_
for i in range(6):
    j = (i + 1) % 6
    for h, (o, q) in enumerate((("b", "m"), ("m", "a"))): K_.sherd(o + str(i), o + str(j), q + str(j), q + str(i), off=.0050 + .0026 * ((i * 2 + h) % 3), r=p.M1, puff=.0022, thick=.0040, seed=i * 2 + h)
rim = [k for k in K_.E if k[0][0] == k[1][0] and (k[0][0] != "m" or k not in (("m1", "m2"), ("m3", "m4")))]      # the plate's edge and most of the cracks round the blow stay dark, else it is a spider's web
K_.seams(.0080, .0029, p.S5, skip=rim)
c, n = B.at(6.3, 0, .0060); lathe([(.0085, -.003), (.0075, .0025), (.0045, .0045), (0, .0055)], p.S5, c, n, 7, "blow")
done()
