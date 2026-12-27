"""Blender (headless): the Glasswing's knife, made anew beside its bow: a dragonfly whose tail is the blade: ring behind ring in green enamel, each with its light, a keen edge of steel on its belly;
four clear wings for a guard, legs that hold the blade, two great eyes for a pommel. Size and grip as before. -> darner_n/shape/glb/knife.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.CHITIN, S3=p.HIDE); N = 7
n = 57; k = np.linspace(0, 1, n); z = .112 + .328 * k; ed = ip(z, [.112, .14, .20, .26, .32, .38, .41, .440], [-.022, -.0265, -.0315, -.0325, -.031, -.0235, -.0160, .0005]); bk = ip(z, [.112, .14, .20, .26, .32, .38, .41, .440], [.014, .0145, .0135, .0100, .0085, .0080, .0060, .0010]); st_ = np.modf(np.clip(k, 0, .9999) * N)[0]; bk = bk + .0034 * (st_ - .35) * (1 - k ** 4); ed = ed - .0022 * (st_ - .35) * (1 - k ** 3)
E, B = np.stack([0 * k, ed, z], -1), np.stack([0 * k, bk, z], -1); tp = ip(k, [0, .6, .9, 1], [1.10, 1, .66, .05]); blade(E, B, tp, ip(k, [0, .5, 1], [.27, .29, .42]), .62, 0 * k, 3, .0064, .030)
pt = lambda q, a, up=0.: np.array([np.interp(q, k, (E + (B - E) * a)[:, i]) for i in range(3)]) + Z_ * up; th_ = lambda q: float(np.interp(q, k, tp)) * .0064
for i in range(1, N):
    q = i / N
    for x in (1, -1): f = np.linspace(-1, 1, 11); P = np.stack([pt(q, .62 + .33 * v, .0085 * (1 - v * v) - .006) for v in f]); P[:, 0] = x * (th_(q) * (1.04 - .10 * f ** 4) + .0002); T = unit(np.gradient(P, axis=0)); sweep(P, np.cross(X_, T), X_ * x + 0 * P, cham(.4, .4), .0015 * (1.1 - .35 * np.abs(f)), np.full(11, .0014), p.GOLD, "hoop")
for i in range(N - 1):
    q0, q1 = (i + .26) / N, (i + .84) / N; qs = np.linspace(q0, q1, 9); m = np.linspace(-1, 1, 9)
    for x in (1, -1):
        C = np.stack([pt(q, .62) for q in qs]); C[:, 0] = x * (np.array([th_(q) for q in qs]) + .0002); T = unit(np.gradient(C, axis=0)); s = np.cross(X_, T); W = .0042 * (1 - .07 * i) * (1.02 - m ** 2) ** .75; sweep(C, s, X_ * x + 0 * C, cham(.5, .4), W, .0016 * (1.05 - m ** 2) ** .5, p.LIGHT, "light")
        for g in (1, -1): R = C + s * (g * (W + .0005))[:, None]; sweep(R, s, X_ * x + 0 * R, [(1, 0), (0, 1), (-1, 0), (0, -1)], np.full(9, .0008), np.full(9, .0011), p.GOLD, "rim", hard=False)
# ---- the thorax, its clasp and its legs along the blade
collar([(.0128, .0660), (.0175, .0675), (.0200, .0730), (.0190, .0790), (.0150, .0815)], (0, 0, 0), 1.10, 18, p.GOLD); lathe([(.0145, -.034), (.0185, -.026), (.0205, -.014), (.0205, .000), (.0185, .012), (.0150, .021), (.0110, .026), (.0040, .028)], p.CHITIN, (0, -.002, .0980), Z_, 22, "thorax", X_ * 1, .86) if False else collar([(.0140, .0800), (.0172, .0850), (.0182, .0930), (.0178, .1020), (.0160, .1110), (.0125, .1180), (.0050, .1200)], (0, -.002, 0), 1.32, 22, p.CHITIN)
for x in (1, -1):
    lathe([(.0062 * math.cos(v), .0040 * math.sin(v)) for v in np.linspace(0, np.pi / 2, 5)], p.LIGHT, (x * .0165, -.002, .0955), (x, 0, 0), 14, "eye"); turned_([(.0060, -.001), (.0072, .0008), (.0062, .0024)], p.GOLD, (x * .0165, -.002, .0955), (x, 0, 0), 1, 14)
    for g, zz in ((1, .152), (-1, .150), (1, .176), (-1, .173)):
        q = (zz - .112) / .328; a_ = .93 if g > 0 else .30; top = pt(q, a_); C = curve(np.array([(x * .0120, -.002 + g * .012, .108), (x * .0190, -.004 + g * (.021 if zz < .16 else .013), .108 + (zz - .108) * .45), (x * .0150, top[1] * .8 + g * .004, zz - .012), (x * (th_(q) + .0008), top[1], zz)]), 10); T = unit(np.gradient(C, axis=0)); u_ = unit(np.cross(T, Y_)); r_ = .0021 * ip(np.linspace(0, 1, 10), [0, .5, 1], [1.2, .9, .45]); sweep(C, u_, np.cross(T, u_), RND, r_, r_, p.GOLD, "leg", hard=False)
for g in (1, -1):
    for i, (d, L, w_, z0) in enumerate((((0, .94 * g, .30), .128, .058, .102), ((0, .98 * g, -.20), .114, .052, .090))): bugwing((.0030 * (1 if i else -1), g * .014, z0), d, (0, .1 * g, 1), L, w_, i, .03 * (1 if i else -1), 15, 7, .0021); lathe([(.0052, -.002), (.0060, .0020), (.0040, .0065), (.0026, .0080)], p.GOLD, (0, g * .0155, z0), d, 10, "socket")
# ---- grip, neck, the head: two eyes
wound(-.066, .066, .0136, 1.28, p.HIDE, p.GOLD, .0132, .0015, 0, 14); collar([(.0125, -.0740), (.0165, -.0725), (.0180, -.0680), (.0165, -.0640), (.0125, -.0625)], (0, 0, 0), 1.2, 16, p.GOLD); collar([(.0040, -.1060), (.0100, -.1020), (.0135, -.0930), (.0135, -.0820), (.0110, -.0720)], (0, 0, 0), 1.0, 16, p.CHITIN)
for g in (1, -1): ball((0, g * .0088, -.0905), .0135, p.ELYTRA, (0, g, -.25), 18, 11)
lathe([(.0045, 0), (.0040, .0025), (.0016, .0050), (0, .0070)], p.GOLD, (0, 0, -.1035), (0, 0, -1), 10, "chin")
save(os.path.join(SETS, "darner_n", "shape"), "knife")
