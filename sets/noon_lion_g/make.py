"""Blender: the Noon Lion gauntlets: a small gold lion mask at the wrist, its mane runs as rays of gold and steel over the back of the hand to the knuckles; keeled steel fingers with lion claws."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "noon_lion", "noon_lion_b", twins=("M1",)); under(M1, rimplace=S1)
g = lame_h(-.002, -.1060, .0024, .0010, front=scallop(.0050, 1.6), skew=1.0, droop=.0028, waist=.0040); slab("bed plate", g, .0022, M1, 0, 11, .0018, seed=3, weight=HAND, us=ku(4), amount=.26); rim(g, "all", .0015, S1, .0018, 25, HAND)
c = np.array([-.0150, -.0350])                                       # the mane: tongues of flame in two rows, gold over steel
Z = [(-.0560, -.0930), (-.0345, -.1085), (-.0085, -.1150), (.0160, -.1110)]
for j, z in enumerate(Z): z = np.array(z); f = blade(c + (z - c) * .16, z, .0085, (.55, .85, 1, .88, .58, .06), .0050, .0042, bend=(.0016, .0006, -.0006, -.0016)[j], hug=.10); slab("ray", f, .0018, M2, 7, 9, .0010, .0008, .0012, seed=j, weight=HAND, amount=.12, keel=.0018, keelw=.20)
for ring, (n_, L, w, o) in enumerate(((14, .0285, .0062, .0066), (14, .0225, .0058, .0086))):
    for j in range(n_): g_ = TAU * (j + .5 * ring) / n_; d = np.array([math.sin(g_), math.cos(g_) * 1.06]); l = L * (1 + .06 * (-1) ** j) * (.86 if d[1] > .55 else 1); f = blade(c + d * .0100, c + d * l, w, (.62, .95, 1, .84, .48, .06), o, o - .0030, bend=.0018); slab("mane", f, .0015, M2 if ring else S1, 6, 6, .0008, .0007, .0010, seed=20 + j + 20 * ring, weight=HAND, amount=.08, keel=.0014, keelw=.22)
# the mask: brow, muzzle, nose, eyes, ears
n0 = hb(*c)[1]; at = lambda x, t, o=0.0: hb(c[0] + x, c[1] + t, .0092 + o)[0]
def face(x, t):
    """height of the lion's face at x (-1..1), t (-1 chin .. 1 brow)"""
    r = min(x * x * .95 + t * t, 1); h = .0062 * (1 - r) ** .55; ax = abs(x)
    h += .0036 * math.exp(-((ax - .20) / .20) ** 2 - ((t + .38) / .22) ** 2); h += .0030 * math.exp(-(x / .17) ** 2 - ((t - .10) / .42) ** 2); h += .0022 * math.exp(-((ax - .42) / .24) ** 2 - ((t - .42) / .13) ** 2); h -= .0024 * math.exp(-((ax - .40) / .15) ** 2 - ((t - .16) / .12) ** 2); h -= .0016 * math.exp(-((t + .60) / .06) ** 2 - (x / .30) ** 2); h += .0018 * math.exp(-(x / .26) ** 2 - ((t + .78) / .12) ** 2)
    return h
rr, an = np.linspace(0, 1, 9)[1:], np.linspace(0, TAU, 25)[:-1]; P = [at(0, 0, 1.35 * face(0, 0))]; U = [(.5, .5)]
for r in rr:
    for a in an: x, t = r * math.sin(a), r * math.cos(a); P.append(at(x * .0138, t * .0160, 1.35 * face(x, t) - (.004 if r == 1 else 0))); U.append((.5 + .45 * x, .5 + .45 * t))
F = [[0, 1 + j, 1 + (j + 1) % 24] for j in range(24)] + [[1 + 24 * i + j, 1 + 24 * (i + 1) + j, 1 + 24 * (i + 1) + (j + 1) % 24, 1 + 24 * i + (j + 1) % 24] for i in range(7) for j in range(24)]; P = np.array(P); add("mask", P, outw(P, F, n0), np.array(U), M2, HAND)
for s in (-1, 1): gem(at(s * .0056, .0026, .0054), n0, .0016, S5, None, HAND, 1., 8); lathe("ear", [(.0038, -.0030), (.0040, .0012), (.0026, .0024), (.0012, .0012), (0, .0010)], at(s * .0118, .0118, .0014), unit(n0 + X_ * s * .4 + T_ * .2), M2, 9, HAND)
lathe("nose", [(.0027, -.0014), (.0025, .0008), (0, .0015)], at(0, -.0030, 1.35 * face(0, -.19)), unit(n0 - T_ * .4), S1, 8, HAND)
fingers([M1, M1], S1, .0011, thick=.0018, crown=.0008, keel=.0014, front=[POINT(.0045), POINT(.0040)], back=BOW(-.0010), rise=.0012, segs=(0, 1))
claws(S2, S1, .0090, .90, .74, keel=.0020, thick=.0022, dive=.0050)
end()
