"""Blender (headless): the Stormcrown Warden: a thunderbird: slate feathers, a collar of cloud, bronze lightning rods over the back:
make.py -- helm|chest|hands|feet|legs|bow|staff. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import body_kit
import kit3 as k3, soft
from soft import soft_panel
body_kit.STIFF = lambda x, y, z: y > .185 and z > 1.20
which = sys.argv[-1]; p = begin(ME, which)


def arc(a, b, amp=.030, seed=0, r=.0030, n=9, fork=True, away=None):
    """lightning from a to b: sharp turns, thin at its end, now and then a fork"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; s = unit(np.cross(d, Z_ if abs(d[2]) < .85 else X_)); u = np.cross(d, s); rng = np.random.default_rng(seed); k = np.sort(np.concatenate([[0, 1], np.linspace(0, 1, n)[1:-1] + rng.uniform(-.03, .03, n - 2)])); o = rng.uniform(.45, 1, n) * np.array([1, -1] * n)[:n] * amp; o[[0, -1]] = 0; v = rng.uniform(-.4, .4, n) * amp; v[[0, -1]] = 0; P = a + d * (L * k)[:, None] + s * o[:, None] + u * v[:, None]
    if away is not None: P = P + np.asarray(away, float) * np.sin(np.pi * k)[:, None]
    Q = np.concatenate([[P[i], P[i] * .5 + P[i + 1] * .5] for i in range(n - 1)] + [[P[-1]]]); tube(Q, r * 1.35 * np.interp(np.linspace(0, 1, len(Q)), [0, .1, .8, 1], [.6, 1, .8, .2]), p.S5, "arc", 5, 6)
    if fork: i = n // 2; e = P[i] + unit(d * .7 + s * np.sign(o[i]) * .8) * L * .22; m = (P[i] + e) / 2 + u * amp * .4; tube(np.stack([P[i], m, e]), r * np.array([.8, .55, .1]), p.S5, "arc", 5, 6)


def volute(c, n, up, R, r, hand=1, place=None, turns=1.45, tail=.0, seg=9):
    """a curl of cloud: a thick roll that winds in on itself and thins"""
    n = unit(np.asarray(n, float)); up = np.asarray(up, float); up = unit(up - n * up.dot(n)); s = np.cross(up, n) * hand; q = np.linspace(0, 1, 46); th = q * turns * TAU; rad = R * (1 - .86 * q ** .82); C = np.asarray(c, float) + up * (rad * np.cos(th))[:, None] + s * (rad * np.sin(th))[:, None] + n * (r * .55 * q)[:, None]
    if tail: t = np.linspace(1, 0, 9)[:-1]; C = np.concatenate([C[0] - s * (tail * t)[:, None] - up * (tail * .35 * t ** 2)[:, None], C]); w = r * np.concatenate([np.interp(t, [0, 1], [1, .08]), np.interp(q, [0, .5, 1], [1, .72, .42])])
    else: w = r * np.interp(q, [0, .08, .5, 1], [.45, 1, .72, .42])
    pipe(C, w, place or p.S4, "cloud", 5, seg)


def rod(a, d, L, r, ball=.016, rings=3):
    """a lightning rod: bronze, ringed, a ball and a spike at its end; gives back the tip"""
    a, d = np.array(a, float), unit(np.asarray(d, float)); q = np.linspace(0, 1, 9); tube(a + d * (L * q)[:, None], r * (1.15 - .45 * q), p.M2, "rod", 9, 6); [lathe([(r * 1.0, -.008), (r * 1.9, 0), (r * 1.0, .008)], p.S1, a + d * L * z, d, 12) for z in np.linspace(.12, .72, rings)]; b = a + d * L; pearl(b, ball, p.S5, 14, d); lathe([(ball * .62, 0), (ball * .34, ball * 1.0), (0, ball * 3.4)], p.S1, b + d * ball * .75, d, 10); lathe([(r, -.010), (ball * .9, -.002), (ball * .7, ball * .35)], p.S1, b - d * ball * .7, d, 12); return b + d * ball * 4.0


if which == "helm":
    dark_inside(p.S3, off=-.012); low = lambda a: np.where(np.abs(a) < .70, 1.735, 1.735 - .140 * np.clip((np.abs(a) - .70) / .25, 0, 1)); skull(low, .010, p.M1, rows=22, cols=81)
    lit = lambda x, z, o=.02, b=.0: head(np.asarray(x, float), np.asarray(z, float), o, b); a = np.linspace(-1, 1, 41); k = np.linspace(0, 1, 26)[:, None]         # the mask: brows like wings, a long hooked beak of bronze
    top = 1.888 - .030 * np.abs(a) ** 1.5; bot = 1.645 + .085 * np.abs(a) ** .9; Z2 = top[None] + (bot - top)[None] * k; A2 = np.broadcast_to(a * .98, Z2.shape); bk = np.exp(-(np.abs(A2) / .20) ** 1.7) * np.interp(Z2, [1.645, 1.665, 1.72, 1.80, 1.845], [.55, .82, 1, .30, 0]) * .128; dr_ = np.exp(-(np.abs(A2) / .15) ** 1.7) * np.interp(Z2, [1.645, 1.70, 1.76], [.058, .028, 0]); sock = -.012 * np.exp(-((np.abs(A2) - .40) / .16) ** 2 - ((Z2 - 1.788) / .020) ** 2); brow = .014 * np.exp(-((Z2 - (1.812 + .050 * np.abs(A2))) / .014) ** 2) * np.clip(np.abs(A2) * 4, 0, 1)
    P = head(A2, Z2, .020 + bk + sock + brow, .012); P[..., 2] -= dr_; slab(P, .005, p.M2, "mask", None, hn(P)); tube(hoop(P), .0040, p.S1, "rim", 6, 8); near = lambda x, z: P[np.unravel_index(np.argmin((A2 - x) ** 2 + ((Z2 - z) * 6) ** 2), Z2.shape)]
    for sd in (1, -1):                                              # eyes; lightning over the cheeks
        q = np.linspace(0, 1, 13); x = sd * (.24 + .40 * q); z = 1.780 + .024 * q ** 1.4; G = np.stack([head(x, z + e * .0135 * np.sin(np.pi * q ** .75) ** .8, .017, .012) for e in (.8, .25, -.3, -.75)]); face(G, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 13)[None], (4, 13)), np.broadcast_to(np.linspace(.8, .2, 4)[:, None], (4, 13))), -1), hn(G), "eye"); tube(np.array([head(x_, z_ + .0125, .024, .012) for x_, z_ in zip(x, z)]), .0036, p.S1, "lid", 5, 7)
        Q = np.array([lit(sd * x_, z_, .024, .012) for x_, z_ in ((.46, 1.762), (.62, 1.752), (.55, 1.735), (.74, 1.722), (.66, 1.708), (.84, 1.690))]); tube(Q, .0050 * np.array([.5, 1, 1, 1, .8, .2]), p.S5, "arc", 5, 6); stud(near(sd * .10, 1.735) + X_ * sd * .002, (sd, -.4, 0), .0050, p.S3, 8)
    # feathers swept back over the skull, a crest of long ones and three rods between them
    for j, (z_, L, wd, n_) in enumerate(((1.885, .200, .038, 7), (1.840, .225, .040, 8), (1.790, .215, .040, 8), (1.735, .190, .038, 8), (1.680, .160, .034, 8))):
        for sd in (1, -1):
            for i, x in enumerate(np.linspace(.90, 2.75, n_)): b = lit(sd * x, z_ + .012 * math.sin(i * 2 + j), .010 + .004 * (4 - j)); feather(b, unit(np.cross(Z_, nr(np.array(sd * x))) * sd * .75 - Z_ * (.50 + .10 * j) + nr(np.array(sd * x)) * .16), nr(np.array(sd * x)) + Z_ * .2, L * (1 + .08 * math.sin(i * 3)), wd, p.S2 if (i + j) % 4 else p.M1, i + 10 * j, .12, .06)
    for i, x in enumerate(np.linspace(-1, 1, 9)): b = np.array([.052 * x, .010 + .030 * abs(x), 1.925 - .018 * x * x]); feather(b, unit([.62 * x, .62 + .15 * abs(x), .78 - .28 * abs(x)]), (0, -1, .6), .450 - .100 * abs(x) + .03 * (i % 2), .042, p.S2 if i % 2 else p.M1, 60 + i, .16, .05 * x, rows=9)
    T3 = [rod(np.array([.060 * s, -.020, 1.905]), (.52 * s, .16, 1), L * 1.35, .0085, .0165, 2) for s, L in ((-1, .125), (0, .165), (1, .125))]; arc(T3[0], T3[1], .022, 3, .0044, 8, False); arc(T3[1], T3[2], .022, 4, .0044, 8, False)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .15)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .30))], target=(0, .04, 1.86), dist=2.9)
elif which == "chest":
    z = np.linspace(1.475, 1.110, 19); k = np.linspace(0, 1, 19)
    for m in (0, math.pi): plate(1.30 - .10 * np.sin(np.pi * k), z, .018 + .026 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.M1, mid=m, keel=.008, drop=.022, cols=31)
    for j in range(4):                                              # feathers of bronze and slate down the breast
        z_ = 1.262 - .034 * j; n_ = 9 - (j % 2)
        for i, x in enumerate(np.linspace(-1.12, 1.12, n_)): feather(on_body(x, z_, .046 + .002 * (5 - j)), -Z_ + nr(np.array(x)) * .10, nr(np.array(x)), .100, .030, p.M2 if (i + j) % 3 == 0 else p.S2, i + 20 * j, .10, 0)
    c = on_body(0, 1.350, .062); lathe([(.066, -.014), (.076, .000), (.068, .015), (.055, .018)], p.S1, c, (0, -1, .10), 28); lathe([(.056, .010), (.045, .032), (.024, .044), (0, .048)], p.S5, c, (0, -1, .10), 26); [volute(on_body(sd * .50, 1.352, .058), nr(np.array(sd * .50)) + Z_ * .05, Z_, .044, .0150, sd, p.S4, 1.35, .050) for sd in (1, -1)]; [volute(on_body(sd * .86, 1.395, .056), nr(np.array(sd * .86)), Z_, .026, .0090, sd, p.S4, 1.3, .035) for sd in (1, -1)]
    for i, (x, zz) in enumerate(((-.62, 1.462), (.62, 1.462), (-.95, 1.300), (.95, 1.300))): b = on_body(x, min(zz, 1.46), .056); e = c + unit(b - c) * .056; arc(e - Y_ * .012, b, .014, 30 + i, .0044, 7, False)
    # the collar of cloud: rolls all round the neck
    P = skin(np.linspace(-np.pi, np.pi, 13)[None], np.array([1.520]), .050, False)[0]
    for i, x in enumerate(np.linspace(-np.pi, np.pi, 13)[:-1]):
        if abs(x) > .25: volute(P[i] + Z_ * .006 * (-1) ** i, unit(nr(np.array(x)) + Z_ * .55), Z_ * 1.0 - nr(np.array(x)) * .5, .064 + .010 * (i % 2), .0265, 1 if x > 0 else -1, p.S4, 1.35, .074)
    collar(1.470, 1.585, .016, p.M1, p.S1, .024); th = np.linspace(-np.pi, np.pi, 49); tube(skin(th[None], np.array([1.492]), .046, False)[0], 0.0300 * (1 + .16 * np.sin(th * 9)), p.S4, "cloud", 9, 5)
    # cloth that moves, an apron of long feathers over its root, small rods on chains
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.090, .960, .004, p.S3, .004, .003, 9)
    soft_panel(0, .42, 1.090, .430, .024, p.S3, .050, .010, 4, pin=6, point=.10, grow=0, cols=11, turn=True)
    for sd in (1, -1): soft_panel(sd * 1.12, .70, 1.090, .490, .020, p.S3, .062, .018, 5, pin=7, grow=0, cols=13, turn=True); soft_panel(sd * 2.48, .66, 1.090, .440, .020, p.S3, .062, .016, 5, pin=6, grow=0, cols=13, free=.12, turn=True)
    for j, (z_, L, X, o) in enumerate(((1.052, .235, np.linspace(.50, 2.20, 8), .040), (1.076, .165, np.linspace(.60, 2.08, 7), .056))):
        for sd in (1, -1):
            for i, x in enumerate(X): y = np.array(sd * x); feather(on_body(sd * x, z_, o), -Z_ + nr(y) * .26, nr(y), L * (1 + .06 * math.sin(i * 2.3)), .042, p.M2 if (i + j) % 3 == 0 else p.S2, 200 + i + 20 * j, .10, 0, rows=9)
    for x, L in ((.30, .120), (-.24, .190), (-.42, .120)):
        n_ = nr(np.array(x))
        def bolt_(P, n_=n_):
            e = P[-1]; q = unit(P[-1] - P[0]); s_ = unit(np.cross(q, n_)); tube(np.linspace(P[0], e, 13), .0032, p.S1, "chain", 5, 12); lathe([(0, -.008), (.012, -.002), (.013, .008), (0, .012)], p.S1, e, q, 12); K_ = [(0, .008), (.013, .026), (-.010, .036), (.010, .058), (-.004, .066), (.002, .096)]; tube(np.array([e + s_ * a_ + q * b_ for a_, b_ in K_]), np.array([.0060, .0074, .0070, .0062, .0050, .0008]), p.S5, "bolt", 7, 6)
        soft.swing(on_body(x, 1.074, .076), -Z_ + n_ * .14, L, 4, bolt_)
    P, n = belt(1.090, .036, .030, p.S3); c = P[40] + n[40] * .006; lathe([(.034, -.004), (.040, .002), (.034, .010), (.028, .011)], p.S1, c, -Y_, 22); lathe([(.029, .006), (.018, .015), (0, .018)], p.S5, c, -Y_, 18); [volute(P[40 + 6 * sd] + n[40 + 6 * sd] * .010, n[40 + 6 * sd], Z_, .022, .0076, sd, p.S1, 1.3, .030, 7) for sd in (1, -1)]
    for sd in (1, -1):                                              # shoulders: a wing of feathers under a curl of cloud
        lames(sd, ((.170, .255, .096, .106, 1.60), (.095, .195, .106, .120, 1.70), (-.080, .135, .076, .142, 1.9)), p.M1, rim=.0044); D1 = np.array(d1) * [sd, 1, 1]
        for j, (t0, L, r_, n_, wd) in enumerate(((.075, .250, .142, 8, .050), (.030, .230, .156, 7, .050), (-.020, .190, .160, 6, .046))):
            for i, y in enumerate(np.linspace(-1.35, 1.35, n_)): feather(on_sh(sd, t0, y, r_), unit(D1 + out_sh(sd, y) * (.36 + .16 * j)), out_sh(sd, y), L * (1 - .10 * abs(y)), wd, p.M2 if (i + j) % 3 == 0 else p.S2, 300 + i + 20 * j + 100 * sd, .10, .03 * y, rows=8)
        volute(on_sh(sd, -.010, .55, .160), unit(out_sh(sd, .55) + D1 * -.1), unit(D1 * -.4 + Z_), .064, .0260, sd, p.S4, 1.4, .070); volute(on_sh(sd, -.020, -.45, .162), unit(out_sh(sd, -.45)), unit(D1 * -.4 + Z_), .058, .0235, -sd, p.S4, 1.4, .062)
    # the rods: a fan of them on a bronze plate behind the shoulders, lightning from tip to tip
    b0 = np.array([0, .245, 1.375]); lathe([(.078, -.022), (.086, -.006), (.074, .010), (.040, .020), (0, .022)], p.M2, b0 - Y_ * .012, Y_, 28); lathe([(.082, -.010), (.092, -.004), (.082, .004)], p.S1, b0 - Y_ * .012, Y_, 28); lathe([(.030, .016), (.018, .028), (0, .032)], p.S5, b0 - Y_ * .010, Y_, 18); tips = []
    for i, x in enumerate((-1.32, -.86, -.42, .42, .86, 1.32)): d = unit([math.sin(x), .30, math.cos(x)]); tips.append(rod(b0 + np.array([math.sin(x) * .060, .004, math.cos(x) * .060]), d, (.46, .56, .58, .58, .56, .46)[i], .0130, .0260, 3))
    for i in (0, 1, 3, 4): arc(tips[i], tips[i + 1], .040, 40 + i, .0062, 10, True)
    arc(tips[2], tips[3], .044, 47, .0062, 12, False, away=Z_ * .02); soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .08, 1.24), dist=4.1)
elif which == "hands":
    at_ = lambda t, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .05) + o)))(S.W + S.UP * t, S.OUT * math.cos(s) + S.SIDE * math.sin(s)); U, O, D_ = np.array(S.UP), np.array(S.OUT), np.array(S.SIDE); n_ = lambda s: O * math.cos(s) + D_ * math.sin(s)
    wrap(arm_ax(.235, .035), S.OUT, S.SIDE, 0, 1.75, .011, p.M1, 13, 25, belly=.008, drop=.012)
    for j in range(3): [feather(at_(.110 + .045 * j, s, .026 - .003 * j), unit(U + n_(s) * (.30 + .10 * j)), n_(s), .165, .034, p.M2 if (i + j) % 3 == 0 else p.S2, i + 9 * j, .10, 0) for i, s in enumerate(np.linspace(-1.1, 1.1, 5 + j % 2))]
    volute(at_(.075, 0, .030), O, U, .032, .0115, 1, p.S1, 1.35, .030, 8); hand_lames(4, p.M1, .023); h = on_hand(.030, 0, .010)
    if h: lathe([(.014, -.002), (.016, .002), (.010, .006), (0, .008)], p.S5, h[0], h[1], 14)
    end()
elif which == "feet":
    dr = lambda s: np.array(S.Y * math.cos(s) + S.X * math.sin(s)); sh = lambda z, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .06) + o)))(Vector((-.153, .062, z)), S.Y * math.cos(s) + S.X * math.sin(s)); wrap(shin_ax(.405, .125), S.Y, S.X, math.pi, 1.6, .012, p.S3, 12, 21, belly=.004); wrap(shin_ax(.435, .120), S.Y, S.X, 0, 1.65, .017, p.M1, 14, 27, belly=.008, drop=.030, keel=.010)
    for sd in (1, -1): [feather(sh(z, sd * s, .030), unit(Z_ * .8 + dr(sd * s) * .55 - np.array(S.Y) * .45), dr(sd * s), L, .036, p.S2 if i % 2 else p.M2, i + 7 * sd + 20, .10, 0) for i, (z, s, L) in enumerate(((.250, 1.30, .195), (.215, 1.42, .185), (.180, 1.30, .175), (.145, 1.42, .160)))]
    Q = np.array([sh(z, s, .034) for z, s in ((.400, .10), (.350, -.18), (.335, .16), (.270, -.14), (.255, .18), (.170, 0))]); tube(Q, .0062 * np.array([.6, 1, 1, 1, .8, .2]), p.S5, "arc", 5, 6)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .013, p.M1, 9, 27, belly=.006, rimr=.0046)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .010 + .0045 * (3 - i), p.M1, 6, 21, belly=.004, rimr=.0042, thick=.006)
    for x in (-.040, 0, .040): tusk(np.array([[-.165 + x * .9, -.165, .058], [-.170 + x * 1.2, -.235, .058], [-.172 + x * 1.35, -.272, .012]]), .0185, p.M2, p.S1)      # talons
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.15, .010, p.M1, 6, 19, drop=.004); knee(p.M2); end()
elif which == "bow":                                                # two bronze wings, strung with lightning
    bl = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); it = np.interp
    yk = [0, .06, .12, .20, .30, .40, .50, .58, .64, .69, .735, .775, .80]; zk = [.004, .000, -.012, -.012, .006, .042, .100, .166, .222, .258, .272, .262, .238]; y = np.concatenate([np.linspace(0, .60, 34), np.linspace(.615, .80, 18)]); z = it(y, yk, zk)
    for _ in range(6): z[1:-1] = .5 * z[1:-1] + .25 * (z[:-2] + z[2:])
    rr = it(y, [0, .07, .12, .20, .45, .66, .80], [.0150, .0165, .0210, .0200, .0165, .0115, .0045])
    for sd in (1, -1):
        C = bl(np.stack([0 * y, sd * y, z], -1)); T = unit(np.gradient(C, axis=0)); e2 = np.cross(T, np.broadcast_to(X_, C.shape)); e2 *= np.sign(e2[:, 1:2] + 1e-9); loft(C, X_, e2, rr * .92, rr * 1.12, p.M2, "limb", 3.0, 12, .85); g_ = lambda at_, M=C: np.array([it(at_, y, M[:, k]) for k in range(3)])
        for i, at_ in enumerate(np.linspace(.115, .700, 13)): d = unit(g_(at_, T) * (.62 + .025 * i) - g_(at_, e2) * -.70 + X_ * .10 * (-1) ** i); [feather(g_(at_) + g_(at_, e2) * .006 + X_ * s_ * .008, d + X_ * s_ * .05, X_ * s_, (.215 - .008 * i) * (1 + .06 * math.sin(i * 2)), .026 - .0006 * i, p.S2 if i % 3 else p.M2, i + 20 * (s_ > 0) + 50 * (sd > 0), .05, 0, rows=8) for s_ in (1, -1)]
        for at_ in (.100, .330, .560): j = np.linspace(at_ - .010, at_ + .010, 5); Cj, Ej = (np.stack([it(j, y, M[:, k]) for k in range(3)], -1) for M in (C, e2)); o = np.array([.8, 1, 1.1, 1, .8]); loft(Cj, np.broadcast_to(X_, Cj.shape), Ej, (it(j, y, rr) + .0035) * o, (it(j, y, rr) * 1.15 + .0040) * o, p.S1, "band", 9)
        pearl(C[-1], .0125, p.S5, 14); [volute(g_(.095) + X_ * x * .016 + Y_ * -.006, (x, 0, 0), Z_ * sd, .026, .0090, x * sd, p.S4, 1.35, .024, 8) for x in (1, -1)]
        for i, (a0, a1) in enumerate(((.12, .36), (.36, .62), (.62, .79))): arc(g_(a0) - g_(a0, e2) * .021, g_(a1) - g_(a1, e2) * .014, .011, 60 + i + 5 * sd, .0024, 9, False)
    g = np.linspace(-.080, .080, 24); Cg = bl(np.stack([0 * g, g, it(abs(g), y, z)], -1)); bump = 1 + .05 * np.cos(g / .078 * 4.7); loft(Cg, X_, Y_, .0170 * bump, .0225 * bump, p.S3, "grip", 6.2)
    zs = .262; yn = .69; g = np.linspace(-yn, yn, 21); S_ = bl(np.stack([0 * g, g, np.full(21, zs - .012)], -1)); S_[0], S_[-1] = (bl(np.array([0, s * yn, it(yn, y, z) + .004])) for s in (-1, 1)); tube(S_, .0022, p.S5, "string", 6, 6); q = np.abs(g) < .07; tube(S_[q], .0036, p.S3, "string", 6, 14)
    end(views=SHIELD_V, target=(0, .08, 0), dist=3.6)
else:                                                               # a lightning rod for a staff: a ball of storm caught between three prongs, coils under it
    shaft(-.62, .50, .0135, p.S3, .003, vs=1.6); grip(-.105, .105, .0175, p.S3, flat=1.0, turns=12); lathe([(0, -.780), (.006, -.740), (.016, -.700), (.020, -.660), (.0190, -.640), (.0140, -.602)], p.S1, seg=14)
    for z in (-.42, -.20, .17): lathe([(.0145, z - .012), (.021, z - .006), (.023, z), (.021, z + .006), (.0145, z + .012)], p.S1, seg=16)
    q = np.linspace(0, 1, 12 * 11 + 1); tube(np.stack([.0225 * np.cos(q * 11 * TAU), .0225 * np.sin(q * 11 * TAU), .300 + .170 * q], -1), .0058, p.S1, "coil", 6, 8); lathe([(.016, .470), (.046, .488), (.050, .500), (.038, .514), (.018, .524)], p.M2, seg=24); lathe([(.015, .520), (.012, .560), (.016, .600), (.028, .612), (.020, .626), (0, .632)], p.M2, seg=16); c = np.array([0, 0, .735]); pearl(c, .062, p.S5, 26)
    tips = []
    for i in range(3): g = TAU * i / 3 + math.pi / 2; d = np.array([math.cos(g), math.sin(g), 0]); m = np.linspace(0, 1, 21); C = d * np.interp(m, [0, .25, .55, .8, 1], [.034, .104, .128, .100, .070])[:, None] + Z_ * np.interp(m, [0, .25, .55, .8, 1], [.500, .580, .735, .850, .930])[:, None]; [C.__setitem__(slice(1, -1), .5 * C[1:-1] + .25 * (C[:-2] + C[2:])) for _ in range(4)]; pipe(C, .0125 * np.interp(m, [0, .5, 1], [1, 1.05, .55]), p.M2, "prong", 6, 9); tips.append(C[-1]); pearl(C[-1], .0130, p.S1, 12); tusk(np.stack([C[-1], C[-1] + Z_ * .030 - d * .008, C[-1] + Z_ * .070 - d * .010]), .0090, p.S1); [feather(C[j] + d * .010, unit(d * .75 + Z_ * (.75 - .06 * j)), np.cross(d, Z_), .190 - .008 * j, .027, p.S2 if j % 4 else p.M2, i * 9 + j, .06, 0, rows=8) for j in (3, 6, 9, 12)]; arc(c + d * .060, C[14] - d * .008, .010, 80 + i, .0028, 7, False)
    for i in range(3): arc(tips[i], tips[(i + 1) % 3], .016, 90 + i, .0030, 8, False, away=Z_ * .02)
    for i in range(3): g = TAU * (i + .5) / 3 + math.pi / 2; d = np.array([math.cos(g), math.sin(g), 0]); volute(d * .058 + Z_ * .520, d, Z_, .030, .0105, 1 if i % 2 else -1, p.S4, 1.35, .030, 8)
    end(views=FACE_V, target=(0, 0, .14), dist=4.0)
