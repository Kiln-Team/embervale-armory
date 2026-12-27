"""Blender: the Kintsugi gauntlets: one smooth porcelain plate over the back of the hand, once broken into nine sherds and mended with gold; one sherd was never found and is gold itself. Porcelain shells on the fingers, a small rose."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "kintsugi"); under(SEAM, thick=.0012); wrists(M2, S1, .0014, .0022, .0014, bow=.003); q_ = np.random.default_rng(8)
g = lame_h(-.003, -.1085, .0046, .0010, front=scallop(.0050, 2.0), skew=1.0, droop=.0030, waist=.0030)
N_ = dict(a0=(0, 0), a1=(.56, 0), a2=(1, 0), b0=(0, .40), b1=(.34, .29), b2=(.68, .45), b3=(1, .30), c0=(0, .76), c1=(.40, .60), c2=(.70, .77), c3=(1, .66), d0=(0, 1), d1=(.255, 1), d2=(.62, 1), d3=(1, 1)); E_ = {}; n_ = 9
def edge_of(a, b):
    k = (min(a, b), max(a, b))
    if k not in E_:
        A, Z = np.array(N_[k[0]], float), np.array(N_[k[1]], float); x = np.linspace(0, 1, n_); d = Z - A; r = np.random.default_rng(sum(map(ord, "".join(k))) * 7 + ord(k[0][0])); o = r.choice([-1, 1]) * np.interp(x, np.linspace(0, 1, 5), [0, r.uniform(.5, 1), -r.uniform(.4, 1), r.uniform(.3, .9), 0]) * .040; border = (A[0] == Z[0] and A[0] in (0, 1)) or (A[1] == Z[1] and A[1] in (0, 1)); E_[k] = A + d * x[:, None] + np.array([-d[1], d[0]]) * (0 if border else 1) * o[:, None] / max(np.linalg.norm(d), .2)
    return E_[k] if k[0] == a else E_[k][::-1]
def sherd(a, b, c, d, place, seed, lift):
    T, D_, L, R = edge_of(a, b), edge_of(d, c), edge_of(a, d), edge_of(b, c); s = np.linspace(0, 1, n_); at = lambda C, x: np.array([np.interp(x, s, C[:, 0]), np.interp(x, s, C[:, 1])])
    def f(x, y): p = (1 - y) * at(T, x) + y * at(D_, x) + (1 - x) * at(L, y) + x * at(R, y) - (1 - x) * (1 - y) * T[0] - x * (1 - y) * T[-1] - (1 - x) * y * D_[0] - x * y * D_[-1]; P, N = g(*p); return P + N * lift, N
    slab("sherd", f, .0030, place, 9, 9, .0014, .0008, .0014, seed=seed, weight=HAND, amount=.24)
for i, (q, pl, l) in enumerate(((("a0", "a1", "b1", "b0"), M1, 0), (("a1", "a2", "b3", "b2"), M2, .0004), (("a1", "a1", "b2", "b1"), M1, -.0002), (("b0", "b1", "c1", "c0"), M2, .0004), (("b1", "b2", "c2", "c1"), S5, -.0006), (("b2", "b3", "c3", "c2"), M1, .0001), (("c0", "c1", "d1", "d0"), M1, 0), (("c1", "c2", "d2", "d1"), M2, .0005), (("c2", "c3", "d3", "d2"), M1, .0002))): sherd(*q, pl, 20 + i, l)
for i, ((a, b), C) in enumerate(E_.items()):                         # the gold in the breaks, with drops where it ran
    if a == b or (C[0][0] == C[-1][0] and C[0][0] in (0, 1)) or (C[0][1] == C[-1][1] and C[0][1] in (0, 1)): continue
    k = np.linspace(0, 1, 13); U = np.stack([np.interp(k, np.linspace(0, 1, n_), C[:, j]) for j in (0, 1)], -1); P, N = many(g, U[:, 0], U[:, 1]); tube("gold", P + N * .0030, .0013 * (1 + .32 * np.sin(np.arange(13) * 1.9 + i)), S5, 5, HAND, n=N, squash=.8)
for a in ("b1", "b2", "c1", "c2"): P, N = g(*N_[a]); lathe("drop", [(.0026, 0), (.0024, .0009), (.0013, .0016), (0, .0018)], P + N * .0030, N, S5, 9, HAND)
rim(g, "all", .0017, S1, .0020, 33, HAND)
def rose(c, n, r):
    n = unit(n); e = unit(np.cross(n, T_)); w = np.cross(n, e)
    for ring, (m, R, up) in enumerate(((5, 1., .22), (4, .70, .50), (3, .42, .80))):
        for j in range(m): a = TAU * (j + .5 * ring) / m + .3; d = e * math.cos(a) + w * math.sin(a); k = np.linspace(0, 1, 5)[:, None]; C = c + d * r * R * (.12 + .88 * k) + n * r * (up * k ** 1.5 * .8 + .10 * ring); leaf("rose", C, np.cross(n, d) * (r * R * .62 * np.array([.35, .8, 1, .85, .35]))[:, None], unit(n - d * .5), S2, cup=-.30, cols=5, weight=HAND, thick=.0006)
    lathe("rose heart", [(r * .16, 0), (r * .19, r * .5), (0, r * .75)], c, n, S2, 7, HAND)
p, n = g(.86, .07); rose(p + n * .0038, n, .0098)
for a in (.6, 2.9): p, n = g(.86, .07); d = unit(np.cross(n, T_)) * math.cos(a) + T_ * math.sin(a); k = np.linspace(0, 1, 5)[:, None]; leaf("leaf", p + n * .0040 + d * (.006 + .0105 * k), np.cross(n, d) * (.0040 * np.array([.4, 1, .9, .5, .05]))[:, None], n, S4, cup=.2, cols=3, weight=HAND)
def mend(i, k, f, w):
    if (i, k) in ((0, 0), (2, 0), (3, 1), (1, 1), (4, 0)): r = np.random.default_rng(i * 3 + k); q = np.linspace(0, 1, 8); u = np.interp(q, [0, .3, .6, 1], [.05, .42, .50, .92]) if i % 2 else np.interp(q, [0, .35, .6, 1], [.92, .60, .38, .10]); v = np.interp(q, [0, .3, .6, 1], [.15, .35, .62, .90]) + r.uniform(-.03, .03, 8); P, N = many(f, np.clip(u, 0, 1), np.clip(v, 0, 1)); tube("gold", P + N * .0026, .0008 * (1 + .3 * np.sin(np.arange(8) * 2. + i)), S5, 4, w, n=N)
fingers([M1, M2, M1], S1, .0011, thick=.0020, crown=.0020, front=BOW(.0028), back=BOW(-.0010), rise=.0010, fn=mend, nv=5)
end()
