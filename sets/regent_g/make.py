"""Blender: the Regent gauntlets: three tiers of ribbed mother-of-pearl shell over the back of the hand, a great pearl in gold at the wrist, a sprig of coral along the outer edge; fingers of shell and gold."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "regent", twins=("M1",)); under(M1, rimplace=S1); wrists(M1, S1, .0014, .0022, .0010, bow=.003)
def tier(t0, t1, off, rise, n, d, seed, x0=0., x1=0., us=None, skew=1.0, place=M2):
    wave = lambda u: math.cos((u - .5) * TAU * n + (math.pi if n % 2 == 0 else 0)); front = lambda x: -d * wave((x + 1) / 2) * .5 - .0030 * (1 - x * x); f = lame_h(t0, t1, off, rise, front=front, skew=skew, droop=.0028, x0=x0, x1=x1); slab("shell", f, .0020, place, n * 6 + 1, 8, .0012, .0009, seed=seed, weight=HAND, amount=.17, relief=lambda u, v: .0015 * wave(u) * min(max(v, 0), 1) ** .5); return f, n
for f, n in (tier(-.0660, -.1070, .0026, .0024, 9, .0040, 5), tier(-.0350, -.0790, .0050, .0032, 5, .0040, 6, .0010, -.0010), tier(-.0010, -.0460, .0070, .0036, 3, .0040, 7, .0030, -.0030)):
    q = np.linspace(0, 1, n * 6 + 1); P, N = many(f, q, 1.); tube("rim", P + N * (.0010 + .0012 * np.cos((q - .5) * TAU * n + (math.pi if n % 2 == 0 else 0)))[:, None], .0012, S1, 5, HAND, n=N)
c, n = hb(-.0060, -.0050, .0110); gem(c, unit(n + T_ * .12), .0088, S5, S1, HAND, 1.15, 14)
for a in np.linspace(0, TAU, 5)[:-1] + .78: e = unit(np.cross(n, T_)) * math.cos(a) + T_ * math.sin(a); k = np.linspace(0, 1, 5)[:, None]; tube("prong", c + e * (.0118 - .0066 * k ** 1.6) + n * (.0010 + .0100 * k), np.array([.0014, .0013, .0011, .0009, .0006]), S1, 5, HAND, n=e)
def sprig(p, n, d, L, r, seed, depth=2):
    q = np.random.default_rng(seed); k = np.linspace(0, 1, 6)[:, None]; s = np.cross(n, d); C = p + d * L * k + s * L * .16 * np.sin(k * 5 + seed) + n * L * .06 * np.sin(k * 3); tube("coral", C, r * np.interp(k[:, 0], [0, .8, 1], [1, .72, .80]), S2, 6, HAND, n=n); lathe("coral", [(r * .80, -.0004), (r * .95, r * .4), (0, r * .9)], C[-1], d, S2, 6, HAND)
    if depth:
        for j, x in enumerate((.36, .66)): g_ = (-1) ** (j + seed); sprig(C[int(x * 5)], n, unit(d * .75 + s * g_ * .85 + n * .12), L * (.52 - .08 * j), r * .70, seed * 3 + j, depth - 1)
p, n = hb(-.0125, -.0100, .0100); e = unit(np.array([-.95, -1, 0])); e = unit(e - n * n.dot(e)); sprig(p, n, e, .0480, .0033, 2)
fingers([M2, M1, M1], S1, .0011, thick=.0018, crown=.0010, front=[scallop(0) if 0 else (lambda x: .0022 * math.cos(x * math.pi * 3) * .5 + .0030 * (1 - x * x)), BOW(.0030), BOW(.0030)], back=BOW(-.0010), rise=.0016, relief=[lambda u, v: .0007 * math.cos((u - .5) * TAU * 3) * min(max(v, 0), 1) ** .5, None, None], nu=13, nv=4)
end()
