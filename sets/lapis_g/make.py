"""Blender: the Lapis Stargazer's gloves: lapis leather with fingers of dark suede; on the back a panel of midnight leather with a star map in brass thread (two orbits with planets round a lapis stone, lines out to a star on each knuckle),
dark finger pieces edged with brass, brass thimbles, a corded wrist strap with a crescent. blender -b --factory-startup --python lapis_g/make.py"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from gloveparts import *  # noqa
CAPS, THREAD, GEM, CORD_, STRAP, PAD, BRASS = B[:7]
begin(ME, os.path.join(ME, "..", "lapis_fur", "glb", "hands_rigged.glb"), top=.12, less=.45)
K = [f.J[0] for f in G.F[:4]]; HUB = np.array([-.012, -.060])
def skin(c):
    """rolls at the joints, the leather gathered on both sides of the strap"""
    h = np.zeros(len(c.x))
    for i, F in enumerate(G.F):
        up = (c.f == i) * st(np.cos(c.a), .0, .6)
        for j in F.L[(0 if i == 4 else 1):-1]: h += up * .0011 * np.cos(np.clip((c.s - j) / .0085, -1.5, 1.5) * np.pi) * (np.abs(c.s - j) < .0128)
    a = np.arctan2(c.x, c.o + .004); d = np.abs(c.t - .010); return h + (np.cos(a * 17 + 1.5 * np.sin(a * 3)) * .0016 + .0014) * st(d, .006, .010) * (1 - st(d, .012, .028)) - .0012 * (1 - st(d, .004, .010))
shape(skin); seam_lines(a_=1.22, stop=lambda i: G.F[i].L[-2] + .008)
for n, (P, N) in G.lines.items(): tube("seam", P + N * .0002, .0012, CORD_, 4, vs=60, n=N, ends=False)
for i in range(5): cap(i, G.F[i].L[-2] + .0085, CAPS, .0009, tip=.0005, arch=.0060, rim=.0013, rows=9, seg=14, rimplace=BRASS)
# the panel: narrow at the wrist, a scallop over each knuckle
XS = np.array([-.0720, -.0470, -.0215, .0045, .0290]); TS_ = np.array([-.0990, -.1110, -.1170, -.1160])
def low(x): i = int(np.clip(np.searchsorted(XS, x) - 1, 0, 3)); k = (x - XS[i]) / (XS[i + 1] - XS[i]) * 2 - 1; return float(np.interp(x, .5 * (XS[1:] + XS[:-1]), TS_)) - .0085 * (1 - abs(k) ** 1.8)
def pan(u, v): x1 = -.0720 + .1010 * u; x0 = -.0300 + .0530 * u; t0 = -.0125 - .0045 * math.sin(math.pi * u); b = v; w = b ** .62; x = x0 + (x1 - x0) * w; return bk(x, t0 + (low(x1) - t0) * b, .0003)
up = lambda x, t, off=.0022: bk(x, t, off); HI = .0022
US = np.unique(np.concatenate([np.linspace(XS[i], XS[i + 1], 5) for i in range(4)])); US = (US + .0720) / .1010
sheet("panel", pan, HI, A_, 17, 13, .0018, .0012, record="panel", us=US); e = np.linspace(0, 1, 33); q = np.linspace(0, 1, 9)
EDGE = [many(pan, np.unique(np.concatenate([US + 0, .5 * (US[1:] + US[:-1])])), 1.), many(pan, 0., q), many(pan, 1., q), many(pan, np.linspace(0, 1, 9), 0.)]
for P, N in EDGE: tube("panel edge", P + N * .0006, .0011, BRASS, 4, vs=70, n=N, ends=False)
def orbit(rx, ry, turn, n=29): a = np.linspace(0, TAU, n); x, y = rx * np.cos(a), ry * np.sin(a); return many(up, HUB[0] + x * math.cos(turn) - y * math.sin(turn), HUB[1] + x * math.sin(turn) + y * math.cos(turn))
(P1, N1), (P2, N2) = orbit(.0150, .0170, 0), orbit(.0270, .0210, .75)
tube("orbit", loop(P1), .0011, BRASS, 5, ends=False); tube("orbit", loop(P2), .0009, BRASS, 4, ends=False); G.lines["orbit1"], G.lines["orbit2"] = (P1, N1), (P2, N2)
for P, N, j, r, pl in ((P1, N1, 6, .0029, GEM), (P1, N1, 19, .0021, BRASS), (P2, N2, 10, .0033, BRASS), (P2, N2, 23, .0028, GEM)): lathe("planet", [(r * 1.4, -.001), (r * 1.35, r * .35), (r, r * .4), (r * .8, r * 1.0), (0, r * 1.35)], P[j], N[j], pl, 9)
c, n = up(*HUB, .0026); star("star", c, n, T_, .0135, BRASS, 8, deep=.16, long=1.25); lathe("bezel", [(.0064, -.001), (.0066, .0020), (.0056, .0034), (.0048, .0030)], c, n, BRASS, 14); disc("stone", c + n * .0016, n, .0050, .0026, GEM, 12, .9)
for i in range(4):                                                   # a star on each knuckle, its line to the outer orbit
    kx, kt = .5 * (XS[i] + XS[i + 1]), TS_[i] - .0005; p, m = up(kx, kt, .0024); away = unit(np.array([HUB[0] - kx, HUB[1] - kt, 0])); lathe("knuckle", [(.0088, -.0015), (.0085, .0006), (.0076, .0010), (.0072, .0004), (.0040, .0009), (0, .0011)], p, m, BRASS, 14); star("knuckle star", p + m * .0010, m, away, .0074, BRASS, 8, deep=.34, long=1.0); a = P2[np.argmin(np.linalg.norm(P2[:, :2] - [kx, kt], axis=1))]; L = many(up, np.linspace(a[0], kx, 6), np.linspace(a[1], kt, 6)); G.lines["ray%d" % i] = L; tube("ray", L[0], .0008, BRASS, 4, ends=False)
segments(PAD, BRASS)
strap(.010, .0072, STRAP, .0022, nu=26, nv=2)
for t in (.0030, .0170): P, _ = many(lambda a: rnd(t, a, .0022), np.linspace(-np.pi, np.pi, 27)); tube("strap edge", loop(P), .0010, BRASS, 4, ends=False)
p, m = rnd(.010, .0, .0030); s = unit(np.cross(T_, m)); a = np.linspace(0, TAU, 17)[:, None]; tube("buckle", loop(p + (T_ * np.cos(a) + s * np.sin(a)) * .0112 + m * .0010), .0017, BRASS, 6, ("at", p), ends=False); a = np.linspace(.75, TAU - .75, 13)[:, None]; k = np.linspace(-1, 1, 13); tube("moon", p + m * .0012 + (s * np.cos(a) + T_ * np.sin(a)) * .0063, .0003 + .0024 * (1 - k ** 2) ** .8, BRASS, 6, ("at", p), squash=.7, n=m); disc("moon stone", p + s * .0032 + m * .0008, m, .0025, .0018, GEM, 9, .8, ("at", p))
end()
