"""Blender (headless): the Glasswing's darner, second look: a dragonfly for a knife. Its tail is the blade: seven lacquer plates that lie one over the next, each with a gold lip and a lit pane,
over a dark blade with a pale ground edge, stepped at every joint; gold legs clasp the root, the wings are the guard, the head with its two faceted eyes the pommel. darner.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
OUT = sys.argv[-1]; p = begin(OUT, "knife"); exec(borrow("glasswing", "glass", "dome")); DARK = (p.M1[0] + .56 * .36, p.M1[1], p.M1[0] + .56 * .78, p.M1[3])
n = 176; k = np.linspace(0, 1, n); z = .090 + .350 * k; mid = -.0040 * np.sin(k * 3) - .0045 * np.sin(k * np.pi) ** 2; keys = [0, .08, .30, .55, .78, .90, .96, 1]
we, wb = ip(k, keys, [.0150, .0190, .0215, .0220, .0195, .0135, .0070, .0004]), ip(k, keys, [.0130, .0150, .0150, .0135, .0110, .0075, .0040, .0004])
for _ in range(14): we[1:-1] = .5 * we[1:-1] + .25 * (we[:-2] + we[2:]); wb[1:-1] = .5 * wb[1:-1] + .25 * (wb[:-2] + wb[2:])
line_ = lambda y: np.stack([0 * k, y, z], -1); E_, B_ = line_(mid - we), line_(mid + wb); J = np.array([.030, .175, .315, .445, .565, .675, .775, .870]); tp = ip(k, [0, .55, .88, 1], [1.05, .92, .62, .10])      # the tail's joints
E2 = outline(E_, B_, k, [(a, b, .0034) for a, b in zip(J[:-1], J[1:])], back=False); B2 = outline(E_, B_, k, [(a, b, .0040) for a, b in zip(J[:-1], J[1:])])
forge(E_, B_, [[(0, .0003, .0003), (.12, .0024, .0024), (.27, .0050, .0050)], [(.27, .0050, .0050), (.55, .0060, .0060), (.86, .0052, .0052)], [(.86, .0052, .0052), (1, .0026, .0026)]], p.M1, tp, E2=E2, B2=B2)
on = lambda kk, a: np.stack([ip(kk, k, E_[:, i]) * (1 - a) + ip(kk, k, B_[:, i]) * a for i in range(3)], -1)
for x in (1, -1):
    for j, (a, b) in enumerate(zip(J[:-1], J[1:])):                 # one plate: arched, thicker towards the tip, its lip bowed over the next one
        q = np.linspace(0, 1, 11)[:, None]; v = np.linspace(-1, 1, 15)[None]; w = .285 * (1 - .10 * (1 - q) ** 2); kk = (a - .004) + (b - a + .012 + .020 * (1 - v ** 2)) * q; A_ = .560 + w * v; h = (.0052 + .0026 * q ** 1.3 + .0030 * np.sqrt(np.clip(1 - v ** 2, 0, 1))) * ip(kk, k, tp)
        P = grid_(on(kk, A_) + X_ * (x * h)[..., None]); skirt = P[-1] - X_ * x * .0030; low = np.stack([P[:, 0], P[:, 0] - X_ * x * .0030]), np.stack([P[:, -1], P[:, -1] - X_ * x * .0030]); U = np.stack([np.broadcast_to(A_, h.shape), np.broadcast_to(.06 + .88 * kk, h.shape)], -1); uv = lambda r: np.stack([np.stack([np.array(put(p.M1, float(c[0]), float(np.clip(c[1], 0, 1)))) for c in row]) for row in r])
        face(P, uv(U), np.broadcast_to(X_ * x, P.shape), "plate"); G = np.stack([P[-1], skirt]) + 1.3e-6; face(G, uv(np.stack([U[-1], U[-1]])), np.broadcast_to(Z_, G.shape), "plate")
        for sg, s in zip((-1, 1), low): s = s + 1.3e-6; face(s, uv(np.stack([U[:, 0 if sg < 0 else -1]] * 2)), np.broadcast_to(Y_ * sg, s.shape), "plate")
        tube(P[-1] + X_ * x * .0002, .00115, p.S1, "lip", 6, 8)
        m = np.linspace(.20, .80, 13); c = on(a + (b - a) * m, 0 * m + .560) + X_ * (x * (.0052 + .0026 * m ** 1.3 + .0030) * ip(a + (b - a) * m, k, tp))[:, None]; r = np.sin(np.linspace(.25, np.pi - .25, 13)); W = (.0036 - .0003 * j) * r; loft(c, Y_, X_ * x, W, .0011 * r + .0002, p.S5, "pane", 3, 10, 1.0)
        tube(np.concatenate([c + Y_ * W[:, None] * 1.05, (c - Y_ * W[:, None] * 1.05)[::-1], (c + Y_ * W[:, None] * 1.05)[:1]]), .00075, p.S1, "pane rim", 5, 8)
wound(-.070, .056, .0131, 1.28, p.S3, p.S1, .0116, .0015)
for a_, b_, R in ((.052, .064, .0160), (-.076, -.066, .0150)): collar_([(R - .002, a_), (R + .002, a_ + .002), (R + .0032, a_ + .0045), (R + .0032, b_ - .0045), (R + .002, b_ - .002), (R - .002, b_)], p.S1, 1.18)
c = np.stack([0 * k[:15], 0 * k[:15], np.linspace(.062, .100, 15)], -1); q = np.linspace(0, 1, 15); rr = .0225 * np.sin(np.pi * np.clip(.10 + .80 * q, 0, 1)) ** .6; loft(c, X_, Y_, rr * .86, rr * 1.02, DARK, "thorax", 3, 20, .9); [tube(np.stack([rr[i] * .87 * np.cos(np.linspace(0, TAU, 29)), rr[i] * 1.03 * np.sin(np.linspace(0, TAU, 29)), 0 * np.linspace(0, TAU, 29) + c[i, 2]], -1), .0010, p.S1, "seam", 5, 8) for i in (4, 10)]
for x in (1, -1):
    for sg in (1, -1):
        for i, (hi, out_, r0) in enumerate(((.170, .0205, .0024), (.142, .0225, .0025), (.116, .0210, .0025))):      # legs: hip, knee, a foot that holds the blade
            b = np.array([x * .0120, sg * (.0085 + .0030 * i), .094 - .006 * i]); knee = np.array([x * .0165, sg * (out_ + .006), (b[2] + hi) / 2 + .002]); foot = np.array([x * .0070, sg * out_ * .62 - .003, hi]); g = np.linspace(0, 1, 15)[:, None]; C = (1 - g) ** 2 * b + 2 * g * (1 - g) * (knee * 1.5 - (b + foot) * .25) + g ** 2 * foot; tube(C, r0 * ip(g[:, 0], [0, .42, .5, .58, 1], [1, .62, .95, .6, .30]), p.S1, "leg", 7, 8)
    dome((x * .0085, 0, -.0938), (x * .85, 0, -.45), Z_, .0175, .0150, .0105, p.M2, 9, 25)
    g = np.linspace(0, 1, 8)[:, None]; tusk(np.array([x * .0040, -.0100, -.0975]) + np.array([-x * .0030, -.0060, -.0110]) * g + Y_ * .004 * g ** 2, .0026, p.S1, None, 7, .9, .6)      # its jaws
q = np.linspace(0, 1, 13); c = np.stack([0 * q, 0 * q, -.072 - .030 * q], -1); rr = np.sin(np.pi * np.clip(.16 + .74 * q, 0, 1)) ** .6; loft(c, X_, Y_, .0120 * rr, .0165 * rr, DARK, "head", 3, 18, .9)
for sg in (1, -1): glass((0, sg * .012, .078), (0, sg, .42), Z_, .130, .036, 1, .02, r=.0022, rows=17, cols=7); glass((.004, sg * .012, .070), (0, sg, -.10), Z_, .110, .032, 2, .02, r=.0020, rows=17, cols=7)
save(OUT, "knife")
