"""Blender (headless): the Tuskreaver cleaver, made anew: a slab of black iron as the hammer left it, its belly ground to a bright edge; a carved tusk for a spine, tied on with cord through holes in the iron;
violet crystal at the tusk's root. Outline, length, grip, charms as before. -> cleaver_n/shape/glb/cleaver.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from more import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE); rg = np.random.default_rng(3); sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# ---- the iron
n = 57; k = np.linspace(0, 1, n); zc = .083 + .404 * k; edge = -.050 - .062 * np.sin(np.clip(k * 1.15 + .02, 0, 1) * np.pi * .62) - .018 * k + .030 * sm(k, .93, 1.0) ** 1.5; kz = (zc - .070) / .525; Hy = lambda z: (lambda q: .030 + .020 * np.sin(q * 3.0) - .115 * q ** 4)((np.asarray(z, float) - .070) / .525); back = Hy(zc + .034 * k ** 3) - .007
for c, d, w in ((.37, .0062, .012), (.655, .0045, .010), (.80, .0026, .007)): edge = edge + d * np.exp(-((k - c) / w) ** 2)
lift = lambda a, k_: .034 * a * k_ ** 3; thk = .0074 * (1 - .22 * k); bev = .300 + .030 * np.sin(k * 21) * .5 + .012 * np.sin(k * 47); fr = np.array([0, .10, .22, .36, .50, .64, .78, .90, 1.0]); P0 = lambda a: np.stack([0 * k, edge + (back - edge) * a, zc + lift(a, k)], -1)
def dent(P, s): x = np.sin(P[..., 1] * 210 + 3 * np.sin(P[..., 2] * 90) + s) * np.sin(P[..., 2] * 190 + 2.4 * np.sin(P[..., 1] * 120 + s * 2)); return .0008 * x
for s in (1, -1):
    G = []
    for f in fr: Q = P0(bev + (1 - bev) * f); Q[:, 0] = s * (thk * (1 + .10 * f) + dent(Q, s) * np.clip(f * 8, 0, 1)); G.append(Q)
    G = np.stack(G); face(G, uvs(p.CAST, .02 + .96 * k[None], .02 + .96 * fr[:, None]), np.broadcast_to(X_ * s, G.shape), "slab")
    B = []
    for f, t in ((0, .0004), (.10, .0016), (.55, .0050), (.96, .0071), (1.0, .0074)): Q = P0(bev * f); Q[:, 0] = s * t * (thk / .0074); B.append(Q)
    B = np.stack(B); face(B, uvs(p.STEEL, .02 + .96 * k[None], np.array([0, .10, .55, .96, 1.0])[:, None] * .96 + .02), np.broadcast_to(X_ * s - Y_ * .3, B.shape), "ground")
    for i, sg in ((0, -1), (-1, 1)):                                 # the ends
        A = np.concatenate([B[:, i], G[1:, i]]); M = A * [0, 1, 1]; F = np.stack([A, M]); face(off(F), uvs(p.CAST, np.linspace(.02, .98, len(A))[None], np.array([[.02], [.05]])), np.broadcast_to(Z_ * sg, F.shape), "end")
    A = G[-1]; F = np.stack([A, A * [0, 1, 1]]); face(off(F), uvs(p.CAST, .02 + .96 * k[None], np.array([[.95], [.98]])), np.broadcast_to(Y_, F.shape), "spine")
# ---- the tusk
q = np.linspace(0, 1, 40); H = np.stack([0 * q, Hy(.070 + .525 * q), .070 + .525 * q], -1); T = unit(np.gradient(H, axis=0)); o = np.cross(X_, T); o *= np.sign(o[:, 1:2].mean()); R = .0232 * np.clip(1 - q, 0, 1) ** .50 * (1 - .05 * sum(np.exp(-((q - c) / .008) ** 2) for c in (.349, .385, .531, .573))) + .0005; a = np.linspace(0, TAU, 19); G = H[:, None] + (o[:, None] * np.cos(a)[None, :, None] + X_ * np.sin(a)[None, :, None] * .80) * R[:, None, None]; face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * q[:, None]), G - H[:, None], "tusk"); lathe([(.0232, 0), (.0190, .004), (0, .005)], p.TUSK, H[0], -Z_, 18, "root")
# ---- the lashings: cord through a hole in the iron, over the tusk
at = lambda z: np.array([np.interp(z, H[:, 2], H[:, i]) for i in range(3)])
for i, z in enumerate((.150, .238, .322, .402, .462)):
    c = at(z); j = int(np.argmin(np.abs(H[:, 2] - z))); r = R[j]; e, u = o[j], T[j]; deep = .0235 - .0022 * i; hole = c - e * (r + deep)
    m = 4 if i < 3 else 3
    for v in range(m):
        w = (v - (m - 1) / 2) * .0074; th = np.linspace(-2.45, 2.45, 11); top = np.stack([np.cos(th), np.sin(th)], -1); L = []
        for ct, sn in top: L.append(c + u * w + e * ((r + .0030) * ct) + X_ * ((r * .80 + .0030) * sn))
        L = np.array(L); s0, s1 = hole + X_ * -.0092 + u * w * .30, hole + X_ * .0092 + u * w * .30; C = np.concatenate([[hole + u * w * .30, s0], L, [s1, hole + u * w * .30]]); C = curve(C, 17); rope(C, .0031, 6, p.ROPE)
    for sx in (1, -1):
        lathe([(.0088, .0000), (.0100, .0012), (.0088, .0026), (.0062, .0026), (.0054, .0004)], p.GOLD, hole + X_ * sx * float(np.interp(z, zc, thk)) * 1.02, X_ * sx, 14, "eye"); d = [c - e * (r * .55) + X_ * sx * (r * .80 + .0032) + u * g * m * .0040 for g in (-1, 1)]; C = np.linspace(d[0], d[1], 5) + X_ * (sx * .0022 * np.sin(np.linspace(0, np.pi, 5)))[:, None]; rope(C, .0027, 6, p.ROPE)
    if i in (1, 3): t_ = np.linspace(0, 1, 9); s_ = 1 if i == 1 else -1; C = hole + X_ * s_ * .0108 - e * .004 * t_[:, None] - Z_ * (.036 * t_)[:, None] + X_ * s_ * (.003 * np.sin(t_ * 5))[:, None]; rope(C, .0026, 6, p.ROPE)
# ---- bolster, grip, toe
z = np.array([.056, .061, .066, .086, .092, .096]); sweep(np.c_[0 * z, 0 * z + .000, z], Y_, X_, cham(.34, .42), np.array([.034, .0405, .0425, .0425, .0405, .035]), np.array([.0150, .0185, .0200, .0200, .0185, .0130]), p.GOLD, "bolster"); [rivet((sx * .0190, v, .076), (sx, 0, 0), .0060, p.GOLD, 10) for sx in (1, -1) for v in (-.024, .024)]
bend = lambda z: .010 * np.sin((z + .095) * 14) - .006; wound(-.090, .058, .0150, 1.28, p.HIDE, p.GOLD, .0150, .0017, 0, 16, bend=lambda z: np.stack([0 * z, bend(z)], -1)) if False else None
z = np.linspace(-.092, .060, 41); w = .0150 * (1 + .075 * np.abs(np.sin(np.arange(41) * np.pi / 4)) ** .6); C = np.stack([0 * z, bend(z), z], -1); a = np.linspace(0, TAU, 14); G = C[:, None] + (X_ * np.cos(a)[None, :, None] + Y_ * np.sin(a)[None, :, None] * 1.28) * w[:, None, None] + Z_ * (.0040 * np.sin(a))[None, :, None]; face(G, uvs(p.HIDE, .02 + .96 * a[None] / TAU, .02 + .96 * np.linspace(0, 1, 41)[:, None]), G - C[:, None], "grip")
y0 = float(bend(-.095)); z = np.array([-.086, -.090, -.096, -.108, -.113, -.117]); sweep(np.c_[0 * z, 0 * z + y0, z], Y_, X_, cham(.42, .42), np.array([.0170, .0212, .0222, .0222, .0205, .0165]), np.array([.0135, .0172, .0182, .0182, .0165, .0130]), p.GOLD, "ferrule")
q = np.linspace(0, 1, 14); K = np.stack([0 * q, y0 - .040 * q ** 1.6, -.108 - .046 * q], -1); T2 = unit(np.gradient(K, axis=0)); e = unit(np.cross(T2, X_)); r = .0158 * np.clip(1 - q, 0, 1) ** .6 + .0005; a = np.linspace(0, TAU, 13); G = K[:, None] + (e[:, None] * np.cos(a)[None, :, None] + X_ * np.sin(a)[None, :, None] * .85) * r[:, None, None]; face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * q[:, None]), G - K[:, None], "toe")
bristles(lambda a: np.array([.0165 * math.cos(a), .030 * math.sin(a), .064]), lambda a: np.array([math.cos(a), math.sin(a), 0]), -Z_, 26, .034, .0022, 7, p.CLOTH)
# ---- crystal: at the tusk's root on both sides, a few further up
for sx in (1, -1): cluster(at(.108) + X_ * sx * .0125 + Y_ * .004, X_ * sx * .8 + Y_ * .55 + Z_ * .5, .046, 6, 70 + sx); cluster(at(.192) + X_ * sx * .0120 + Y_ * .006, X_ * sx * .8 + Y_ * .7 - Z_ * .1 * sx, .030, 5, 80 + sx)
cluster(at(.282) + Y_ * .013, Y_ + Z_ * .3 + X_ * .2, .028, 4, 90)
join("cleaver_n", "cleaver", "gristle_soft/glb/cleaver.glb", dict(IRON=gp.M1, GOLD=gp.S1, TUSK=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
