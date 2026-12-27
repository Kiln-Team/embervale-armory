"""Blender (headless): the Lapis Stargazer: a robe of night blue with stars in brass thread, a veiled face, two crossed rings with planets round the head:
make.py -- hood|chest|hands|feet|legs|staff|wand. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def ball(c, r, place, seg=16, d=(0, 0, 1)): a = np.linspace(-np.pi / 2, np.pi / 2, 11); lathe([(max(r * math.cos(x), 0), r * math.sin(x)) for x in a], place, c, d, seg, "ball")


def star(c, n, up, R, place, points=8, inner=.36, deep=.22, glow=None, long=1.0):
    """a star with a ridge down each point; every other point shorter"""
    n = unit(n); u = np.asarray(up, float); u = unit(u - n * u.dot(n)); s = np.cross(u, n); m = points * 2; a = np.arange(m + 1) * TAU / m; r = np.where(np.arange(m + 1) % 2 == 1, inner * .62, np.where(np.arange(m + 1) % 4 == 0, 1.0, .62)) * R; r = np.where(np.arange(m + 1) % m == 0, r * long, r); O = np.array(c) + u * (r * np.cos(a))[:, None] + s * (r * np.sin(a))[:, None]; uv = np.stack([.5 + .45 * np.sin(a) * r / R / max(long, 1), .5 + .45 * np.cos(a) * r / R / max(long, 1)], -1)
    for sg in (1, -1):
        for i in range(m): tri = np.stack([O[i:i + 2], np.broadcast_to(np.array(c) + n * sg * R * deep, (2, 3))]); U_ = np.stack([uv[i:i + 2], np.full((2, 2), .5)]); face(tri, np.stack(put(place, U_[..., 0], U_[..., 1]), -1), np.broadcast_to(n * sg, tri.shape), "star")
    if glow: ball(np.array(c) + n * R * deep * .75, R * .20, glow, 12)


def orbit(c, n, R, r, planets, marks=24, up=(0, 0, 1), flat=2.2, place=None):
    """a flat brass ring with marks, planets on it: (angle, size, place)"""
    n = unit(n); u = np.cross(up, n); u = unit(u if np.linalg.norm(u) > 1e-3 else np.cross((1, 0, 0), n)); v = np.cross(n, u); c = np.array(c); a = np.linspace(0, TAU, 65); o = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]; loft(c + o * R, n, o, r * flat, r, place or p.S1, "ring", 6, 8, .7)
    for i in range(marks): x = TAU * i / marks; o = u * math.cos(x) + v * math.sin(x); q = np.linspace(-1, 1, 3)[:, None]; tube(c + o * (R + r) + n * r * flat * (.45 if i % 4 else .95) * q, r * .26, p.S4, "mark", 4, 6)
    for x, s, pl in planets: o = u * math.cos(x) + v * math.sin(x); b = c + o * R; ball(b, s, pl); ring(b, unit(n * .8 + o * .5), s * 1.45, s * .14, p.S1, n=21, sides=6)
    return lambda x: c + (u * math.cos(x) + v * math.sin(x)) * R


if which == "hood":
    a = np.linspace(-np.pi, np.pi, 81); k = np.linspace(0, 1, 32)[:, None]; f_ = np.exp(-(np.abs(a) / .90) ** 4)[None]; low = 1.826 * f_ + 1.590 * (1 - f_); z = ZC + TOP * .9995 - (ZC + TOP * .9995 - low) * k ** 1.25; P = head(a[None], z, .012); n = hn(P); P = P + n * ((np.sin(a[None] * 5 + 4 * k) * .0045 + np.sin(a[None] * 11 - 3 * k) * .0018) * k)[..., None]; P[..., 1] -= .030 * np.exp(-(a[None] / .85) ** 2) * k ** 3; P[0] = P[0].mean(0); slab(P, .006, p.M1, "hood", np.stack(np.broadcast_arrays(.5 + .47 * a[None] / np.pi, .985 - .97 * k), -1), n); tube(P[-1], .0060, p.S1, "rim", 7, 9)
    cowl(p.M1, hem=p.S1)
    # the veil: from the brow to the breast, folds that fall from the nose, stars on it
    dark_inside(p.S3, off=-.012); s, r = np.linspace(-1.10, 1.10, 45), np.linspace(0, 1, 26)[:, None]; z = 1.842 - .262 * r; x = s[None]; P = head(x, np.maximum(z, 1.60), .002 + .006 * r, .020 * np.exp(-((z - 1.725) / .045) ** 2) + .006); P[..., 2] = np.broadcast_to(z, P.shape[:2]); P = P + hn(P) * (.0040 * np.sin(x * 13 + 1.0 * np.sin(x * 3)) * r ** 1.2)[..., None]; P[..., 2] -= .022 * np.exp(-(x / .5) ** 2) * r ** 2; slab(P, .003, p.M2, "veil", np.stack(np.broadcast_arrays(.5 + .47 * x / 1.10, .97 - .94 * r), -1), hn(P)); tube(P[-1], .0030, p.S1, "hem", 6, 9)
    # a brass band over the brow with a star, the eyes two lights behind the veil
    a = np.linspace(-1.12, 1.12, 41); P = np.stack([head(a, 1.836 + e + .012 * np.exp(-(a / .30) ** 2), .020 + o) for e, o in ((.013, 0), (.006, .004), (-.006, .004), (-.013, 0))]); slab(P, .004, p.S1, "band", None, hn(P)); c = head(np.array(0.), np.array(1.852), .034); star(c, (0, -1, .15), (0, 0, 1), .044, p.S1, 8, glow=p.S5, long=1.35)
    for sd in (1, -1): t = np.linspace(-1, 1, 11); O = head(sd * (.34 + .15 * t), 1.764 + .004 * t, .0075, .010); tube(O + [0, -.002, 0], .0040 * (1 - .85 * t ** 2), p.S5, "eye", 7, 5)
    # the rings of the sky
    H = np.array([0, .012, 1.812]); f1 = orbit(H, (.38, .30, .90), .236, .0046, ((1.2, .0230, p.S2), (3.6, .0150, p.S5), (5.3, .0180, p.S4))); f2 = orbit(H, (-.40, .34, .88), .262, .0040, ((.5, .0170, p.S5), (2.4, .0260, p.M2), (4.4, .0130, p.S2)), marks=0)
    for sd in (1, -1):                                              # arms from the hood hold them
        c = head(np.array(sd * 1.75), np.array(1.800), .016); lathe([(.024, -.004), (.026, .003), (.018, .009), (0, .012)], p.S1, c, (sd, .12, 0), 18)
        for f_ in (f1, f2): Q = np.array([f_(x) for x in np.linspace(0, TAU, 241)]); t0 = Q[np.argmin(np.linalg.norm(Q - c - np.array([0, .02, 0]), axis=1))]; q = np.linspace(0, 1, 9)[:, None]; tube(c + (t0 - c) * q + np.array([0, .014, 0]) * np.sin(np.pi * q), .0042, p.S1, "arm", 6, 8)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.78), dist=2.4)
elif which == "chest":
    # a short stiff yoke under the belt, everything below it is cloth, edge to edge: layers of cloth do not stop at each other
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.075, .965, .004, p.S4, .004, .003, 9)
    for m in (.58, -.58): soft_panel(m, .22, 1.080, .450, .026, p.S4, .040, .010, 7, grow=0, cols=7)
    for m, hf, z1, o_ in ((1.30, .50, .480, .024), (-1.30, .50, .480, .024), (2.24, .44, .440, .028), (-2.24, .44, .440, .028)): soft_panel(m, hf, 1.080, z1, o_, p.M1, .050, .011, 7, point=.05, grow=0, cols=11, free=1 if abs(m) < 1.8 else .12)
    soft_panel(0, .36, 1.085, .430, .030, p.S3, .036, .004, 3, point=.10, grow=0, turn=True); soft_panel(np.pi, .46, 1.085, .410, .030, p.M1, .050, .006, 3, point=.10, cols=11, grow=0, free=.12)
    # the robe's upper part: a mantle of pointed layers over breast and back
    for sd in (1, -1): lapel(sd, .34, -.02, 1.310, 1.165, .046, .014 + .004 * (sd > 0), p.M2, p.S1)
    for i, (z1, o_, pl) in enumerate(((1.300, .020, p.M1), (1.370, .030, p.S4))):
        a = np.linspace(-np.pi, np.pi, 97); k = np.linspace(0, 1, 13)[:, None]; pt = np.abs(np.sin(a * 3.5 + .5 * np.pi * (i == 0) + np.pi / 2)) ** 1.2; low = z1 - .048 * (1 - pt); T = np.broadcast_to(a, (13, 97)); Z_r = 1.545 + (low[None] - 1.545) * k
        R_ = [skin(a[None], np.array([z_]), o_ + .010, False)[0] for z_ in np.linspace(1.545, z1 - .05, 14)]; G = np.zeros((13, 97, 3)); zl = np.linspace(1.545, z1 - .05, 14)
        for c_ in range(97): Q = np.array([x[c_] for x in R_]); G[:, c_] = np.stack([np.interp(-Z_r[:, c_], -zl, Q[:, e]) for e in range(3)], -1)
        G = G + nr(T) * (.004 * np.sin(a * 14)[None] * k)[..., None]; slab(G, .004, pl, "mantle", None, nr(T)); tube(G[-1], .0036, p.S1, "hem", 6, 6)
    collar(1.480, 1.640, .014, p.M2, p.S1, .030)
    c = on_body(0, 1.420, .058); orbit(c, (0, -1, .1), .052, .0050, ((.6, .0110, p.S5), (3.4, .0085, p.S2)), marks=16); orbit(c, (.75, -.65, .1), .043, .0032, ((2.0, .0070, p.S5),), marks=0); star(c - Y_ * .004, (0, -1, .1), (0, 0, 1), .036, p.S1, 8, glow=p.S5)
    th = np.linspace(-np.pi, np.pi, 73); zz = np.linspace(1.180, 1.062, 9); P = np.stack([skin(th[None], np.array([z]), .024 + .004 * math.sin(math.pi * q), False)[0] for z, q in zip(zz, np.linspace(0, 1, 9))]); P[..., 2] += .006 * np.sin(th * 2 + np.linspace(0, 5, 9)[:, None]); slab(P, .005, p.S4, "sash", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(th[None] * 2.5), np.linspace(.95, .55, 9)[:, None]), -1), np.broadcast_to(nr(th), P.shape)); [tube(P[e], .0050, p.S1, "rim", 7, 9) for e in (0, 4, -1)]
    for a_, L, s_, pl in ((.55, .260, .017, p.S5), (.72, .185, .013, p.S2), (-.62, .220, .015, p.S5), (-.80, .300, .020, p.M2)):      # planets on cords
        b = on_body(a_, 1.070, .046); n_ = nr(np.array(a_))
        def planet(P, s_=s_, pl=pl): e = P[-1]; q = unit(P[-1] - P[0]); tube(np.linspace(P[0], e, 13), .0026, p.S1, "cord", 6, 14); ball(e + q * s_, s_, pl); ring(e + q * s_, (.3, .3, .9), s_ * 1.4, .0024, p.S1, n=19, sides=6)
        soft.swing(b, -Z_ + n_ * .12, L, 4, planet)
    for sd in (1, -1):                                              # the shoulders: a cap of night, a brass ring round it that stands free, planets
        lames(sd, ((.105, .235, .100, .108, 1.75), (-.080, .135, .074, .124, 1.90)), p.M1, rim=.0050); dn = np.array(d1) * [sd, 1, 1]
        c = on_sh(sd, .035, 0, .020); orbit(c, dn + np.array([0, 0, .42]), .172, .0052, ((1.1, .0210, p.S2), (2.5, .0140, p.S5), (.1, .0120, p.S5)), marks=20, up=(0, 1, 0)); star(on_sh(sd, .045, .10, .133), out_sh(sd, .10, .25), Z_, .052, p.S1, 8, deep=.18, glow=p.S5, long=1.2)
        for a_ in (-1.2, 1.2): q = np.linspace(0, 1, 7)[:, None]; b0, b1 = on_sh(sd, .040, a_, .112), on_sh(sd, .036, a_, .190); tube(b0 + (b1 - b0) * q, .0042, p.S1, "arm", 6, 7)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.02), dist=3.4)
elif which == "hands":
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -2.8, -2.8 + TAU * 3.4, .030, .215, .0200, .003, p.S4, 220, .0032, .0018); G = wrap(arm_ax(.215, .045), S.OUT, S.SIDE, 0, 1.45, .012, p.M1, 13, 23, belly=.010, drop=.022)
    for k0, r_ in ((.062, .0060), (.196, .0070)): coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, r_, .021, p.S1)
    c = S.W + S.UP * .130; b = np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .029)); star(b, S.OUT, S.UP, .038, p.S1, 8, deep=.18, glow=p.S5, long=1.35); orbit(b, np.array(S.OUT) + np.array(S.UP) * .25, .046, .0028, ((.8, .0080, p.S5), (3.9, .0070, p.S2)), marks=0)
    h = on_hand(.045, 0, .005)
    if h: star(h[0], h[1], -np.array(S.UP), .024, p.S1, 8, deep=.2, glow=p.S5); [tube(np.array([on_hand(t, s_ * t * .30, .004)[0] for t in np.linspace(.062, .092, 5) if on_hand(t, s_ * t * .30, .004)]), .0022, p.S1, "chain", 5, 9) for s_ in (-1, 0, 1)]
    end()
elif which == "feet":
    coil(shin_ax(.455, .115), S.Y, S.X, -2.8, -2.8 + TAU * 5.0, .05, .93, .0260, .004, p.S4, 300, .0032, .0022); wrap(shin_ax(.440, .200), S.Y, S.X, 0, 1.25, .014, p.M1, 13, 23, belly=.006, drop=.040, keel=.006)
    for z in (.395, .260): coil(shin_ax(z, z - .008), S.Y, S.X, -math.pi, math.pi, 0, 1, .0060, .024, p.S1)
    c = Vector((-.153, .062, .335)); b = np.array(c + S.Y * ((reach(c, S.Y) or .06) + .032)); star(b, (0, -1, .1), (0, 0, 1), .040, p.S1, 8, deep=.18, glow=p.S5, long=1.35)
    for i in range(3): y0, y1 = -.015 - .046 * i, -.078 - .044 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.20 - .1 * i, .005 + .002 * (2 - i), p.M1, 6, 17, belly=.002, rimr=.0026, thick=.0035, drop=.012)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.M1, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    for k0 in (.02, -.14): coil(thigh_ax(0, 1), S.F, S.S, -2.6, -2.6 + TAU * 2.4, k0, k0 - .12, .0200, .004, p.S4, 150, .0032, .0022)
    end()
elif which == "staff":
    shaft(-.62, .56, .0140, p.S2, .0, vs=1.6); grip(-.105, .105, .0180, p.S3, flat=1.0, turns=12); lathe([(0, -.760), (.006, -.710), (.014, -.660), (.0200, -.640), (.0195, -.612), (.0145, -.602)], p.S1, seg=14)
    for z in (.17, .33, .47): lathe([(.0145, z - .012), (.021, z - .006), (.023, z), (.021, z + .006), (.0145, z + .012)], p.S1, seg=16)
    q = np.linspace(0, 1, 60); [tube(np.stack([.0165 * np.cos(q * 15 + f), .0165 * np.sin(q * 15 + f), .18 + .28 * q], -1), .0026, p.S5 if f == 0 else p.S1, "thread", 6, 8) for f in (0, np.pi)]
    lathe([(.0145, .540), (.030, .556), (.024, .572), (.034, .590), (.042, .606), (.030, .618), (0, .620)], p.S1); C_ = np.array([0, 0, .800]); R = .185
    for sg in (1, -1): a = np.linspace(-np.pi / 2, np.pi / 2, 25); loft(np.stack([sg * R * 1.06 * np.cos(a), 0 * a, .800 + R * 1.06 * np.sin(a)], -1), Y_, np.stack([sg * np.cos(a), 0 * a, np.sin(a)], -1), .0085, .0055, p.S1, "cradle", 6, 8)
    orbit(C_, (0, 0, 1), R, .0050, ((.7, .0160, p.S5), (3.9, .0120, p.S2)), marks=24, up=(0, 1, 0)); orbit(C_, (.55, .30, .78), R * .90, .0046, ((1.8, .0200, p.M2), (4.6, .0130, p.S5)), marks=0); orbit(C_, (-.70, .25, .55), R * .78, .0040, ((.2, .0130, p.S5), (3.0, .0150, p.S4)), marks=0)
    tube(np.array([[0, 0, .615], [0, 0, .70], [0, 0, .90], [0, 0, 1.02]]), .0034, p.S1, "axis", 6, 6); ball(C_, .046, p.S5, 20); star(C_, (0, -1, 0), (0, 0, 1), .125, p.M1, 8, inner=.34, deep=.30, long=1.0); star(C_, (1, 0, 0), (0, 0, 1), .105, p.M1, 8, inner=.34, deep=.30)
    lathe([(.012, 0), (.018, .012), (.012, .026), (0, .034)], p.S1, (0, 0, .990)); star((0, 0, 1.070), (0, -1, 0), (0, 0, 1), .060, p.M1, 8, glow=p.S5, long=1.4)
    for a_, L in ((.35, .150), (2.45, .215), (4.55, .180)):         # star charms on chains under the cradle
        d_ = np.array([math.cos(a_), math.sin(a_), 0])
        def charm(P, d_=d_): e = P[-1]; q_ = unit(e - P[0]); tube(np.linspace(P[0], e, 13), .0024, p.S1, "cord", 5, 12); ball(e + q_ * .010, .0085, p.S5, 10); star(e + q_ * .046, d_, -q_, .036, p.M1, 8, inner=.36, deep=.30, long=1.35)
        soft.swing(np.array([0, 0, .592]) + d_ * .038, -Z_ + d_ * .06, L, 4, charm, joint=2)
    soft.save_weapon()
    end(views=FACE_V, target=(0, 0, .16), dist=3.7)
else:
    shaft(-.125, .290, .0108, p.S2, 0, .0008, 2.4); grip(-.070, .070, .0148, p.S3, flat=1.0, turns=9); lathe([(0, -.184), (.008, -.172), (.0135, -.152), (.0165, -.136), (.0150, -.122), (.011, -.116)], p.S1, seg=14)
    q = np.linspace(0, 1, 40); [tube(np.stack([.0125 * np.cos(q * 13 + f), .0125 * np.sin(q * 13 + f), .090 + .17 * q], -1), .0020, p.S5 if f == 0 else p.S1, "thread", 6, 8) for f in (0, np.pi)]
    lathe([(.0110, .275), (.020, .286), (.016, .296), (.024, .308), (.019, .318), (0, .320)], p.S1, seg=16); C_ = np.array([0, 0, .412]); a = np.linspace(-1.35, np.pi + 1.35, 41) ; o = np.stack([np.cos(a), 0 * a, np.sin(a)], -1); loft(C_ + o * .092, Y_, o, .0070 * np.interp(np.abs(np.linspace(-1, 1, 41)), [0, 1], [.6, 1.3]), .0046, p.S1, "ring", 8, 8)
    orbit(C_, (.35, .75, .55), .072, .0030, ((.8, .0100, p.S2), (3.6, .0080, p.S5)), marks=0); star(C_, (0, -1, 0), (0, 0, 1), .068, p.M1, 8, inner=.36, deep=.34, long=1.25); star(C_, (1, 0, 0), (0, 0, 1), .050, p.M1, 8, inner=.36, deep=.34); ball(C_, .020, p.S5, 16)
    end(views=FACE_V, target=(0, 0, .16), dist=1.8)
