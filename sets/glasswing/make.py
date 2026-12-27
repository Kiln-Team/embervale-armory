"""Blender (headless): the Glasswing Skirmisher: a dragonfly: a helm of two great eyes, four glass wings folded down the back, green lacquer, bamboo:
make.py -- helm|chest|hands|feet|legs|bow|knife. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import body_kit
body_kit.STIFF = lambda x, y, z: y > .205 and x > .09 and z < 1.62
which = sys.argv[-1]; p = begin(ME, which)


def glass(b, d, lead, L, w, seed=0, bow=.05, thick=.0022, rows=25, cols=11, r=.0036):
    """an insect's wing: b = its root, d = along it, lead = the side of its strong front edge; bow = how far it arches out of its plane"""
    d = unit(np.asarray(d, float)); s = np.asarray(lead, float); s = unit(s - d * s.dot(d)); n = np.cross(d, s); k = np.linspace(0, 1, rows); f = np.interp(k, [0, .06, .18, .35, .60, .80, .92, .98, 1], [.05, .14, .42, .70, .95, 1, .82, .48, .16]); front = np.interp(k, [0, .1, .5, .85, 1], [.03, .06, .10, .08, -.10]); q = np.linspace(-1, 0, cols)
    P = np.asarray(b, float) + d * (L * k)[:, None, None] + s * (w * (front[:, None] + (f + .03)[:, None] * q[None]))[..., None] + n * (L * bow * np.sin(np.pi * k * .85)[:, None] + w * .035 * np.sin(q[None] * np.pi * 3) * f[:, None])[..., None]; slab(P, thick, p.S2, "wing", np.stack(np.broadcast_arrays(.02 + .96 * (1 + q[None]), .98 - .96 * k[:, None]), -1), np.broadcast_to(n, P.shape))
    tube(P[:, -1], r * np.interp(k, [0, .5, 1], [1.5, 1, .45]), p.S1, "vein", 6, 8); tube(P[:, 6], r * .55 * (1.3 - k), p.S1, "vein", 4, 8); j = int(rows * .86); loft(P[j - 2:j + 2, -1] - s * w * .035, n, s, np.full(4, r * .9), np.array([.3, 1, 1, .3]) * w * .035, p.S5, "spot", 4, 6)
    lathe([(r * 1.2, -.012), (r * 3.2, -.004), (r * 3.4, .008), (r * 1.6, .022)], p.S1, b, d, 10); return P


def dome(c, n, up, ru, rs, h, place, rows=13, cols=33, part="dome"):
    n = unit(np.asarray(n, float)); up = np.asarray(up, float); up = unit(up - n * up.dot(n)); s = np.cross(up, n); a = np.linspace(0, TAU, cols)[None]; k = np.linspace(.03, 1.12, rows)[:, None] * np.pi / 2; P = np.asarray(c, float) + (up * np.cos(a)[..., None] * ru + s * np.sin(a)[..., None] * rs) * np.sin(k)[..., None] + n * (h * np.cos(k))[..., None]
    nn = unit(n * np.cos(k)[..., None] + (up * np.cos(a)[..., None] + s * np.sin(a)[..., None]) * np.sin(k)[..., None]); face(P, np.stack(put(place, .5 + .48 * np.sin(k) * np.sin(a), .5 + .48 * np.sin(k) * np.cos(a)), -1), nn, part); return P


if which == "helm":
    dark_inside(p.S3, off=-.010); AW = .42; low = lambda a: np.where(np.abs(a) < AW, 1.812 - .02 * (np.abs(a) / AW) ** 2, 1.594 + (1.780 - 1.594) * np.exp(-((np.abs(a) - AW) / .26) ** 2)); skull(low, .010, p.M1, rows=22, cols=81, keel=.010)
    for sd in (1, -1):                                              # the eyes meet on the brow
        o = unit(nr(np.array(sd * .74)) + Z_ * .42); c = head(np.array(sd * .74), np.array(1.862), -.012, .0); P = dome(c, o, Z_ + X_ * sd * -.42, .094, .070, .054, p.M2, 15, 41, "eye"); tube(P[-2], .0048, p.S1, "rim", 7, 10)
        b = head(np.array(sd * .16), np.array(1.912), .018); q = np.linspace(0, 1, 19); C = b + np.stack([sd * (.030 * q + .075 * q ** 2), -.085 * np.sin(q * 2.6) + .200 * q ** 2.2, .150 * np.sin(q * 1.9) - .015 * q ** 3], -1); tube(C, .0050 * (1.1 - .85 * q), p.S1, "feeler", 7, 7); [tube(np.stack([C[j], C[j] + np.array([sd * .012, .006, .016]) * (1.2 - .5 * q[j])]), np.array([.0014, .0004]), p.S1, "feeler", 4, 5) for j in range(7, 18, 2)]
    a = np.linspace(-1, 1, 41); k = np.linspace(0, 1, 16)[:, None]; top, bot = 1.788 - .030 * np.abs(a) ** 1.6, 1.565 + .050 * np.abs(a) ** 1.4; w_ = .46 + .52 * np.clip(k * 1.7, 0, 1); P = head(a[None] * w_, top[None] + (bot - top)[None] * k, .016 + .010 * np.sin(np.pi * k), .034 * np.sin(np.pi * np.clip(k * .8 + .15, 0, 1))); slab(P, .005, p.M1, "mask", None, hn(P)); tube(hoop(P), .0036, p.S1, "rim", 6, 8)
    for sd in (1, -1):                                              # jaws that close over the mouth
        for z_, L, w0 in ((1.640, .088, .017),): q = np.linspace(0, 1, 12); C = np.array([head(np.array(sd * (.74 - .66 * x)), np.array(z_ + .030 - .078 * x ** 1.3), .026 + .012 * math.sin(x * np.pi), .040) for x in q]); loft(C, Z_, hn(C), w0 * np.interp(q, [0, .3, .8, 1], [.7, 1, .5, .08]), .0065 * (1.1 - .7 * q), p.M1, "jaw", 4, 9, .8); [tube(C[j] - Z_ * w0 * .7 + np.array([[0, 0, 0], [0, 0, -.009], [0, 0, -.015]]), np.array([.0032, .0022, .0004]), p.S1, "tooth", 5, 5) for j in (5, 7, 9)]
    for x, z_, r in ((0, 1.850, .0085), (-.12, 1.828, .0068), (.12, 1.828, .0068)): b = head(np.array(x), np.array(z_), .012, .012); lathe([(r, -r * .6), (r * .92, r * .4), (r * .6, r * .8), (0, r)], p.S5, b, nr(np.array(x)), 14); tube(b + r * 1.05 * (Z_ * np.cos(np.linspace(0, TAU, 19))[:, None] + np.cross(Z_, nr(np.array(x))) * np.sin(np.linspace(0, TAU, 19))[:, None]), .0020, p.S1, "rim", 5, 8)      # three small eyes between the great ones
    for i in range(4): x = np.linspace(-1.0, 1.0, 25) * (1 - .06 * i) + np.pi; z = 1.905 - .072 * i; P = np.stack([head(x, z + e + .016 * np.cos((x - np.pi) * 1.5) * -1, .016 + o) for e, o in ((.030, .002), (.012, .008), (-.012, .014), (-.034, .018))]); slab(P, .004, p.M1, "neck", None, hn(P)); tube(P[-1], .0030, p.S1, "rim", 5, 8)                            # scales down the neck
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, 0, 1.80), dist=2.1)
elif which == "chest":
    z = np.linspace(1.478, 1.285, 12); k = np.linspace(0, 1, 12)
    for m in (0, math.pi): plate(1.30 - .10 * np.sin(np.pi * k), z, .020 + .030 * np.sin(np.pi * np.clip(.15 + .75 * k, 0, 1)), p.M1, mid=m, keel=.018, drop=.030, cols=31, rim=.0038)
    for i in range(4):                                              # the body's rings below the breast
        zz = np.linspace(1.315 - .050 * i, 1.252 - .050 * i, 5)
        for m in (0, math.pi): plate(np.full(5, 1.20 - .05 * i), zz, .020 + .010 * np.linspace(0, 1, 5), p.M1 if i % 2 == 0 else p.S4, mid=m, keel=.012, drop=.020, cols=25, rim=.0030)
    for sd in (1, -1):
        for z_ in (1.36, 1.27, 1.18): band(np.concatenate([skin(np.array([[x]]), np.array([z_]), .032, False)[0] for x in sd * np.linspace(1.00, 2.14, 9)]), nr(sd * np.linspace(1.00, 2.14, 9)), .010, p.S3); stud(on_body(sd * 1.05, z_, .044), nr(np.array(sd * 1.05)), .0062, p.S1, 8)
        for i in range(4): x = np.linspace(.30, .86 - .06 * i, 8); C = np.array([on_body(sd * y, 1.430 - .036 * i - .05 * (y - .3), .052 + .010 * math.cos(y)) for y in x]); tube(C, .0046 * np.interp(np.linspace(0, 1, 8), [0, .5, 1], [.4, 1, .3]), p.S5, "light", 6, 7)                                      # lit slits across the breast
        lapel(sd, .30, .06, 1.500, 1.290, .016, .050, p.S1, p.S1)
    b = on_body(0, 1.335, .072); dome(b, -Y_, Z_, .040, .022, .016, p.S5); lathe([(.026, 0), (.030, .004), (.024, .008)], p.S1, b - Y_ * -.004, -Y_, 18)
    # skirts of bamboo splints, laced, over cloth
    for m, hf, z1 in ((0, .56, .640), (1.25, .60, .600), (-1.25, .60, .600), (np.pi, .72, .560)): panel(m, hf, 1.085, z1, .010, p.S3, .034, .014, 7, cols=19, point=.03)
    for m in (.0, 1.02, -1.02, 2.02, -2.02, np.pi):
        for r_, (z0, z1) in enumerate(((1.080, .965), (.955, .840), (.830, .715))):
            n_ = 7
            if m == 0 and r_ == 2: continue
            for j in range(n_):
                a_ = m + (j - (n_ - 1) / 2) * .118 * (1 - .04 * r_); zz = np.linspace(z0, z1 - .012 * math.cos((j - 3) * .5), 5); C = np.array([skin(np.array([[a_]]), np.array([y]), .030 + .020 * r_ + .020 * q_)[0, 0] for y, q_ in zip(zz, np.linspace(0, 1, 5))]); s = unit(np.cross(nr(np.array(a_)), Z_)); loft(C, s, nr(np.array(a_)), np.full(5, .0092), np.full(5, .0050), p.S4, "splint", 2, 7, .9)
            x = m + np.linspace(-.42, .42, 13) * (1 - .04 * r_)
            for f in (.16, .84): tube(np.array([skin(np.array([[y]]), np.array([z0 + (z1 - z0) * f]), .036 + .020 * r_ + .020 * f)[0, 0] for y in x]), .0030, p.S1 if f > .5 else p.S3, "lace", 5, 9)
    P, n = belt(1.092, .032, .030, p.S3); c = P[40] + n[40] * .004; dome(c, -Y_, X_, .046, .026, .018, p.M1); [glass(c + X_ * sd * .020 - Y_ * .010, (sd, -.12, .35), Z_, .110, .040, sd, .02, r=.0020, rows=13, cols=7) for sd in (1, -1)]
    collar(1.480, 1.600, .016, p.M1, p.S1, .030)
    for sd in (1, -1):                                              # shoulders in lacquer and splints
        lames(sd, ((.180, .270, .096, .106, 1.60), (.105, .205, .104, .120, 1.70), (-.085, .145, .074, .142, 1.92)), p.M1, rim=.0042); D1 = np.array(d1) * [sd, 1, 1]
        b = on_sh(sd, .030, 0, .128); dome(b, out_sh(sd, 0), D1, .058, .044, .034, p.M2, 11, 31); q = np.linspace(-1.2, 1.2, 11)
        for i, x in enumerate(q): C = np.array([on_sh(sd, t_, x, o_) for t_, o_ in ((.262, .110), (.300, .114), (.345, .112))]); loft(C, unit(np.cross(D1, out_sh(sd, x))), out_sh(sd, x), np.full(3, .0100), np.full(3, .0048), p.S4, "splint", 2, 7, .9)
        tube(np.array([on_sh(sd, .275, x, .118) for x in np.linspace(-1.3, 1.3, 17)]), .0030, p.S3, "lace", 5, 9); [tube(np.array([on_sh(sd, t_, x, o_) for x in np.linspace(-.9, .9, 13)]), .0036, p.S5, "light", 5, 9) for t_, o_ in ((.118, .146),)]
        for i, (z_, d, L, w_) in enumerate(((1.420, (sd * .74, .52, -.40), .74, .165), (1.355, (sd * .46, .50, -.76), .80, .190))): b = np.array([sd * .085, .205, z_]); glass(b, d, (sd * .4, .1, 1), L, w_, i, .05)
    c = np.array([0, .200, 1.385]); dome(on_body(math.pi, 1.385, .040), Y_, Z_, .085, .062, .040, p.M1); end(target=(0, .10, 1.14), dist=3.7)
elif which == "hands":
    O, D_, U = np.array(S.OUT), np.array(S.SIDE), np.array(S.UP); at_ = lambda t, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .05) + o)))(S.W + S.UP * t, S.OUT * math.cos(s) + S.SIDE * math.sin(s)); dir_ = lambda s: O * math.cos(s) + D_ * math.sin(s)
    wrap(arm_ax(.235, .040), S.OUT, S.SIDE, 0, 1.55, .010, p.M1, 13, 23, belly=.008, drop=.012, rimr=.0034)
    for s in np.linspace(-.72, .72, 7): C = np.array([at_(t, s, .018) for t in np.linspace(.070, .215, 5)]); loft(C, unit(np.cross(dir_(s), U)), dir_(s), np.full(5, .0072), np.full(5, .0042), p.S4, "splint", 2, 7, .9)
    for t in (.095, .190): coil(arm_ax(t, t + .001), S.OUT, S.SIDE, -1.45, 1.45, 0, 1, .0050, .022, p.S3)
    glass(at_(.060, 0, .020), U + O * .55, O, .190, .062, 1, .03, r=.0026, rows=17, cols=9); hand_lames(4, p.M1, .022); end()
elif which == "feet":
    dr = lambda s: np.array(S.Y * math.cos(s) + S.X * math.sin(s)); sh = lambda z, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .06) + o)))(Vector((-.153, .062, z)), S.Y * math.cos(s) + S.X * math.sin(s)); coil(shin_ax(.440, .130), S.Y, S.X, -2.8, -2.8 + TAU * 4.0, .05, .95, .0300, .004, p.S3, 240, .0032, .0022)
    wrap(shin_ax(.425, .150), S.Y, S.X, 0, 1.20, .016, p.M1, 13, 23, belly=.006, drop=.030, keel=.012, rimr=.0034)
    for s in (1.35, 1.58, 1.81, -1.35, -1.58, -1.81): C = np.array([sh(z, s, .014) for z in np.linspace(.170, .390, 6)]); loft(C, unit(np.cross(dr(s), Z_)), dr(s), np.full(6, .0088), np.full(6, .0046), p.S4, "splint", 2, 7, .9)
    for z in (.200, .360): [coil(shin_ax(z, z - .001), S.Y, S.X, a0, a1, 0, 1, .0055, .019, p.S3) for a0, a1 in ((1.05, 2.05), (-2.05, -1.05))]
    b = sh(.392, 0, .026); dome(b, dr(0), Z_, .034, .026, .018, p.M2, 9, 25); [glass(sh(.250, s, .026), Z_ + dr(s) * .55, dr(s), .185, .056, 2, .03, r=.0026, rows=17, cols=9) for s in (1.45, -1.45)]
    for i in range(4): y0, y1 = .010 - .044 * i, -.050 - .042 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, (1.35, 1.4, 1.4, 1.3)[i], .005 + .002 * (3 - i), p.M1, 5, 17, belly=.002, rimr=.0028, thick=.004)
    end()
elif which == "legs":
    F, s_, D_ = np.array(S.F), np.array(S.S), np.array(S.D); A_ = S.HIP - S.KNEE
    for s in np.linspace(-.55, 1.25, 8): d = S.F * math.cos(s) + S.S * math.sin(s); C = np.array([np.array(c + d * ((reach(c, d) or .08) + .012)) for c in (S.KNEE + A_ * t for t in np.linspace(.20, .72, 6))]); loft(C, unit(np.cross(np.array(d), D_)), np.array(d), np.full(6, .0098), np.full(6, .0050), p.S4, "splint", 2, 7, .9)
    for t in (.28, .64): coil(thigh_ax(t, t + .001), S.F, S.S, -math.pi, math.pi, 0, 1, .0058, .018, p.S3)
    wrap(thigh_ax(-.03, -.17), S.F, S.S, .10, 1.10, .010, p.M1, 6, 19, drop=.004); r0 = knee(p.M1); dome(np.array(S.KNEE + S.F * (r0 + .006)), F, D_, .036, .028, .018, p.M2, 9, 25); end()
elif which == "bow":
    bl = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); it = np.interp
    yk = [0, .06, .12, .20, .30, .40, .50, .58, .64, .69, .735, .775, .80]; zk = [.004, .000, -.012, -.012, .006, .042, .100, .166, .222, .258, .272, .262, .238]; y = np.concatenate([np.linspace(0, .60, 34), np.linspace(.615, .80, 18)]); z = it(y, yk, zk)
    for _ in range(6): z[1:-1] = .5 * z[1:-1] + .25 * (z[:-2] + z[2:])
    rr = it(y, [0, .07, .12, .20, .45, .66, .80], [.0150, .0160, .0190, .0180, .0150, .0110, .0045]); nodes = (.150, .260, .370, .480, .590, .690); bump = 1 + sum(.16 * np.exp(-((y - q) / .007) ** 2) for q in nodes)
    for sd in (1, -1):
        C = bl(np.stack([0 * y, sd * y, z], -1)); T = unit(np.gradient(C, axis=0)); e2 = np.cross(T, np.broadcast_to(X_, C.shape)); e2 *= np.sign(e2[:, 1:2] + 1e-9); loft(C, X_, e2, rr * bump, rr * bump, p.S4, "limb", 3.0, 12, .95); g_ = lambda at_: np.array([it(at_, y, C[:, k]) for k in range(3)])
        for at_ in (.105, .205, .425): j = np.linspace(at_ - .012, at_ + .012, 5); Cj, Ej = (np.stack([it(j, y, M[:, k]) for k in range(3)], -1) for M in (C, e2)); o = np.array([.8, 1, 1, 1, .8]); loft(Cj, np.broadcast_to(X_, Cj.shape), Ej, (it(j, y, rr) + .0040) * o, (it(j, y, rr) + .0035) * o, p.M1 if at_ == .105 else p.S1, "band", 9)
        for i, (at_, d, L, w_) in enumerate(((.125, (0, .92, .42 * sd), .330, .088), (.215, (0, .62, .80 * sd), .390, .104))):          # the bow's own four wings
            glass(g_(at_) + Y_ * .014 + X_ * .004 * (-1) ** i, d, (0, .2, sd), L, w_, i, .03 * (-1) ** i, thick=.0028, r=.0030)
        glass(g_(.735), (0, -.35, sd), (0, 1, 0), .150, .046, 3, .02, r=.0022, rows=15, cols=7)
        for x in (1, -1): dome(g_(.105) + X_ * x * .018, (x, 0, 0), Z_, .024, .016, .009, p.S5, 7, 19)
    g = np.linspace(-.080, .080, 24); Cg = bl(np.stack([0 * g, g, it(abs(g), y, z)], -1)); bump = 1 + .05 * np.cos(g / .078 * 4.7); loft(Cg, X_, Y_, .0170 * bump, .0225 * bump, p.S3, "grip", 6.2)
    zs = .262; yn = .69; g = np.linspace(-yn, yn, 21); S_ = bl(np.stack([0 * g, g, np.full(21, zs - .012)], -1)); S_[0], S_[-1] = (bl(np.array([0, s * yn, it(yn, y, z) + .004])) for s in (-1, 1)); tube(S_, .0021, p.S5, "string", 6, 6); q = np.abs(g) < .07; tube(S_[q], .0036, p.S3, "string", 6, 14)
    end(views=SHIELD_V, target=(0, .08, 0), dist=3.6)
else:                                                               # a dragonfly for a knife: its tail the blade
    k = np.linspace(0, 1, 49); z = .090 + .350 * k; seg = np.abs(np.sin(np.pi * k * 7)) ** .5; w_ = np.interp(k, [0, .10, .45, .82, .94, 1], [.0165, .0215, .0180, .0145, .0085, .0004]); blade(-w_ * (.80 + .20 * seg) - .004 * np.sin(k * 3), w_ * .62 * (.80 + .20 * seg) - .004 * np.sin(k * 3), z, p.M1, .0085, .40)
    for x in (1, -1):
        for i in range(6): zz = .090 + .350 * (np.linspace(.18, .82, 7) + i) / 7; q = (zz - .09) / .35; tube(np.stack([x * .0072 * (1.1 - .45 * q), -.002 - .004 * np.sin(q * 3), zz], -1), .0026 * np.array([.3, .8, 1, 1, 1, .8, .3]) * (1.1 - .5 * i / 6), p.S5, "light", 5, 6)
    g = np.linspace(-.078, .066, 22); loft(np.stack([0 * g, .004 * np.sin(g * 26), g], -1), X_, Y_, .0128 * (1 + .05 * np.sin(g * 210)), .0165 * (1 + .05 * np.sin(g * 210)), p.S3, "grip", 6); lathe([(.015, .060), (.021, .068), (.022, .080), (.014, .092)], p.M1, seg=16); lathe([(.013, -.094), (.020, -.086), (.019, -.076), (.013, -.070)], p.S1, seg=14)
    for x in (1, -1): dome((x * .010, 0, -.096), (x * .8, 0, -.5), Z_, .016, .013, .010, p.M2, 8, 21)
    for sg in (1, -1): glass((0, sg * .012, .078), (0, sg, .42), Z_, .130, .036, 1, .02, r=.0022, rows=17, cols=7); glass((.004, sg * .012, .070), (0, sg, -.10), Z_, .110, .032, 2, .02, r=.0020, rows=17, cols=7)
    end(views=EDGE_V, target=(0, 0, .16), dist=1.6)
