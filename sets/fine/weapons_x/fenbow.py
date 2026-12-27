"""Blender (headless): the Fen Stalker's bow, second look: a marsh newt. A crest of webbed spines runs down the back of each limb over rows of scales, the light glows in a groove between two
brass lips, each tip ends in the newt's curled tail. Limb, grip, bands and string are the ones of the Dunewalker's new bow, on the line both first bows shared. fenbow.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
sys.path.insert(0, os.path.join(SETS, "fenstalker")); import fen_shape as F  # noqa
OUT = sys.argv[-1]; begin(OUT, "bow"); B = Recurve(); B.parts(F.W_LIMB, F.W_BRASS, F.W_GLOW, F.W_GRIP, F.W_CORD); y, wd, th, at = B.y, B.wd, B.th, B.at; W_ = np.array([.135, .180, .228, .278, .330, .382, .432, .480, .525, .566, .602])
for sd, C, T, e2 in B.limbs:
    H_ = lambda q: ip(q, [.110, .150, .235, .36, .52, .612], [.002, .030, .052, .046, .028, .010])
    yy = np.linspace(.112, .612, 76); d = np.abs(yy[:, None] - W_[None]).min(1); gap = ip(yy, W_, np.gradient(W_)); web = H_(yy) * (1 - .52 * np.sin(np.pi * np.clip(d / gap, 0, .5)) ** 1.0); lean = .85; rows = np.linspace(0, 1, 5)      # the web hangs in bows between the spines
    c = np.stack([at(C, q) for q in yy]); t = np.stack([at(T, q) for q in yy]); e = np.stack([at(e2, q) for q in yy]); P = np.stack([c + e * (ip(yy, y, th) * .8 + web * r)[:, None] + t * (web * r * lean)[:, None] for r in rows], 1)
    slab(P, .0022, F.W_SCALE, "web", None, np.broadcast_to(X_, P.shape)); tube(P[:, -1], .0011, F.W_BRASS, "hem", 5, 8)
    for q in W_: b, t, e = at(C, q) + at(e2, q) * ip(q, y, th) * .6, at(T, q), at(e2, q); m = np.linspace(0, 1, 9)[:, None]; h = H_(q) * 1.16 + .006; tusk(b + (e + t * lean) * h * m + t * h * .10 * m ** 2, .0046 * (h / .060) ** .5, F.W_LIMB, None, 8, .9, .55, side=X_)      # the spines
    for x in (1, -1):                                               # scales down both shoulders of the limb, two rows
        for j in range(12): q = .118 + .042 * j; t, e = at(T, q), at(e2, q); d = unit(t + e * .10); b = at(C, q) + e * ip(q, y, th) * .80; vane((b[1], b[2]), (d[1], d[2]), x, .058 - .0022 * j, .0105 - .0004 * j, F.W_SCALE, None, ip(q, y, wd) * .72 + .0010 * (j % 2), .0020, .0030, 0, 7)
    c, t, e = at(C, .7842), at(T, .7842), at(e2, .7842); c = c + t * .0075 / abs(t[2]); g = np.linspace(0, 1, 40); a = g * 6.6; R = .0190 * (1 - .74 * g); u, v = unit(t * .95 + e * .30), unit(e * .95 - t * .30)       # the curled tail
    o = c + v * .0190; K = o + u * (R * np.sin(a))[:, None] - v * (R * np.cos(a))[:, None]; tusk(np.concatenate([c + t * np.linspace(-.036, -.004, 7)[:, None], K]), .0092, F.W_LIMB, F.W_BRASS, 11, .95, .42, .02, side=X_)
save(OUT, "bow")
