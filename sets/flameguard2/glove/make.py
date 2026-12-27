"""Blender: the Flameguard's gauntlets (platekit): three plates over the back of the hand with bronze edges, a small flame beaten on the largest, riveted finger plates. The bracer comes from ../make.py -- hands (cuff/)."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "flameguard2", src="glove/cuff", twins=("M1",)); under(M1, rimplace=S1); wrists(M1, S1, .0016, .0022)
for i, (t0, t1, off) in enumerate(((-.0610, -.1080, .0026), (-.0330, -.0700, .0050), (-.0030, -.0420, .0074))):
    f = lame_h(t0, t1, off, .0010, front=scallop(.0048, 2.2) if i == 0 else BOW(-.0045), skew=1.0 if i == 0 else .7, droop=.0030, waist=.0020); slab("hand plate", f, .0030, M1, 0 if i == 0 else 13, 9, .0022, seed=3 + i, weight=HAND, us=ku(4) if i == 0 else None, amount=.26); rim(f, "front", .0018, S1, .0022, 29, HAND)
    for u in (.075, .925): q, n = f(u, .55); rivet(q + n * .0030, n, .0026, S1, HAND)
    if i == 2: top = f
for x0, x1, a, b, w in ((.5, .5, .90, .10, .0052), (.40, .30, .86, .34, .0036), (.60, .70, .86, .34, .0036)):
    k = np.linspace(0, 1, 9); Q, N_ = zip(*[top(x0 + (x1 - x0) * t + .035 * math.sin(t * 5.4) * (1 if x1 >= .5 else -1), a + (b - a) * t) for t in k]); Q, N_ = np.array(Q), np.array(N_); C = Q + N_ * .0078; T__ = unit(np.gradient(C, axis=0)); leaf("flame", C, unit(np.cross(T__, N_)) * (w * np.interp(k, [0, .3, .7, 1], [.75, 1, .5, .05]))[:, None], N_, S1, .3, 5, HAND, .0010)
def studs(i, k, f, w):
    if k == 0:
        for u in (.17, .83): q, n = f(u, .50); rivet(q + n * .0022, n, .0017, S1, w, 7)
fingers(M1, S1, .0011, thick=.0024, crown=.0010, front=BOW(.0018), rise=.0014, fn=studs, nu=9)
end()
