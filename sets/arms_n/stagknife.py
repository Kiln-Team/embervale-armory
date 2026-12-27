"""Blender (headless): the Silverhart's knife, made anew beside its bow: a leaf of steel ground to two edges, its veins in silver, moonlight in its midrib, leaves at its foot; a guard and a grip of antler.
Size and grip as before. -> stagknife_n/shape/glb/knife.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE)
n = 34; k = np.linspace(0, 1, n); z = .120 + .300 * k; hw = ip(z, [.120, .150, .20, .23, .26, .29, .32, .35, .38, .405, .420], [.018, .0235, .029, .0312, .0335, .0335, .0318, .0270, .0190, .0090, .0004]); yc = -.0062 + .0045 * k + .0022 * np.sin(k * 5); t = .0070 * ip(k, [0, .7, .93, 1], [1.05, .90, .60, .12]); V_ = .02 + .96 * k
at = lambda a, h: np.stack([0 * k + h, yc + hw * a, z], -1)
bev = .70 - .03 * np.sin(k * 19); rib = .0042 * ip(k, [0, .8, 1], [1.15, .6, .3]) / np.maximum(hw, .004) * ip(k, [0, .86, .96, 1], [1, 1, .10, 0])
for s in (1, -1):
    for g in (1, -1):
        G = np.stack([at(g * a, 0) + X_ * (s * h)[:, None] for a, h in ((1 + 0 * k, 0 * k + .0002), (.975 + 0 * k, t * .10 + .0002), ((1 + bev) / 2, t * .34), (bev + .012, t * .60), (bev, t * .62))]); face(G, uvs(p.STEEL, V_[None], np.array([.02, .10, .55, .94, .98])[:, None]), X_ * s + 0 * G, "ground")
        Q = np.stack([at(g * a, 0) + X_ * (s * h)[:, None] for a, h in ((bev, t * .62), (bev - .02, t * .56), ((bev + rib) / 2, t * .56), (rib + .06, t * .62), (rib, t * .74))]); v_ = np.linspace(.02, .47, 5) if g > 0 else np.linspace(.98, .53, 5); face(Q, uvs(p.CAST, V_[None], v_[:, None]), X_ * s + 0 * Q, "body")
    Q = np.stack([at(g * rib, 0) + X_ * (s * t * q)[:, None] for g, q in ((-1, .74), (0, .80), (1, .74))]); face(Q, uvs(p.CAST, V_[None], np.array([.47, .50, .53])[:, None]), X_ * s + 0 * Q, "floor")
    j = np.arange(1, n - 2); C = at(0, 0)[j] + X_ * (s * t[j] * .74)[:, None]; sweep(C, Y_, X_ * s + 0 * C, cham(.45, .5), (rib * hw)[j] * .95 * ip(k[j], [0, .80, 1], [1, 1, .15]), np.full(len(j), .0016), p.LIGHT, "midrib")
    for g in (1, -1):
        C = at(g * rib * ip(k, [0, .82, .96, 1], [1, 1, .35, .2]), 0)[:-2] + X_ * (s * t[:-2] * .74)[:, None]; T = unit(np.gradient(C, axis=0)); sweep(C, np.cross(X_, T), X_ * s + 0 * C, cham(.5, .5), .0014 * ip(k[:-2], [0, 1], [1.2, .6]), .0019 * ip(k[:-2], [0, 1], [1.1, .5]), p.GOLD, "rail")
        for i in range(6):                                           # veins, as a leaf has them: they leave the rib low and bend up along the edge
            q0 = .20 + .105 * i; f = np.linspace(0, 1, 10); q = q0 + .125 * f ** 1.25 * (1 - .05 * i); aa = np.interp(q0, k, rib) + (np.interp(q, k, bev) - .02 - np.interp(q0, k, rib)) * f ** .85; I = lambda M: np.interp(q, k, M); P = np.stack([s * (I(t) * .575 + .0002), I(yc) + g * I(hw) * aa, I(z)], -1); T = unit(np.gradient(P, axis=0)); sweep(P, np.cross(X_, T), X_ * s + 0 * P, cham(.4, .45), .0013 * (1.25 - f * .85), .0012 * (1.2 - f * .7), p.GOLD, "vein")
A = np.stack([at(1, 0)[0], at(.7, t[0] * .6)[0], at(0, t[0] * .74)[0], at(-.7, t[0] * .6)[0], at(-1, 0)[0]]); F = np.stack([A, A * [-1, 1, 1]]); face(off(F), uvs(p.CAST, np.linspace(.02, .98, 5)[None], np.array([[.02], [.05]])), -Z_ + 0 * F, "end")
for s in (1, -1):                                                    # leaves at the foot of the blade
    for g, L, w_ in ((0, .074, .0125), (1, .058, .0105), (-1, .058, .0105)): a_ = g * .50; d = np.array([0, math.sin(a_), math.cos(a_)]); quill(np.array([np.array([s * (.0118 - .0042 * f + .0045 * math.sin(f * 2.6)), -.005 + g * .007, .098]) + d * L * f for f in (0, .25, .5, .75, 1)]), s, w_, .0017, p.SHELL, .0, 0, g + 2)
# ---- the guard: two antlers from one burr, two tines each
for g in (1, -1):
    C = curve(np.array([(0, g * .006, .086), (0, g * .030, .086), (0, g * .050, .096), (0, g * .0610, .115), (0, g * .0650, .136), (0, g * .0665, .152)]), 18); m = np.linspace(0, 1, 18); antler(C, .0095 * ip(m, [0, .25, .7, .92, 1], [1.10, .92, .62, .28, .03]) + .0002, .05, 1.0, 13, g + 2)
    for j, L, d in ((6, .036, (.10, .12 * g, 1)), (10, .026, (-.35, .75 * g, .62))): c = C[j]; d = unit(np.array(d, float)); f = np.linspace(-.05, 1, 10)[:, None]; Q = c + d * L * f + np.array([0, .10 * g if j == 6 else 0, .25]) * L * np.maximum(f, 0) ** 2; antler(Q, .0056 * ip(np.linspace(0, 1, 10), [0, .15, .6, .9, 1], [1.1, .9, .55, .2, .03]) + .0002, .35, 1.0, 9, j, X_ if j == 6 else Z_)
collar([(.0120, .0700), (.0165, .0712), (.0185, .0760), (.0185, .0935), (.0170, .0990), (.0135, .1010), (.0040, .1020)], (0, -.002, 0), 1.18, 20, p.GOLD)
def burr(z0, R, r, el, lob): a = np.linspace(0, TAU, 31); o = np.stack([np.cos(a), np.sin(a) * el, 0 * a], -1); r_ = r * (1 + .30 * np.sin(a * lob) + .15 * np.sin(a * 7 + 1)); r_[-1] = r_[0]; sweep(o * R + Z_ * (z0 + .0014 * np.sin(a * 7))[:, None], Z_ + 0 * o, unit(o), RND, r_ * .85, r_, p.TUSK, "burr", caps=False, hard=False)
burr(.0650, .0150, .0050, 1.12, 11); burr(-.0790, .0165, .0052, 1.10, 9)
zz = np.linspace(-.100, .074, 26); C = np.stack([0 * zz, .0022 * np.sin((zz + .02) * 34) - .001, zz], -1); antler(C, .0142 * (1 + .16 * np.exp(-((zz + .085) / .018) ** 2) + .05 * np.sin(zz * 70)) * ip(zz, [-.100, -.094, -.086, .08], [.45, .85, 1, 1]), .0, .62, 16, 1)
for z0 in (-.052, .044): collar([(.0138, z0 - .0075), (.0162, z0 - .0065), (.0170, z0 - .0030), (.0156, z0), (.0170, z0 + .0030), (.0162, z0 + .0065), (.0138, z0 + .0075)], (0, float(.0022 * np.sin((z0 + .02) * 34) - .001), 0), 1.06, 18, p.GOLD)
collar([(.0020, -.1065), (.0062, -.1050), (.0088, -.1010), (.0080, -.0960)], (0, -.001, 0), 1., 12, p.GOLD); crystal(np.array([0, -.001, -.1040]), -Z_, .0235, .0056, 7, False, p.LIGHT)
save(os.path.join(SETS, "stagknife_n", "shape"), "knife")
