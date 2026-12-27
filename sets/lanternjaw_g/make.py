"""Blender: the Lanternjaw gauntlets: a scaled hand like the back of a deep-sea fish: a low fin down its middle, a lip over the knuckles from which small teeth hang, lamps along its flanks, scaled fingers with teeth for claws."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "lanternjaw"); under(M1, rimplace=None); wrists(M1, S1, .0014, .0020, .0014, bow=.003)
g = lame_h(-.002, -.1040, .0050, .0014, front=scallop(.0042, 2.0), skew=1.0, droop=.0036, waist=.0035); T_OP = lambda u, v: .0026 + .0044 * max((1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), 0) ** .6
slab("fish", g, .0026, M1, 0, 15, .0044, seed=3, weight=HAND, us=ku(5), amount=.26); rim(g, "left", .0015, S1, .0018, 13, HAND); rim(g, "right", .0015, S1, .0018, 13, HAND); rim(g, "back", .0015, S1, .0018, 13, HAND)
P, N = many(g, ku(6), 1.); tube("lip", P + N * .0014, .0030, M1, 7, HAND, n=N, squash=.85)
r_ = np.random.default_rng(5)
for i in range(4):                                                   # teeth: four under each bow of the lip, uneven
    for j, x in enumerate((.12, .34, .60, .86)): u = KU[i] + (KU[i + 1] - KU[i]) * (x + r_.uniform(-.03, .03)); p, n = g(u, .995); q, _ = g(u, .90); d = unit(p - q); tooth(p - d * .0005 + n * .0002, d - n * .10, (.0118, .0160, .0142, .0106)[j] * r_.uniform(.85, 1.1), (.0023, .0029, .0027, .0021)[j], M2, HAND, bend=-.22, n=n, sides=5, rows=5)
# the fin: rays with a skin between them
k = np.linspace(.03, .74, 10); U = .47 - .02 * k; hgt = .0150 * np.sin(np.pi * np.linspace(.13, .93, 10)) ** .8; B0, B1 = [], []
for u, v, h in zip(U, k, hgt): p, n = g(u, v); a = p + n * T_OP(u, v) * .7; b = a + n * h + T_ * h * .75; B0.append(a); B1.append(b); tube("fin ray", a + (b - a) * np.linspace(0, 1.06, 4)[:, None], np.array([.0011, .0010, .0007, .0003]), M2, 5, HAND, n=X_)
B0, B1 = np.array(B0), np.array(B1); W_ = np.linspace(0, 1, 28); lay = lambda A: np.stack([np.interp(W_, np.linspace(0, 1, 10), A[:, i]) for i in range(3)], -1); a, b = lay(B0), lay(B1); dip = .22 * np.abs(np.sin(W_ * 9 * np.pi)); Q = np.stack([a, a + (b - a) * .5, a + (b - a) * (1 - dip)[:, None]], 1); UV = np.stack(np.broadcast_arrays(W_[:, None], np.array([.95, .5, .05])[None]), -1)
for s in (1, -1): add("fin", Q + X_ * s * .0003, outw(Q, gridfaces(28, 3), X_ * s), UV, S2, HAND)
for u, vs in ((.13, (.24, .46, .68)), (.86, (.20, .42, .64))):
    for v, r in zip(vs, (.0030, .0037, .0030)): p, n = g(u, v); gem(p + n * (T_OP(u, v) - .0004), n, r, S5, S1, HAND, 1., 10)
fingers(M1, S1, .0011, thick=.0018, crown=.0016, front=[scallop(.0) if 0 else BOW(.0036), BOW(.0030), BOW(.003)], back=BOW(-.0012), rise=.0014, segs=(0, 1), nv=5)
claws(M2, S1, .0085, .92, .74, keel=.0014, thick=.0020)
end()
