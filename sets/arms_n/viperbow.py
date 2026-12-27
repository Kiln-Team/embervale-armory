"""Blender (headless): the Viper's bow, made anew: each limb a viper's body with rows of keeled scales on its back and broad plates on its belly, its head the tip, jaws open; drops of venom glow along the
flanks; a small golden snake winds round each limb. Line, size, grip and string as before. -> viperbow_n/shape/glb/bow.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wild import *  # noqa
from bows import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE)
rr = [.0150, .0165, .0215, .0255, .0205, .0150, .0130, .0125]; b = Bow([.004, .000, -.010, -.006, .016, .050, .108, .174, .228, .262, .272, .256, .226], [.0150, .0165, .0225, .0250, .0205, .0150, .0130, .0125], [.0165, .0170, .0225, .0245, .0200, .0148, .0128, .0125], .80)
def head(o, T, up):
    i0 = len(V); u1, G = jaw(0, .110, [.0125, .0205, .0265, .0265, .0225, .0185, .0145, .0050], [.0100, .0160, .0195, .0190, .0155, .0130, .0110, .0045], [.000, .0005, .0015, .003, .0045, .006, .0075, .010], 1, p.CHITIN, p.PETAL, 15, .0018); l1, G2 = jaw(0, .098, [.0125, .0190, .0235, .0220, .0180, .0135, .0045], [.0110, .0125, .0115, .0095, .0080, .0070, .0030], [.000, .003, .009, .0165, .0245, .0325, .0400], -1, p.PORC, p.PETAL, 13, .0016)
    for x in (1, -1):
        f = lambda t, a_: u1(t, a_ if x > 0 else np.pi - a_); e = f(.46, .42) + [0, .0006, 0]; o1 = unit(np.array([x, .35, .12])); turned_([(.0056, -.003), (.0062, 0), (.0054, .0015), (.0042, .0018)], p.GOLD, e, o1, seg=14); lathe([(.0045 * math.cos(v), .0028 * math.sin(v) + .0007) for v in np.linspace(0, np.pi / 2, 5)], p.LIGHT, e, o1, 12, "eye"); s = np.linspace(-1, 1, 5); sweep(e + o1 * .0036 + Z_ * (.0038 * s)[:, None], np.cross(o1, Z_), o1 + np.zeros((5, 3)), cham(.4, .4), .0009 * (1.05 - np.abs(s)), np.full(5, .0007), p.DARK, "slit")
        t = np.linspace(.24, .76, 11); L = np.array([f(v, .74) for v in t]) + [x * .0010, .0012, 0]; w = np.sin(np.pi * np.linspace(.06, .97, 11)); T1 = unit(np.gradient(L, axis=0)); o2 = unit(np.array([x, .9, 0])); sweep(L, unit(np.cross(T1, o2)), o2 + 0 * L, cham(.45, .5), .0046 * w + .0004, .0030 * w + .0003, p.ELYTRA, "brow", hard=False); lathe([(.0017, 0), (.0010, .0005), (0, .0002)], p.DARK, f(.93, .8) + [0, .0002, 0], (x, .5, .4), 8, "nostril")
        g = f(.82, 0); horn(np.array([g + [-x * .0020, .002, 0], g + [-x * .0018, -.007, .002], g + [-x * .0020, -.015, .000], g + [-x * .0026, -.022, -.005]]), .0034, rope_=0, seg=8); [horn(np.array([l1(v, 0 if x > 0 else np.pi) + np.array([-x * .0015, j, 0]) for j in (-.001, .002, .0045, .0065)]), .0019, rope_=0, seg=6) for v in (.60, .75)]
    m = np.linspace(0, 1, 12); L = np.stack([0 * m, -.006 - .018 * m + .012 * np.sin(m * 3), .030 + .085 * m], -1); T1 = unit(np.gradient(L, axis=0)); sweep(L, X_, np.cross(T1, X_), cham(.4, .4), .0042 * (1 - .45 * m), np.full(12, .0012), p.PETAL, "tongue", hard=False)
    for x in (1, -1): F = L[-1] + np.stack([x * .009 * m[:5] / m[4] * .8, -.002 * m[:5] / m[4], .018 * m[:5] / m[4]], -1); T1 = unit(np.gradient(F, axis=0)); e1 = np.cross(T1, Y_); sweep(F, e1, np.cross(T1, e1), cham(.4, .4), .0018 * (1.08 - m[:5] / m[4]), np.full(5, .0010), p.PETAL, "tongue", hard=False)
    placed(i0, o, up, T)
for sd in (1, -1):
    b.side(sd); y = np.linspace(.080, .800, 66); c, t, e, w, h_ = b.at(y); sq = lambda x, q=.88: np.sign(x) * np.abs(x) ** q
    a = np.linspace(np.radians(58), np.radians(302), 13); G = c[:, None] + e[:, None] * (h_[:, None] * sq(np.cos(a)))[..., None] + X_ * (w[:, None] * sq(np.sin(a)))[..., None]; face(G, uvs(p.CHITIN, np.linspace(.02, .98, 13)[None], np.linspace(.02, .98, 66)[:, None]), G - c[:, None], "back")
    ns = 42; yb = np.concatenate([np.array([0, .82, .98]) / ns + i / ns for i in range(ns)]); lf = np.tile([.0, 1., .55], ns) * .0011 - .0002; yb = .080 + .720 * np.r_[yb, 1.]; lf = np.r_[lf, 0]; c, t, e, w, h_ = b.at(yb); a = np.linspace(np.radians(-61), np.radians(61), 7); G = c[:, None] + e[:, None] * ((h_ + lf)[:, None] * sq(np.cos(a)) * 1.02)[..., None] + X_ * ((w + lf)[:, None] * sq(np.sin(a)))[..., None]; face(G, uvs(p.PORC, np.linspace(.02, .98, 7)[None], (.02 + .96 * (yb - .08) / .72)[:, None]), e[:, None] + 0 * G, "belly")
    b.cuff([.072, .076, .082, .092, .102, .108, .112], [-.001, .0020, .0040, .0028, .0040, .0024, -.0006], p.GOLD, [(math.cos(v), math.sin(v)) for v in np.linspace(0, TAU, 17)[:-1]]); b.cuff([.640, .643, .647, .657, .661, .664], [.0000, .0024, .0030, .0030, .0024, .0000], p.GOLD, [(math.cos(v), math.sin(v)) for v in np.linspace(0, TAU, 15)[:-1]])
    for i, y0 in enumerate(np.r_[np.linspace(.135, .620, 20), .690, .715, .740]):
        c, t, e, w, h_ = b.at(np.array([y0])); s_ = (1 - .35 * (y0 - .13) / .6)
        for x in (1, -1): o = unit(X_ * x - e[0] * .28); pt = c[0] + X_ * x * w[0] * .95 - e[0] * h_[0] * .26; d1 = t[0]; d2 = np.cross(o, d1); L = np.stack([pt - d1 * .0062 * s_, pt, pt + d1 * .0085 * s_]); sweep(L, d2, o + 0 * L, [(-1, -.4), (-.45, .7), (.45, .7), (1, -.4)], np.array([.0002, .0036, .0002]) * s_, np.array([.0004, .0019, .0004]), p.LIGHT, "drop", hard=False)
    head(b.C[-1] - b.T[-1] * .010, b.T[-1], -b.E[-1])
    q = np.linspace(0, 1, 62); y = .125 + .245 * q; c, t, e, w, h_ = b.at(y); A = q * 14.6 * sd; r = .0072 * ip(q, [0, .04, .085, .13, .20, .6, 1], [.35, 1.15, 1.25, .78, .95, .85, .12]); L = c + X_ * ((w + r * .75) * np.cos(A))[:, None] + e * ((h_ + r * .75) * np.sin(A))[:, None]; scaled(L, r, p.GOLD, .82, 8, up=t[0]); [lathe([(.0013, 0), (.0008, .0008), (0, .0011)], p.LIGHT, L[4] + unit(L[4] - c[4]) * r[4] * .55 + t[4] * x * r[4] * .62, unit(L[4] - c[4]) + t[4] * x, 6, "eye") for x in (1, -1)]
b.grip(p.HIDE, p.GOLD); b.string(.262, .69, p.CORD)
save(os.path.join(SETS, "viperbow_n", "shape"), "bow")
