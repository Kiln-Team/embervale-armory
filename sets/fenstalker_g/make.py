"""Blender: the Fenstalker's gloves: dark eel leather, the back under rows of overlapping fish scales, a small fin along the outer edge, webs in the roots of the fingers, a brown strap."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
SC1, SC2, BRASS, TIP, STRAP, FIN, WEB, CORD_ = B
begin(ME, os.path.join(ME, "..", "fenstalker_fur", "glb", "hands_rigged.glb"), top=.12, less=.75)
shape(lambda c: rolls(c) + gathers(c, .012, .0014)); sewn(CORD_, 1.25)
q = np.random.default_rng(3); rows = 8
for r in range(rows):                                                # from the knuckles up: each row covers the roots of the one below
    k = r / (rows - 1); t = -.0935 + .0800 * k; m = (6, 5)[r % 2] if r < 6 else (5, 4)[r % 2]; hw = .0400 - .0165 * k; cx = -.0215 + .0190 * k; L = .0235 - .004 * k; wd = hw / m * 1.32
    for j in range(m):
        x = cx + (j - (m - 1) / 2) * 2 * hw / m; tt = t - .0105 * (1 - abs((x - .002) / .045)) * (1 - k * .6) + q.uniform(-.0008, .0008); fan = (x - cx) * 2.2 * (1 - k); s = np.array([0, .3, .60, .80, .93, 1]); C, N = many(lambda y: bk(x + fan * y * .18, tt - L * y, .0012 + .0030 * y), s); w = wd * np.interp(s, [0, .3, .60, .80, .93, 1], [.82, 1.0, .98, .82, .50, .12]); T = unit(np.gradient(C, axis=0)); leaf("scale", C, unit(np.cross(T, N)) * w[:, None], N, SC1 if q.random() < .62 else SC2, cup=.16, cols=5, ridge=.10, both=False)
# the fin: rays from the outer edge, swept back, skin between them
R0, _ = many(lambda t: edge_(t), np.linspace(-.096, -.022, 8)); ln = np.array([.012, .019, .025, .029, .030, .027, .021, .012]); D_ = unit(np.stack([-np.ones(8), np.linspace(.30, 1.0, 8), np.full(8, .42)], -1)); u = np.linspace(0, 1, 8 * 3 - 2); f = np.arange(len(u)) / 3; ip = lambda A: np.stack([np.interp(f, np.arange(8), A[:, i]) for i in range(3)], -1); E_ = R0 + D_ * ln[:, None]; notch = 1 - .20 * np.sin(np.pi * (f % 1)); V = np.linspace(0, 1, 4); r0, e0 = ip(R0) + [.0015, 0, 0], ip(E_)
Q = np.stack([r0 + (r0 * 0 + (e0 - r0)) * v * (1 - (1 - notch[:, None]) * v ** 2) for v in V]); UV = np.stack(np.broadcast_arrays(u[None], 1 - V[:, None]), -1); F = gridfaces(*Q.shape[:2]); nn = np.array([.3, 0, 1]); F = outw(Q, F, nn)
from glovekit import _weights
Wt = np.tile(_weights(r0, "skin"), (4, 1)); add("fin", Q, F, UV, FIN, Wt); add("fin", Q - nn * .0006, [x[::-1] for x in F], UV, FIN, Wt)
for i in range(8): tube("ray", np.stack([R0[i] + [.001, 0, 0] + D_[i] * ln[i] * v for v in (0, .5, 1.06)]), np.array([.0014, .0011, .0004]), SC1, 5, ("at", R0[i]), ends=False)
for i in range(3):                                                   # webs
    s = np.linspace(-1, 1, 5); V = np.linspace(0, 1, 4); Q = np.zeros((4, 5, 3))
    for a, v in enumerate(V):
        L = .012 + .0330 * v; A, Bp = fin(i, min(L, G.F[i].L[1] + .0005), 1.35, -.0008)[0], fin(i + 1, min(L + (.006 if i == 0 else 0), G.F[i + 1].L[1] + .0005), -1.35, -.0008)[0]; Q[a] = A + (Bp - A) * ((s + 1) / 2)[:, None] + np.array([0, .0065, .0]) * (v * (1 - s ** 2))[:, None]
    F = outw(Q, gridfaces(4, 5), O_); UV = np.stack(np.broadcast_arrays((s[None] + 1) / 2, 1 - V[:, None]), -1); add("web", Q, F, UV, WEB); add("web", Q - O_ * .0006, [x[::-1] for x in F], UV, WEB)
strap(.012, .0080, STRAP, .0024, nu=26, nv=2); buckle(.012, -.35, BRASS)
for t in (.0045, .0195): P, _ = many(lambda a: rnd(t, a, .0020), np.linspace(-np.pi, np.pi, 25)); tube("strap edge", loop(P), .0009, CORD_, 4, ends=False)
end()
