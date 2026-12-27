"""Blender: Springjaw, the back: a trap shut over the calf: two iron jaws, their steel teeth locked into each other over the embers"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("springjaw", ME, calf=False, less=(("p.S4, 14, 41", "p.S4, 9, 29"), ("np.linspace(-math.pi, math.pi, 33)", "np.linspace(-math.pi, math.pi, 25)"))); p = S.p
B = Back(); W_ = lambda k: .06 + .30 * math.sin(math.pi * np.clip((k - 2.0) / 7.6, 0, 1)) ** .6      # the bow of the jaws, from hinge to hinge
lame(B, 2.6, 8.7, .0020, p.S5, None, rows=6, cols=3, u0=-.15, u1=.15, thick=.0015, part="glow")
for sd in (1, -1):
    n = 9; G, D = np.zeros((n, 3, 3)), np.zeros((n, 3, 3))
    for i, k in enumerate(np.linspace(9.0, 2.5, n)):
        for j, e in enumerate((0, .5, 1)): G[i, j], D[i, j] = B.at(k, sd * (W_(k) + .24 * e), .0060 + .0050 * (j == 1))
    slab(G, .0045, p.M1, "jaw", uv_true(G, seed=5 + sd), D); tube(hoop(G), .0024, p.S1, "rim", 4, 8)
    for i in range(5): k = 8.05 - 1.12 * i - .56 * (sd < 0); fang(B, k, sd * (W_(k) + .06), -sd * (W_(k) * .55), .50, .0100, p.S2, droop=.12)
for k in (9.0, 2.35):
    c, n = B.at(k, 0, .0050); lathe([(.0150, -.004), (.0150, .0040), (.0110, .0065), (.0060, .0065), (.0050, .0085), (0, .0090)], p.S1, c, n, 10, "hinge")
for i, k in enumerate((1.75, 1.25, .80)): c, n = B.at(k, 0, .0048); ring(c, n if i % 2 == 0 else X_, .0095, .0028, p.S1, .0125, up=X_ if i % 2 == 0 else n, n=11, sides=5)      # the last links of its chain on the heel
done()
