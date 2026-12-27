"""Blender: the Dunewalker gauntlets: very light: barred hawk feathers fold over the back of the hand from a small bronze clasp; one short bronze guard per finger, the rest is glove."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "dunewalker"); wrists(M1, S1, .0012, .0016, .0012, bow=.004, n=1)
c = np.array([-.0135, -.0170])                                       # one wing: long feathers from the clasp to the knuckles, short ones over their roots
def fan(n_, x0, x1, tips, w, off, r0, seed):
    for j in sorted(range(n_), key=lambda j: -abs(j - (n_ - 1) / 2)): u = j / (n_ - 1); z = np.array([x0 + (x1 - x0) * u, float(np.interp(u, np.linspace(0, 1, len(tips)), tips))]); plume(c + (z - c) * r0, z, w, M2, off, off + .0010 + .0007 * (j % 2), seed + j, HAND, rows=9, prof=(.22, .42, .62, .80, .94, 1, .92, .66, .12), bend=.0026 * (2 * u - 1))
fan(7, -.0630, .0215, (-.0800, -.0960, -.1060, -.1110, -.1130, -.1080, -.0930), .0090, .0014, .06, 3); fan(6, -.0480, .0150, (-.0560, -.0700, -.0770, -.0790, -.0720, -.0600), .0080, .0038, .06, 20); fan(5, -.0330, .0060, (-.0380, -.0480, -.0520, -.0490, -.0390), .0066, .0058, .06, 40)
p, n = hb(c[0], c[1], .0070); lathe("clasp", [(.0135, -.0030), (.0135, .0008), (.0118, .0022), (.0090, .0022), (.0076, .0034), (.0060, .0034)], p, n, M1, 20, HAND, up=T_); gem(p + n * .0024, n, .0052, S5, S1, HAND, 1., 12)
for d in (-.0024, 0, .0024): P, N = zip(*[hb(x, c[1] + .0010 + d, float(np.interp(j, [0, 1, 17, 18], [-.0022, .0016, .0016, -.0022]))) for j, x in enumerate(np.linspace(hand_x(-.016, -1) - .003, hand_x(-.016, 1) + .003, 19))]); tube("cord", np.array(P), .0012, S2, 5, HAND, n=np.array(N))
for s in (-1, 1): p, n = hb(hand_x(-.016, s) + s * .0012, c[1] + .0010, .0010); rivet(p, n, .0036, S1, HAND, 10)
for i in range(5):                                                   # wound cord at the first joint, a small quill plate on the first bone
    s0, s1 = phalanx(i, 0, .0030); w = bone_of(i, .5 * (s0 + s1)); g = span(i, s0 + .002, s1 - .0015, .84 if i != 3 else .74, POINT(.0050, 1.3), BOW(-.0020), .0030, .0008, .20); slab("guard", g, .0014, M1, 8, 6, .0012, .0009, .0014, 0.0, w, 30 + i, .16, keel=.0008); rim(g, "all", .0008, S1, .0008, 11, w)
    s0, s1 = phalanx(i, 1, .0030); w = bone_of(i, .5 * (s0 + s1)); g = span(i, s0 + .001, s1 - .001, .78 if i != 3 else .70, POINT(.0060, 1.2), BOW(-.0020), .0022, .0010, .34); k = np.linspace(0, 1, 6); M = [g(.5, a) for a in k]; leaf("feather", np.array([m[0] + m[1] * .0008 for m in M]), np.array([g(1., a)[0] - g(0., a)[0] for a in k]) / 2 * np.interp(k, [0, .2, .7, 1], [.7, 1, .9, .12])[:, None], np.array([m[1] for m in M]), M2, cup=.45, cols=5, weight=w, thick=.0006, ridge=.10)
    a_ = np.linspace(-1.45, 1.45, 11)
    for d in (0, .0021): P, N = zip(*[fb(i, s0 - .0012 + d, a, .0012) for a in a_]); tube("cord", np.array(P), .0010, S2, 5, w, n=np.array(N))
end()
