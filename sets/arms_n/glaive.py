"""Blender (headless): the Bonepicker's glaive, made anew: a blade forged in layers, its belly ground bright, embers in a channel; seven feathers of steel lie over one another along its back, hooks of bone
tied between them; a vulture's skull, feathers, wound grips. Outline, length, grip and charms as before. -> glaive_n/shape/glb/glaive.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from birds import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE)
n = 64; k = np.linspace(0, 1, n) ** .97; z = .800 + .720 * k; ed = -.046 - .172 * np.sin(np.pi * np.clip(k * .80 + .06, 0, 1)) + .010 * k + .262 * k ** 3.2; bk = .036 - .024 * np.sin(k * 3.0) + .150 * k ** 2.6; ed = np.minimum(ed, bk - .001); ed = np.minimum(ed + ip(k, [0, .040, .066, .125], [.034, .030, -.014, 0]), bk - .001)
for c, d, w in ((.30, .0040, .010), (.52, .0055, .011), (.71, .0030, .008)): ed = ed + d * np.exp(-((k - c) / w) ** 2)
E = np.stack([0 * k, ed, z], -1); B = np.stack([0 * k, bk, z + .035 * k], -1); tp = ip(k, [0, .55, .90, 1], [1.10, 1, .72, .08]); on = sm(k, .085, .105) * (1 - sm(k, .80, .83)); blade(E, B, tp, ip(k, [0, .5, .85, 1], [.34, .32, .40, .55]), .60, on, 1)
P0 = lambda kk, a: np.array([np.interp(kk, k, (E + (B - E) * a)[:, i]) for i in range(3)])
for x in (1, -1):                                                    # clasps over the channel; the steel feathers, the lowest on top
    for kk in (.27, .46, .65): c0, c1 = P0(kk, .555), P0(kk, .645); q = np.linspace(-1.5, 1.5, 7)[:, None]; C = (c0 + c1) / 2 + (c1 - c0) / 2 * q; C[:, 0] = x * float(np.interp(kk, k, tp)) * .0066 * np.array([.95, 1.05, 1.22, 1.26, 1.22, 1.05, .95]); sweep(C, Z_, X_ * x, cham(.35, .5), .0050, .0015, p.BRONZE, "clasp"); [rivet(C[j] + X_ * x * .0010, (x, 0, 0), .0030, p.BRONZE, 8) for j in (1, 5)]
    N = 8
    for i in range(N):
        k0 = .015 + .098 * i; L = .245 - .010 * i; f = lambda t: P0(min(k0 + L * t, 1), .74 + .055 * math.sin(i * 2.3) * 0 + (.30 + .010 * i) * t ** 1.5 * (1 if k0 + L * t < .97 else .9)); lay_ = lambda t: x * (float(np.interp(min(k0 + L * t, 1), k, tp)) * .0068 + .0019 + .0002 * (N - i)); C = np.array([f(t) + X_ * lay_(t) for t in (0, .25, .5, .75, 1)]); w = .0205 * (1 - .055 * i); C2 = quill(C, x, w, .0030, p.SHELL if i % 2 else p.IRON, .0034, 2, 7 * i + (x > 0)); [rivet(C2[j] + X_ * x * .0026, (x, 0, 0), .0036, p.GOLD, 9) for j in (1, 3)]
for i, kk in enumerate((.235, .43, .615)): b = P0(kk, .93); s_ = 1 - .11 * i; horn(b + np.array([[0, -.012, -.010], [0, .012, .000], [0, .040, .012], [0, .062, .036], [0, .070, .066]]) * s_, .0165 * s_, rope_=2)
# ---- the vulture's skull that holds it
def skull(c, L):
    m, sg = 40, 24; q = np.linspace(0, 1, m); a = np.linspace(0, TAU, sg + 1); y = -.045 * L / .16 + L * 1.02 * q; dz = L * ip(q, [0, .25, .5, .7, .85, .95, 1], [0, .015, -.02, -.035, -.075, -.175, -.265]); W = L * ip(q, [0, .04, .14, .28, .42, .52, .70, .88, 1], [.02, .13, .205, .220, .165, .105, .080, .055, .006]); U_ = L * ip(q, [0, .04, .14, .28, .42, .52, .70, .85, .95, 1], [.02, .12, .19, .215, .175, .135, .125, .105, .06, .006]); D_ = L * ip(q, [0, .04, .14, .28, .42, .52, .70, .88, 1], [.02, .11, .165, .160, .115, .080, .065, .050, .006])
    for A_ in (W, U_, D_, dz):
        for _ in range(2): A_[1:-1] = .5 * A_[1:-1] + .25 * (A_[:-2] + A_[2:])
    ca, sa = np.cos(a), np.sin(a); G = np.stack([W[:, None] * np.sign(ca) * np.abs(ca) ** .9, np.repeat(y[:, None], sg + 1, 1), dz[:, None] + np.where(sa > 0, U_[:, None], D_[:, None]) * sa], -1); mid = np.stack([0 * y, y, dz], -1)
    def sink(qc, zc, rq, rz, dep, lip): r = np.sqrt(((q[:, None] - qc) / rq) ** 2 + ((G[..., 2] - dz[:, None]) / L - zc) ** 2 / rz ** 2); f = np.clip(1.25 - r, 0, 1); f = f * f * (3 - 2 * f); ridge = np.exp(-((r - 1.18) / .22) ** 2); G[..., 0] += np.sign(G[..., 0]) * (-dep * f + lip * ridge) * (np.abs(ca) > .15)
    sink(.335, .055, .078, .080, .105 * L, .010 * L); sink(.590, .040, .050, .026, .055 * L, .006 * L); G = G + np.asarray(c); face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * q[:, None]), G - (mid + c)[:, None], "skull")
    e = lambda qq, zz: np.array([np.interp(qq, q, W), np.interp(qq, q, y), np.interp(qq, q, dz) + zz * L])
    for x in (1, -1):
        s = e(.335, .055) * [x, 1, 1] + c; lathe([(.066 * L, 0), (.050 * L, .016 * L), (0, .022 * L)], p.DARK, s - X_ * x * .098 * L, (x, 0, 0), 14, "socket"); lathe([(.026 * L, 0), (.018 * L, .014 * L), (0, .020 * L)], p.LIGHT, s - X_ * x * .082 * L, (x, 0, 0), 10, "eye"); s = e(.590, .040) * [x, 1, 1] + c; lathe([(.030 * L, 0), (0, .006 * L)], p.DARK, s - X_ * x * .050 * L, (x, 0, 0), 10, "nostril")
        t = np.linspace(0, 1, 9); C = np.stack([x * L * ip(t, [0, .5, 1], [.150, .200, .110]), c[1] + L * (-.10 + .36 * t), c[2] + L * (.118 + .040 * np.sin(t * 2.6))], -1); T = unit(np.gradient(C, axis=0)); sweep(C, unit(np.cross(T, Z_)), Z_, RND, .020 * L * np.sin(np.pi * np.clip(.12 + .8 * t, 0, 1)), .016 * L * np.sin(np.pi * np.clip(.12 + .8 * t, 0, 1)), p.TUSK, "brow", hard=False)
    # the lower jaw, a little open
    t = np.linspace(0, 1, 17); ya = c[1] + L * (.06 + .58 * t); zc = c[2] + L * (-.128 - .062 * t + .030 * t ** 3); w = L * ip(t, [0, .25, .7, 1], [.130, .115, .055, .010]); [sweep(np.stack([x * w, ya, zc], -1), X_, Z_, cham(.4, .4), L * .014 * (1.1 - .3 * t), L * .026 * ip(t, [0, .2, .8, 1], [1.2, 1.1, .8, .5]), p.TUSK, "jaw", hard=False) for x in (1, -1)]
skull(np.array([0, .004, .786]), .158)
# ---- under the skull: bolster, langets, a skirt of feathers in two rounds
sway = lambda z: .006 * np.sin(np.asarray(z) * 3.1); at_ = lambda z: np.array([0, float(sway(z)), z]); q = np.linspace(-.36, .775, 60); a = np.linspace(0, TAU, 17); rr = .0160 + .0010 * np.sin(q * 17) + .0006 * np.sin(q * 43); G = np.stack([np.outer(rr, np.cos(a)), sway(q)[:, None] + np.outer(rr, np.sin(a)), np.repeat(q[:, None], 17, 1)], -1); face(G, uvs(p.HAFT, .02 + .96 * a[None] / TAU, .02 + .96 * np.linspace(0, 1, 60)[:, None]), G - np.stack([0 * q, sway(q), q], -1)[:, None], "pole")
collar([(.0170, .640), (.0212, .643), (.0225, .649), (.0212, .655), (.0190, .659), (.0190, .688), (.0230, .692), (.0285, .702), (.0300, .709), (.0285, .716), (.0245, .721), (.0245, .733), (.0295, .739), (.0312, .746), (.0300, .752), (.0180, .762)], (0, .010, 0) if 0 else (0, float(sway(.70)), 0))
for r_, m, z0, L, w, le, sd in ((.0205, 11, .688, .118, .0125, .20, 1), (.0225, 11, .684, .086, .0110, .34, 40)):
    for i in range(m): A = TAU * (i + .5 * (sd > 1)) / m; d = np.array([math.cos(A), math.sin(A), 0]); plume(at_(z0) + d * r_, -Z_ + d * le, d, L * (1 + .10 * math.sin(i * 2.7)), w, p.WING if (i + (sd > 1)) % 3 else p.FAN, sd + i, .35)
rope(np.array([at_(.681) + [.0245 * math.cos(x), .0245 * math.sin(x), .0045 * math.sin(3 * x) * 0 + .004 * x / TAU - .002] for x in np.linspace(0, TAU * 2, 41)]) , .0026, 7, p.ROPE)
# ---- grips, rings of bone, the foot
for a_, b_ in ((-.11, .12), (.34, .52)):
    wound(a_, b_, .0190, 1.10, p.HIDE, p.BRONZE, .0165, .0019, .006, 14)
    for e, s in ((a_, -1), (b_, 1)): collar([(.0180, -.0095), (.0235, -.0080), (.0250, -.0040), (.0250, .0040), (.0235, .0080), (.0180, .0095)], at_(e + s * .002), 1.08)
for zc in (-.152, -.176, .164, .572): collar([(.0165, -.0070), (.0212, -.0062), (.0238, -.0030), (.0232, .0032), (.0205, .0064), (.0165, .0070)], at_(zc), 1., 16, p.TUSK)
collar([(.0165, -.330), (.0205, -.334), (.0205, -.341), (.0180, -.345), (.0225, -.354), (.0252, -.366), (.0252, -.376), (.0212, -.386), (.0165, -.391)][::-1], (0, float(sway(-.36)), 0)); y0 = float(sway(-.38)); horn(np.array([[0, y0, -.372], [0, y0 + .001, -.400], [0, y0 + .008, -.440], [0, y0 + .022, -.474], [0, y0 + .036, -.492]]), .0195, rope_=0)
join("glaive_n", "glaive", "carrion_soft/glb/glaive.glb", dict(WING=gp.M1, FAN=gp.M2, GOLD=gp.S1, TUSK=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
