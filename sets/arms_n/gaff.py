"""Blender (headless): the Lanternjaw's gaff, made anew: a hook forged in one piece, dark and hammered, its inner side ground sharp, a welded barb; lights of the deep in bronze cups, fish spines
lashed on along the back, a fin at the ferrule; a lantern and a scaled lure swing at the foot. Line, size, grip and hanging points as before. -> gaff_n/shape/glb/gaff.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wild import *  # noqa
from swing import hung, done_
import soft
begin_(); hung("gaff_n", "gaff"); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE)
n = 60; q = np.linspace(0, 1, n); th = np.pi * 1.30 * np.clip((q - .56) / .44, 0, 1); Zs = np.where(q < .56, .150 + .445 * q / .56, .595 + .095 * np.sin(th)); Ys = np.where(q < .56, -.030 * np.sin(q / .56 * np.pi), .095 - .095 * np.cos(th)); C = np.stack([0 * q, Ys, Zs], -1)
for _ in range(3): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:])
T = unit(np.gradient(C, axis=0)); N = np.cross(T, X_); w = ip(q, [0, .10, .45, .60, .80, .95, 1], [.022, .030, .040, .036, .026, .012, .001]); sh = ip(q, [0, .5, .7, 1], [.010, .012, .004, 0]); wn = w - .010 * np.clip(1 - np.abs(q - .02) / .06, 0, 1)
for c_, d in ((.21, .0030), (.36, .0042), (.47, .0026)): wn = wn - d * np.exp(-((q - c_) / .010) ** 2)
E, B = C + N * (wn - sh)[:, None], C - N * (w + sh)[:, None]; tp = ip(q, [0, .08, .6, .92, 1], [1.45, 1.25, 1.1, .75, .10]); blade(E, B, tp, ip(q, [0, .06, .5, 1], [.12, .28, .32, .5]), .60, 0 * q, 9, .0074, .03)
at = lambda k, a: np.array([np.interp(k, q, (E + (B - E) * a)[:, i]) for i in range(3)]); vec = lambda k, M: unit(np.array([np.interp(k, q, M[:, i]) for i in range(3)])); tk = lambda k: float(np.interp(k, q, tp)) * .0074
b, t, m = C[int(.93 * n)], T[int(.93 * n)], N[int(.93 * n)]; i0 = np.interp(.93, q, w); s0 = b - m * i0 * .4; horn(np.array([s0, s0 - m * i0 * .9 - t * .006, s0 - m * i0 * 1.6 - t * .020, s0 - m * i0 * 2.0 - t * .038]), .0074, rope_=0, seg=8, place=p.STEEL)      # the barb
for i, k in enumerate((.155, .235, .315, .395, .475)):               # spines of a fish, each lashed to the back
    o, t = -vec(k, N), vec(k, T); b = at(k, .97); L = .037 + .004 * (i % 2); horn(np.array([b - o * .004 - t * .002, b + o * L * .35 - t * .001, b + o * L * .72 - t * L * .14, b + o * L - t * L * .42]), .0078, rope_=1, seg=9)
for k in (.12, .20, .28, .36, .44, .52):
    for x in (1, -1): c = at(k, .60) + X_ * x * tk(k) * .92; turned_([(.0104, -.001), (.0112, .0012), (.0096, .0032), (.0074, .0030)], p.BRONZE, c, (x, 0, 0), seg=12); lathe([(.0078 * math.cos(v), .0052 * math.sin(v) + .0014) for v in np.linspace(0, np.pi / 2, 5)], p.LIGHT, c, (x, 0, 0), 11, "light")
# ---- ferrule, fin, grip, foot
collar([(.0150, .1000), (.0215, .1020), (.0250, .1060), (.0250, .1110), (.0225, .1140), (.0225, .1200), (.0262, .1240), (.0275, .1310), (.0262, .1380), (.0225, .1420), (.0225, .1480), (.0245, .1510), (.0225, .1555), (.0120, .1600)], place=p.BRONZE, seg=22); a = np.linspace(0, TAU * 3, 49); rope(np.stack([.0232 * np.cos(a), .0232 * np.sin(a), .1135 + .0034 * a / TAU], -1), .0020, 6, p.ROPE)
k = np.linspace(0, 1, 13); rays = [];
for i, g in enumerate(np.linspace(-1.05, -.15, 5)): L = .098 * (.72 + .28 * math.sin(i * .9 + .4)); d = np.array([0, math.cos(g), math.sin(g)]); rays.append(np.array([0, .0225, .118 + .008 * i]) + d * (L * k)[:, None] - Z_ * (.020 * k ** 2)[:, None])
for i in range(4):
    R0, R1 = rays[i], rays[i + 1]; u = np.linspace(0, 1, 5); G = np.stack([R0 + (R1 - R0) * v for v in u]); cut = 1 - .30 * np.sin(np.pi * u); G = np.stack([np.stack([np.interp(k * c_, k, G[j][:, a_]) for a_ in range(3)], -1) for j, c_ in enumerate(cut)]); G[..., 0] += (.0035 * np.sin(np.pi * u))[:, None] * k[None] * (-1) ** i
    for x in (1, -1): face(G + X_ * x * .0005, uvs(p.WING, ((i + u) / 4 * .94 + .03)[:, None], .02 + .96 * k[None]), X_ * x + 0 * G, "fin")
for R in rays: T1 = unit(np.gradient(R, axis=0)); sweep(R, X_, np.cross(T1, X_), [(1, 0), (0, 1), (-1, 0), (0, -1)], .0026 * (1.15 - k), .0026 * (1.15 - k), p.TUSK, "ray", hard=False)
wound(-.112, .100, .0158, 1.15, p.HIDE, p.BRONZE, .0180, .0017, 0, 13); collar([(.0145, -.1120), (.0205, -.1135), (.0245, -.1185), (.0262, -.1260), (.0255, -.1340), (.0215, -.1420), (.0170, -.1470), (.0185, -.1500), (.0170, -.1530), (.0120, -.1540)][::-1], place=p.BRONZE, seg=20); c = np.array([0, 0, -.1600]); lathe([(max(.0150 * math.cos(v), 0), .0150 * math.sin(v)) for v in np.linspace(-np.pi / 2, .9, 9)], p.LIGHT, c, Z_, 14, "light")
for i in range(4): A = TAU * i / 4 + .4; o = np.array([math.cos(A), math.sin(A), 0]); v = np.linspace(.75, -1.25, 7); L = c + o * (.0158 * np.cos(v))[:, None] + Z_ * (.0158 * np.sin(v))[:, None]; T1 = unit(np.gradient(L, axis=0)); s = np.cross(Z_, o); sweep(L, s + 0 * L, np.cross(T1, s), cham(.45, .45), .0024 * ip(np.arange(7), [0, 4, 6], [1.2, .9, .2]), .0014, p.BRONZE, "claw", hard=False)
# ---- what swings: a small lantern on a cord, a lure of scales
P1 = np.array([.021214596927165985, .023159684613347054, -.14]); D1 = np.array([.025260100640978896, .02757610445657766, -.23982048514430876]); P2 = np.array([-.021566249430179596, .022763021290302277, -.14]); D2 = np.array([-.027745032847158804, .029284683501056716, -.2897307274274151])
for P_ in (P1, P2): o = unit(P_ * [1, 1, 0]); A = np.linspace(0, TAU, 11); tube(P_ - o * .0035 + np.outer(.0055 * np.cos(A), o) + np.outer(.0055 * np.sin(A), Z_), .0014, p.BRONZE, "eye", 5, 6)
def lamp(P):
    d = unit(P[-1] - P[0]); e = P[-1]; rope(np.array([P[0] - d * .002, P[1], P[2], e - d * .012]), .0016, 6, p.ROPE); lathe([(max(.0105 * math.cos(v), 0), .0105 * math.sin(v)) for v in np.linspace(-np.pi / 2, np.pi / 2, 8)], p.LIGHT, e, d, 12, "light"); turned_([(.0030, -.0165), (.0070, -.0135), (.0100, -.0085), (.0110, -.0060), (.0095, -.0050)], p.BRONZE, e, d, seg=12); s = unit(np.cross(d, X_)); f = np.cross(d, s)
    for i in range(4): A = TAU * i / 4; o = s * math.cos(A) + f * math.sin(A); v = np.linspace(-.6, 1.5, 7); L = e + o * (.0116 * np.cos(v))[:, None] + d * (.0118 * np.sin(v))[:, None]; T1 = unit(np.gradient(L, axis=0)); t_ = np.cross(d, o); sweep(L, t_ + 0 * L, np.cross(T1, t_), [(1, 0), (0, 1), (-1, 0), (0, -1)], np.full(7, .0013), np.full(7, .0011), p.BRONZE, "rib", caps=False, hard=False)
def lure(P):
    d = unit(P[-1] - P[0]); f = unit(np.cross(d, Y_)); s = np.cross(f, d); L = np.linalg.norm(P[-1] - P[0]); rope(np.array([P[0] - d * .002, P[0] + d * L * .16, P[0] + d * L * .30]), .0016, 6, p.ROPE); turned_([(.0025, .0), (.0052, .003), (.0052, .008), (.0040, .011)], p.BRONZE, P[0] + d * L * .28, d, seg=10); t = np.linspace(0, 1, 13); C_ = P[0] + d * (L * (.32 + .68 * t))[:, None]; W = .0135 * ip(t, [0, .15, .45, .72, .80, 1], [.35, .85, 1, .42, .40, 1.05]); x = np.linspace(-1, 1, 5)
    for y in (1, -1): Q = C_[:, None] + s * (W[:, None] * x)[..., None] + f * (y * (.0032 * (1 - x ** 2)[None] * ip(t, [0, .5, .8, 1], [.8, 1, .4, .15])[:, None] + .0004))[..., None] + d * (.012 * np.abs(x)[None] * np.clip((t - .8) / .2, 0, 1)[:, None])[..., None]; face(Q, uvs(p.WING, (.5 + .47 * x)[None], .02 + .96 * t[:, None]), f * y + 0 * Q, "lure"); lathe([(.0030, 0), (.0022, .0014), (0, .0018)], p.LIGHT, C_[2] + f * y * .0030, f * y, 8, "eye")
soft.swing(P1, unit(D1 - P1), np.linalg.norm(D1 - P1), 4, lamp, {"damping": 0.22, "dragCoefficient": 0.12}, 1); soft.swing(P2, unit(D2 - P2), np.linalg.norm(D2 - P2), 5, lure, {"damping": 0.4, "dragCoefficient": 0.45}, 1)
done_("gaff_n", "gaff")
