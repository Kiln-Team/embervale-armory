"""Blender: the Dunesting gauntlets: the plates of a scorpion back over the hand and its tail laid down over them, the sting curved out over the knuckles; keeled finger plates with thorns."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "dunesting"); under(M1, rimplace=S1); wrists(M1, S1, .0013, .0020, .0012, bow=.003)
for k, (a, b) in enumerate(((-.004, -.0360), (-.0260, -.0590), (-.0490, -.0820), (-.0720, -.1090))): f = lame_h(a, b, .0052 - .0007 * k, .0032, front=(scallop(.0065, 1.2) if k == 3 else (lambda x: -.0060 * (1 - abs(x)) ** 1.3)), skew=.9, droop=.0022, x0=.002 - .001 * k, x1=-.002 + .001 * k); slab("tergite", f, .0022, (M2, M1)[k % 2], 11 if k < 3 else 0, 6, .0014, seed=5 + k, weight=HAND, us=None if k < 3 else ku(5), keel=.0, amount=.22); rim(f, "front", .0013, S1, .0012, 15 if k < 3 else 21, HAND)
L = np.array([(-.0060, .0030), (-.0072, -.0125), (-.0092, -.0275), (-.0118, -.0420), (-.0150, -.0560), (-.0186, -.0695)])
for k, (x, t) in enumerate(L):                                       # the tail
    d = L[min(k + 1, 5)] - L[max(k - 1, 0)]; p, n = hb(x, t, .0085); q = 1 - .055 * k; bead("tail", p, np.array([d[0], d[1], 0]) - n * n.dot([d[0], d[1], 0]), n, .0186, .0136 * q, .0078 * q, (M1, M2)[k % 2], HAND, taper=.20); e = unit(np.array([d[0], d[1], 0])); r_, m = [], []
    for s in (-1, 1): o = np.cross(n, e) * s; tooth(p + o * .0088 * q + n * .0048 * q - e * .001, e * .9 + n * .45 + o * .25, .0068, .0014, S2, HAND, sides=4, rows=4, name="thorn")
p, n = hb(-.0216, -.0835, .0125); e = unit(np.array([-.0030, -.0150, 0])); a = np.linspace(0, 1, 7); lathe("bulb", [(.0010, -.0105), (.0078, -.0078), (.0108, -.0018), (.0096, .0048), (.0060, .0092), (.0032, .0112)], p, unit(e + n * .10), M2, 12, HAND, up=n); tooth(p + e * .0100 + n * .0008, e * .95 + n * .42, .0285, .0038, S2, HAND, bend=-.36, n=n, sides=7, rows=9, name="sting")
def thorn(i, k, f, w):
    if k == 0 and i < 4: p, n = f(.5, .55); d = unit(f(.5, 1.)[0] - f(.5, .2)[0]); tooth(p + n * .0022, d * .8 + n * .7, .0066, .0018, S2, w, bend=-.2, n=n, sides=5, rows=4, name="thorn")
fingers([M2, M1, M2], S1, .0011, thick=.0018, crown=.0012, keel=.0014, front=[POINT(.0045), POINT(.0040), POINT(.0050)], rise=.0014, fn=thorn)
end()
