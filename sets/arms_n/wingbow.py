"""Blender (headless): the Glasswing's bow, made anew: each limb a dragonfly's long tail, ring behind ring, a light in each; clear wings with golden spars stand out from the grip, eyes at the thorax.
Line, size, grip and string as before. -> wingbow_n/shape/glb/bow.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late import *  # noqa
from bows import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.CHITIN, S3=p.HIDE); b = Bow([.004, .000, -.012, -.012, .006, .042, .100, .166, .222, .258, .272, .262, .238], [.0150, .0160, .0185, .0180, .0150, .0112, .0075, .0045], [.0165, .0175, .0205, .0195, .0155, .0116, .0078, .0045], .80); sq = lambda x, q=.86: np.sign(x) * np.abs(x) ** q
nd_ = np.array([.118, .168, .222, .280, .340, .402, .466, .530, .592, .650, .702, .748, .790])
for sd in (1, -1):
    b.side(sd); a = np.linspace(0, TAU, 17)
    for i in range(12):                                              # one ring of the tail: thin waist, a lip over the next
        y0, y1 = nd_[i], nd_[i + 1]; k = np.array([-.04, .02, .10, .30, .55, .80, .92, .985, 1.0]); g = np.array([.72, .80, .86, .90, .95, 1.07, 1.12, 1.10, .84]); y = y0 + (y1 - y0) * k; c, t, e, w, h_ = b.at(np.minimum(y, .80)); G = c[:, None] + e[:, None] * ((h_ * g)[:, None] * sq(np.cos(a)))[..., None] + X_ * ((w * g)[:, None] * sq(np.sin(a)))[..., None]; face(off(G), uvs(p.CHITIN, .02 + .96 * a[None] / TAU, (.02 + .96 * (i + np.clip(k, 0, 1) * .98) / 12)[:, None]), G - c[:, None], "ring")
        b.cuff([y1 - .0065, y1 - .0055, y1 - .0015, y1 - .0005], [w[-2] * .10, w[-2] * .10 + .0013, w[-2] * .10 + .0013, w[-2] * .05], p.GOLD, [(math.cos(v), math.sin(v)) for v in np.linspace(0, TAU, 17)[:-1]])
        if i < 9:
            ym = np.linspace(y0 + (y1 - y0) * .20, y0 + (y1 - y0) * .74, 7); c, t, e, w, h_ = b.at(ym); m = np.linspace(-1, 1, 7)
            for x in (1, -1): sweep(c + X_ * x * (w * .915)[:, None], e, X_ * x + 0 * c, cham(.5, .4), .0042 * (1.02 - m ** 2) ** .7 * (1 - .05 * i), .0016 * (1.05 - m ** 2) ** .5, p.LIGHT, "light")
    b.cuff([.072, .075, .081, .088, .092, .098, .106, .114, .120], [-.001, .0022, .0036, .0024, .0010, .0024, .0036, .0024, -.0002], p.GOLD, [(math.cos(v), math.sin(v)) for v in np.linspace(0, TAU, 19)[:-1]]); g_ = lambda y: tuple(m[0] for m in b.at(np.array([y])))
    for x in (1, -1): c, t, e, w, h_ = g_(.096); C0 = c + X_ * x * w * .80; [lathe([(.0125 * math.cos(v), .0100 * math.sin(v)) for v in np.linspace(-.3, np.pi / 2, 7)], p.ELYTRA, C0, X_ * x + e * .25, 18, "eye")]; turned_([(.0128, -.0030), (.0142, -.0005), (.0126, .0020)], p.GOLD, C0, X_ * x + e * .25, seg=18)
    # ---- four wings, two small ones at the tip
    for i, (y0, d, L, w_) in enumerate(((.128, (0, .92, .42 * sd), .330, .118), (.196, (0, .62, .80 * sd), .385, .136))): c, t, e, w, h_ = g_(y0); r0 = c + e * h_ * .70 + X_ * .0045 * (-1) ** i; bugwing(r0, d, (0, -.2, sd), L, w_, i, .035 * (-1) ** i, 19, 9, .0030); turned_([(.0070, -.002), (.0082, .003), (.0064, .009), (.0040, .013)], p.GOLD, r0, d, seg=12)
    c, t, e, w, h_ = g_(.742); bugwing(c - e * h_ * .3, (.0, -.35, sd), (0, 1, 0), .145, .066, 3, .02, 13, 7, .0019)
    for x in (1, -1): c, t, e, w, h_ = g_(.794); C = curve(np.array([c, c + t * .012 + X_ * x * .004, c + t * .024 + X_ * x * .009 - e * .004, c + t * .030 + X_ * x * .0085 - e * .012]), 9); T = unit(np.gradient(C, axis=0)); u_ = unit(np.cross(T, Y_)); R_ = .0030 * np.linspace(1, .15, 9); sweep(C, u_, np.cross(T, u_), RND, R_, R_, p.CHITIN, "clasper", hard=False)
b.grip(p.HIDE, p.GOLD); b.string(.262, .69, p.LIGHT); g_m = np.linspace(-.068, .068, 9); tube(bl(np.stack([0 * g_m, g_m, np.full(9, .262 - .012)], -1)), .0040, p.HIDE, "string", 6, 14)
save(os.path.join(SETS, "wingbow_n", "shape"), "bow")
