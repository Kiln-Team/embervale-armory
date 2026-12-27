"""python steppewarden_n/cloak_tex.py: the Steppe Warden's shawl: a thick woollen blanket folded corner to corner, so two points hang down the back, one over the other; madder red with stripes and
steps along both edges, a running horse knotted into the weave, a fringe on both layers. On fine/cloak_loom.py's cloth (the cloth itself is not changed) -> steppewarden_n_f/tex_src/cloak"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "fine"))
from cloak_loom import *  # noqa
from cloak_loom import F, PX, Loom, curve, mix, nd, ramp, rgb, st
c = Loom("steppewarden", seed=23); X, Y, L = c.X, c.Y, c.L; P = .0042                                     # one thread of the weave
RED, DEEP, CREAM, OCHRE, DARK = (.47, .120, .080), (.26, .058, .046), (.78, .71, .57), (.68, .43, .17), (.125, .080, .062)
XC = .012; wob = .0016 * c.fbm(.05, 8)


def low(tip): return tip - np.sqrt((X - XC) ** 2 + .012 ** 2) * .98 + .012                                 # the point of the folded cloth, a little round


def blanket(m, d, stripes, field, seed, thick):
    """d = how far inside the lower edge, metres. Stripes run along both edges and meet in a mitre; every colour changes only from thread to thread"""
    side = np.where(X > XC, 1, -1); along = (X - XC) * side * 1.40; n = np.floor((d + wob) / P); j = np.floor((along + wob) / P); q = (n + .5) * P; col = np.broadcast_to(rgb(field), X.shape + (3,)).copy(); a = 0
    for wide, what, one, two in stripes:
        on = (q >= a) & (q < a + wide); k = np.zeros(X.shape, bool); z = (q - a) / wide; h = int(round(wide / P))
        if what == "step": s = np.abs(np.mod(j, 2 * h) - h) / h; k = s > np.floor(np.abs(z * 2 - 1) * h / 2) * 2 / h                 # stepped diamonds
        if what == "tooth": s = np.abs(np.mod(j, h + 2) - (h + 2) / 2) * 2 / (h + 2); k = s > np.floor(z * h / 2) * 2 / h             # stepped teeth that point inwards
        if what == "dash": k = np.mod(j, 6) < 3
        col = np.where(on[..., None], np.where(k[..., None], rgb(two), rgb(one)), col); a += wide
    r = np.random.default_rng(seed); tn, tj = r.random(4096).astype(F)[n.astype(int) % 4096], r.random(4096).astype(F)[j.astype(int) % 4096]; fn, fj = np.abs(np.sin(np.pi * (d + wob) / P)), np.abs(np.sin(np.pi * (along + wob) / P)); over = np.mod(n + j, 2) < 1; h = np.where(over, fn ** .6, fj ** .6 * .75)
    fuzz = c.noise(.0018, 200 + seed) * .5 + c.noise(.0032, 201 + seed) * .5; streak = .16 * (tn - .5) + .10 * (tj - .5) + .10 * c.fbm(.09, 202 + seed); lip = np.clip(c.inside(m) / .006, 0, 1)
    c.shadow(m, .020, .85, .008, .003); c.put(m, col * (1 + streak + .10 * fuzz)[..., None], (.70 + .30 * h + .05 * fuzz) * (.72 + .28 * lip), thick * np.sqrt(np.clip(1 - (1 - lip) ** 2, 0, 1)) + .00095 * h + .00040 * fuzz, 0, .94)


def fringe(y, long, seed, cols):
    """tassels of twisted wool, knotted at the cloth's edge, a colour each"""
    p = .0128; g = np.random.default_rng(seed); n = int(c.nx / PX / p) + 4; t = (X + c.nx / PX / 2) / p; e = np.array([y[min(int((k * p - c.nx / PX / 2) * 0 + c.pad), c.ny - 1), min(max(int(((k + .5) * p) * PX), 0), c.nx - 1)] for k in range(n)]); allm = np.zeros(X.shape, F)
    for k in range(n):
        x0 = (k + .5) * p - c.nx / PX / 2; y0 = e[k] - .002; l = long * g.uniform(.84, 1.06)
        if y0 < .10 or abs(x0) > float(c.w(y0)) / 2 - .002: continue
        z = np.linspace(0, 1, 14); path = np.stack([x0 + .0022 * np.sin(z * 3 + g.uniform(0, 6)) * z, y0 + l * z], 1); w = np.interp(z, [0, .10, .16, .24, .8, 1], [.0060, .0095, .0066, .0098, .0104, .0074]); m = c.stroke((path, w)); u = (X - x0 - .0022 * np.sin((Y - y0) / l * 3) * 0) / .0052; tw = .5 + .5 * np.sin((Y * 1.0 + (X - x0) * 1.1) * 2 * np.pi / .0072); col = rgb(cols[k % len(cols)]) * g.uniform(.85, 1.12)
        c.shadow(m, .006, .55, .002, .001); c.put(m, col, (.50 + .34 * tw + .26 * np.sqrt(np.clip(1 - u ** 2, 0, 1))) * (1 - .45 * st(np.abs(Y - y0 - l * .16), .0034, .0008)), .0044 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) + .0007 * tw, 0, .92); allm = np.maximum(allm, m)
    return allm > .5


# ---- the lower point
y1 = low(L - .068); m1 = c.body & (Y < y1); d1 = (y1 - Y) * .71; blanket(m1.astype(F), d1, [(4 * P, "", DEEP, 0), (2 * P, "", OCHRE, 0), (8 * P, "step", CREAM, RED), (2 * P, "", OCHRE, 0), (3 * P, "", DARK, 0), (9 * P, "", CREAM, 0)], CREAM, 1, .0030); f1 = fringe(y1, .060, 3, [CREAM, CREAM, RED])
# ---- the upper point lies over it
y2 = low(L - .245); m2 = c.body & (Y < y2); f2_ = (c.body & (Y < y2)); d2 = (y2 - Y) * .71
blanket(m2.astype(F), d2, [(3 * P, "", DARK, 0), (2 * P, "", CREAM, 0), (4 * P, "dash", OCHRE, DARK), (2 * P, "", CREAM, 0)], RED, 2, .0046); f2 = fringe(y2, .050, 4, [RED, RED, OCHRE])
c.mask = m1 | (f1 & c.body & (Y < L - .003)) | m2 | (f2 & c.body); c.edge_()
# ---- a running horse, knot by knot (drawn smooth, then set on the threads)
K = .0039; W_, H_ = 57, 41; Z = 16; im = Image.new("L", (W_ * Z, H_ * Z), 0); dr = ImageDraw.Draw(im)
def limb(pts, w, n=60):
    q = curve(pts, n); w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(w)), w)
    for (x, y), r in zip(q, w): dr.ellipse([(x - r) * Z, (y - r) * Z, (x + r) * Z, (y + r) * Z], fill=255)
limb([(16, 20.5), (22, 20.5), (29, 21.5), (36, 20.5), (40, 18.5)], [4.6, 5.0, 4.2, 5.2, 4.6]); limb([(38, 18), (42, 12.5), (46.5, 7.5)], [5.2, 3.5, 2.3]); limb([(46, 7.2), (50, 9.6), (54, 13.2)], [2.7, 2.0, 1.3]); dr.polygon([(x * Z, y * Z) for x, y in ((44.6, 6), (46, .6), (48.2, 5.6))], fill=255)
limb([(39, 22.5), (45.5, 24.5), (50, 20.5), (54, 23)], [2.8, 1.7, 1.1, 1.2]); limb([(37, 23), (42, 28.5), (48, 28.5), (51.5, 32)], [2.6, 1.6, 1.1, 1.2]); limb([(14, 22), (13.5, 28), (7, 29.5), (2, 34)], [4.0, 2.2, 1.2, 1.2]); limb([(17, 23), (18.5, 29.5), (12.5, 33), (8.5, 38)], [3.4, 1.9, 1.1, 1.2])
limb([(12, 17.5), (7.5, 13.5), (3, 15), (.8, 20.5)], [1.5, 1.8, 2.1, .8]); [limb([(45 - 2.5 * k, 5.6 + 2.9 * k), (40.5 - 2.5 * k, 4.2 + 2.6 * k), (35.6 - 2.3 * k, 6.6 + 2.6 * k)], [1.6, 1.4, .7]) for k in range(4)]
H = np.asarray(im.resize((W_, H_), Image.BOX), F) / 255 > .5; H = nd.binary_fill_holes(H)                       # binary_closing would thicken the legs
def knots(M, cx, cy, col, seed, flip=False):
    a, b = (X - cx + wob * .6) / K + M.shape[1] / 2, (Y - cy + wob * .6) / K + M.shape[0] / 2; i, j = np.floor(a).astype(int), np.floor(b).astype(int); ok = (i >= 0) & (i < M.shape[1]) & (j >= 0) & (j < M.shape[0]); on = ok & M[np.clip(j, 0, M.shape[0] - 1), np.clip(M.shape[1] - 1 - i if flip else i, 0, M.shape[1] - 1)] & m2
    r = np.random.default_rng(seed).random(8192).astype(F)[(i * 131 + j * 17) % 8192]; v = np.abs((np.mod(a, 1) - .5)) * 2; v2 = np.mod(b + .8 * v, 1); h = (.5 + .5 * np.sin(np.pi * v2)) * (1 - .35 * (1 - v) ** 4); s = on.astype(F); c.shadow(s, .004, .45, .0015, .0005); c.put(s, rgb(col) * (.88 + .24 * r)[..., None], .56 + .46 * h, c.h + .0011 * h + .0003, 0, .92)
knots(H, .012, .138, CREAM, 6)
q = np.abs(np.arange(13) - 6); q1, q2 = q[:, None] + 0 * q[None], q[None] + 0 * q[:, None]; S_ = (q1 + q2 <= 3) | (q1 == 0) | (q2 == 0) | ((q1 == q2) & (q1 <= 4)); knots(S_, .012, .254, OCHRE, 7)                 # the sun under it
# ---- the folded edge round the neck: the cloth rolled over, sewn down with ochre wool
e = np.where(Y < .30, c.side, 9).astype(F); r_ = st(Y, .030, .027) * c.mask; c.patch(r_, DEEP, .0036, 0, .0040, None, shade=.7, lumps=.15); t = np.mod((X + Y * .5) / .0115, 1); w_ = st(np.abs(t - .5), .17, .12) * (Y > .0235) * (Y < .040) * c.mask; c.cord(nd.gaussian_filter(w_, .6), OCHRE, 0, .0014, shade=.4)
c.wear(.30, .06, .15, dust=(.24, .19, .13)); D_ = os.path.join(ME, "..", "steppewarden_n_f"); c.finish(os.path.join(D_, "tex_src", "cloak"), os.path.join(D_, "work"), relief=.9); print("CLOAK steppewarden ok")
