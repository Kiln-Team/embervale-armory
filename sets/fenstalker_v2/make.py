"""Blender (headless): the Fen Stalker's second version, a frilled lizard: an orange frill round the neck, a lizard's jaw over the hood, horn scales, vials of
glow dust that swing at the belt: make.py -- hood|chest|hands|feet|legs. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which); cnt_ = [0]


def scale(b, d, n, ln, wd, r, bend=.10, lift=.10):
    """one broad horn scale, its free end standing off a little"""
    cnt_[0] += 1; feather(np.array(b), d, n, ln, wd, r, cnt_[0], bend, 0, lift, 8, .55)


def fan(B, D, L, r, spine, sag_=.16, sp=.0050, rows=9, sub=6):
    """a membrane between spines: B = their roots, D = the way each points, L = their lengths; the edge hangs in between them"""
    B, D, L = np.asarray(B, float), unit(np.asarray(D, float)), np.asarray(L, float); m = len(B); x = np.linspace(0, m - 1, (m - 1) * sub + 1); f = lambda A: np.stack([np.interp(x, range(m), A[:, a]) for a in range(3)], -1); b, d, ln = f(B), unit(f(D)), np.interp(x, range(m), L)
    ln = ln * (1 - sag_ * np.sin(np.pi * (x % 1)) ** .8); k = np.linspace(0, 1, rows)[:, None, None]; G = b[None] + d[None] * ln[None, :, None] * k; n = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); G = G - n * (.012 * np.sin(np.pi * (x % 1)) ** 2)[None, :, None] * k
    slab(G, .0030, r, "frill", np.stack(np.broadcast_arrays(np.linspace(.02, .98, len(x))[None], .98 - .96 * k[..., 0]), -1), n)
    for i in range(m): q = np.linspace(0, 1.07, 9)[:, None]; tube(B[i] + D[i] * L[i] * q, sp * (1.15 - .85 * q[:, 0]), spine, "spine", 6, 7)


if which == "hood":
    dark_inside(p.S3, off=-.010); skull(lambda a: np.where(np.abs(a) < 1.02, 1.812, 1.598 + .214 * np.exp(-((np.abs(a) - 1.02) / .12) ** 2)), .016, p.M2, rows=24, cols=81, rim=None, fold=.003)
    a = np.linspace(-1.12, 1.12, 41); k = np.linspace(0, 1, 13)[:, None]; P = head(a[None], 1.722 + .012 * np.abs(a[None]) - .150 * k, .010 + .004 * np.sin(a[None] * 6 + 7 * k), .034 * np.sin(np.pi * (.25 + .5 * k))); P[..., 0] *= 1 - .30 * k ** 1.5; P[..., 1] += .030 * k ** 2; slab(P, .004, p.S2, "veil", None, hn(P))                       # the veil
    # the lizard's upper jaw lies over the brow and juts out in front
    q = np.linspace(0, 1, 17); C = np.stack([0 * q, -.020 - .275 * q, 1.888 - .012 * q - .085 * q ** 2.2], -1); W_ = np.interp(q, [0, .25, .5, .8, 1], [.122, .140, .112, .066, .036]); H_ = np.interp(q, [0, .25, .5, .8, 1], [.034, .044, .040, .030, .018]); T = unit(np.gradient(C, axis=0)); U_ = np.cross(np.broadcast_to(X_, T.shape), T); U_ = U_ * np.sign(U_[:, 2:3]); loft(C, X_, U_, W_, H_, p.M1, "jaw", 1.6, 24, .75)
    ball_ = C[-1]; lathe([(0, -.012), (.030, -.010), (.036, 0), (.030, .010), (.016, .018), (0, .021)], p.M1, ball_, unit(C[-1] - C[-2]), 18)      # the nose closes the snout
    for sd in (1, -1):
        for i in range(8): x = .34 + .085 * i; c = np.array([np.interp(x, q, C[:, a_]) for a_ in range(3)]); w_ = np.interp(x, q, W_); b = c + X_ * sd * w_ * .86 - Z_ * np.interp(x, q, H_) * .62; tusk(b + (np.array([0, -.10, -1]) * (.030 + .010 * (i % 3 == 1)) * np.linspace(0, 1, 7)[:, None]), .0068, p.S4, None, 8)
        c = np.array([np.interp(.40, q, C[:, a_]) for a_ in range(3)]); e = c + np.array([sd * .086, 0, .026]); n = unit(np.array([sd * .85, -.35, .45])); lathe([(.026, -.008), (.028, .004), (.022, .012)], p.S1, e, n, 18); lathe([(.022, .006), (.015, .016), (0, .020)], p.S5, e, n, 16)
        c = np.array([np.interp(.97, q, C[:, a_]) for a_ in range(3)]); stud(c + np.array([sd * .016, -.004, .014]), unit(np.array([sd * .5, -.6, .6])), .0060, p.S3, 8)
        t = np.linspace(-1, 1, 9); tube(head(sd * (.34 + .15 * t), 1.776 + .005 * t, .006, .020), .0074 * (1 - .75 * t ** 2), p.S5, "eye", 7, 5)
        for i in range(5): scale(head(np.array(sd * (1.32 + .22 * i)), np.array(1.835 - .012 * i), .020), np.array([sd * .55, .55, .20 - .12 * i]), hn(head(np.array(sd * (1.32 + .22 * i)), np.array(1.835 - .012 * i))), .150 - .010 * i, .0370, p.S4, .06, .20)       # scales swept back from the temples
    for i in range(8): z = 1.898 - .036 * i if i > 1 else 1.904; b = head(np.array(np.pi), np.array(min(z, 1.900)), .016) if i > 0 else np.array([0, .030, 1.914]); scale(b, unit(np.array([0, .75 + .02 * i, .75 - .13 * i])), unit(np.array([0, .75, -.6])) * -1, .185 - .010 * i, .0520, p.S4, .04, .10)                                       # the crest
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, -.02, 1.80), dist=2.4)
elif which == "chest":
    z = np.linspace(1.470, 1.115, 16); k = np.linspace(0, 1, 16)
    for m in (0, math.pi): plate(1.28 - .10 * np.sin(np.pi * k), z, .014 + .014 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.S4, mid=m, drop=.014, cols=31)
    # the frill: spines with a skin between them, from collarbone to collarbone behind the neck
    A_ = np.linspace(-1.95, 1.95, 13); B = np.array([on_body(np.pi + x, 1.515 - .030 * abs(x) / 1.95, .046) for x in A_]); D = np.array([unit(nr(np.array(np.pi + x)) * (.80 + .25 * abs(x) / 1.95) + Z_ * (.95 - .30 * abs(x) / 1.95)) for x in A_]); fan(B, D, .330 - .110 * (np.abs(A_) / 1.95) ** 1.6, p.M1, p.S2, .17, .0085)
    tube(B, .0130, p.S3, "root", 8, 9); collar(1.470, 1.600, .016, p.M2, p.S3, .012)
    # the skirt: indigo cloth that moves, scales over the hips
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.085, .960, .004, p.M2, .004, .003, 9)
    soft_panel(0, .40, 1.085, .420, .024, p.M2, .046, .012, 4, point=.10, grow=0, cols=11)
    for sd in (1, -1): soft_panel(sd * 1.10, .70, 1.085, .500, .022, p.M2, .060, .020, 5, point=.05, pin=6, grow=0, cols=13); soft_panel(sd * 2.47, .67, 1.085, .410, .022, p.M2, .060, .018, 5, point=.06, grow=0, cols=13, free=.12)
    for sd in (1, -1):
        for j, (z_, n_c) in enumerate(((.965, 4), (1.020, 5), (1.075, 4))):
            for i in range(n_c): x = sd * (1.42 + (i - (n_c - 1) / 2) * .27); b = skin(np.array([[x]]), np.array([z_]), .036 + .008 * j)[0, 0]; scale(b, -Z_ + nr(np.array(x)) * .14, nr(np.array(x)), .125, .0400, p.S2, .06, .06)
    P, n = belt(1.095, .040, .034, p.S3); belt(1.132, .007, .040, p.S1); belt(1.058, .007, .040, p.S1); c = P[40] + n[40] * .006; lathe([(.044, -.002), (.046, .008), (.034, .016), (0, .018)], p.S1, c, n[40], 20); lathe([(.022, .014), (.016, .024), (0, .028)], p.S5, c, n[40], 14)
    s = np.linspace(-1, 1, 65); th = s * np.pi; Q_ = np.concatenate([skin(np.array([[a_]]), np.array([z_]), .040, False)[0] for a_, z_ in zip(th, 1.300 - .150 * np.sin(th))]); band(Q_, nr(th), .0185, p.S3)
    for a_, L in ((.50, .115), (.68, .150), (-.56, .135)):          # vials of glow dust on cords
        n_ = nr(np.array(a_))
        def vial(P, n_=n_): e = P[-1]; q = unit(P[-1] - P[0]); tube(np.linspace(P[0], e, 11), .0032, p.S3, "cord", 5, 12); lathe([(0, -.006), (.012, -.004), (.013, .008), (.010, .012)], p.S1, e, q, 12); lathe([(.010, .010), (.017, .022), (.019, .042), (.014, .060), (0, .066)], p.S5, e, q, 14); [tube(np.array([e + q * .010 + s_ * .012, e + q * .040 + s_ * .0205, e + q * .066 + s_ * .003]), .0018, p.S1, "cage", 5, 4) for s_ in (n_, -n_, np.cross(q, n_), -np.cross(q, n_))]
        soft.swing(on_body(a_, 1.078, .062), -Z_ + n_ * .14, L, 4, vial)
    for sd in (1, -1):                                              # shoulders: broad horn scales, the upper ones standing up like a lizard's back
        for j, t in enumerate((.270, .215, .160, .105, .050, -.005)):
            m = 7 - (j % 2); r_ = .104 + .030 * math.exp(-((t - .03) / .10) ** 2)
            for i in range(m): x = (i - (m - 1) / 2) * .56; scale(on_sh(sd, t, x, r_), np.array(d1) * [sd, 1, 1] + out_sh(sd, x) * .16, out_sh(sd, x), .150, .0560, p.S2, .08, .10)
        big = 1.0 if sd > 0 else .72
        for i, (t, L) in enumerate(((-.030, .200), (.030, .235), (.090, .200), (.150, .150))): scale(on_sh(sd, t, 0, .130 - .004 * i), out_sh(sd, 0, .55 + .10 * i), np.array(d1) * [-sd, -1, -1] + 0, L * big, .0500, p.S2, .05, .05)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.16), dist=3.3)
elif which == "hands":
    U, O, Q = np.array(S.UP), np.array(S.OUT), np.array(S.SIDE); wrap(arm_ax(.235, .030), S.OUT, S.SIDE, 0, 1.95, .010, p.M1, 14, 27, belly=.006, drop=.010)
    for j, t in enumerate((.090, .135, .180, .225)):
        for i in range(4 - j % 2): s = (i - (3 - j % 2) / 2) * .58; c = S.W + S.UP * t; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); scale(np.array(c + d * ((reach(c, d) or .05) + .018)), -U + np.array(d) * .14, np.array(d), .095, .0350, p.S4, .06, .08)
    T_ = np.linspace(.060, .240, 6); B = np.array([np.array(S.W + S.UP * t + S.OUT * ((reach(S.W + S.UP * t, S.OUT) or .05) + .022)) for t in T_]); fan(B, np.array([O * (1.0 - .10 * i) + U * (.35 + .22 * i) for i in range(6)]), np.interp(T_, [.06, .16, .24], [.060, .120, .165]), p.M2, p.S4, .18, .0050)       # a fin along the forearm
    for k0 in (.045, .215): coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0085, .016, p.S3)
    for i, s in enumerate((-.024, 0, .024)):
        h = on_hand(.050, s, .006)
        if h: scale(h[0] - U * 0, unit(-U + np.array(h[1]) * .20), np.array(h[1]), .052, .0165, p.S4, .06, .08)
    end()
elif which == "feet":
    wrap(shin_ax(.440, .110), S.Y, S.X, 0, 1.70, .016, p.M1, 14, 27, belly=.010, drop=.018, keel=.010); coil(shin_ax(.460, .115), S.Y, S.X, -2.8, -2.8 + TAU * 4.6, .03, .93, .0235, .004, p.S2, 280, .0032, .0022)
    for j, z in enumerate((.255, .315, .375, .430)):
        for i in range(3 - j % 2): s = (i - (2 - j % 2) / 2) * .62; c = Vector((-.153, .062, z)); d = S.Y * math.cos(s) + S.X * math.sin(s); scale(np.array(c + d * ((reach(c, d) or .06) + .030)), -Z_ + np.array(d) * .12, np.array(d), .120, .0430, p.S4, .06, .08)
    for z in (.400, .170): coil(shin_ax(z, z - .001), S.Y, S.X, -math.pi, math.pi, 0, 1, .0095, .022, p.S3)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.S3, 9, 27, belly=.006, rimr=.0040)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .008 + .0035 * (3 - i), p.M1, 6, 21, belly=.004, rimr=.0036, thick=.006)
    lathe([(.047, -.016), (.046, .000), (.041, .012), (.029, .021), (.012, .026), (0, .0265)], p.S3, (-.179, -.172, .040), (-.10, -1, -.10), 18)
    for x in (-.030, 0, .030): q = np.linspace(0, 1, 9)[:, None]; tusk(np.array([-.182 + x, -.176, .050]) + np.array([x * .4, -.062, .012]) * q - Z_ * .036 * q ** 2, .0105, p.S4, None, 9)                                          # claws
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    r0 = knee(p.M1); F, D_, s_ = np.array(S.F), np.array(S.D), np.array(S.S); c = np.array(S.KNEE + S.F * (r0 + .008)); [scale(c + s_ * x + D_ * y, -D_ + F * .25, F, .085, .0300, p.S4, .06, .10) for x, y in ((-.024, 0), (.024, 0), (0, .022))]; end()
