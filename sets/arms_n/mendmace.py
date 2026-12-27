"""Blender (headless): the Kintsugi mace, made anew: a porcelain bell with a thick lip, a chip out of it, thin gold in its cracks, roses at its shoulder; gilt mounts, a dark shaft.
Length, grip, charms as before. -> mendmace_n/shape/glb/mace.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charms import *  # noqa
from kit3 import shaft, leafy
import bell_n as bn
from bell_n import R, thick, cut, CRACKS, Z0, Z1
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE)
shaft(-.120, .600, .0152, p.HAFT); wound(-.112, .108, .0180, 1.05, p.HIDE, p.GOLD, .0165, .0017, 0, 16)
for v in (-.116, .114, .240, .368): collar_([(.0165, v - .009), (.0230, v - .006), (.0245, v), (.0230, v + .006), (.0165, v + .009)], p.GOLD, 1.03)
collar_([(.0165, -.120), (.0215, -.125), (.0275, -.134), (.0275, -.140), (.0225, -.148), (.0120, -.1535), (0, -.155)], p.GOLD)
turned_([(.0155, .425), (.0225, .430), (.0240, .438), (.0195, .446), (.0230, .453), (.0290, .462), (.0290, .472), (.0215, .482), (.0160, .487)], p.GOLD, seg=24)      # the clapper
# ---- the bell
f = lambda a, z, r: np.stack([r * np.cos(a), r * np.sin(a), z], -1); a = np.linspace(-np.pi, np.pi, 97)[None]; k = np.r_[0, .012, .035, .065, np.linspace(.10, 1, 20)][:, None]; c = cut(a); z = c + (Z1 - c) * k
O = f(a, z, R(z)); face(O, uvs(p.PORC, .02 + .96 * (a + np.pi) / TAU, .10 + .86 * k), O - np.stack([0 * z, 0 * z, z], -1), "bell")
I_ = f(a, z[:-4], R(z[:-4]) - thick(z[:-4])); face(I_, uvs(p.PORC, .02 + .96 * (a + np.pi) / TAU, .10 + .86 * k[:-4]), -(I_ - np.stack([0 * z[:-4], 0 * z[:-4], z[:-4]], -1)), "inside")
s = np.linspace(0, 1, 5)[:, None]; bow = np.sin(np.pi * s) * .0030 * (c < Z0 + 1e-5); G = f(np.broadcast_to(a, (5, 97)), c - bow, R(c) - thick(c) * s); face(G, uvs(p.PORC, .02 + .96 * (a + np.pi) / TAU, .01 + .05 * s), np.broadcast_to(-Z_, G.shape), "lipunder")
def seam(L, seed, w0=.0011, w1=.0027, inner=False):
    """gold drawn along a crack: it swells and thins"""
    q = np.random.default_rng(seed); n = len(L); s = np.linspace(0, 1, n); w = w0 + (w1 - w0) * np.clip(.4 + .5 * np.sin(s * q.uniform(10, 18) + q.uniform(0, 6)) + .3 * np.sin(s * q.uniform(28, 40)), 0, 1) * (1 - .5 * s ** 4); r = R(L[:, 1]); M = np.stack([L[:, 0] * .078, L[:, 1]], -1); T = np.gradient(M, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; nr = np.stack([-T[:, 1], T[:, 0]], -1); rows = []
    for g, o in ((-1.0, -.0014), (-.70, .0007), (0, .0015), (.70, .0007), (1.0, -.0014)): Q = M + nr * (w * g)[:, None]; za = np.clip(Q[:, 1], Z0, Z1); rows.append(f(Q[:, 0] / .078, za, R(za) + o))
    P = np.stack(rows, 1); face(P, uvs(p.SEAM, np.array([[.05, .25, .5, .75, .95]]), .02 + .96 * s[:, None]), P - np.stack([0 * r, 0 * r, L[:, 1]], -1)[:, None], "seam")
for i, L in enumerate(CRACKS): seam(L, 20 + i, *((.0013, .0030) if i < 4 else (.0009, .0020)))
b = np.linspace(bn.CHIP - .30, bn.CHIP + .30, 41); zc = cut(b); C = f(b, zc, R(zc) - thick(zc) * .10); T = unit(np.gradient(C, axis=0)); o = unit(np.stack([np.cos(b), np.sin(b), 0 * b], -1)); sweep(C, o, np.cross(T, o), cham(.4, .4), .0020, .0016, p.SEAM, "chip")
# ---- the crown: gilt cap with petals, the ring
turned_([(.0430, .6735), (.0445, .6765), (.0425, .6800), (.0340, .6860), (.0240, .6910), (.0175, .6965), (.0200, .7010), (.0205, .7050), (.0150, .7100), (.0110, .7140), (.0110, .7200), (.0075, .7250), (0, .7265)], p.GOLD, seg=32)
for i in range(10):
    A = TAU * i / 10; d = np.array([math.cos(A), math.sin(A), 0]); t = np.linspace(0, 1, 7); zz = .682 - .030 * t; C = d * (R(zz) + .0022 - .0012 * t)[:, None] + Z_ * zz[:, None]; n = unit(d + Z_ * .5); sd = np.cross(Z_, d); leafy(C, sd * (.0098 * np.sin(np.pi * np.clip(.30 + .70 * t, 0, 1)) ** .7 + .0004)[:, None], n, p.GOLD, "lappet", cup=.10, thick=.0022, cols=5)
link((0, 0, .7470), Z_, Y_, .0330, .0300, .0068, p.GOLD, 36)
# ---- roses, thin petals with a rolled lip
def rose(c, n, r, seed, petals):
    q = np.random.default_rng(seed); n = unit(np.asarray(n, float)); e1 = unit(np.cross(n, Z_)); e2 = np.cross(n, e1); tot = len(petals); c = np.asarray(c, float); lathe([(0, .50 * r), (.10 * r, .46 * r), (.13 * r, .30 * r), (.08 * r, 0)][::-1], p.ROSE, c, n, 8, "heart")
    for l, m in enumerate(petals):
        g = (l + 1) / tot; k = np.linspace(0, 1, 5)[:, None]; s = np.linspace(-1, 1, 7 if l > 0 else 5)[None]; ph = q.uniform(0, TAU)
        for j in range(m):
            A = ph + TAU * j / m + q.normal(0, .08); hw = (1.25 - .30 * g) * q.uniform(.92, 1.08) * TAU / m * .74 + .10; size = r * (.24 + .76 * g ** 1.1) * q.uniform(.94, 1.06); wd = np.sin(np.pi * np.clip(.16 + .62 * k, 0, 1)); rho = size * (.16 + .84 * k ** (.85 + .55 * (1 - g))) * (1 - .10 * np.abs(s) ** 2.5 * k); top = r * (.62 - .34 * g) * np.sin(np.clip(k * (1.15 + .42 * g), 0, 1.9) * np.pi / 2 * .92) - r * .085 * g * k ** 5 - r * .06 * np.abs(s) ** 2 * k + r * .025 * np.sin(s * 5 + j) * k ** 3
            an = A + hw * s * wd; P = c + e1 * (rho * np.cos(an))[..., None] + e2 * (rho * np.sin(an))[..., None] + n * top[..., None]; U = uvs(p.ROSE, .5 + .46 * s * wd, .03 + .94 * k); nn = n + 0 * P; face(P, U, nn, "petal"); face(P - n * .0008, U, -nn, "petal")
    for j in range(3): A = q.uniform(0, 1) + TAU * j / 3; d = e1 * math.cos(A) + e2 * math.sin(A); k = np.linspace(0, 1, 7); C = c + d * (r * (.35 + 1.0 * k))[:, None] + n * (r * (.02 + .16 * np.sin(k * 2.4)))[:, None]; sd = np.cross(n, d); leafy(C, sd * (r * .28 * np.sin(np.pi * np.clip(.10 + .90 * k, 0, 1)) ** .8 + .0005)[:, None], n, p.LEAF, "leaf", cup=.22, thick=.0010, cols=5)
def on(A, z, h=0.): d = np.array([math.cos(A), math.sin(A), 0]); return d * (float(R(z)) + h) + Z_ * z, unit(d + Z_ * .42)
Hp = np.pi / 2
for i, (A, z, r, m) in enumerate(((-Hp + .10, .612, .0310, (3, 4, 5, 6)), (-Hp + .66, .628, .0225, (3, 4, 5)), (-Hp - .42, .634, .0235, (3, 4, 5)), (-Hp + .42, .574, .0190, (3, 4, 5)), (Hp - .05, .618, .0270, (3, 4, 5, 6)), (Hp + .50, .632, .0205, (3, 4, 5)))): c, n = on(A, z, .0015); rose(c, n, r, 60 + i, m)
def stem(A0, z0, A1, z1, seed):
    q = np.linspace(0, 1, 13); A = A0 + (A1 - A0) * q; z = z0 + (z1 - z0) * q + .007 * np.sin(q * 7 + seed); C = f(A, z, R(z) + .0022); T = unit(np.gradient(C, axis=0)); o = f(A, 0 * z, 1 + 0 * z); sweep(C, unit(np.cross(T, o)), o, cham(.5, .5), .0017 * (1.2 - .7 * q), .0017 * (1.2 - .7 * q), p.LEAF, "stem", hard=False)
    for j, s in ((4, 1), (7, -1), (10, 1), (12, -1)):
        d = unit(T[j] * .8 + np.cross(o[j], T[j]) * s); k = np.linspace(0, 1, 7); L = C[j] + d * (.0200 * k)[:, None] + o[j] * (.0020 * np.sin(k * 3))[:, None]; leafy(L, np.cross(o[j], d) * (.0062 * np.sin(np.pi * np.clip(.08 + .92 * k, 0, 1)) ** .8 + .0004)[:, None], o[j], p.LEAF, "leaf", cup=.2, thick=.0010, cols=5)
stem(-Hp + .35, .586, -Hp + .95, .535, 1); stem(-Hp - .3, .605, -Hp - .85, .560, 2); stem(Hp - .3, .605, Hp - .80, .570, 3); stem(Hp + .3, .610, Hp + .85, .575, 4)
join("mendmace_n", "mace", "ringing_soft/glb/mace.glb", dict(PORC=gp.M1, CLOTH=gp.M2, GOLD=gp.S1, CORD=gp.S3, LIGHT=gp.S5), ("PORC",))
