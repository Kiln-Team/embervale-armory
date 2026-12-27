"""Blender (headless): the Tuskreaver great axe, made anew: two crescents of carved tusk, sharpened outside, held by plates of black iron with two sheets of hide laid and stitched over them; copper sleeve and
bands, cord, bristles; violet crystal that has grown at a few places. Outline, length, grips, charms as before. -> tuskaxe_n/shape/glb/greataxe.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from more import *  # noqa
from kit3 import shaft
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE)
shaft(-.335, 1.170, .0165, p.HAFT); wound(-.100, .120, .0190, 1.12, p.HIDE, p.GOLD, .0165, .0017, 0, 14); wound(.340, .505, .0190, 1.12, p.HIDE, p.GOLD, .0165, .0017, 0, 14)
for v in (-.108, .128, .332, .514): collar_([(.0170, v - .008), (.0240, v - .005), (.0254, v), (.0240, v + .005), (.0170, v + .008)], p.GOLD, 1.08)
# ---- below: a copper shoe, a short tusk
collar_([(.0175, -.262), (.0245, -.268), (.0258, -.276), (.0238, -.284), (.0238, -.322), (.0262, -.330), (.0262, -.342), (.0215, -.348)], p.GOLD, 1.05); [rivet((sx * .0240, 0, -.303), (sx, 0, 0), .0052, p.GOLD, 10) for sx in (1, -1)]
def horn(H, r0, n=14, place=None, flat=1.0):
    H = curve(H, 16); T = unit(np.gradient(H, axis=0)); e1 = unit(np.cross(T, X_)); e2 = np.cross(T, e1); k = np.linspace(0, 1, len(H)); R = r0 * np.clip(1 - k, 0, 1) ** .60 + .0006; a = np.linspace(0, TAU, n + 1); G = H[:, None] + (e1[:, None] * np.cos(a)[None, :, None] + e2[:, None] * np.sin(a)[None, :, None] * flat) * R[:, None, None]; face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * k[:, None]), G - H[:, None], "horn")
horn([(0, 0, -.340), (0, .004, -.370), (0, .016, -.400), (0, .032, -.424)], .0205)
# ---- the crescents
sec = [(1.0, 0), (.62, .34), (.18, .62), (-.35, .72), (-.80, .50), (-1.0, 0), (-.80, -.50), (-.35, -.72), (.18, -.62), (.62, -.34)]
def bit(sd, R, ln):
    k = np.linspace(0, 1, 45); a = np.radians(-101 + 181 * k); zc = .985 if sd < 0 else .975; H = np.stack([0 * k, sd * (.055 + R * np.cos(a) * (1 + .10 * k)), zc + R * 1.02 * np.sin(a) + .03 * k ** 3], -1); T = unit(np.gradient(H, axis=0)); o = unit(np.cross(T, X_)); o *= np.sign((o * (H - [0, sd * .055, zc])).sum(1).mean())
    r = .0535 * ln * np.clip(1 - k, 0, 1) ** .55 * (1 - .22 * np.exp(-(k / .06) ** 2)) + .0008; grv = 1 - .05 * sum(np.exp(-((k - c) / .010) ** 2) for c in (.17, .235, .52, .585)); P = np.array(sec); P2 = np.concatenate([P, P[:1]]); ln_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P2, axis=0), axis=1))]; ln_ /= ln_[-1]
    G = H[:, None] + o[:, None] * (P2[None, :, :1] * r[:, None, None]) + X_ * (P2[None, :, 1:] * (r * .60 * grv)[:, None, None]); m = H - o * (r * .2)[:, None]
    for h_ in (slice(0, 6), slice(5, 11)): face(G[:, h_], uvs(p.TUSK, (.02 + .96 * ln_[h_])[None], .02 + .96 * k[:, None]), G[:, h_] - m[:, None], "tusk")
    # the web: iron, and two sheets of hide a side
    i0, i1 = 9, 32; J = (H - o * (r * .55)[:, None])[i0:i1]; n = len(J); t = np.linspace(0, 1, n); base = np.stack([0 * t, sd * (.016 + 0 * t), np.linspace(.900, 1.080, n)], -1)
    def at(f, tt, x):
        f, tt = np.broadcast_arrays(np.asarray(f, float), np.asarray(tt, float)); B = np.stack([np.interp(tt, t, base[:, i]) for i in range(3)], -1); Q = np.stack([np.interp(tt, t, J[:, i]) for i in range(3)], -1); O = B + (Q - B) * f[..., None]; O[..., 2] = B[..., 2] + (Q[..., 2] - B[..., 2]) * f ** 2.1; O[..., 0] = x; return O
    f = np.linspace(0, 1.0, 13)[:, None]; tt = np.linspace(0, 1, 23)[None]
    for s in (1, -1):
        F = at(f, tt, s * .0070 * (1 - .15 * f)); face(F, uvs(p.CAST, .02 + .96 * f, .02 + .96 * tt), np.broadcast_to(X_ * s, F.shape), "iron")
        def sheet(fa, fb, ta, tb, x0, th, seed, place, v0):
            q = np.random.default_rng(seed); w = q.normal(0, 1, 9); w2 = q.normal(0, 1, 9); K = np.linspace(0, 1, 9)[:, None]; M = np.linspace(0, 1, 19)[None]; wob = np.interp(M, np.linspace(0, 1, 9), w) * .014; fe = fb + wob; te0, te1 = ta + np.interp(K, np.linspace(0, 1, 9), w2) * .006, tb - np.interp(K, np.linspace(0, 1, 9), w) * .006
            ff = fa + (fe - fa) * K; mm = te0 + (te1 - te0) * M; puff = .0016 * np.sin(np.pi * M) ** .5 * np.sin(np.pi * np.clip(K, 0, 1)) ** .5; P = at(ff, mm, 0); P[..., 0] = s * (x0 + th + puff); L_ = P.copy(); L_[..., 0] = s * x0
            G = np.concatenate([L_[:, :1], P, L_[:, -1:]], 1); face(G, uvs(place, np.concatenate([[[.02]], .05 + .90 * M, [[.98]]], 1), v0 + .48 * (.02 + .96 * K)), np.broadcast_to(X_ * s, G.shape), "hide"); e_ = np.stack([P[-1], L_[-1]]); face(e_, uvs(place, .05 + .90 * M, v0 + .48 * np.array([[.975], [.995]])), np.broadcast_to(o[(i0 + i1) // 2], e_.shape), "hideedge"); return lambda f_, m_: at(fa + (np.interp(m_, M[0], fe[0]) - fa) * f_, np.interp(m_, [0, 1], [ta, tb]), s * (x0 + th + .0004))
        A = sheet(.02, .80, .075, .925, .0062, .0058, 11 + (sd > 0) + 3 * (s > 0), p.FAN, 0.0); B = sheet(.02, .50, .17, .83, .0122, .0052, 21 + (sd > 0) + 3 * (s > 0), p.FAN, .5)
        m = np.linspace(.05, .95, 15); f1 = np.linspace(.18, .93, 9)
        stitches(A(.935, m), X_ * s, 11, .0017, .0085, .35, p.ROPE); [stitches(A(f1, np.full(9, e)), X_ * s, 6, .0017, .0085, .35, p.ROPE) for e in (.055, .945)]; stitches(B(.90, m), X_ * s, 8, .0015, .0070, .35, p.ROPE)
        for m_, f_ in ((.12, .74), (.5, .78), (.88, .74)): c = A(f_ * .985, np.array([m_]))[0]; turned_([(.0098, 0), (.0098, .0018), (.0072, .0046), (.0030, .0058), (0, .0060)], p.GOLD, c, X_ * s, 1, 12)
    for e in (0, 1): E_ = at(np.linspace(0, 1, 13), np.full(13, e), 0.); T_ = unit(np.gradient(E_, axis=0)); sweep(E_, X_, np.cross(T_, X_), cham(.45, .45), .0098, .0062, p.GOLD, "binding", caps=False)
    # bands of copper that hold the tusk to the iron, wrapped right over its back; cord at its root
    def band(x, w, d=.0034):
        i = int(round(x * 44)); c, e, u = H[i], o[i], T[i]; Q = np.array([(.70, .34), (.18, .68), (-.35, .80), (-.95, .58), (-1.30, .32)]); L = [c + e * (y * r[i]) + X_ * (z * r[i] * .60 + d * 0) for y, z in Q]
        for sx in (1, -1): Cb = np.array([(sx * (abs(v[0]) + .0010), v[1], v[2]) for v in L]); T_ = unit(np.gradient(Cb, axis=0)); n_ = np.cross(u, T_); n_ *= np.sign(n_[:, :1]) * sx; sweep(Cb, u, n_, cham(.2, .5), w * ip(np.linspace(0, 1, 5), [0, .3, 1], [.45, 1, 1.15]), d, p.GOLD, "claw"); rivet(Cb[3] + n_[3] * (d - .0004), n_[3], .0052, p.GOLD, 10)
    for x in ((.29, .47, .66) if sd < 0 else (.30, .48, .66)): band(x, .0105 * ln)
    for x in (.055, .075, .095, .115): i = x * 44; c, e, u = (np.array([np.interp(i, np.arange(45), M[:, j]) for j in range(3)]) for M in (H, o, T)); rr = np.interp(i, np.arange(45), r); q = np.linspace(0, TAU, 19); rope(c - e * rr * .05 + e * ((rr * 1.02 + .003) * np.cos(q))[:, None] + X_ * ((rr * .46 + .003) * np.sin(q))[:, None], .0040, 8, p.ROPE, close=True)
    return H, o, r
A_, B_ = bit(-1, .262, 1.0), bit(1, .205, .84)
# ---- the sleeve on the shaft with its langets, bands, cord above and below, the spike
sweep(np.c_[0 * np.arange(6), 0 * np.arange(6), [.885, .893, .905, 1.075, 1.087, 1.095]], X_, Y_, cham(.42, .42), np.array([.0215, .0250, .0265, .0265, .0250, .0215]), np.array([.0240, .0280, .0300, .0300, .0280, .0240]), p.IRON, "sleeve")
for v in (.905, .990, 1.075): sweep(np.c_[0 * np.arange(4), 0 * np.arange(4), [v - .010, v - .007, v + .007, v + .010]], X_, Y_, cham(.42, .42), np.array([.0268, .0300, .0300, .0268]), np.array([.0302, .0335, .0335, .0302]), p.GOLD, "band"); [rivet((sx * .0298, 0, v), (sx, 0, 0), .0060, p.GOLD, 10) for sx in (1, -1)]
for sx in (1, -1): zz = np.linspace(.900, .775, 9); sweep(np.c_[0 * zz + sx * .0205, 0 * zz, zz], Y_, X_ * sx, cham(.3, .5), .0100 * ip(zz, [.775, .79, .82, .90], [.1, .75, .8, 1]), .0032, p.IRON, "langet"); [rivet((sx * .0232, 0, v), (sx, 0, 0), .0046, p.GOLD, 8) for v in (.805, .872)]
coil(.822, 5, .0205, .0036, .0085, flat=1.1); collar_([(.0175, .742), (.0265, .748), (.0280, .756), (.0255, .764), (.0255, .775), (.0190, .784)], p.GOLD, 1.12); coil(1.100, 3.5, .0180, .0036, .0085, flat=1.1)
collar_([(.0180, 1.132), (.0270, 1.138), (.0284, 1.146), (.0262, 1.154), (.0262, 1.168), (.0285, 1.176), (.0270, 1.184), (.0200, 1.188)], p.GOLD, 1.1); horn([(0, 0, 1.176), (0, -.012, 1.215), (0, -.024, 1.260), (0, -.020, 1.300)], .0225)
bristles(lambda a: np.array([.0215 * math.cos(a), .0240 * math.sin(a), .748]), lambda a: np.array([math.cos(a), math.sin(a), 0]), -Z_, 40, .085, .0030, 5, p.CLOTH)
# ---- crystal: on the big tusk's belly, where the tusks meet, by the spike; a small one on the back bit
(H, o, r), (H2, o2, r2) = A_, B_
for i, x, sz, m in ((16, .1, .062, 7), (35, .0, .034, 5)): [cluster(H[i] - o[i] * r[i] * .35 + X_ * sx * r[i] * .32, X_ * sx * 1.0 - o[i] * .55 + T_ * .5, sz * (1 if sx > 0 else .85), m, 5 + i + (sx > 0), flat=X_ * 0) for sx, T_ in ((1, unit(H[i + 1] - H[i])), (-1, -unit(H[i + 1] - H[i])))]
for sx in (1, -1): cluster(H[2] + X_ * sx * .024 + Z_ * .010 - Y_ * .012, X_ * sx + Z_ * .5 - Y_ * .5, .066, 7, 40 + sx); cluster(H2[14] - o2[14] * r2[14] * .35 + X_ * sx * r2[14] * .32, X_ * sx - o2[14] * .5, .046, 6, 50 + sx)
cluster((.010, .012, 1.190), (.5, .7, .8), .046, 6, 61); cluster((-.010, .010, 1.190), (-.7, .5, .7), .028, 4, 62)
join("tuskaxe_n", "greataxe", "twintusk_soft/glb/greataxe.glb", dict(CLOTH=gp.M2, GOLD=gp.S1, TUSK=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
