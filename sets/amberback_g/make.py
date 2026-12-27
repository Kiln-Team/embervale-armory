"""Blender: the Amberback gauntlets: a beetle: two ribbed wing cases that part over the knuckles, the ringed body between them, a drop of amber where they meet; round barrels on the fingers, horn claws."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "amberback", twins=("M1",)); under(M1, rimplace=S1); wrists(M1, S1, .0014, .0020, .0014, bow=.003)
for k, (a, b) in enumerate(((-.030, -.0560), (-.048, -.0760), (-.068, -.0960), (-.087, -.1090))): f = lame_h(a, b, .0018, .0030, front=(scallop(.0045, 2.2) if k == 3 else (lambda x: -.0040 * (1 - x * x))), x0=.0060 if k < 3 else .001, x1=-.0040 if k < 3 else -.001, skew=.9, droop=.001); slab("ring", f, .0020, M1, 11 if k < 3 else 0, 5, .0016, seed=5 + k, weight=HAND, us=None if k < 3 else ku(4)); rim(f, "front", .0013, S1, .0012, 13 if k < 3 else 21, HAND)
MID = lambda v: -.0085 - .0125 * v
def wing(sg):
    def fn(u, v):
        t = -.001 - .1050 * v + (.0060 * u if sg < 0 else 0) * v; c = MID(v) + sg * (.0007 + .0150 * max(v - .16, 0) ** 1.5 * 1.3); e = hand_x(t, sg) - sg * .0005; e = c + (e - c) * (max(1 - (max(v - .52, 0) / .50) ** 2.4, 0) ** .5 * .97 + .03) * (.80 + .20 * min(v / .22, 1) ** .6); c2 = c + (e - c) * .16 * max(v - .80, 0) / .20; w = u if sg > 0 else 1 - u; p = c2 + (e - c2) * w; return hb(p, t, .0074 + .0012 * v - .0038 * w ** 3)
    return fn
for sg in (-1, 1): f = wing(sg); slab("wing case", f, .0024, M2, 21, 13, .0046, seed=11 + sg, weight=HAND, amount=.30, relief=lambda u, v: -.0008 * (.5 + .5 * math.cos(u * TAU * 5)) ** 2 * math.sin(math.pi * min(max(v, 0), 1)) ** .4); rim(f, "all", .0015, S1, .0016, 19, HAND)
c, n = hb(MID(0) + .0005, -.0070, .0130); gem(c, unit(n + T_ * .15), .0078, S5, S1, HAND, 1.0)
for i, x in enumerate((-1, 1)): p, m = hb(MID(0) + x * .0145, -.0055, .0095); rivet(p, m, .0026, S1, HAND)
fingers(M1, S1, .0012, thick=.0018, crown=.0026, front=BOW(.0025), back=BOW(-.0015), rise=.0010, segs=(0, 1), nu=9, nv=5)
claws(S2, S1, .0085, .98, .70, keel=.0012, thick=.0020)
end()
