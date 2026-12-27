"""Blender (headless): the Silverhart Strider: a silver stag's face with branching antlers, pine-green wool, white fur, silver leaves, ice that hangs from the
tines: make.py -- hood|chest|hands|feet|legs|bow|knife. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def drop(c, L=.034, r=.0062, hang=.016, seed=0):
    """a drop of ice on a silver thread, alight"""
    c = np.array(c); tube(np.stack([c, c - Z_ * hang * .5, c - Z_ * hang]), .0011, p.S1, "thread", 5, 6); crystal(c - Z_ * (hang - .002), -Z_, L, r, p.S5, seed, 6, .45)


def antler(C, r0, tines, place=None, power=.42, drops=0, seed=0, flat=.86):
    """a beam along C, tines from it: (where on it, way out, length, curve towards)"""
    C = np.asarray(C, float); n = 40; s = np.linspace(0, 1, len(C)); q = np.linspace(0, 1, n); H = np.stack([np.interp(q, s, C[:, i]) for i in range(3)], -1)
    for _ in range(12): H[1:-1] = .5 * H[1:-1] + .25 * (H[:-2] + H[2:])
    pl = place or p.S2; tusk(H, r0, pl, None, 11, flat, power, .012, side=None); T = unit(np.gradient(H, axis=0)); tips = []
    for i, (k, d, L, to) in enumerate(tines):
        j = int(k * (n - 1)); b = H[j]; d = unit(d); to = np.asarray(to, float); m = np.linspace(0, 1, 13)[:, None]; Q = b + d * L * m + to * L * m ** 2 * .55; tusk(Q, r0 * (1 - k) ** power * .72, pl, None, 9, .9, .55); tips.append(Q[-3])
    for i, c in enumerate(tips[:drops]): drop(c, .044 + .014 * (i % 2), .0088, .014 + .008 * (i % 3), seed + i)
    return H, tips


def leaf(b, d, n, L, w, seed=0, curl=.22, lift=.05): petal(b, d, n, L, w, p.M2, curl=curl, cup=-.30, lift=lift, rib=p.S1, ribr=.0020, rows=9, cols=5, sharp=.75)


if which == "hood":
    a = np.linspace(-np.pi, np.pi, 81); k = np.linspace(0, 1, 30)[:, None]; f_ = np.exp(-(np.abs(a) / .98) ** 4)[None]; low = 1.838 * f_ + 1.590 * (1 - f_); z = ZC + TOP * .9995 - (ZC + TOP * .9995 - low) * k ** 1.25; P = head(a[None], z, .011); n = hn(P); P = P + n * ((np.sin(a[None] * 5 + 4 * k) * .005 + np.sin(a[None] * 11 - 3 * k) * .002) * k)[..., None]; P[0] = P[0].mean(0); slab(P, .006, p.M1, "hood", np.stack(np.broadcast_arrays(.5 + .47 * a[None] / np.pi, .985 - .97 * k), -1), n); tube(P[-1], .0055, p.S3, "rim", 7, 9); e, en = P[-1], n[-1]; g_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]; g2 = np.linspace(0, g_[-1], 150)[:-1]; at_ = lambda V: np.stack([np.interp(g2, g_, V[:, c_]) for c_ in range(3)], 1); a2 = np.interp(g2, g_, a); fall = np.abs(np.interp(g2, g_, np.gradient(e[:, 2], g_))); fur(at_(e), unit(at_(en)), unit(np.stack([np.sin(a2) * (.9 - .55 * fall), -.55 + 0 * a2, .55 * np.cos(a2) * (1 - fall) - .95 * fall], -1)), .062, .0150, p.S4, 5, 1.0)
    cowl(p.M1, hem=p.S3); dark_inside(p.S3, off=-.014)
    # the stag's face: rings along its muzzle, silver
    k = np.linspace(0, 1, 30); cy = np.interp(k, [0, .30, .62, 1], [-.092, -.140, -.215, -.300]); cz = np.interp(k, [0, .30, .62, 1], [1.835, 1.785, 1.725, 1.672]); W_ = np.interp(k, [0, .12, .30, .48, .72, .90, 1], [.062, .088, .094, .070, .045, .043, .030]); Hh = np.interp(k, [0, .12, .30, .48, .72, .90, 1], [.030, .050, .062, .053, .038, .035, .022]); q = np.linspace(-np.pi / 2 - .75, np.pi / 2 + .75, 41)
    T = unit(np.stack([0 * k, np.gradient(cy), np.gradient(cz)], -1)); N_ = np.stack([0 * k, T[:, 2], -T[:, 1]], -1); N_ *= np.sign(N_[:, 2:3]); C = np.stack([0 * k, cy, cz], -1); sq = lambda x: np.sign(x) * np.abs(x) ** .82
    G = np.stack([C + X_ * (W_ * sq(math.sin(x)))[:, None] + N_ * (Hh * sq(math.cos(x)))[:, None] for x in q], 1); ex = np.exp(-(((k - .30) / .085) ** 2))[:, None] * np.exp(-(((np.abs(q) - 1.02) / .26) ** 2))[None]; G = G + (unit(G - C[:, None])) * (-.016 * ex + .012 * np.exp(-(((k - .19) / .07) ** 2))[:, None] * np.exp(-(((np.abs(q) - .85) / .35) ** 2))[None] + .004 * np.exp(-(q / .12) ** 2)[None])[..., None]; nn = unit(G - C[:, None]); slab(G, .005, p.M2, "stag", np.stack(np.broadcast_arrays(.5 + .47 * (q / q[-1])[None], (.97 - .94 * k)[:, None]), -1), nn); tube(hoop(G), .0040, p.S1, "rim", 6, 9)
    tip = G[-1]; lathe([(.026, -.004), (.024, .006), (.012, .012), (0, .013)], p.S3, C[-1] + N_[-1] * .002, T[-1], 14, "nose")
    for sd in (1, -1):
        j = int(.30 * 29); x = sd * 1.02; c = C[j] + X_ * (W_[j] * sq(math.sin(x))) + N_[j] * (Hh[j] * sq(math.cos(x))); o = unit(c - C[j] + np.array([0, -.03, 0])); t = np.linspace(-1, 1, 13); eye_ = c - o * .0075 + T[j] * (.021 * t)[:, None] + N_[j] * (.0070 * (1 - t ** 2))[:, None]; tube(eye_, .0088 * (1 - .80 * t ** 2), p.S5, "eye", 8, 5)
        for f, r_ in ((1.5, .0030), (-1.35, .0024)): tube(c - o * .001 + T[j] * (.027 * t)[:, None] + N_[j] * (f * .0068 * (1 - t ** 2))[:, None], r_, p.S1, "lid", 6, 8)
        c = C[-2] + X_ * sd * .017 + N_[-2] * .013 + T[-1] * .008; tube(c + np.stack([sd * .007 * t, 0 * t, .004 * (1 - t ** 2)], -1), .0022 * (1.1 - t ** 2), p.S3, "nostril", 6, 6)
        i = np.arange(9, 27); tube(np.array([G[m, 20 + sd * 7] for m in i]) + nn[i, 20 + sd * 7] * .002, .0020, p.S1, "line", 5, 8); [stud(G[m, 20 + sd * 11], nn[m, 20 + sd * 11], .0042, p.S1, 8) for m in (12, 15, 18, 21, 24)]
        # an ear, and the antlers
        b = np.array([sd * .098, -.015, 1.862]); petal(b, (sd * 1, .22, .28), (sd * .15, -1, .25), .125, .034, p.M1, curl=.12, cup=.55, lift=.05, rows=12, cols=9, sharp=.8, thick=.005, edge=p.S3); fur(b + np.array([sd * 1, .22, .28]) * np.linspace(.015, .07, 9)[:, None], np.array([0, -1., .2]), np.array([sd * 1., -.1, .35]), .034, .0060, p.S4, 30 + sd, .3)
        b = np.array([sd * .058, -.040, 1.885]); lathe([(.026, -.008), (.028, .002), (.023, .012), (.019, .016)], p.S1, b, (sd * .35, .05, 1), 14); B_ = b + np.array([[0, 0, 0], [sd * .050, .030, .075], [sd * .130, .070, .150], [sd * .215, .070, .235], [sd * .260, .020, .330], [sd * .245, -.045, .415], [sd * .195, -.085, .475]])
        antler(B_, .0275, ((.10, (sd * .15, -1, .25), .115, (0, 0, .5)), (.33, (sd * .35, -.80, .55), .125, (0, 0, .6)), (.52, (sd * 1, .1, .30), .120, (0, -.1, .7)), (.64, (-sd * .35, .1, 1), .130, (sd * -.1, -.2, .2)), (.80, (sd * .7, .2, .7), .100, (0, -.1, .4)), (.44, (sd * .3, 1, .3), .085, (0, 0, .5))), drops=6, seed=40)
        [drop(B_[i_] + np.array([0, 0, -.010]), .055, .0100, .024, 60 + i_) for i_ in (2, 3)]
    a = np.linspace(-.95, .95, 9)
    for i, x in enumerate(a): b = head(np.array(x), np.array(1.862 - .016 * abs(x)), .012); leaf(b, unit([math.sin(x) * .9, -.10 + .30 * abs(x), 1]), unit([math.sin(x), -math.cos(x), -.2]), .105 - .022 * abs(x), .0200, i, .10)                      # a wreath of silver leaves over the brow
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, -.02, 1.92), dist=2.9)
elif which == "chest":
    z = np.linspace(1.470, 1.115, 16); k = np.linspace(0, 1, 16)
    plate(1.34 - .10 * np.sin(np.pi * k), z, .012 + .014 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.M1, mid=0, drop=.012, cols=31, rimof=p.S3); plate(1.36 - .10 * np.sin(np.pi * k), z, .012 + .012 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.M1, mid=math.pi, drop=.012, cols=31, rimof=p.S3)
    # the breast: leather yoke with silver leaves that grow from the belt to the left shoulder
    for sd in (1, -1): lapel(sd, .60, .10, 1.500, 1.120, .034, .030, p.S3, p.S1)
    q = np.linspace(0, 1, 40); A_, Z1 = -.42 + 1.00 * q, 1.135 + .330 * q; C = np.array([on_body(x + .10 * math.sin(y * 9), y, .040) for x, y in zip(A_, Z1)]); tube(C, .0052 * (1.2 - .5 * q), p.S1, "stem", 7, 8); T = unit(np.gradient(C, axis=0))
    for i, j in enumerate(range(3, 40, 3)): nn = nr(np.array(A_[j])); sg = (-1) ** i; s = np.cross(nn, T[j]); leaf(C[j] + nn * .003, unit(T[j] * .8 + s * sg + nn * .15), nn, .105 + .014 * (i % 3), .0275, i)
    for i, (x, y, ln) in enumerate(((.42, 1.40, .10), (-.30, 1.40, .08), (.05, 1.30, .10))): b = on_body(x, y, .046); C = np.stack([b, b - Z_ * .02, b - Z_ * .04]); drop(b, .058, .0110, .024, i)
    # skirts: wool, a hide of white fur over one hip, leather tails
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.090, .960, .004, p.M1, .004, .003, 9)
    soft_panel(0, .42, 1.090, .430, .024, p.TORSO, .050, .010, 4, pin=4, point=.08, grow=0, cols=11)
    for sd in (1, -1): soft_panel(sd * 1.12, .70, 1.090, .490, .020, p.TORSO, .062, .018, 5, pin=6, grow=0, cols=13); soft_panel(sd * 2.48, .66, 1.090, .440, .020, p.TORSO, .062, .016, 5, pin=6, grow=0, cols=13, free=.12)
    for j in range(5): a = np.concatenate([np.linspace(.62, 2.10, 26), -np.linspace(.62, 2.10, 26)]) + .03 * (j % 2); b = np.concatenate([skin(np.array([[x]]), np.array([1.085 - .034 * j]), .030 + .006 * j)[0] for x in a]); fur(b, nr(a), unit(nr(a) * .25 - Z_), .095, .0170, p.S4, 200 + 60 * j, .25)          # a white pelt over both hips
    for sd in (1, -1):
        for i, x in enumerate((.72, 1.12, 1.52, 1.92)): b = on_body(sd * x, 1.062, .064); leaf(b, unit(-Z_ + nr(np.array(sd * x)) * .22), nr(np.array(sd * x)), .150, .0400, 30 + i, .10, .06)
    P, n = belt(1.098, .030, .036, p.S3); c = P[40] + n[40] * .006
    for sd in (1, -1): antler(c + np.array([[sd * .008, 0, 0], [sd * .036, -.004, .010], [sd * .062, .004, .034], [sd * .070, .010, .062]]), .0080, ((.35, (sd * .5, -.2, -.6), .026, (0, 0, .4)), (.60, (sd * 1, 0, .2), .026, (0, 0, .5))))
    lathe([(.019, 0), (.020, .006), (.013, .012), (0, .014)], p.S1, c, n[40], 16); crystal(c + n[40] * .008, n[40], .016, .010, p.S5, 3, 6, .4)
    for x, L in ((.30, .125), (-.26, .190), (-.44, .130)):           # ice on silver chains
        n_ = nr(np.array(x))
        def ice_(P, n_=n_, k_=int(x * 100)): e = P[-1]; q = unit(P[-1] - P[0]); tube(np.linspace(P[0], e, 13), .0032, p.S1, "chain", 5, 12); lathe([(0, -.008), (.011, -.002), (.012, .008), (0, .012)], p.S1, e, q, 12); crystal(e + q * .006, q, .062, .0125, p.S5, k_, 6, .45)
        soft.swing(on_body(x, 1.074, .072), -Z_ + n_ * .14, L, 4, ice_)
    # fur round the neck
    collar(1.480, 1.600, .016, p.M1, p.S3, .012)
    for j, (z_, off, ln, cnt) in enumerate(((1.478, .050, .125, 60), (1.512, .056, .120, 58), (1.545, .054, .100, 54))): a = np.linspace(-np.pi, np.pi, cnt, False) + .07 * j; b = np.concatenate([skin(np.array([[x]]), np.array([z_]), off, False)[0] for x in a]); fur(b, nr(a), unit(nr(a) * .60 - Z_ * .80), ln, .0190, p.S4, 400 + 90 * j, .35)
    # the left shoulder in silver leaves, the right in fur; an antler stands from each
    dn = lambda sd: np.array(d1) * [sd, 1, 1]
    for sd in (1, -1): lames(sd, ((.120, .235, .098, .106, 1.65), (-.070, .150, .076, .126, 1.85)), p.M1, rim=.0044)
    for j, (t, r_, L) in enumerate(((.250, .118, .130), (.190, .134, .145), (.130, .148, .155), (.070, .156, .160), (.010, .152, .150))):
        for i in range(8 - (j % 2)): a_ = -1.45 + 2.9 * i / (7 - (j % 2)); leaf(on_sh(1, t, a_, r_), unit(dn(1) + out_sh(1, a_) * .26), out_sh(1, a_), L, .0430, 70 + 10 * j + i, .16, .08)
        a = np.linspace(-1.55, 1.55, 24); fur(np.array([on_sh(-1, t, x, r_ - .004) for x in a]), np.array([out_sh(-1, x) for x in a]), dn(-1), .140, .0225, p.S4, 500 + 30 * j, .30)
    for sd in (1, -1):
        b = on_sh(sd, .020, -.05, .150); up = out_sh(sd, -.05); s = 1.45 if sd > 0 else 1.15; lathe([(.022, -.006), (.024, .003), (.019, .012), (.015, .015)], p.S1, b, unit(up + dn(sd) * .4), 14)
        antler(b + s * np.array([[0, 0, 0], [sd * .050, .010, .070], [sd * .110, .035, .125], [sd * .150, .045, .195], [sd * .150, .030, .265]]), .0170 * s, ((.28, (sd * .5, -1, .5), .100 * s, (0, 0, .6)), (.50, (sd * 1, .1, .1), .095 * s, (0, 0, .7)), (.66, (-sd * .5, -.1, 1), .085 * s, (0, 0, .2)), (.42, (sd * .2, 1, .4), .080 * s, (0, 0, .5))), drops=4, seed=20)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.18), dist=3.4)
elif which == "hands":
    wrap(arm_ax(.232, .030), S.OUT, S.SIDE, 0, 1.85, .010, p.S3, 13, 25, belly=.006, drop=.012); U = np.array(S.UP)
    for k0 in (.060, .130): coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0050, .018, p.S1)
    for j, t in enumerate((.190, .150, .110, .070)):
        for i in range(3 + j % 2): s = (i - (1 + .5 * (j % 2))) * .62; c = S.W + S.UP * t; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); nn = np.array(d); leaf(np.array(c + d * ((reach(c, d) or .05) + .018)), unit(-U + nn * .16), nn, .098, .0300, 10 * j + i, .12)
    for j, t in enumerate((.200, .218)):
        a = np.linspace(-np.pi, np.pi, 34, False) + .1 * j; b, nn = [], []
        for x in a: c = S.W + S.UP * t; d = S.OUT * math.cos(x) + S.SIDE * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .055) + .020))); nn.append(list(d))
        fur(np.array(b), np.array(nn), -U, .085, .0170, p.S4, 20 + j, .35)
    for i, s in enumerate((-.022, 0, .022)):
        h = on_hand(.012, s, .005)
        if h: leaf(h[0], unit(-U + np.array(S.SIDE) * s * 12), h[1], .062, .0145, 60 + i, .06)
    end()
elif which == "feet":
    wrap(shin_ax(.430, .110), S.Y, S.X, 0, 2.3, .010, p.S3, 14, 27, belly=.004, drop=.008)
    coil(shin_ax(.455, .115), S.Y, S.X, -2.8, -2.8 + TAU * 3.0, .22, .93, .0090, .018, p.M1, 200, .0032)
    for j, z in enumerate((.385, .325, .265, .205)):
        for i in range(2 + j % 2): s = (i - (.5 + .5 * (j % 2))) * .62; c = Vector((-.153, .062, z)); d = S.Y * math.cos(s) + S.X * math.sin(s); nn = np.array(d); leaf(np.array(c + d * ((reach(c, d) or .06) + .026)), unit(-Z_ + nn * .14), nn, .120, .0360, 10 * j + i, .12)
    for j, z in enumerate((.415, .440)):
        a = np.linspace(-np.pi, np.pi, 40, False) + .08 * j; b, nn = [], []
        for x in a: c = Vector((-.153, .062, z)); d = S.Y * math.cos(x) + S.X * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .07) + .024))); nn.append(list(d))
        fur(np.array(b), np.array(nn), -Z_, .110, .0200, p.S4, 20 + j, .35)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.S3, 9, 27, belly=.006, rimr=.0042)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .010 + .0045 * (3 - i), p.S3, 6, 21, belly=.004, rimr=.0042, thick=.006)
    lathe([(.050, -.016), (.050, .000), (.045, .014), (.031, .025), (.013, .030), (0, .0305)], p.M2, (-.179, -.172, .042), (-.10, -1, -.10), 18)
    leaf((-.172, -.030, .122), (0, -1, -.35), (0, -.3, 1), .110, .0340, 90, .05); end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.15, .010, p.S3, 6, 19, drop=.004); knee(p.M2); end()
elif which == "bow":
    bl = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); it = np.interp
    yk = [0, .06, .12, .20, .30, .40, .50, .58, .64, .69, .735, .775, .80]; zk = [.004, .000, -.012, -.012, .006, .042, .100, .166, .222, .258, .272, .262, .238]; y = np.concatenate([np.linspace(0, .60, 34), np.linspace(.615, .80, 18)]); z = it(y, yk, zk)
    for _ in range(6): z[1:-1] = .5 * z[1:-1] + .25 * (z[:-2] + z[2:])
    rr = it(y, [0, .07, .12, .20, .45, .66, .80], [.0150, .0170, .0235, .0225, .0185, .0130, .0040])
    for sd in (1, -1):
        C = bl(np.stack([0 * y, sd * y, z], -1)); T = unit(np.gradient(C, axis=0)); e2 = np.cross(T, np.broadcast_to(X_, C.shape)); e2 *= np.sign(e2[:, 1:2] + 1e-9); b_ = 1 + .05 * np.sin(y * 70); loft(C, X_, e2, rr * b_ * .92, rr * b_, p.S2, "limb", 2.4, 14, .95)
        for i, (at_, d, L) in enumerate(((.185, (.10, 1, .55 * sd), .120), (.300, (-.16, 1, .75 * sd), .150), (.420, (.14, 1, .85 * sd), .135), (.540, (-.10, 1, .80 * sd), .105), (.640, (.06, .9, .9 * sd), .075))):
            c = np.array([it(at_, y, C[:, k]) for k in range(3)]); d = unit(d); m = np.linspace(0, 1, 13)[:, None]; Q = c + d * L * m + np.array([0, -.35, .55 * sd]) * L * m ** 2 * .6; tusk(Q, it(at_, y, rr) * .82, p.S2, None, 10, .9, .55, .01)
            if i in (0, 1, 2): drop(Q[-3], .036, .0066, .018, i + 5 * (sd > 0))
        for at_, w_ in ((.105, .016), (.250, .008), (.690, .010)): j = np.linspace(at_ - w_, at_ + w_, 5); Cj, Ej = (np.stack([it(j, y, M[:, k]) for k in range(3)], -1) for M in (C, e2)); o = np.array([.8, 1, 1, 1, .8]); loft(Cj, np.broadcast_to(X_, Cj.shape), Ej, (it(j, y, rr) + .0040) * o, (it(j, y, rr) + .0035) * o, p.S1, "silver", 9)
        for x in (1, -1):
            for i, at_ in enumerate((.125, .175, .225, .275, .325)): c, t_, e_ = (np.array([it(at_, y, M[:, k]) for k in range(3)]) for M in (C, T, e2)); leaf(c + X_ * x * it(at_, y, rr) * .96 , unit(t_ * sd * np.sign(t_[2] * sd + 1e-9) * (1 if sd > 0 else -1) + e_ * .45 * (-1) ** i), X_ * x, .070 - .005 * i, .0145, i, .10)
    g = np.linspace(-.080, .080, 24); Cg = bl(np.stack([0 * g, g, it(abs(g), y, z)], -1)); bump = 1 + .05 * np.cos(g / .078 * 4.7); loft(Cg, X_, Y_, .0170 * bump, .0225 * bump, p.S3, "grip", 6.2)
    zs = .262; yn = .69; g = np.linspace(-yn, yn, 21); S_ = bl(np.stack([0 * g, g, np.full(21, zs - .012)], -1)); S_[0], S_[-1] = (bl(np.array([0, s * yn, it(yn, y, z) + .004])) for s in (-1, 1)); tube(S_, .0021, p.S1, "string", 6, 6); q = np.abs(g) < .07; tube(S_[q], .0036, p.S3, "string", 6, 14)
    end(views=[("front", (1, .02, .02)), ("tq", (.8, .8, .15)), ("side", (.05, 1, .02)), ("back", (.6, -1, .15))], target=(0, -.05, 0), dist=3.7)
else:                                                               # a hunter's knife: a broad silver leaf on an antler's stump
    k = np.linspace(0, 1, 34); z = .085 + .335 * k; ed = -np.interp(k, [0, .06, .22, .50, .80, 1], [.016, .024, .021, .034, .026, .0055]); bk = np.interp(k, [0, .10, .45, .62, .80, 1], [.013, .012, .013, .017, .010, -.005]); blade(ed, bk, z, p.M1, .0052, .34)
    for x in (1, -1): q = np.linspace(.05, .74, 20); tube(np.stack([x * .0054 + 0 * q, np.interp(q, k, ed) * .16 + .002, .085 + .335 * q], -1), .0020 * (1.1 - q), p.S5, "vein", 5, 6); [tube(np.stack([x * .0055 + 0 * m, .002 + sg * (.003 + .013 * m), .085 + .335 * (a + .05 * m)], -1), .0013 * (1.2 - m), p.S1, "vein", 5, 5) for a in (.16, .28, .40, .52, .64) for sg in (1, -1) for m in [np.linspace(0, 1, 5)]]
    g = np.linspace(-.075, .070, 20); loft(np.stack([0 * g, .004 * np.sin(g * 30), g], -1), X_, Y_, .0125 * (1 + .06 * np.sin(g * 160)), .0165 * (1 + .05 * np.sin(g * 130 + 1)), p.S2, "antler", 6); [lathe([(.016, z_ - .005), (.0195, z_), (.016, z_ + .005)], p.S1, seg=14) for z_ in (-.040, .040)]; lathe([(.014, -.090), (.023, -.084), (.024, -.076), (.016, -.070)], p.S1, seg=14); lathe([(0, -.094), (.013, -.092), (.014, -.088)], p.S2, seg=14)
    for sg in (1, -1): q = np.linspace(0, 1, 13)[:, None]; tusk(np.array([0, sg * .008, .076]) + np.array([0, sg * .062, .004]) * q + np.array([0, 0, .034]) * q ** 2, .0105, p.S2, None, 10, .85, .5)
    lathe([(.016, .066), (.0215, .072), (.0215, .082), (.013, .090)], p.S1, seg=14); [leaf((x * .010, 0, .080), (0, -.1, 1), (x, 0, 0), .058, .0135, 3, .02) for x in (1, -1)]; drop((0, .013, -.082), .026, .0052, .022, 4); end(views=EDGE_V, target=(0, -.02, .16), dist=1.6)
