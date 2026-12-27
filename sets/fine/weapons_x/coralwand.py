"""Blender (headless): the Moonjelly's coral wand, second look: living coral. Three stems twist round each other out of a scalloped gold collar and open into five tapering branches that bend in
over the moon pearl like fingers; each forks into fine twigs with small cups at their tips; the pearl sits in an open shell with a ruffled lip. A wound grip; the jelly's arms hang as before. coralwand.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
OUT = sys.argv[-1]; p = begin(OUT, "wand"); exec(borrow("moonjelly", "arm")); R_ = np.random.default_rng(5)


def limb(K_, r0, r1, v0, v1, seed=0, cup=True, sides=12, n=34):
    """one branch of coral through the points K_: it thins from r0 to r1, swells a little here and there, is rough with low knobs and ends in a small cup; returns its line and directions"""
    K_ = np.asarray(K_, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K_, axis=0), axis=1))]; C = np.stack([ip(np.linspace(0, t[-1], n), t, K_[:, i]) for i in range(3)], -1)
    for _ in range(max(6, n // 3)): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:])
    q = np.random.default_rng(seed); k = np.linspace(0, 1, n); T = unit(np.gradient(C, axis=0)); s = unit(np.cross(T, unit(q.normal(size=3)))); 
    for i in range(1, n): s[i] = unit(s[i - 1] - T[i] * (T[i] @ s[i - 1]))
    e = np.cross(T, s); a = np.linspace(0, TAU, sides + 1); r = (r0 + (r1 - r0) * k ** .8) * (1 + .07 * np.sin(k * 11 + seed) + .05 * np.sin(k * 23 + seed * 2)); bump = 1 + .055 * np.sin(a[None] * 3 + k[:, None] * 17 + seed) * np.sin(k[:, None] * 31 + a[None] * 2)
    P = C[:, None] + (s[:, None] * np.cos(a)[None, :, None] + e[:, None] * np.sin(a)[None, :, None]) * (r[:, None] * bump)[..., None]; P[:, -1] = P[:, 0]
    if cup:                                                         # the cup: a flared lip and a hollow
        o = s[-1] * np.cos(a)[:, None] + e[-1] * np.sin(a)[:, None]; w = r[-1]; P = np.concatenate([P, np.stack([C[-1] + T[-1] * (w * h) + o * w * m for h, m in ((.45, 1.22), (.95, 1.42), (1.10, 1.24), (.70, .75), (.35, .05))])])
    vv = np.r_[v0 + (v1 - v0) * k, np.linspace(v1, min(v1 + .05, .98), len(P) - n)]; face(P, np.stack([np.stack([np.array(put(p.M2, .03 + .94 * j / sides, 1 - v)) for j in range(sides + 1)]) for v in vv]), P - np.concatenate([C, np.repeat(C[-1:], len(P) - n, 0)])[:, None], "coral"); return C, T


lathe([(0, -.150), (.0120, -.1450), (.0175, -.1310), (.0165, -.1190), (.0120, -.1120)], p.S1, seg=22); limb([(0, 0, -.118), (0, 0, -.095), (0, 0, -.066)], .0112, .0112, .05, .14, 3, False, 14, 12)
wound(-.074, .074, .0140, 1.0, p.S3, p.S1, .0120, .0015)
for z_ in (-.074, .074): collar_([(.0135, z_ - .0060), (.0170, z_ - .0045), (.0180, z_ - .0012), (.0180, z_ + .0012), (.0170, z_ + .0045), (.0135, z_ + .0060)], p.S1, 1.0)
collar_([(.0120, .090), (.0165, .093), (.0150, .099), (.0150, .104), (.0205, .112), (.0225, .121), (.0190, .126), (.0140, .127)], p.S1); a = np.linspace(0, TAU, 73); tube(np.stack([.0225 * np.cos(a), .0225 * np.sin(a), .121 + .0040 * np.cos(a * 9)], -1), .0022, p.S1, "scallop", 6, 9); limb([(0, 0, .070), (0, 0, .082), (0, 0, .096)], .0110, .0110, .05, .12, 4, False, 14, 10)
c = np.array([0, 0, .318]); q = np.linspace(0, 1, 30)               # the twisted stem
for i in range(3): g = TAU * i / 3 + q * 4.4; r = .0085 * np.sin(np.pi * np.clip(.18 + .62 * q, 0, 1)) + .0040 * q; limb(np.stack([r * np.cos(g) + .006 * np.sin(q * 5), r * np.sin(g), .116 + .134 * q], -1), .0108, .0082, .06, .32, 10 + i, False, 12, 30)
for i in range(5):                                                  # the fingers over the pearl, and what grows from them
    g = TAU * i / 5 + .3; o = np.array([math.cos(g), math.sin(g), 0]); s = np.array([-math.sin(g), math.cos(g), 0]); tall = (.394, .374, .386, .366, .388)[i]
    C, T = limb([o * .004 + Z_ * .232, o * .034 + Z_ * .254 + s * .004, o * .060 + Z_ * .288 + s * .004, o * .066 + Z_ * .326, o * (.050 + .010 * (i % 2)) + Z_ * .358 - s * .006, o * .022 + Z_ * tall - s * .010], .0098, .0030, .26, .90, i, True, 12, 44)
    for kk, up, side, L in ((.34, .15, .75, .052), (.50, .75, -.60, .058), (.66, .60, .65, .040), (.80, .9, -.35, .026)):
        j = int(kk * 43); b = C[j]; d = unit(o * 1.0 + Z_ * up + s * side); D, TD = limb([b, b + d * L * .45 + s * side * .004, b + d * L * .72 + Z_ * L * .20, b + d * L * .86 + Z_ * L * .50], .0056 * (1.25 - .7 * kk), .0026, .40 + .3 * kk, .92, i * 7 + j, True, 9, 18)
        if L > .035:
            for m, w in ((8, 1), (11, -1)): f = unit(TD[m] + s * w * .9 + Z_ * .35); limb([D[m], D[m] + f * L * .20, D[m] + f * L * .34 + Z_ * L * .08], .0032, .0021, .60, .94, i * 13 + m, True, 8, 10)
a = np.linspace(0, TAU, 57); k = np.linspace(0, 1, 13)              # the open shell under the pearl
P = np.stack([np.stack([(.008 + .043 * np.sin(u * 1.62)) * (1 + .055 * u ** 2 * np.cos(a * 14)) * np.cos(a), (.008 + .043 * np.sin(u * 1.62)) * (1 + .055 * u ** 2 * np.cos(a * 14)) * np.sin(a), .256 + .042 * u ** 1.7 + .0045 * u ** 3 * np.cos(a * 7) + 0 * a], -1) for u in k]); slab(P, .0024, p.S4, "shell", None, np.broadcast_to(-Z_, P.shape)); tube(P[-1], .0019, p.S1, "lip", 6, 9)
pearl(c, .0400, p.S5, 30)
[arm(np.array([.014 * math.cos(g), .014 * math.sin(g), .112]), np.array([math.cos(g), math.sin(g), 0]), .100 + .03 * (i % 2), .0075 if i % 2 else .0016, p.S2 if i % 2 else p.S5, i, n=13, out=.16, flat=bool(i % 2), end_=None if i % 2 else p.S5) for i, g in enumerate(np.linspace(0, TAU, 7)[:-1])]
save(OUT, "wand")
