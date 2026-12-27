"""Blender (headless): the Lantern-Moth Oracle: a deep fur hood with two lamp eyes in the dark and feathered feelers, a white ruff, moth's wings in
layers on the shoulders and all round the skirt, small lanterns on chains: make.py -- hood|chest|hands|feet|legs. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)
FUR = p.S4 if which == "hood" else p.S2


def wing(c, d, n, L, W, curl=.10, cup=.22, lift=.05, wave=.004, rim_=.0030):
    """a moth's wing from its root c along d, n = up out of it: narrow at the root, broad and round at the end"""
    d, n = unit(np.asarray(d, float)), np.asarray(n, float); n = unit(n - d * n.dot(d)); k = np.linspace(0, 1, 16); C = np.asarray(c, float) + d * (L * k)[:, None] + n * (L * (lift * np.sin(k * 2.4) - curl * k ** 2.2))[:, None]
    T = unit(np.gradient(C, axis=0)); N_ = unit(np.cross(np.cross(T, n), T)); w = W * np.interp(k, [0, .12, .35, .62, .82, .93, 1], [.16, .40, .78, 1, .90, .62, .16]); G = leafy(C, unit(np.cross(T, N_)) * w[:, None], N_, p.M2, "wing", cup, wave, .004, cols=9, rib=p.S1, ribr=.0024)
    tube(np.concatenate([G[:, 0], G[::-1, -1]]), rim_, p.S3, "rim", 5, 8); return C


def lamp(c, n, r, claws=0):
    """a round lamp in a gold ring"""
    n = unit(np.asarray(n, float)); lathe([(r * 1.04, -.34 * r), (r * 1.24, -.12 * r), (r * 1.22, .12 * r), (r * 1.00, .20 * r)], p.S1, c, n, 28); lathe([(r * 1.00, .04 * r), (r * .95, .30 * r), (r * .74, .58 * r), (r * .40, .74 * r), (0, .80 * r)], p.S5, c, n, 24, "lamp")
    if claws:
        e = unit(Z_ - n * n.dot(Z_)); s = np.cross(e, n)
        for i in range(claws): a = TAU * (i + .5) / claws; o = e * math.cos(a) + s * math.sin(a); k = np.linspace(0, 1, 8)[:, None]; tusk(c + o * r * (1.16 - .56 * k ** 1.3) + n * r * (.10 + .72 * np.sin(k * 1.7)), r * .12, p.S1, None, 7)


def feeler(C, W, n):
    """a moth's feeler: a stem with a comb of soft plumes on both sides"""
    C = np.asarray(C, float); t = np.linspace(0, 1, len(C)); q = np.linspace(0, 1, 46); H = np.stack([np.interp(q, t, C[:, i]) for i in range(3)], -1)
    for _ in range(14): H[1:-1] = .5 * H[1:-1] + .25 * (H[:-2] + H[2:])
    tube(H, .0074 * (1.05 - .8 * q), p.S1, "stem", 8, 14); T = unit(np.gradient(H, axis=0)); s = unit(np.cross(T, n))
    for j in range(5, 45): f = math.sin(math.pi * min(.12 + .86 * q[j], 1)) ** .7; [feather(H[j], T[j] * .75 + s[j] * sg, np.asarray(n, float), W * f, .0085, p.S2, j, .16, 0, 0, 6) for sg in (1, -1)]


if which == "hood":
    a = np.linspace(-np.pi, np.pi, 81); k = np.linspace(0, 1, 30)[:, None]; f_ = np.exp(-(np.abs(a) / .98) ** 4)[None]; low = 1.850 * f_ + 1.590 * (1 - f_); top = ZC + TOP * .9995; z = top - (top - low) * k ** 1.25; P = head(a[None], z, .014); n = hn(P); P[0] = P[0].mean(0); slab(P, .006, p.M1, "hood", np.stack(np.broadcast_arrays(.5 + .47 * a[None] / np.pi, .985 - .97 * k), -1), n); e, en = P[-1], n[-1]
    dark_inside(p.S3, off=-.012)
    # the coat: rows of soft fur from the crown down, longer towards the neck
    for j in range(13):
        zz = (1.9075, 1.900)[j] if j < 2 else 1.950 - .030 * j; cnt = (9, 18)[j] if j < 2 else int(26 + 3.0 * min(j - 2, 7)); b0 = 0 if zz > 1.862 else 1.02; x = np.linspace(b0, 2 * np.pi - b0, cnt, endpoint=b0 > 0) + .06 * (j % 2); b = head(x, zz, .016); m = hn(b); d = unit(-Z_ + m * m[:, 2:3]); fur(b, m, d, .060 + .0022 * j, .0135, FUR, 100 + 20 * j, .22)
    i = np.arange(0, 80); fur(e[i], en[i], unit(np.stack([np.sin(a[i]) * .9, 0 * a[i] - .60, .60 * np.cos(a[i])], -1)), .062, .0135, FUR, 5, .8)
    # two lamp eyes in the dark
    for sd in (1, -1): c = head(np.array(sd * .50), np.array(1.762), -.008); lamp(c, unit([sd * .42, -1, .04]), .0400)
    # a veil below the eyes, with drops of gold
    x = np.linspace(-1.16, 1.16, 45); r = np.linspace(0, 1, 14)[:, None]; z = 1.712 - .010 * np.cos(x * 1.2)[None] - .118 * r - .022 * r * np.exp(-(x / .5) ** 2)[None]; P = head(x[None], z, .004 + .012 * r); n = hn(P); P = P + n * ((.0040 * np.sin(x * 13))[None] * r)[..., None]; slab(P, .005, p.M1, "veil", part_uv(14, 45, .3, .3), n); tube(P[0], .0050, p.S1, "rim", 7, 9)
    for j in range(4, 42, 6): c = P[-1, j]; tube(np.stack([c, c - Z_ * .008, c - Z_ * .016]), .0012, p.S1, "thread", 5, 5); lathe([(0, .0), (.0058, -.008), (.0066, -.015), (0, -.022)][::-1], p.S1, c - Z_ * .014, (0, 0, 1), 10)
    # the brow: a gold band with a lantern stone, small wings swept back from it, and the feelers
    x = np.linspace(-1.55, 1.55, 45); C = head(x, 1.874 - .022 * np.abs(x) ** 1.4, .040); tube(C, .0074, p.S1, "brow", 8, 9); lamp(C[22] + np.array([0, -.006, .004]), (0, -1, .42), .0215, 4)
    for sd in (1, -1):
        b = head(np.array(sd * 1.28), np.array(1.838), .040)
        for el, L, W in ((-.42, .185, .062), (.34, .235, .078)): wing(b, (sd * .62, .80, el), (sd * .80, -.55, .22), L, W, .06, .16)
        b = head(np.array(sd * .42), np.array(1.888), .026); feeler(b + np.array([[0, 0, 0], [sd * .035, -.045, .070], [sd * .100, -.070, .165], [sd * .190, -.040, .250], [sd * .275, .045, .290], [sd * .325, .140, .270]]), .078, unit([sd * -.35, -.75, .55])); lathe([(.016, -.006), (.017, .003), (.012, .012), (.008, .016)], p.S1, b, (sd * .4, -.3, 1), 14)
    cowl(p.M1, hem=p.S1)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, -.02, 1.86), dist=2.6)
elif which == "chest":
    z = np.linspace(1.470, 1.115, 16); k = np.linspace(0, 1, 16)
    for m in (0, math.pi): plate(1.34 - .10 * np.sin(np.pi * k), z, .012 + .014 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.M1, mid=m, drop=.012, cols=31, rimof=p.S3)
    # the breast: soft fur down to a point, a great lantern stone in it, two wings folded under it
    for j in range(3): h_ = 1.02 - .200 * j; x = np.linspace(-h_, h_, 17 - 3 * j); zz = 1.462 - .036 * j; b = np.array([on_body(y, zz, .040) for y in x]); fur(b, nr(x), unit(-Z_ + nr(x) * .22), .082, .0150, FUR, 700 + 30 * j, .25)
    for sd in (1, -1): wing(on_body(sd * .10, 1.300, .066), (sd * .92, 0, -.62), nr(np.array(sd * .55)), .215, .078, .22, .10); wing(on_body(sd * .06, 1.305, .074), (sd * 1, 0, .16), nr(np.array(sd * .55)), .200, .066, .30, .10)
    lamp(on_body(0, 1.300, .088), (0, -1, .06), .046, 6)
    # the skirt: wings of cloth, a ring of small stiff ones over their roots
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.090, .960, .004, p.S4, .004, .003, 9)
    soft_panel(0, .42, 1.090, .440, .024, p.M2, .050, .010, 4, pin=4, point=.10, grow=0, cols=11)
    for sd in (1, -1): soft_panel(sd * 1.12, .70, 1.090, .480, .020, p.M2, .062, .018, 5, pin=5, point=.06, grow=0, cols=13); soft_panel(sd * 2.48, .66, 1.090, .430, .020, p.M2, .062, .016, 5, pin=5, point=.06, grow=0, cols=13, free=.12)
    for j in range(2): x = np.concatenate([np.linspace(.50, 2.15, 24), -np.linspace(.50, 2.15, 24)]) + .035 * j; b = np.array([on_body(y, 1.078 - .026 * j, .034 + .006 * j) for y in x]); fur(b, nr(x), unit(nr(x) * .3 - Z_), .078, .0150, FUR, 200 + 50 * j, .25)
    for sd in (1, -1):
        for x in (.66, 1.12, 1.58, 2.02): y = np.array(sd * x); wing(on_body(sd * x, 1.066, .062), unit(-Z_ + nr(y) * .30), nr(y), .205, .068, .10, .16)
    P, n = belt(1.098, .032, .034, p.S3); [tube(P + [0, 0, dz], .0040, p.S1, "rim", 6, 9) for dz in (.030, -.030)]; lamp(P[40] + n[40] * .008, n[40], .024, 4)
    for x, L in ((.29, .120), (-.24, .190), (-.42, .125)):           # small lanterns on chains
        n_ = nr(np.array(x))
        def lantern(P, n_=n_):
            e = P[-1]; q = unit(P[-1] - P[0]); s = unit(np.cross(q, n_)); m_ = np.cross(s, q); tube(np.linspace(P[0], e, 13), .0030, p.S1, "chain", 5, 12); lathe([(0, -.012), (.012, -.004), (.021, .006), (.020, .010), (0, .011)], p.S1, e, q, 14); lathe([(.010, .009), (.0185, .020), (.0195, .036), (.0120, .050), (0, .052)], p.S5, e, q, 14, "lamp"); lathe([(0, .050), (.014, .050), (.015, .056), (.004, .064), (0, .072)], p.S1, e, q, 14)
            for i in range(4): a_ = TAU * i / 4 + .4; o = m_ * math.cos(a_) + s * math.sin(a_); t = np.linspace(0, 1, 7)[:, None]; tube(e + q * (.008 + .044 * t) + o * (.0165 + .0060 * np.sin(np.pi * t)), .0021, p.S1, "bar", 5, 6)
        soft.swing(on_body(x, 1.074, .074), -Z_ + n_ * .14, L, 4, lantern)
    # the ruff
    collar(1.480, 1.600, .016, p.M1, p.S1, .012)
    for j, (z_, off, ln, cnt) in enumerate(((1.478, .052, .125, 58), (1.512, .058, .120, 56), (1.545, .056, .104, 52))): x = np.linspace(-np.pi, np.pi, cnt, False) + .07 * j; b = np.concatenate([skin(np.array([[y]]), np.array([z_]), off, False)[0] for y in x]); fur(b, nr(x), unit(nr(x) * .62 - Z_ * .80), ln, .0200, FUR, 400 + 90 * j, .35)
    # the shoulders: three wings one over the other, the upper ones raised as if about to open
    for sd in (1, -1):
        lames(sd, ((.120, .235, .098, .106, 1.65), (-.070, .150, .076, .126, 1.85)), p.M1, rim=.0040); t_ = unit(np.array(d1) * [sd, 1, 1])
        for a_, r_, up_, L, W in ((.95, .118, .10, .270, .098), (-.95, .118, .10, .270, .098), (.50, .134, .30, .325, .120), (-.55, .134, .30, .325, .120), (0, .150, .56, .390, .142)): u_ = unit(out_sh(sd, a_)); wing(on_sh(sd, -.055, a_ * .8, r_), t_ + u_ * up_, u_, L, W, .16, .24, rim_=.0040)
        x = np.linspace(-1.5, 1.5, 17)
        for j, t in enumerate((-.030, -.062)): fur(np.array([on_sh(sd, t, y, .150 + .010 * j) for y in x]), np.array([unit(out_sh(sd, y)) for y in x]), t_, .090, .0165, FUR, 500 + 30 * j + sd, .45)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.16), dist=3.3)
elif which == "hands":
    wrap(arm_ax(.232, .030), S.OUT, S.SIDE, 0, 1.85, .010, p.M1, 13, 25, belly=.010, drop=.012, rimr=.0040); U = np.array(S.UP)
    for k0 in (.060, .130): coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0060, .022, p.S3)
    for t, s, L, W in ((.205, .62, .185, .062), (.205, -.62, .185, .062), (.222, 0, .215, .076)): c = S.W + S.UP * t; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); m = np.array(d); wing(np.array(c + d * ((reach(c, d) or .05) + .032)), unit(-U + m * .22), m, L, W, .10, .20)
    c = S.W + S.UP * .205; lamp(np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .050)), np.array(S.OUT), .019)
    for j, t in enumerate((.212, .234)):
        a = np.linspace(-np.pi, np.pi, 32, False) + .1 * j; b, nn = [], []
        for x in a: c = S.W + S.UP * t; d = S.OUT * math.cos(x) + S.SIDE * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .055) + .022))); nn.append(list(d))
        fur(np.array(b), np.array(nn), -U, .070, .0150, FUR, 20 + j, .40)
    end()
elif which == "feet":
    wrap(shin_ax(.440, .110), S.Y, S.X, 0, 2.6, .010, p.M1, 14, 29, belly=.006, drop=.008, rimr=.0040); coil(shin_ax(.455, .115), S.Y, S.X, -2.8, -2.8 + TAU * 3.0, .16, .86, .0070, .020, p.S3, 200, .0032)
    for s, z, L, W in ((1.25, .330, .200, .070), (-1.25, .330, .200, .070), (0, .400, .220, .076)): c = Vector((-.153, .062, z)); d = S.Y * math.cos(s) + S.X * math.sin(s); m = np.array(d); wing(np.array(c + d * ((reach(c, d) or .06) + .030)), unit(-Z_ + m * .24), m, L, W, .12, .20)
    c = Vector((-.153, .062, .392)); lamp(np.array(c + S.Y * ((reach(c, S.Y) or .06) + .046)), np.array(S.Y), .019)
    for j, z in enumerate((.415, .442)):
        a = np.linspace(-np.pi, np.pi, 38, False) + .08 * j; b, nn = [], []
        for x in a: c = Vector((-.153, .062, z)); d = S.Y * math.cos(x) + S.X * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .07) + .024))); nn.append(list(d))
        fur(np.array(b), np.array(nn), -Z_, .095, .0180, FUR, 20 + j, .35)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.S3, 9, 27, belly=.006, rimr=.0042)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .010 + .0045 * (3 - i), p.S3, 6, 21, belly=.004, rimr=.0042, thick=.006)
    lathe([(.050, -.016), (.050, .000), (.045, .014), (.031, .025), (.013, .030), (0, .0305)], p.S1, (-.179, -.172, .042), (-.10, -1, -.10), 18); end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.M1, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.15, .010, p.S3, 6, 19, drop=.004); knee(p.M1); end()
