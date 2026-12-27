"""Blender (headless): the Emberforged Bastion, a walking furnace: black iron, brass rims, fire behind bars and vents:
make.py -- helm|chest|hands|feet|legs|shield|hammer. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)


def frame(n, up): n = unit(n); up = np.asarray(up, float); up = unit(up - n * up.dot(n)); return n, up, np.cross(up, n)


def fan(O, c, n, uv, place, part="fire"): U_ = np.stack([uv, np.full_like(uv, .5)]); face(np.stack([O, np.broadcast_to(c, O.shape)]), np.stack(put(place, U_[..., 0], U_[..., 1]), -1), np.broadcast_to(n, (2,) + O.shape), part)


def vent(c, n, d, ln, hw, r=.0040):
    """a slot of fire along d in a brass frame"""
    n, d, s = frame(n, d); q = np.linspace(0, TAU, 25); x, y = np.cos(q), np.sin(q); O = np.array(c) + d * ((ln - hw) * np.tanh(4 * x) + hw * x)[:, None] + s * (hw * np.sign(y) * np.abs(y) ** .8)[:, None]; tube(O + n * r * .3, r, p.S1, "rim", 6, 9); fan(O, np.array(c), n, np.stack([.5 + .45 * x, .5 + .22 * y], -1), p.S5)


def door(c, n, up, w, h, r=.009, bars=4, cross=2, deep=.014, hinge=True):
    """an arched fire door: glow behind iron bars, a brass frame, hinges and a latch"""
    n, u, s = frame(n, up); c = np.array(c); a = np.linspace(0, np.pi, 19); X = np.concatenate([w * np.cos(a), np.linspace(-w, w, 9)[1:-1] * 1.0, [w]]); Y = np.concatenate([h - w + w * np.sin(a), np.full(8, -h)]); X = np.concatenate([X[:19], [-w], X[19:]]); Y = np.concatenate([Y[:19], [-h], Y[19:]]); X[-1], Y[-1] = X[0], Y[0]; X = np.insert(X, -1, w); Y = np.insert(Y, -1, -h)
    pt = lambda x, y, o=0.0: c + s * np.asarray(x)[..., None] + u * np.asarray(y)[..., None] + n * np.asarray(o)[..., None]
    fan(pt(X, Y, -deep * .2), pt(0., 0., -deep * .2), n, np.stack([.5 + .42 * X / w, .5 + .42 * Y / h], -1), p.S5)
    tube(pt(X, Y, r * .5), r, p.S1, "frame", 9, 7); tube(pt(X * 1.17, Y * 1.0 + .17 * w * np.sign(Y) * (np.abs(Y) > h - w), 0), r * .62, p.S2, "frame", 7, 7)
    for i in range(bars): x = w * (-1 + 2 * (i + 1) / (bars + 1)); top = h - w + math.sqrt(w * w - x * x); y = np.linspace(-h, top, 9); tube(pt(x + 0 * y, y, deep * .5 + .10 * w * math.cos(x / w * 1.3)), r * .60, p.S2, "bar", 7, 9)
    for j in range(cross): y = -h + (2 * h - w * .6) * (j + 1) / (cross + 1); x = np.linspace(-w, w, 11); loft(pt(x, y + 0 * x, deep * .75 + .10 * w * np.cos(x / w * 1.3)), u, n, r * .85, r * .42, p.S2, "bar", 8, 8)
    if hinge:
        for y in (-h * .55, h * .35): x = np.linspace(-w * 1.42, -w * .92, 5); loft(pt(x, y + 0 * x, r * .9), u, n, r * np.array([.9, 1.5, 1.2, 1.2, 1.2]), r * .5, p.S1, "hinge", 8, 8); stud(pt(-w * 1.27, y, r * 1.2), n, r * .7, p.S1, 8)
        x = np.linspace(w * .85, w * 1.40, 5); loft(pt(x, -h * .10 + 0 * x, r * 1.1), u, n, r * 1.0, r * .6, p.S1, "latch", 8, 8); ring(pt(w * 1.30, -h * .10 - r * 1.6, r * 1.8), n, r * 1.9, r * .45, p.S1)


def pipe(C, r, flare=1.35):
    """a chimney along C with a brass mouth and fire down in it"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); e = np.cross(T[-1], X_ if abs(T[-1][0]) < .8 else Y_); e = unit(e); e1 = np.broadcast_to(e, C.shape); e2 = np.cross(T, e1); loft(C, e1, e2, r, r, p.S2, "pipe", 5, 14, 1.0); t = T[-1]; lathe([(r * 1.02, -r * .9), (r * flare, -r * .5), (r * flare, r * .5), (r * 1.02, r * .7), (r * .80, r * .5), (r * .78, -r * .2)], p.S1, C[-1], t, 16); lathe([(r * .82, r * .15), (0, r * .15)], p.S5, C[-1], t, 14, "fire")
    lathe([(r * 1.02, -r * .30), (r * 1.18, -r * .2), (r * 1.18, r * .2), (r * 1.02, r * .3)], p.S1, C[len(C) // 3], T[len(C) // 3], 16)


if which == "helm":
    dark_inside(p.S3, off=-.020); RX, RY = .124, .150
    def bk(a, z, off=0.0):                                          # a bucket: straight walls, a keel in front, a little narrower at the crown and the neck
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); k = np.clip((z - 1.590) / .300, 0, 1); f = 1 - .10 * sm(k, .60, 1.0) - .06 * (1 - k) ** 2; m = .020 * np.exp(-(a / .30) ** 2); return np.stack([(RX * f + off) * np.sin(a), -(RY * f + off + m) * np.cos(a) - .002, z], -1)
    bn = lambda a: unit(np.stack([np.sin(a) * RY, -np.cos(a) * RX, 0 * a], -1))
    AW, Z0, Z1 = .74, 1.692, 1.800
    a = np.linspace(AW, TAU - AW, 61); z = np.linspace(1.888, 1.590, 16)[:, None]; P = bk(a[None], z); slab(P, .006, p.M1, "wall", np.stack(np.broadcast_arrays(np.linspace(.02, .98, 61)[None], np.linspace(.98, .02, 16)[:, None]), -1), np.broadcast_to(bn(a), P.shape))
    for z0, z1 in ((1.888, Z1), (Z0, 1.572)): a = np.linspace(-AW, AW, 27); z = np.linspace(z0, z1, 8)[:, None] - (.022 * np.exp(-(a / .28) ** 2)[None] * np.linspace(0, 1, 8)[:, None] if z1 < 1.6 else 0); P = bk(a[None], z); slab(P, .006, p.M1, "front", part_uv(8, 27, .2, .4), np.broadcast_to(bn(a), P.shape))
    k = np.linspace(0, 1, 9)[:, None]; a = np.linspace(-np.pi, np.pi, 61); top = bk(a[None], 1.888); P = top * [1, 1, 0] * (1 - k)[..., None] + np.stack(np.broadcast_arrays(0 * a[None], 0 * a[None], 1.888 + .030 * (1 - (1 - k) ** 2)), -1); slab(P, .005, p.M1, "crown", np.stack(np.broadcast_arrays(.5 + .30 * np.sin(a[None]) * (1 - k), .72 + .24 * np.cos(a[None]) * (1 - k)), -1), np.broadcast_to(Z_, P.shape)); tube(bk(a, 1.888 + 0 * a, .003), .0070, p.S1, "rim", 8, 8)
    a = np.linspace(AW, TAU - AW, 61); tube(bk(a, 1.590 + 0 * a, .002), .0060, p.S1, "rim", 7, 8); a = np.linspace(-AW, AW, 27); tube(bk(a, 1.572 - .022 * np.exp(-(a / .28) ** 2), .002), .0060, p.S1, "rim", 7, 8)
    # the fire behind the bars
    a = np.linspace(-AW, AW, 27); z = np.linspace(Z1, Z0, 7)[:, None]; P = bk(a[None], z, -.012); face(P, np.stack(put(p.S5, np.broadcast_to(np.linspace(.04, .96, 27)[None], (7, 27)), np.broadcast_to(np.linspace(.86, .14, 7)[:, None], (7, 27))), -1), np.broadcast_to(bn(a), P.shape), "fire")
    for i in range(9): x = AW * (-1 + 2 * (i + .5) / 9); zz = np.linspace(Z0, Z1, 7); tube(bk(x + 0 * zz, zz, .003 + .004 * np.sin(np.linspace(0, np.pi, 7))), .0052 if i != 4 else .0078, p.S2, "bar", 8, 9)
    q = np.concatenate([np.linspace(-AW, AW, 25), np.full(5, AW), np.linspace(AW, -AW, 25), np.full(5, -AW)]); zz = np.concatenate([np.full(25, Z1), np.linspace(Z1, Z0, 5), np.full(25, Z0), np.linspace(Z0, Z1, 5)]); tube(bk(q, zz, .004), .0068, p.S1, "rim", 8, 8)
    a = np.linspace(-AW * 1.05, AW * 1.05, 25); P = np.stack([bk(a, Z1 + .010 + e - .010 * np.exp(-(a / .22) ** 2), .004 + o) for e, o in ((.022, .000), (.012, .012), (0, .018), (-.006, .008))]); slab(P, .004, p.S1, "brow", None, np.broadcast_to(bn(a), P.shape))      # a visor over the fire
    zz = np.linspace(Z0 - .004, 1.556, 9); loft(bk(0 * zz, zz, .003), X_, Y_, .0075, .0055, p.S1, "keel", 8, 8)
    for sd in (1, -1):
        for i in range(4): x = sd * (.20 + .130 * i); vent(bk(np.array(x), np.array(1.634 + .004 * i), .007), bn(np.array(x)), (0, 0, 1), .024 - .002 * i, .0042, .0024)
        for x, zz in ((1.05, 1.70), (1.05, 1.79), (1.05, 1.615), (1.9, 1.62), (1.9, 1.865), (1.05, 1.865)): stud(bk(np.array(sd * x), np.array(zz), .006), bn(np.array(sd * x)), .0062, p.S1, 9)
        zz = np.linspace(1.888, 1.590, 9); loft(bk(sd * 1.50 + 0 * zz, zz, .005), Y_, X_, .0110, .0050, p.S1, "band", 6, 8)
        c = bk(np.array(sd * 1.50), np.array(1.745), .010); lathe([(.026, -.004), (.027, .004), (.020, .009), (.012, .008), (0, .012)], p.S1, c, (sd, 0, 0), 20)
        k = np.linspace(0, 1, 12); pipe(np.stack([sd * (.074 + .030 * np.sin(k * 2.0)), .100 + .090 * np.sin(k * 1.9) ** .8, 1.720 + .270 * k], -1), .0220)
    k = np.linspace(0, 1, 15); tusk(np.stack([0 * k, -.150 + .270 * k, 1.893 + .032 * np.sin(k * np.pi)], -1), .020, p.S1, None, 10, .55, .25)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, 0, 1.78), dist=2.1)
elif which == "chest":
    z = np.linspace(1.485, 1.110, 22); k = np.linspace(0, 1, 22)
    for m in (0, math.pi): plate(1.30 - .10 * np.sin(np.pi * k), z, .018 + .036 * np.sin(np.pi * np.clip(.10 + .80 * k, 0, 1)), p.M1, mid=m, keel=.006, drop=.016, cols=33)
    for sd in (1, -1):                                              # the sides: a riveted band and three vents
        plate(np.full(12, .40), np.linspace(1.400, 1.110, 12), .012, p.S2, mid=sd * 1.57, cols=9, narrow=True)
        for i in range(3): a_ = sd * (.74 + .03 * i); vent(on_body(a_, 1.350 - .052 * i, .066 - .004 * i), nr(np.array(a_)), np.cross(nr(np.array(a_)), Z_) * sd + Z_ * -.25, .044, .0072)
    c = on_body(0, 1.325, .066); door(c, (0, -1, .10), (0, 0, 1), .062, .082, .0085, 4, 2)
    for x, zz in ((.12, 1.462), (.36, 1.470), (.60, 1.468), (.20, 1.175), (.46, 1.180), (.80, 1.190), (1.10, 1.30), (1.12, 1.40)):
        for sd in (1, -1): stud(on_body(sd * x, zz, .040 + .018 * math.exp(-((zz - 1.31) / .12) ** 2)), nr(np.array(sd * x)), .0068, p.S1, 9)
    for i in range(3): vent(on_body(math.pi, 1.40 - .060 * i, .068), (0, 1, 0), (1, 0, 0), .070 - .006 * i, .0085)
    # the skirt: a leather apron before and behind, plates at the hips
    AP, AN = panel(0, .40, 1.095, .560, .030, p.M2, .034, .004, 3, hem=p.S1, edge=p.S3, cols=15, point=.03); panel(np.pi, .60, 1.095, .560, .026, p.M2, .044, .008, 5, hem=p.S1, edge=p.S3, cols=19)
    for m in (1.05, -1.05, 1.85, -1.85, 2.45, -2.45): panel(m, .46, 1.090, .640, .012, p.S4, .030, .010, 7, cols=13)
    for i in range(4):
        a = 1.085 - i * .078
        for m, hf in ((.88, .44), (-.88, .44), (1.75, .44), (-1.75, .44)): plate(np.full(6, hf * (1 - .04 * i)), np.linspace(a, a - .096, 6), .028 + .008 * i + .012 * np.linspace(0, 1, 6), p.M1, mid=m, drop=.012, cols=13, hang=True, narrow=True)
    for i, j in enumerate((8, 11, 14)): vent(AP[j, 7] + AN[j, 7] * .005, AN[j, 7], (1, 0, 0), .040 - .004 * i, .0070, .0036)          # vents down the apron
    z = np.linspace(1.640, 1.475, 9); T = np.broadcast_to(np.linspace(-np.pi, np.pi, 57), (9, 57)); P = skin(T, z, .034, False) + nr(T) * (.020 * np.linspace(1, 0, 9) ** 2)[:, None, None]; slab(P, .007, p.M1, "gorget", None, nr(T)); [tube(P[e], .0070, p.S1, "rim", 8, 10) for e in (0, -1)]
    for i in range(12): a_ = TAU * (i + .5) / 12; stud(on_body(a_, 1.530, .043), nr(np.array(a_)), .0060, p.S1, 8)
    for sd in (1, -1):                                              # shoulders: a boiler's round head with vents, two plates under it, two chimneys
        lames(sd, ((.180, .262, .096, .104, 1.65), (.110, .205, .104, .116, 1.75), (-.085, .145, .070, .146, 1.95)), p.M1, rim=.0058)
        for a_ in (-.95, -.32, .32, .95): vent(on_sh(sd, .085, a_, .149), out_sh(sd, a_, .15), np.array(d1) * [sd, 1, 1], .036, .0085, .0046)
        for a_ in (-1.55, -.63, 0, .63, 1.55): stud(on_sh(sd, .020, a_, .137), out_sh(sd, a_, -.1), .0080, p.S1, 9)
        for a_, L, r_ in ((-.62, .125, .0230), (-1.10, .095, .0200)): b0 = on_sh(sd, -.005, a_, .118); d = unit(out_sh(sd, a_, -.10) + Z_ * .5); q = np.linspace(0, 1, 10)[:, None]; pipe(b0 + d * L * q + Z_ * .030 * q ** 2, r_)
    P, n = belt(1.095, .036, .024, p.S3); c = P[40] + n[40] * .004; lathe([(.048, 0), (.048, .008), (.040, .012), (.034, .008), (0, .008)], "p" and p.S1, c, n[40], 8); lathe([(.030, .009), (0, .013)], p.S5, c, n[40], 16, "fire")
    for i in range(4): a_ = math.pi * i / 4 + .3; t = np.array([math.cos(a_), 0, math.sin(a_)]); q = np.linspace(-1, 1, 5)[:, None]; tube(c + n[40] * .014 + t * .036 * q, .0036, p.S2, "bar", 6, 9)
    end()
elif which == "hands":
    wrap(arm_ax(.235, .030), S.OUT, S.SIDE, 0, 1.95, .012, p.M1, 14, 27, belly=.010, drop=.010); wrap(arm_ax(.245, .205), S.OUT, S.SIDE, 0, 1.75, .026, p.M1, 5, 25, belly=.003)
    c = S.W + S.UP * .130; r0 = (reach(c, S.OUT) or .05) + .024
    for i in range(3): s = (i - 1) * .52; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); r1 = (reach(c, d) or .05) + .0235; vent(np.array(c + d * r1), np.array(d), np.array(S.UP), .046, .0080, .0042)
    for s in (-1.15, 1.15):
        for t in (.060, .185): c = S.W + S.UP * t; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); stud(np.array(c + d * ((reach(c, d) or .05) + .022)), np.array(d), .0062, p.S1, 8)
    hand_lames(4, p.M1, .024); end()
elif which == "feet":
    wrap(shin_ax(.395, .130), S.Y, S.X, math.pi, 1.45, .012, p.M1, 12, 21, belly=.004); wrap(shin_ax(.440, .115), S.Y, S.X, 0, 1.75, .018, p.M1, 14, 27, belly=.010, drop=.014, keel=.006); wrap(shin_ax(.455, .405), S.Y, S.X, 0, 1.60, .032, p.M1, 5, 23, belly=.003)
    for i in range(3): c = Vector((-.153, .062, .335 - .050 * i)); vent(np.array(c + S.Y * ((reach(c, S.Y) or .06) + .036)), (0, -1, .02), (1, 0, 0), .034 - .003 * i, .0078, .0042)
    for s in (-1.1, 1.1):
        for z in (.37, .27, .17): c = Vector((-.153, .062, z)); d = S.Y * math.cos(s) + S.X * math.sin(s); stud(np.array(c + d * ((reach(c, d) or .06) + .029)), np.array(d), .0066, p.S1, 8)
    for i in range(4): y0, y1 = .010 - .044 * i, -.050 - .042 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, (1.45, 1.5, 1.5, 1.4)[i], .005 + .002 * (3 - i), p.M1, 5, 17, belly=.002, rimr=.0030, thick=.004)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .14), S.F, S.S, .35, 1.50, .010, p.M1, 12, 25, belly=.008, drop=.010); wrap(thigh_ax(.78, .52), S.F, S.S, .35, 1.40, .019, p.M1, 7, 23, drop=.010)
    for k0, k1, o, w in ((.20, .02, .012, 1.25), (-.02, -.17, .010, 1.15)): wrap(thigh_ax(k0, k1), S.F, S.S, .10, w, o, p.M1, 6, 19, drop=.004)
    r0 = knee(p.M1); c = np.array(S.KNEE + S.F * (r0 + .020)); lathe([(.028, -.006), (.029, .004), (.023, .008), (.018, .004), (0, .004)], p.S1, c, S.F, 18); lathe([(.018, .005), (0, .008)], p.S5, c, S.F, 14, "fire"); s_ = np.array(S.S); [tube(c + np.array(S.F) * .009 + s_ * .008 * x + np.array(S.D) * np.linspace(-.022, .022, 5)[:, None], .0026, p.S2, "bar", 6, 9) for x in (-1, 0, 1)]
    for s in (-.5, .35, 1.2): c = S.KNEE + (S.HIP - S.KNEE) * .33; d = S.F * math.cos(s) + S.S * math.sin(s); vent(np.array(c + d * ((reach(c, d) or .08) + .020)), np.array(d), np.array(S.D), .034, .0070, .0038)
    end()
elif which == "shield":
    CY, CZ, HW, HH = .150, -.12, .330, .560; y_, z_ = np.linspace(-1, 1, 25), np.linspace(-1, 1, 33); top = lambda y: 1 - .26 * np.abs(y) ** 2.4; bot = lambda y: -1 + .10 * np.abs(y) ** 3; bx = lambda y: .125 - .95 * (y * HW) ** 2
    Y, K_ = np.meshgrid(y_, np.linspace(0, 1, 33)); Zz = bot(Y) + (top(Y) - bot(Y)) * K_
    for off, place, sg in ((0, p.M1, 1), (-.024, p.S4, -1)): P = np.stack([bx(Y) + off, CY + HW * Y, CZ + HH * Zz], -1); face(P, np.stack(put(place, .5 + .48 * Y, .5 + .48 * Zz), -1), np.broadcast_to(X_ * sg, P.shape), "body"); E_ = hoop(P) if sg > 0 else E_
    tube(E_ - [.011, 0, 0], .0170, p.S1, "rim", 9, 5)
    for zz in (.66, -.70): y = np.linspace(-.97, .97, 25); loft(np.stack([bx(y) + .006, CY + HW * y, CZ + HH * (zz + 0 * y)], -1), Z_, X_, .030, .0085, p.S2, "band", 3, 8); [stud((bx(v) + .014, CY + HW * v, CZ + HH * zz), (1, 0, 0), .0125, p.S1, 10) for v in (-.85, -.5, -.17, .17, .5, .85)]
    door((.140, CY, CZ - .020), (1, 0, 0), (0, 0, 1), .165, .245, .0190, 5, 2, .030)
    for sd in (1, -1):
        for i in range(3): v = sd * (.80); vent((bx(v) + .006, CY + HW * v, CZ + HH * (.30 - .26 * i)), unit([1, sd * .5, 0]), (0, 0, 1), .046, .0110, .0056)
    for i in range(5): v = (i - 2) * .20; vent((bx(v) + .006, CY + HW * v, CZ + HH * (.80 - .02 * abs(i - 2))), (1, 0, 0), (0, 0, 1), .036 - .004 * abs(i - 2), .0100, .0052)
    shield_back(CY, CZ, .100); end(views=SHIELD_V, target=(.06, CY, CZ + .02), dist=3.1)
elif which == "hammer":
    shaft(-.155, .600, .0155, p.S2); grip(-.130, .110, .0200, p.S3, flat=1.05, turns=13); lathe([(0, -.212), (.018, -.206), (.028, -.190), (.029, -.172), (.020, -.150), (.017, -.140)], p.S1)
    for z in (.20, .225, .40): lathe([(.016, z - .008), (.0235, z - .004), (.0235, z + .004), (.016, z + .008)], p.S1)
    Z = .560; q = np.linspace(0, 1, 17); y = -.150 + .235 * q; w = 1.36 * np.interp(q, [0, .14, .2, .45, .8, 1], [.047, .049, .036, .034, .042, .046]); y, w = np.r_[y[0], y, y[-1]], np.r_[.001, w, .001]; loft(np.stack([0 * y, y, Z + 0 * y], -1), X_, Z_, w * .92, w * 1.12, p.M1, "head", 2.5, 24, .42)       # the anvil: a broad face in front, a waist round the fire
    lathe([(.0, 0), (.054, 0), (.0590, .008), (.0590, .022), (.050, .029), (0, .032)], p.M2, (0, -.150, Z), (0, -1, 0), 8); q = np.linspace(0, 1, 16)[:, None]; tusk(np.array([0, .078, Z]) + np.array([0, .205, .012]) * q + np.array([0, 0, -.075]) * q ** 2.2, .058, p.M1, p.S1, 14, .9, .8)                                                    # its horn behind
    for sd in (1, -1): [vent((sd * (.0445 + .004 * (y0 > -.01)), y0, Z), (sd, 0, 0), (0, 0, 1), .038, .0095, .0046) for y0 in (-.066, -.036, -.006)]; [stud((sd * .053, .048, Z + e), (sd, 0, 0), .0070, p.S1, 8) for e in (.022, -.022)]
    lathe([(.020, -.075), (.030, -.066), (.040, -.055), (.036, -.040)], p.S1, (0, -.008, Z), seg=16); k = np.linspace(0, 1, 8); pipe(np.stack([0 * k, -.008 + .012 * k, Z + .042 + .070 * k], -1), .0200)
    end(views=EDGE_V, target=(0, 0, .22), dist=2.5)
