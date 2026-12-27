"""Blender (headless): the Silverhart Strider's head, third version: a silver visor with a stag's brow under a green hood, white fur round it, a circlet of silver
leaves, antlers hung with ice: make.py -- hood. -> glb/, work/"""
import os, sys
os.environ.setdefault("FUR", "3")
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from sculpt import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)


def drop(c, L=.034, r=.0062, hang=.016, seed=0):
    """a drop of ice on a silver thread, alight"""
    c = np.array(c); tube(np.stack([c, c - Z_ * hang * .5, c - Z_ * hang]), .0011, p.S1, "thread", 5, 6); crystal(c - Z_ * (hang - .002), -Z_, L, r, p.S5, seed, 6, .45)


def antler(C, r0, tines, power=.42, flat=.86):
    """a beam along C, tines from it: (where on it, way out, length, curve towards) -> the tines' tips"""
    H = smoothline(C, 36, 9); tusk(H, r0, p.S2, None, 11, flat, power, .012, side=None); tips = []; T = unit(np.gradient(H, axis=0))
    for k, d, L, to in tines:
        j = int(k * 35); d = unit(d); m = np.linspace(0, 1, 9)[:, None]; b = H[j] - d * r0 * .3; rt = r0 * (1 - k) ** power * .78; tusk(b + d * L * m + np.asarray(to, float) * L * m ** 2 * .55, rt, p.S2, None, 7, .9, .55); tips.append((b + d * L * m + np.asarray(to, float) * L * m ** 2 * .55)[-3])
    for j in (1, 3): tube(H[j] + r0 * 1.02 * (unit(np.cross(T[j], X_)) * np.cos(np.linspace(0, TAU, 19))[:, None] + np.cross(T[j], unit(np.cross(T[j], X_))) * np.sin(np.linspace(0, TAU, 19))[:, None]), .0038, p.S2, "burr", 6, 8)
    return H, tips


def leaf(b, d, n, L, w): petal(b, d, n, L, w, p.M2, curl=.22, cup=-.30, lift=.05, rib=p.S1, ribr=.0018, rows=5, cols=5, sharp=.80)


liner(p.S3, .098, .118)
# ---- the hood: cloth drawn back over the crown, folds that run from the brow to the nape and gather under the circlet
a = np.linspace(-np.pi, np.pi, 89); k = np.linspace(0, 1, 28)[:, None]; f_ = np.exp(-(np.abs(a) / 1.06) ** 5)[None]; low = 1.872 * f_ + 1.588 * (1 - f_); top = ZC + TOP * .9995; z = top - (top - low) * k ** 1.2; P = head(a[None], z, .012); n = hn(P); b = np.abs(a)[None]
under = sm(k, .34, .50)      # cloth gathered under the circlet: valleys that run down and part, broad backs between them
warp = .16 * np.sin(4.2 * k + 2 * b) + .10 * np.sin(9 * k + a[None]); fd = under * (.0230 * folds(b * 1.45 + .35 * k + warp) + .0110 * folds(b * 3.1 - 1.0 * k + 1.7 * warp + .3) - .014) * (.55 + .6 * sm(b, .9, 2.2)) + .0050 * (1 - under) * np.sin(b * 6 + 3 * k) * sm(k, .08, .25)
P = P + n * fd[..., None]; P[0] = P[0].mean(0); P[..., 1] += .012 * np.exp(-(np.abs(b - np.pi) / .6) ** 2) * np.sin(np.pi * k) ; P = P - n * (.044 * sm(k, .80, .96) * sm(b, 1.7, 2.2))[..., None]; P = iron(P, wrap=True, fixed=(1, 2)); n = hn(P); hP = P; hN = n; face(P, np.stack(put(p.M1, *np.broadcast_arrays(.5 + .47 * a[None] / np.pi, .985 - .97 * k)), -1), n, "hood"); tube(P[-1], .0050, p.S3, "rim", 7, 9)
cowl1(p.M1, lambda th, q: .020 * folds(q * 2.4 + .30 * np.cos(th + .4) + .14 * np.sin(2 * th)) * (1 - .5 * q) + .014 * folds(th * 1.6 + .8 * q + .2 * np.sin(3 * th)) * sm(q, .45, .9) - .006, hem=p.S3)
# ---- the visor: brow, bridge, cheek and jaw as chiselled planes; the muzzle short, cut off square
Zs = np.array([1.905, 1.868, 1.832, 1.800, 1.765, 1.728, 1.692, 1.664, 1.640, 1.612]); KEEL = [-.100, -.146, -.170, -.182, -.196, -.211, -.226, -.232, -.214, -.176]
XB = [.030, .038, .040, .034, .027, .023, .022, .021, .018, .014]; XC = [.066, .080, .086, .078, .066, .053, .043, .040, .034, .026]; YC = [-.086, -.118, -.138, -.140, -.146, -.160, -.180, -.194, -.182, -.152]; XE = [.090, .104, .110, .110, .104, .092, .076, .064, .052, .040]; YE = [-.050, -.058, -.066, -.066, -.068, -.078, -.098, -.118, -.122, -.112]
def visor(s, z, off=0.0):
    s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); it = lambda V: np.interp(z, Zs[::-1], np.array(V)[::-1]); it2 = lambda V: (it(V) * 2 + np.interp(z + .010, Zs[::-1], np.array(V)[::-1]) + np.interp(z - .010, Zs[::-1], np.array(V)[::-1])) / 4; a = np.abs(s)
    xs = np.stack([0 * z, it2(XB), it2(XC), it2(XE)], -1); ys = np.stack([it2(KEEL) - .0035, it2(KEEL), it2(YC), it2(YE)], -1); at_ = [0, .22, .62, 1.0]; i = np.clip(np.searchsorted(at_, a, "right") - 1, 0, 2); f = (a - np.take(at_, i)) / np.diff(at_)[i]; g = lambda V: np.take_along_axis(V, i[..., None], -1)[..., 0] * (1 - f) + np.take_along_axis(V, i[..., None] + 1, -1)[..., 0] * f
    x, y = g(xs), g(ys); n = unit(np.stack([x * 1.2, y + .03, 0 * x], -1)); return np.stack([x * np.sign(s), y, z], -1) + n * (.004 * np.sin(np.pi * np.clip((a - .22) / .40, 0, 1)) + off)[..., None]


half = np.array([0, .06, .13, .20, .235, .30, .37, .44, .51, .58, .615, .65, .73, .82, .91, 1.0]); ss = np.concatenate([-half[::-1], half[1:]]); A_ = np.abs(ss)
ez = lambda s: 1.786 + .034 * np.clip((s - .27) / .56, 0, 1); S0, S1_ = .27, .83      # the eyes: long cuts that rise outwards
q = np.linspace(0, 1, 34)[:, None]; zt, zb = 1.898 - .030 * A_ ** 2, 1.650 + .010 * np.exp(-(A_ / .10) ** 2) + .058 * A_ ** 2.6; z = zt[None] * (1 - q) + zb[None] * q; w = np.clip((A_[None] - S0) / (S1_ - S0), 0, 1); mid = np.sin(np.pi * w) ** .7 * (A_[None] > S0) * (A_[None] < S1_)
d = z - ez(A_[None]); sink = -.0150 * np.exp(-(d / .011) ** 2) * mid; brow = .0100 * np.exp(-((d - .021) / .010) ** 2) * sm(A_[None], .16, .40) * (1 - .6 * sm(A_[None], .80, 1.0)); cheek = .0050 * np.exp(-((d + .026) / .012) ** 2) * mid; blaze = .0030 * np.clip(1 - A_[None] / .20, 0, 1) * sm(z, 1.70, 1.80); line_ = -.0030 * np.exp(-((A_[None] - (.72 - .3 * sm(z, 1.76, 1.67))) / .035) ** 2) * (z < 1.765)
G, Gn = armour(visor(ss[None], z, .002 + sink + brow + cheek + blaze + line_), p.M2, (0, 0, 1.74), .005, part="stag", rim=p.S1, r=.0034, two=False)
# the muzzle's end: nostrils and the lip
z = np.linspace(1.668, 1.606, 9)[:, None]; m = np.concatenate([-half[::-1], half[1:]]) * .94; armour(visor(m[None], z + .050 * np.abs(m)[None] ** 2.6, -.0045), p.M2, (0, 0, 1.70), .004, part="jaw", rim=p.S1, sides="blr", r=.0028, uv=part_uv(9, 31, .15, .4), back=p.S3)
for sd in (1, -1):
    t = np.linspace(-1, 1, 15); C = mirror(visor(.40 + .13 * t, 1.6745 + .010 * t + .0035 * (1 - t ** 2), .0016), sd); T = unit(np.gradient(C, axis=0)); o = unit(C - np.array([0, -.10, 1.70])); u = unit(np.cross(T, o)); u *= np.sign(u[:, 2:3]); hw = .0052 * (1 - t ** 2)[:, None] ** .8; blade_(C, u, o, np.maximum(hw[:, 0], .0002), .0006, p.S3, "nostril", 5); tube(np.concatenate([C + u * hw * 1.15, (C - u * hw * 1.15)[::-1]]), .0015, p.S1, "rim", 6, 9)
    # the eye: a cold light deep in its cut, a lid of silver over and under it
    t = np.linspace(0, 1, 19); s_ = S0 + .03 + (S1_ - S0 - .06) * t; C = mirror(visor(s_, ez(s_), -.0095), sd); tube(C, .0066 * np.sin(np.pi * np.clip(t, .02, .98)) ** .7, p.S5, "eye", 8, 5)
    for h_, r_, o_ in ((.0088, .0026, -.0010), (-.0082, .0020, -.0025)): tube(mirror(visor(s_, ez(s_) + h_ * np.sin(np.pi * np.clip(t, .02, .98)) ** .7, o_), sd), r_ * np.interp(t, [0, .1, .9, 1], [.2, 1, 1, .2]), p.S1, "lid", 6, 8)
    # plates that close the jaw, one under the other, back under the hood
    for i in range(3): q = np.linspace(0, 1, 5)[:, None]; a = np.linspace(0, 1, 10)[None]; a = .62 + .34 * q ** 1.5 + (1.0 - .34 * q ** 1.5) * a; z = 1.790 - .046 * i - .062 * q - .020 * np.clip(1.62 - a, 0, 1) * q; armour(mirror(head(a, z, -.012 + .009 * q - .001 * i), sd), p.M2, (0, 0, 1.70), .003, .001, part="lame", rim=p.S1, sides="b", r=.0024, two=False, uv=part_uv(5, 10, .15, .4))
# ---- the brow's crest: a spine of silver from between the eyes up over the forehead
k = np.linspace(0, 1, 24); C = visor(0 * k, 1.786 + .118 * k, .0055); C[-6:, 2] += .010 * np.linspace(0, 1, 6) ** 2; blade_(C, X_, unit(np.stack([0 * k, -1 + .5 * k, .25 + .75 * k], -1)), .0085 * np.interp(k, [0, .35, 1], [.15, 1, .5]), .0085 * np.interp(k, [0, .35, 1], [.3, 1, .7]), p.S1, "spine", 9)
c = visor(np.array(0.), np.array(1.862), .010); o = unit([0, -.86, .50]); lathe([(.0165, -.004), (.0172, .003), (.0130, .0055)], p.S1, c, o, 22); crystal(c - o * .004, o, .016, .0125, p.S5, 5, 8, .35, .02)
# ---- throat, fur
for i in range(4): a = np.linspace(-np.pi, np.pi, 19)[None]; q = np.linspace(0, 1, 3)[:, None]; r_ = .094 + .004 * i + .005 * q; armour(np.stack(np.broadcast_arrays(r_ * np.sin(a) * 1.02, .010 - r_ * np.cos(a) * 1.12, 1.692 - .030 * i - .040 * q), -1), p.S3, (0, 0, 1.64), .003, .001, part="throat", two=False, uv=part_uv(3, 19, .4, .4))
e, en = hP[-1], hN[-1]; g_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]
for row, (m, lift, ln, o_) in enumerate(((58, .75, .068, .004), (40, .35, .058, -.004))):
    g2 = np.linspace(0, g_[-1], m + 1)[:-1] + .004 * row; at_ = lambda V: np.stack([np.interp(g2, g_, V[:, c_]) for c_ in range(3)], 1); a2 = np.interp(g2, g_, np.linspace(-np.pi, np.pi, 89)); fall = np.abs(np.interp(g2, g_, np.gradient(e[:, 2], g_))); ok = np.abs(a2) < 1.75; sg = np.sign(a2)
    D = np.stack([sg * (.75 - .55 * row) * (.35 + .65 * fall), -.40 + 0 * a2, .80 * (1 - fall) - 1.0 * fall], -1); coat(at_(e)[ok] + unit(at_(en))[ok] * o_, unit(at_(en) + np.array([0, -.5, 0]))[ok], unit(D)[ok], ln * 1.05, .0150, p.S4, 5 + row, lift, strands=7, two=row == 0, at=(0, .45, 1), wild=.5)
q = np.random.default_rng(4); th = np.concatenate([np.linspace(-1.30, 1.30, 30), np.linspace(-1.1, 1.1, 24), np.linspace(-.9, .9, 14)]); lv = np.concatenate([np.full(30, 0.), np.full(24, 1.), np.full(14, 2.)]); R_ = .140 + .016 * (2 - lv); Pm = np.stack([R_ * np.sin(th), .020 - R_ * 1.0 * np.cos(th), 1.548 + .022 * lv + .006 * q.normal(size=len(th))], -1); O_ = np.stack([np.sin(th), -np.cos(th), .3 + 0 * th], -1); coat(Pm, unit(O_), unit(np.stack([.35 * np.sin(th), -.35 * np.cos(th), -1 + 0 * th], -1)), .070, .0165, p.S4, 12, .45, strands=7, at=(0, .45, 1), wild=.5)
# ---- the circlet: a band over the hood, leaves standing in it towards the brow
a = np.linspace(-np.pi, np.pi, 73); zc = lambda a: 1.858 + .012 * np.cos(a) - .004; P = np.stack([head(a, zc(a) + e_, .0235 + o_) for e_, o_ in ((.010, 0), (.006, .0035), (-.006, .0035), (-.010, 0))]); slab(P, .004, p.S1, "circlet", None, hn(P))
for x in (-1.36, -1.10, -.86, -.64, .64, .86, 1.10, 1.36): b = head(np.array(x), np.array(zc(x)), .027); leaf(b, unit([math.sin(x) * .75, .10 + .25 * abs(x), 1]), unit([math.sin(x), -math.cos(x), -.2]), .112 - .034 * (abs(x) - .6), .0185)
for x in (1.75, 2.2, 2.7, np.pi, -2.7, -2.2, -1.75): b = head(np.array(x), np.array(zc(x)), .027); lathe([(.0088, -.002), (.0090, .003), (.0050, .006), (0, .0065)], p.S1, b, hn(b), 12); leaf(b, unit([math.sin(x) * .5, .30, 1]), unit([math.sin(x), -math.cos(x), .1]), .050, .0120)
for sd in (1, -1):
    b = np.array([sd * .104, -.012, 1.852]); d = np.array([sd * 1, .30, .10]); petal(b, d, (sd * .10, -1, .20), .135, .034, p.M1, curl=.14, cup=.55, lift=.05, rows=11, cols=9, sharp=.8, thick=.005, edge=p.S3); coat(b + unit(d) * np.linspace(.018, .085, 9)[:, None] + np.array([0, -.004, 0]), np.array([0, -1., .2]), np.array([sd * 1., -.1, .30]), .036, .0070, p.S4, 30 + sd, .3, strands=7, at=(0, .45, 1), wild=.5)
    b = np.array([sd * .056, -.034, 1.880]); lathe([(.034, -.012), (.036, .000), (.031, .010), (.030, .020), (.026, .024)], p.S1, b, (sd * .35, .05, 1), 20)
    B_ = b + np.array([[0, 0, 0], [sd * .050, .035, .075], [sd * .125, .080, .150], [sd * .205, .085, .235], [sd * .245, .035, .330], [sd * .232, -.030, .410], [sd * .190, -.070, .465]]); H, tips = antler(B_, .0310, ((.09, (sd * .10, -1, .30), .125, (0, 0, .6)), (.32, (sd * .30, -.85, .55), .135, (0, 0, .6)), (.52, (sd * 1, .1, .35), .120, (0, -.1, .7)), (.66, (-sd * .35, .1, 1), .130, (sd * -.1, -.2, .2)), (.82, (sd * .7, .2, .7), .095, (0, -.1, .4))))
    for i, c in enumerate((tips[1], tips[2], H[16], H[25])): drop(np.array(c) - Z_ * (.012 if i > 1 else 0), .044 + .010 * (i % 2), .0085, .016 + .008 * (i % 3), 40 + i)
census(); end(views=[("front", (0, -1, .05)), ("tq", (.75, -1, .15)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, -.01, 1.88), dist=2.2)
