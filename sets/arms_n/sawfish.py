"""Blender (headless): the Lantern sea great sword, made anew: the beak of a sawfish: flat, tapering, rough skin over a middle ridge, teeth of many sizes each in its own socket; a guard of two fins with rays,
brass mounts, lantern pearls in cups. Length, grip, charms as before. -> sawfish_n/shape/glb/sawfish.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from more import *  # noqa
from kit3 import shaft, pearl
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE); rg = np.random.default_rng(12); Z0, Z1 = .150, 1.230
shaft(-.290, .140, .0148, p.HAFT); wound(-.262, .108, .0172, 1.10, p.HIDE, p.GOLD, .0170, .0017, 0, 16)
collar_([(.0165, -.258), (.0235, -.263), (.0245, -.271), (.0215, -.278), (.0280, -.290), (.0290, -.302), (.0240, -.313), (.0140, -.320), (0, -.322)], p.GOLD); collar_([(.0170, .104), (.0245, .108), (.0260, .115), (.0240, .122)], p.GOLD, 1.08)
# ---- the beak
half = lambda k: np.interp(k, [0, .03, .10, .30, .60, .88, .94, .975, .992, 1], [.040, .046, .0475, .0440, .0390, .0335, .0305, .0230, .0130, .0008])
k = np.r_[np.linspace(0, .90, 46), np.linspace(.92, 1, 9)][:, None]; y = np.array([0, .07, .16, .30, .44, .54, .64, .78, .90, 1.0]); y = np.r_[-y[::-1], y[1:]][None]; ay = np.abs(y); w = half(k); zz = Z0 + (Z1 - Z0) * k - .010 * 0; T0 = .0150 * (1 - .42 * k) * np.interp(k, [0, .93, 1], [1, .9, .12])
prof = np.interp(ay, [0, .07, .16, .30, .44, .54, .64, .78, .90, 1.0], [1.0, .97, .84, .74, .70, .60, .66, .62, .50, .12]); und = 1 + .02 * np.sin(k * 60 + 3 * y); X = T0 * prof * und + .0006
for s in (1, -1): P = np.stack(np.broadcast_arrays(s * X, w * y, zz), -1); face(P, uvs(p.CHITIN, .02 + .96 * (y + 1) / 2, .02 + .96 * k), np.broadcast_to(X_ * s, P.shape), "beak")
# ---- teeth, each in its socket
sec = [(1.0, 0), (.45, .62), (-.35, .92), (-.82, .62), (-.92, 0), (-.82, -.62), (-.35, -.92), (.45, -.62)]
for sd in (1, -1):
    z = .262
    i = 0
    while z < 1.172:
        kk = (z - Z0) / (Z1 - Z0); L = (.050 - .010 * kk) * rg.uniform(.72, 1.18) * (1 if i % 5 else 1.10); hw = .0112 * (.80 + .20 * L / .05) * rg.uniform(.9, 1.1); lean = .10 + .28 * kk + rg.normal(0, .06); d = unit(np.array([rg.normal(0, .05), sd, lean])); root = np.array([0, sd * (float(half(kk)) - .010), z]); stump = (sd > 0 and i == 7) or (sd < 0 and i == 13); m = np.linspace(0, 1, 8); C = root + d * ((.010 + L * (.42 if stump else 1)) * m)[:, None] + Z_ * (.007 * m ** 2.2)[:, None]; e = unit(np.cross(X_, d)); e *= np.sign(e[2]); t_ = np.interp(m, [0, .25, .6, .85, 1], [.92, 1, .74, .42, .05] if not stump else [.92, 1, .96, .85, .55])
        sweep(C, e, X_, sec, hw * t_, .0062 * (1 - .25 * kk) * t_ ** .8, p.TUSK, "tooth", hard=False)
        a = np.linspace(0, TAU, 15); rows = []      # the socket: a lip of skin round the root
        for o, g in ((-.0060, 1.55), (.0000, 1.52), (.0042, 1.34), (.0056, 1.16), (.0046, .98)): rows.append(root + d * (.0095 + o) + e * (hw * g * np.cos(a))[:, None] + X_ * (.0066 * (1 - .3 * kk) * g * np.sin(a))[:, None])
        G = np.stack(rows); face(G, uvs(p.SHELL, .02 + .96 * a[None] / TAU, np.linspace(.02, .98, 5)[:, None]), G - (root + d * .002), "socket")
        z += (.056 - .016 * kk) * rg.uniform(.86, 1.16); i += 1
# ---- pearls in brass cups along the ridge
for j, z in enumerate(np.linspace(.300, 1.060, 7)):
    kk = (z - Z0) / (Z1 - Z0); x = .0150 * (1 - .42 * kk); r = .0098 - .0032 * j / 6
    for s in (1, -1): lathe([(r * 1.45, -.004), (r * 1.50, .0006), (r * 1.25, .0030), (r * .98, .0036), (r * .90, .0010)], p.GOLD, (s * x * .92, 0, z), X_ * s, 16, "cup"); pearl((s * (x * .92 + .0022), 0, z), r * .92, p.LIGHT, 12, X_ * s)
# ---- the root in brass: a socket with straps up the beak
sweep(np.c_[0 * np.arange(7), 0 * np.arange(7), [.118, .124, .136, .160, .186, .194, .198]], Y_, X_, cham(.30, .50), np.array([.0250, .0300, .0340, .0470, .0520, .0520, .0490]), np.array([.0190, .0215, .0225, .0215, .0205, .0205, .0180]), p.GOLD, "socket")
for s in (1, -1):
    for v in (-.034, .034): zz_ = np.linspace(.186, .258, 7); sweep(np.c_[s * (np.interp(zz_, [.186, .258], [.0185, .0118])), v * np.interp(zz_, [.186, .258], [1, .86]), zz_], Y_, X_ * s, cham(.3, .5), .0070 * np.array([1, 1, .82, .74, .9, .72, .08]), .0030, p.GOLD, "strap"); [rivet((s * (np.interp(z, [.186, .258], [.0185, .0118]) + .0026), v * np.interp(z, [.186, .258], [1, .86]), z), (s, 0, 0), .0046, p.GOLD, 8) for z in (.196, .238)]
    lathe([(.0270, -.008), (.0285, .000), (.0275, .006), (.0225, .0095), (.0195, .0060)], p.GOLD, (s * .0215, 0, .158), X_ * s, 22, "boss"); pearl((s * .0265, 0, .158), .0185, p.LIGHT, 18, X_ * s)
    for a in np.linspace(0, TAU, 8, False): rivet((s * .0268, .0252 * math.cos(a), .158 + .0252 * math.sin(a)), (s, 0, 0), .0028, p.GOLD, 6)
# ---- the guard: two fins; rays that swell and fork, skin between them with a hollow edge
for sd in (1, -1):
    n = 8; th = np.linspace(-.62, .86, n); Ln = .112 * np.array([.62, .82, .95, 1.0, 1.0, .94, .82, .60]); org = np.array([0, sd * .030, .152]); rays = []; k = np.linspace(0, 1, 11)
    for i in range(n): d = np.array([0, sd * math.cos(th[i]), math.sin(th[i])]); o = np.array([0, -d[2], d[1]]) * sd; root = org + np.array([0, 0, (i - 3.5) * .0058]); rays.append(root + d * (Ln[i] * k)[:, None] + np.array([0, 0, 1]) * (-.014 * k ** 2 * (1 - th[i]))[:, None] + X_ * (.0050 * np.sin(k * 2.6 + i * 1.9) * k)[:, None])
    for i, C in enumerate(rays):
        T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, X_)); r = .0040 * (1 - .72 * k) * (1 + .12 * np.cos(k * 40)) * (1.15 if i in (0, n - 1) else 1); sweep(C, e, X_, [(math.cos(t), math.sin(t)) for t in np.linspace(0, TAU, 8, False)], r, r * 1.05, p.TUSK, "ray", hard=False)
    for i in range(n - 1):
        m = np.linspace(0, 1, 7)[None]; K = np.linspace(0, 1, 11)[:, None]; sag = 1 - (.16 * np.sin(np.pi * m) + .05 * (rg.random() - .3) * np.sin(3 * np.pi * m)) * K ** 2; A, B = rays[i], rays[i + 1]; at = lambda M, q: np.stack([np.interp(q, k, M[:, j]) for j in range(3)], -1); Kq = K * .965 * sag; G = at(A, Kq) * (1 - m[..., None]) + at(B, Kq) * m[..., None]; pf = .0016 * np.sin(np.pi * m) * (1 - .5 * K)
        for s in (1, -1): F = G + X_ * (s * (pf * .4 + .0010 * (1 - .55 * K)))[..., None]; face(F, uvs(p.WING, (i + .02 + .96 * m) / (n - 1), (.02 + .46 * K) + (.5 if s < 0 else 0)), np.broadcast_to(X_ * s, F.shape), "skin")
join("sawfish_n", "sawfish", "longmeal_soft/glb/sawfish.glb", dict(LEAF=gp.M1, FAN=gp.M2, GOLD=gp.S1, TUSK=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
