"""Blender (headless): the Fen Stalker's bow, made anew: limbs of dark horn, bog oak and scaled skin in layers, lashed; a fin with spines along the back of each; tips carved like a fern's curl; brass.
Line, size, grip and string as before. -> fenbow_n/shape/glb/bow.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bows import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE); rg = np.random.default_rng(4)
b = Bow([.004, .000, -.004, .004, .020, .046, .100, .168, .226, .262, .268, .246, .218], [.0135, .0145, .018, .0225, .0205, .0130, .0090, .0040], [.019, .019, .022, .0155, .0125, .0100, .0085, .0035], .735)
for sd in (1, -1):
    b.side(sd); b.layers(p.TUSK, p.HAFT, p.CHITIN)
    b.cuff([.074, .078, .083, .090, .096, .104, .110, .114], [-.001, .0020, .0036, .0020, .0034, .0020, .0032, -.0004], p.GOLD); b.cuff([.604, .607, .610, .618, .621, .624], [.0002, .0022, .0026, .0026, .0022, .0002], p.GOLD); b.cuff([.700, .703, .706, .714, .717, .720], [.0002, .0024, .0030, .0030, .0024, .0002], p.GOLD)
    for y0, n in ((.128, 5), (.585, 5), (.640, 4), (.728, 3)): b.lash(y0, n, .0020)
    b.inlay(.146, .566, .0008, p.LIGHT, 60)
    # the fin: spines out of the skin, webs with a hollow edge between them
    ys = np.linspace(.150, .560, 15); k = np.linspace(0, 1, 8); rays = []
    for i, y in enumerate(ys):
        c, t, e, w, h_ = (m[0] for m in b.at(np.array([y]))); f = i / 14; L = .060 * np.interp(f, [0, .12, .35, 1], [.55, .95, 1.0, .36]) * (1 + .07 * (-1) ** i); d = unit(e + t * (.62 + .35 * f)); C = c + e * (h_ * .80) + d * ((L + .003) * k)[:, None] + t * (L * .20 * k ** 2)[:, None] + X_ * (.0016 * np.sin(i * 2.1) * k)[:, None]; rays.append(C); T = unit(np.gradient(C, axis=0)); u = unit(np.cross(T, X_)); r = (.0036 - .0009 * f) * (1 - .86 * k ** 1.3) + .0002; sweep(C, u, X_, [(math.cos(x), math.sin(x)) for x in np.linspace(0, TAU, 7, False)], r * 1.15, r, p.SHELL, "spine", hard=False)
        turned_([(.0052 - .0014 * f, -.001), (.0046 - .0012 * f, .0022), (.0026, .0040)], p.CHITIN, c + e * h_ * .92, d, 1, 10)
    q = np.linspace(0, 1, 8)[:, None]; m = np.linspace(0, 1, 6)[None]
    for i in range(14):
        A, B = rays[i], rays[i + 1]; K = q * (.93 * (1 - .34 * np.sin(np.pi * m) ** .8 * (1 - .25 * m))); at = lambda M, v: np.stack([np.interp(v, k, M[:, j]) for j in range(3)], -1); G = at(A, K) * (1 - m[..., None]) + at(B, K * .80) * m[..., None]
        for s in (1, -1): F = G + X_ * (s * (.0013 - .0006 * q + .0006 * np.sin(np.pi * m)))[..., None]; face(F, uvs(p.WING, (i + .02 + .96 * m) / 14, .02 + .46 * q + (.5 if s < 0 else 0)), np.broadcast_to(X_ * s, F.shape), "web")
    # the curl
    P0 = np.array([.7300, .2690]); H = [(.730, .2690), (.748, .2630), (.764, .2500), (.7755, .2350)]; c0 = np.array([.7690, .2135]); an = np.linspace(.95, -7.0, 30); rad_ = .0225 * np.exp(-.185 * (an[0] - an)); H += [(c0[0] + r_ * np.cos(x), c0[1] + r_ * np.sin(x)) for x, r_ in zip(an, rad_)]; H = np.array(H); H = curve(bl(np.c_[0 * H[:, 0], sd * H[:, 0], H[:, 1]]), 60); q_ = np.linspace(0, 1, 60); T = unit(np.gradient(H, axis=0)); e = np.cross(T, X_); rr = np.interp(q_, [0, .12, .35, .7, .93, 1], [.0082, .0074, .0070, .0052, .0046, .0010]) * (1 + .08 * np.abs(np.sin(q_ * 62))); a = np.linspace(0, TAU, 13); G = H[:, None] + (e[:, None] * np.cos(a)[None, :, None] + X_ * np.sin(a)[None, :, None] * 1.1) * rr[:, None, None]; face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * q_[:, None]), G - H[:, None], "curl")
    ctr = bl(np.array([0, sd * c0[0], c0[1]])); [lathe([(.0046, .004), (.0050, .0070), (.0036, .0088), (0, .0094)], p.GOLD, ctr, X_ * x, 14, "knob") for x in (1, -1)]
b.grip(p.HIDE, p.GOLD); b.string(.262, .69, p.CORD)
save(os.path.join(SETS, "fenbow_n", "shape"), "bow")
