"""Blender (headless): the Lanternjaw Reaver: a deep-sea angler: wet blue-black hide, the open jaws of the fish for a helm, its lamp on a stalk, fins
along arms and back: make.py -- helm|chest|hands|feet|legs|sawfish|gaff. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def spike(b, d, L, r, place, bend=(0, 0, 0), n=7, sides=6):
    """a needle: a tooth, a fin's ray"""
    k = np.linspace(0, 1, n)[:, None]; b, d = np.asarray(b, float), unit(np.asarray(d, float)); tube(b + d * L * k + np.asarray(bend, float) * L * k ** 2, r * np.array([1, .96, .84, .68, .48, .26, .03])[np.linspace(0, 6, n).astype(int)], place, "tooth", sides, 6)


def fin(B, D, L, n, place, ray, rays=7, r=.0032, back=(0, 0, 0), scoop=.22, thick=.0022, rows=8):
    """a fin with spines: B = points along its foot, D = the way it stands at each, L = its height at each, back = how far its tips sweep"""
    B = np.asarray(B, float); D = unit(np.broadcast_to(np.asarray(D, float), B.shape)); m = len(B); L = np.broadcast_to(L, m); x = np.linspace(0, 1, m); web = 1 - scoop * np.sin(np.pi * ((x * (rays - 1)) % 1)); k = np.linspace(0, 1, rows)[:, None, None]; bk = np.asarray(back, float)
    P = B[None] + D[None] * (L * web)[None, :, None] * k + bk * (L * web)[None, :, None] * k ** 2; slab(P, thick, place, "fin", None, np.broadcast_to(np.asarray(n, float), P.shape))
    for i in range(rays):
        j = i / (rays - 1) * (m - 1); g = lambda A: np.array([np.interp(j, np.arange(m), A[:, c]) for c in range(3)]); spike(g(B) - g(D) * .004, g(D), np.interp(j, np.arange(m), L) * 1.10, r, ray, bk, 6, 5)


if which == "helm":
    dark_inside(p.S3, off=-.012)
    # the skull of the fish: upper jaw over the brow, the cheeks run down into the lower jaw, the mouth open between them
    AW = 1.18; low = lambda a: np.where(np.abs(a) < AW, 1.815 - .030 * (np.abs(a) / AW) ** 2.4, 1.580 + (1.785 - 1.580) * np.exp(-((np.abs(a) - AW) / .12) ** 2)); P, n = skull(low, .016, p.M1, rows=24, cols=81, keel=.014)
    a = np.linspace(-1.28, 1.28, 41); up = head(a, 1.818 - .034 * (np.abs(a) / 1.28) ** 2.2, .026, .050); tube(up, .0125 * (1 - .25 * (a / 1.28) ** 2), p.M1, "lip", 8, 7); lo = head(a, 1.600 + .075 * (np.abs(a) / 1.28) ** 2.0, .034, .056); k = np.linspace(0, 1, 9)[:, None]
    PJ = head(np.broadcast_to(a, (9, 41)), (1.604 + .078 * (np.abs(a) / 1.28) ** 2)[None] * (1 - k) + (1.548 + .050 * (np.abs(a) / 1.28) ** 2)[None] * k, .026 + .012 * np.sin(np.pi * k), .054 * (1 - .4 * k)); slab(PJ, .007, p.M1, "jaw", None, hn(PJ)); tube(lo, .0115, p.M1, "lip", 8, 7); tube(PJ[-1], .0045, p.S1, "rim", 6, 8)
    rng = np.random.default_rng(4)
    for i, x in enumerate(np.linspace(-1.10, 1.10, 15)):            # long needle teeth, irregular, pointing in and out
        L = (.060 + .044 * (i % 2) + rng.uniform(-.008, .008)) * (1 - .35 * abs(x) / 1.1); b = head(np.array(x), np.array(1.812 - .034 * (abs(x) / 1.28) ** 2.2), .028, .050); spike(b, -Z_ + nr(np.array(x)) * rng.uniform(-.02, .22), L, .0090, p.M2, nr(np.array(x)) * -.18)
    for i, x in enumerate(np.linspace(-1.02, 1.02, 13)): L = (.062 + .046 * ((i + 1) % 2) + rng.uniform(-.008, .008)) * (1 - .30 * abs(x) / 1.1); b = head(np.array(x), np.array(1.606 + .075 * (abs(x) / 1.28) ** 2), .036, .056); spike(b, Z_ + nr(np.array(x)) * rng.uniform(.02, .20), L, .0095, p.M2, nr(np.array(x)) * -.16)
    for sd in (1, -1):
        for j, (z_, w_) in enumerate(((1.735, .0052),)):            # the wearer's eyes, deep in the throat
            x = np.linspace(.14, .52, 9); E_ = np.stack([head(sd * x, z_ + e * w_ * np.sin(np.pi * np.clip((x - .10) / .46, 0, 1)) ** .6 + .020 * (x - .3), .004, .010) for e in (1, 0, -1)]); face(E_, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 9)[None], (3, 9)), np.broadcast_to(np.linspace(.8, .2, 3)[:, None], (3, 9))), -1), hn(E_), "eye")
        e = head(np.array(sd * .92), np.array(1.880), .022, .02); o = unit(nr(np.array(sd * .92)) + Z_ * .30); lathe([(.052, -.014), (.052, .006), (.041, .018), (.032, .014)], p.M1, e, o, 20); pearl(e + o * .010, .0345, p.S4, 18)                      # the fish's own pale eye
        for j in range(4): x = 1.60 + .20 * j; z = np.linspace(1.770 - .012 * j, 1.640 + .006 * j, 9); q = np.linspace(-1, 1, 9); C = head(sd * (x + .06 * (1 - q ** 2)), z, .024); tube(C, .0060 * (1 - .6 * np.abs(q)), p.S3, "gill", 6, 6)
        a_ = np.linspace(1.35, 2.15, 13); B = head(sd * a_, 1.790 + .030 * (a_ - 1.35) - .16 * (a_ - 1.35) ** 2, .018); fin(B, nr(sd * a_) + Z_ * .35 + Y_ * .8, .185 * np.sin(np.pi * np.linspace(.22, .92, 13)) ** .7, Z_, p.S2, p.M2, 6, .0050, Y_ * .20)
    m = 25; y = np.linspace(-.02, 1, m); an = y * 2.1; t = np.linspace(.18, np.pi * .80, m); C = np.stack([0 * t, .012 - .118 * np.cos(t), 1.858 + .092 * np.sin(t)], -1); C[:, 2] = np.where(t > np.pi / 2, 1.858 + .092 * np.sin(t) - .05 * np.clip(t - np.pi / 2, 0, 2) ** 2, C[:, 2]); C[:, 2] -= .026; d = np.stack([0 * t, -np.cos(t) * .6 + .45, np.sin(t) + .15], -1); fin(C, d, .190 * np.sin(np.pi * np.linspace(.16, .90, m)) ** .7, X_, p.S2, p.M2, 9, .0058, Y_ * .30)
    # the lure: a stalk that arches forward, the lamp hangs before the brow
    q = np.linspace(0, 1, 27); C = np.stack([.012 * np.sin(q * 5), -.055 - .330 * q ** 1.15, 1.945 + .255 * np.sin(q * 2.55) - .045 * q], -1); tube(C, .0165 * (1 - .60 * q), p.M1, "stalk", 9, 7); e = C[-1]; lathe([(.010, .014), (.028, .003), (.035, -.018), (.030, -.030)], p.M1, e, (0, 0, 1), 12); pearl(e - Z_ * .050, .0420, p.S5, 22)
    for i in range(5): g = TAU * i / 5; w = np.linspace(0, 1, 9)[:, None]; tube(e + np.array([math.cos(g), math.sin(g), 0]) * (.026 + .034 * np.sin(w * 2.6)) - Z_ * (.014 + .125 * w), .0038 * (1 - .8 * w[:, 0]), p.S5 if i % 2 else p.S2, "thread", 5, 6)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, -.06, 1.86), dist=2.9)
elif which == "chest":
    z = np.linspace(1.485, 1.105, 24); k = np.linspace(0, 1, 24)
    for i, (z0, z1, w0, w1) in enumerate(((1.490, 1.355, 1.28, 1.22), (1.375, 1.255, 1.24, 1.12), (1.275, 1.165, 1.12, 1.02), (1.185, 1.090, 1.00, .92))):         # hide plates that lie over one another like a lobster's tail
        zz = np.linspace(z0, z1, 7); kk = np.linspace(0, 1, 7)
        for m in (0, math.pi): plate(w0 + (w1 - w0) * kk, zz, .020 + .006 * (3 - i) * 0 + .012 * kk + (.022 if i < 2 else .010) * np.sin(np.pi * np.clip(.2 + .25 * i + .22 * kk, 0, 1)), p.M1, mid=m, keel=.016, drop=.030, cols=29, rim=.0036)
    for sd in (1, -1):
        for z_ in (1.33, 1.23, 1.13): band(np.concatenate([skin(np.array([[x]]), np.array([z_]), .034, False)[0] for x in sd * np.linspace(1.00, 2.14, 9)]), nr(sd * np.linspace(1.00, 2.14, 9)), .010, p.S3); stud(on_body(sd * 1.05, z_, .044), nr(np.array(sd * 1.05)), .0068, p.S1, 8)
        for i, z_ in enumerate(np.linspace(1.420, 1.130, 6)):       # ribs of teeth close over the breast
            x = .74 - .05 * i; spike(on_body(sd * x, z_, .050), -nr(np.array(sd * (x + 1.35))) * .9 + nr(np.array(sd * x)) * .30 - Z_ * .25, .118 - .008 * i, .0130, p.M2, nr(np.array(sd * .1)) * -.10, 8, 7)
        for i, z_ in enumerate(np.linspace(1.400, 1.140, 5)): pearl(on_body(sd * .95, z_, .052), .0085, p.S5, 10)
    c = on_body(0, 1.300, .066); lathe([(.064, -.008), (.069, .008), (.056, .019), (.047, .013)], p.S1, c, (0, -1, .1), 18); pearl(c + np.array([0, -.004, 0]), .0460, p.S5, 18); [spike(c + np.array([math.cos(g), 0, math.sin(g)]) * .063, (math.cos(g), -.7, math.sin(g)), .052, .0095, p.M2, (0, -.25, 0)) for g in np.linspace(0, TAU, 9)[:-1]]
    zz = np.linspace(1.455, 1.130, 21); B = np.stack([on_body(math.pi, x, .030) for x in zz]); fin(B, Y_ + Z_ * .55, .030 * np.sin(np.pi * np.linspace(.20, .90, 21)) ** .7, X_, p.S2, p.M2, 8, .0044, Z_ * -.10)
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.085, .960, .004, p.S4, .004, .003, 9)
    soft_panel(0, .42, 1.085, .430, .024, p.S4, .050, .010, 4, pin=5, point=.09, grow=0, cols=11, turn=True)
    for sd in (1, -1): soft_panel(sd * 1.12, .70, 1.085, .490, .020, p.S4, .062, .018, 5, pin=7, grow=0, cols=13, turn=True); soft_panel(sd * 2.48, .66, 1.085, .440, .020, p.S4, .062, .016, 5, pin=6, grow=0, cols=13, free=.12, turn=True)
    for sd in (1, -1):
        for i in range(3):
            for m in (.92, 1.84): a = 1.080 - i * .066; plate(np.full(6, .45 * (1 - .07 * i)), np.linspace(a, a - .088, 6), .032 + .012 * i + .016 * np.linspace(0, 1, 6), p.M1, mid=sd * m, keel=.008, drop=.028, cols=15, rim=.0040, hang=True, narrow=True)
        a_ = np.linspace(.80, 1.95, 15); B = np.stack([skin(np.array([[sd * x]]), np.array([1.030]), .060)[0, 0] for x in a_]); fin(B, nr(sd * a_) * 1.1 - Z_ * .55, .200 * np.sin(np.pi * np.linspace(.22, .82, 15)) ** .6, nr(np.array(sd * 1.35)), p.S2, p.M2, 7, .0052, (0, .10, 0))
    for x, L in ((.26, .125), (-.30, .185)):                         # small lamps on lines
        n_ = nr(np.array(x))
        def lamp(P, n_=n_): e = P[-1]; q = unit(P[-1] - P[0]); s_ = np.cross(q, n_); tube(np.linspace(P[0], e, 13), .0034, p.S3, "line", 5, 12); lathe([(0, -.008), (.012, -.002), (.016, .008), (.012, .014)], p.M1, e, q, 12); pearl(e + q * .028, .0195, p.S5, 14); [tube(np.array([e + (n_ * math.cos(g) + s_ * math.sin(g)) * (.014 + .009 * math.sin(w * 2.8)) + q * (.008 + .072 * w) for w in np.linspace(0, 1, 6)]), .0019, p.S2, "thread", 5, 5) for g in np.linspace(0, TAU, 5)[:-1]]
        soft.swing(on_body(x, 1.070, .062), -Z_ + n_ * .14, L, 4, lamp)
    z = np.linspace(1.625, 1.475, 8); T = np.broadcast_to(np.linspace(-np.pi, np.pi, 53), (8, 53)); P = skin(T, z, .024, False) + nr(T) * (.030 * np.linspace(1, 0, 8) ** 2)[:, None, None]; slab(P, .006, p.M1, "gorget", None, nr(T)); tube(P[0], .0055, p.S1, "rim", 6, 10)
    for i, x in enumerate(np.linspace(-np.pi, np.pi, 23)[:-1]): spike(P[0][int(round((x + np.pi) / TAU * 52))], Z_ + nr(np.array(x)) * .55, .040 + .014 * (i % 2), .0052, p.M2, nr(np.array(x)) * -.2, 6, 5)
    for sd in (1, -1):                                              # shoulders: the head of the fish, teeth over the arm, fins that rise from it
        lames(sd, ((.185, .272, .096, .108, 1.65), (.110, .210, .106, .122, 1.75), (-.085, .150, .076, .150, 1.95)), p.M1, rim=.0050); D1 = np.array(d1) * [sd, 1, 1]
        for i, x in enumerate(np.linspace(-1.35, 1.35, 11)): spike(on_sh(sd, .150, x, .150), D1 * 1.0 + out_sh(sd, x) * .30, .086 + .040 * (i % 2), .0115, p.M2, out_sh(sd, x) * -.26, 7, 6)
        for i, x in enumerate(np.linspace(-1.2, 1.2, 8)): spike(on_sh(sd, .272, x, .108), D1 * 1.0 + out_sh(sd, x) * .30, .036, .0056, p.M2, out_sh(sd, x) * -.2, 6, 6)
        for x0, L_, w_ in ((-.05, .190, .75), (.95, .120, .5), (-1.00, .120, .5)):
            t_ = np.linspace(-.055, .130, 17); B = np.stack([on_sh(sd, x, x0, .118 + .020 * i_) for i_, x in zip(np.sin(np.linspace(0, np.pi, 17)), t_)]); fin(B, out_sh(sd, x0) + Z_ * .25, 1.75 * L_ * np.sin(np.pi * np.linspace(.24, .90, 17)) ** .7, np.cross(D1, out_sh(sd, x0)), p.S2, p.M2, 6, .0064, D1 * .30)
        for x in (.45, -.50): b = on_sh(sd, .070, x, .150); o = out_sh(sd, x); lathe([(.026, -.008), (.027, .004), (.020, .010), (.016, .008)], p.M1, b, o, 14); pearl(b + o * .006, .0165, p.S4, 12)
        for x in np.linspace(-1.1, 1.1, 5): pearl(on_sh(sd, .215, x, .122), .0075, p.S5, 10)
    P, n = belt(1.090, .034, .026, p.S3); c = P[40] + n[40] * .004; [spike(c + X_ * x + Z_ * .010, (0, -.35, -1), .062 - .5 * abs(x), .0070, p.M2, (0, .2, 0)) for x in np.linspace(-.054, .054, 7)]; tube(sag(c + X_ * -.070 + Z_ * .012, c + X_ * .070 + Z_ * .012, -.006, 9) - Y_ * .004, .0080, p.S1, "jaw", 7, 6)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.16), dist=3.4)
elif which == "hands":
    O, D_, U = np.array(S.OUT), np.array(S.SIDE), np.array(S.UP); at_ = lambda t, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .05) + o)))(S.W + S.UP * t, S.OUT * math.cos(s) + S.SIDE * math.sin(s)); dir_ = lambda s: O * math.cos(s) + D_ * math.sin(s)
    for i, (t0, t1) in enumerate(((.250, .165), (.190, .105), (.130, .030))): wrap(arm_ax(t0, t1), S.OUT, S.SIDE, 0, 2.10, .013 + .005 * (2 - i), p.M1, 7, 27, belly=.008, drop=.010, rimr=.0032)
    t = np.linspace(.055, .235, 17); B = np.stack([at_(x, 0, .022) for x in t]); fin(B, O + U * .55, .170 * np.sin(np.pi * np.linspace(.20, .92, 17)) ** .7, D_, p.S2, p.M2, 7, .0052, U * .20)
    for s in (.85, -.85): [pearl(at_(x, s, .020), .0068, p.S5, 10) for x in (.065, .110, .155, .200)]
    hand_lames(4, p.M1, .024)
    for s in (-.030, -.010, .010, .030):
        h = on_hand(.075, s, .006)
        if h: spike(h[0], -U + h[1] * .35, .040, .0048, p.M2, h[1] * -.25)
    end()
elif which == "feet":
    dr = lambda s: np.array(S.Y * math.cos(s) + S.X * math.sin(s)); sh = lambda z, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .06) + o)))(Vector((-.153, .062, z)), S.Y * math.cos(s) + S.X * math.sin(s)); wrap(shin_ax(.400, .130), S.Y, S.X, math.pi, 1.40, .010, p.S3, 10, 19)
    for i, (z0, z1) in enumerate(((.420, .310), (.335, .225), (.250, .125))): wrap(shin_ax(z0, z1), S.Y, S.X, 0, 1.70, .016 + .003 * (2 - i), p.M1, 7, 25, belly=.006, drop=.020, keel=.012, rimr=.0032)
    for s, L_ in ((2.0, .135), (-2.0, .135)): z = np.linspace(.180, .385, 15); fin(np.stack([sh(x, s, .014) for x in z]), dr(s) + Z_ * .5, L_ * np.sin(np.pi * np.linspace(.2, .92, 15)) ** .7, np.cross(dr(s), Z_), p.S2, p.M2, 6, .0050, Z_ * .2)
    for i, s in enumerate(np.linspace(-1.1, 1.1, 7)): spike(sh(.408, s, .020), Z_ + dr(s) * .40, .038 + .014 * (i % 2), .0052, p.M2, dr(s) * -.2, 6, 5)
    [pearl(sh(z_, s, .026), .0066, p.S5, 10) for s in (.75, -.75) for z_ in (.180, .235, .290, .345)]
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.M1, 9, 27, belly=.006, rimr=.0042)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .010 + .0045 * (3 - i), p.M1, 6, 21, belly=.004, rimr=.0038, thick=.006)
    lathe([(.050, -.016), (.050, .000), (.045, .014), (.031, .025), (.013, .030), (0, .0305)], p.M1, (-.179, -.172, .042), (-.10, -1, -.10), 18)
    [spike((-.179 + x, -.188 + 1.6 * abs(x) ** 1.3, .040), (x * 5, -1, .10), .048, .0080, p.M2, (0, 0, -.3)) for x in np.linspace(-.036, .036, 5)]; end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)
    wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.10, .010, p.M1, 6, 19, drop=.004); r0 = knee(p.M1); F, D_, s_ = np.array(S.F), np.array(S.D), np.array(S.S); c = np.array(S.KNEE + S.F * (r0 + .010)); [spike(c + s_ * x + D_ * (.030 - 8 * x * x), F * .8 + D_ * .7 + s_ * x * 8, .050 - .3 * abs(x), .0066, p.M2, D_ * -.2) for x in np.linspace(-.036, .036, 5)]
    end()
elif which == "sawfish":                                            # the saw of a sawfish on a long grip
    grip(-.270, .130, .0170, p.S3, flat=1.1, turns=22); lathe([(.015, -.266), (.026, -.280), (.028, -.300), (.018, -.318), (0, -.322)], p.S1); [spike((0, 0, -.312), (0, math.cos(g) * .8, -1), .060, .0080, p.M2, (0, -math.cos(g) * .2, 0)) for g in (0, math.pi)]
    z = np.linspace(.165, 1.230, 45); k = (z - z[0]) / (z[-1] - z[0]); w = np.interp(k, [0, .05, .5, .92, .975, 1], [.050, .056, .046, .037, .028, .004]); y = np.linspace(-1, 1, 13)
    for s in (1, -1): P = np.stack([np.broadcast_to(s * (.0145 * (1 - .45 * k[:, None]) * (1 - np.abs(y[None]) ** 2.4) + .0010), (45, 13)), w[:, None] * y[None], np.broadcast_to(z[:, None], (45, 13))], -1); face(P, np.stack(put(p.M1, np.broadcast_to(.02 + .96 * (y[None] + 1) / 2, (45, 13)), np.broadcast_to(.98 - .96 * k[:, None], (45, 13))), -1), np.broadcast_to(X_ * s, P.shape), "saw")
    for sd in (1, -1):
        for i, zz in enumerate(np.linspace(.235, 1.190, 19)):       # its teeth, flat and wide
            g = (zz - z[0]) / (z[-1] - z[0]); L = (.060 - .022 * g) * (1.12 if i % 2 else .92); q = np.linspace(0, 1, 7); C = np.stack([0 * q, sd * (np.interp(g, k, w) - .006 + L * q), zz + .010 * q + .016 * q ** 2], -1); leafy(C, np.stack([0 * q, 0 * q, .0125 * np.interp(q, [0, .5, .85, 1], [1, .78, .42, .03])], -1), X_, p.M2, "tooth", cup=.0, thick=.0075, cols=5)
        for i, zz in enumerate(np.linspace(.270, 1.080, 10)): pearl((sd * .0135, 0, zz), .0088 - .0025 * i / 9, p.S5, 10)
    lathe([(.018, .118), (.034, .130), (.030, .150), (.040, .166), (.030, .180)], p.S1)
    for sd in (1, -1): zz = np.linspace(.128, .215, 11); fin(np.stack([0 * zz, sd * (.026 + .22 * (zz - .128)), zz], -1), np.stack([0 * zz, sd * np.ones(11), np.linspace(-.35, .45, 11)], -1), .118 * np.sin(np.pi * np.linspace(.35, .80, 11)), X_, p.S2, p.M2, 5, .0050, (0, 0, .15), thick=.004); c = np.array([sd * .030, 0, .152]); lathe([(.026, -.008), (.027, .004), (.021, .010)], p.S1, c, (sd, 0, 0), 16); pearl(c + X_ * sd * .004, .0190, p.S5, 14)
    for i in range(3): q = np.linspace(0, 1, 13); strand(np.stack([.012 * np.sin(q * 5 + i), .016 * (i - 1) + .010 * np.sin(q * 4 + i * 2), -.318 - .150 * q - .02 * i * q], -1), .0085 * (1 - .8 * q), X_, p.S2, seed=i)
    end(views=EDGE_V, target=(0, 0, .45), dist=3.9)
else:                                                               # a gaff: a cleaving blade that ends in a barbed hook
    grip(-.115, .105, .0160, p.S3, flat=1.15, turns=13); lathe([(.0145, -.112), (.025, -.122), (.026, -.138), (.016, -.152), (0, -.155)], p.S1); pearl((0, 0, -.160), .0150, p.S5, 12)
    q = np.linspace(0, 1, 37); th = np.pi * 1.30 * np.clip((q - .56) / .44, 0, 1); Zs = np.where(q < .56, .150 + .445 * q / .56, .595 + .095 * np.sin(th)); Ys = np.where(q < .56, -.030 * np.sin(q / .56 * np.pi), .095 - .095 * np.cos(th)); C = np.stack([0 * q, Ys, Zs], -1); T = unit(np.gradient(C, axis=0)); N = np.cross(T, X_); w = np.interp(q, [0, .10, .45, .60, .80, .95, 1], [.022, .030, .040, .036, .026, .012, .001]); sh = np.interp(q, [0, .5, .7, 1], [.010, .012, .004, 0])
    leafy(C - N * sh[:, None], N * w[:, None], X_, p.M1, "blade", cup=.0, thick=.0110, cols=9); tube(C - N * (sh - w * .98)[:, None] * 1.0, .0024, p.S1, "edge", 5, 9)
    b = C[33]; spike(b, unit(-T[33] * .9 - N[33] * np.sign(-N[33][1]) * .9), .046, .0070, p.M2)
    for i, x in enumerate((6, 9, 12, 15, 18)): b = C[x] - N[x] * (sh[x] + w[x] * .92); spike(b, -N[x] - T[x] * .5, .034 + .004 * (i % 2), .0068, p.M2, -T[x] * .3)
    for i in (5, 8, 11, 14, 17, 20): [pearl(C[i] + X_ * s * .0055, .0070, p.S5, 10) for s in (1, -1)]
    lathe([(.016, .100), (.030, .110), (.028, .128), (.034, .142), (.022, .156)], p.S1); zz = np.linspace(.112, .160, 9); fin(np.stack([0 * zz, .024 + 0 * zz, zz], -1), np.stack([0 * zz, 1 + 0 * zz, np.linspace(-.9, -.1, 9)], -1), .092 * np.sin(np.pi * np.linspace(.4, .8, 9)), X_, p.S2, p.M2, 4, .0044, (0, 0, -.25), thick=.004); end(views=EDGE_V, target=(0, .04, .26), dist=2.5)
