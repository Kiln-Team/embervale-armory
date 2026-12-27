"""Blender (headless): the Sunlily Augur: a cream robe with gold hems, petals of gold leaf on the shoulders, an open lily behind the head with a ring of
light that stands free of it: make.py -- hood|chest|hands|feet|legs|staff|wand. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)


def stamen(c, d, n, ln, sp, bulb, place=None, count=6, start=0.0, bend=.35):
    """threads of light with heavy heads"""
    d = unit(d); e1 = unit(np.cross(d, n)); e2 = np.cross(d, e1)
    for i in range(count): a = start + TAU * i / count; o = e1 * math.cos(a) + e2 * math.sin(a); q = np.linspace(0, 1, 10); C = np.array(c) + d * (ln * q)[:, None] + o * (sp * (q + bend * q ** 3))[:, None]; tube(C, .0016 + .0004 * bulb / .008, place or p.S5, "thread", 5, 5); t = unit(C[-1] - C[-2]); lathe([(0, -bulb), (bulb * .55, -bulb * .5), (bulb * .62, bulb * .3), (0, bulb)], p.S5, C[-1], unit(np.cross(t, o + d * .2)), 8, "anther")


if which == "hood":
    # the hood, open in front, falling into the cowl
    a = np.linspace(-np.pi, np.pi, 81); k = np.linspace(0, 1, 32)[:, None]; f_ = np.exp(-(np.abs(a) / .86) ** 4)[None]; low = 1.832 * f_ + 1.590 * (1 - f_); z = ZC + TOP * .9995 - (ZC + TOP * .9995 - low) * k ** 1.25; P = head(a[None], z, .012); n = hn(P); P = P + n * ((np.sin(a[None] * 5 + 4 * k) * .0045 + np.sin(a[None] * 11 - 3 * k) * .0018) * k)[..., None]; P[..., 1] -= .026 * np.exp(-(a[None] / .85) ** 2) * k ** 3; P[0] = P[0].mean(0); slab(P, .006, p.M1, "hood", np.stack(np.broadcast_arrays(.5 + .47 * a[None] / np.pi, .985 - .97 * k), -1), n); tube(P[-1], .0056, p.S1, "rim", 7, 9)
    cowl(p.M1, hem=p.S1)
    # a mask of gold leaf: brow to chin, almond eyes left dark, a closed mouth
    s, r = np.linspace(-1.22, 1.22, 61), np.linspace(0, 1, 40)[:, None]; z = 1.838 - .218 * r; x = s[None]; nose = .024 * np.exp(-(x / .13) ** 2) * np.exp(-((z - 1.722) / .030) ** 2) + .012 * np.exp(-(x / .10) ** 2) * np.exp(-((z - 1.760) / .035) ** 2); lip = .007 * np.exp(-(x / .26) ** 2) * (np.exp(-((z - 1.678) / .006) ** 2) + np.exp(-((z - 1.664) / .007) ** 2)); chin = .010 * np.exp(-(x / .30) ** 2) * np.exp(-((z - 1.634) / .014) ** 2); sock = -.012 * np.exp(-((np.abs(x) - .36) / .20) ** 2) * np.exp(-((z - 1.762) / .017) ** 2); cheek = .006 * np.exp(-((np.abs(x) - .55) / .25) ** 2) * np.exp(-((z - 1.712) / .025) ** 2)
    P = head(x, z, -.008 - .010 * (np.abs(x) / 1.22) ** 4) + hn(head(x, z)) * (nose + lip + chin + sock + cheek)[..., None]; slab(P, .004, p.S4, "mask", None, hn(P))
    for sd in (1, -1):
        t = np.linspace(0, TAU, 25); ex, ez = sd * (.36 + .185 * np.cos(t)), 1.762 + .0100 * np.sin(t) * (1 - .25 * np.cos(t)) + .004 * np.cos(t); O = head(ex, ez, -.0075) + hn(head(ex, ez)) * (-.010 * np.exp(-((np.abs(ex) - .36) / .20) ** 2))[:, None]; O[:, 1] -= .0015; tube(O, .0022, p.S1, "rim", 6, 9); m = O.mean(0); face(np.stack([O, np.broadcast_to(m, O.shape)]), np.broadcast_to(np.array(put(p.S3, .5, .5)), (2, 25, 2)), np.broadcast_to(-Y_, (2, 25, 3)), "eye")
        q = np.linspace(0, 1, 10); b = head(sd * (.40 + .02 * q), 1.744 - .058 * q, -.0065) + hn(head(sd * (.40 + .02 * q), 1.744 - .058 * q)) * .005; tube(b, .0024 * (1 - .6 * q), p.S5, "tear", 5, 5)       # a line of light under each eye
    c = head(np.array(0.), np.array(1.856), .030); lathe([(.0165, -.004), (.018, .002), (.013, .006), (0, .006)], p.S1, c, (0, -1, .3), 18); lathe([(.0115, .005), (.008, .010), (0, .012)], p.S5, c, (0, -1, .3), 14, "stone")
    # the lily behind the head: two rounds of petals, a free ring of light, long stamens
    H = np.array([0, .128, 1.835]); D = unit([0, .55, .22]); e1 = X_; e2 = unit(np.cross(D, e1)) * -1; e2 = e2 if e2[2] > 0 else -e2
    for ring_, (m, ln, wd, st, tilt) in enumerate(((7, .250, .050, 0, .16), (6, .185, .040, .5, .34))):
        for i in range(m):
            a = (i + .5 - m / 2) * (.62 if ring_ == 0 else .66) + 0; o = e1 * math.sin(a) + e2 * math.cos(a); petal(H + o * .030 + D * (.004 - .012 * ring_), o - D * tilt, -D, ln * (1 - .05 * abs(a)), wd, p.M2, curl=-.02 if ring_ else .16, cup=.30, thick=.0032, rib=p.S1, ribr=.0028, rows=16)
    a = np.linspace(-2.35, 2.35, 70); R_ = .190; tube(H + D * -.012 + (e1 * np.sin(a)[:, None] + e2 * np.cos(a)[:, None]) * R_, .0052 * np.sin(np.linspace(.25, np.pi - .25, 70)) ** .5, p.S5, "halo", 8, 4)
    for i in range(9): a = (i - 4) * .46; o = e1 * math.sin(a) + e2 * math.cos(a); L = .245 + .016 * (i % 2 == 0); C = H - D * .014 + o * np.linspace(.206, L, 6)[:, None]; tube(C, .0032 * (1 - .7 * np.linspace(0, 1, 6)), p.S5, "ray", 5, 5)
    lathe([(.060, -.006), (.060, .006), (.046, .012), (.030, .020), (0, .022)], p.S4, H - D * .012, D, 24)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .04, 1.80), dist=2.4)
elif which == "chest":
    # the skirt: a saffron underskirt, cream panels with gold hems over it, a long tabard in front and behind
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.075, .400, .010 + .004 * (abs(m) > 2), p.M2, .034, .014, 9)
    for m, hf, z1, o_ in ((1.42, .52, .520, .022), (-1.42, .52, .520, .022), (2.42, .52, .480, .026), (-2.42, .52, .480, .026)): panel(m, hf, 1.080, z1, o_, p.M1, .046, .010, 7, hem=p.S1, edge=p.S1, point=.06)
    panel(0, .34, 1.085, .450, .034, p.M1, .034, .004, 3, hem=p.S1, edge=p.S1, point=.09, cols=15); panel(np.pi, .44, 1.085, .430, .034, p.M1, .050, .006, 3, hem=p.S1, edge=p.S1, point=.09, cols=17)
    for i, (z_, sz) in enumerate(((.860, .034), (.740, .040), (.610, .046))):                       # lilies of gold leaf down the tabard
        a0 = 0; b = skin(np.array([[0.0]]), np.array([z_]), .062 + .040 * (1.085 - z_) / .6, True)[0, 0]
        for j in range(5): a = (j - 2) * .52; o = np.array([math.sin(a), 0, math.cos(a)]); petal(b - Z_ * sz * .4 + o * .004, o, -Y_, sz * (1.1 - .10 * abs(j - 2)), sz * .22, p.S2, curl=-.10, cup=.2, thick=.002, rows=8, cols=5)
        lathe([(0, -sz * .30), (sz * .10, -sz * .1), (sz * .13, sz * .12), (0, sz * .2)], p.S5, b - Z_ * sz * .42 - Y_ * .004, seg=8, part="bud")
    # the shoulders: a lily laid over each, its petals down the arm
    for sd in (1, -1):
        c = on_sh(sd, -.035, 0, .092); dn = np.array(d1) * [sd, 1, 1]
        for m, ln, wd, r0, t0, r1 in ((5, .270, .062, .094, -.030, .55), (4, .210, .058, .106, -.040, .75)):
            for i in range(m):
                a = (i - (m - 1) / 2) * (.72 if m == 5 else .80); b = on_sh(sd, t0, a, r0); n = out_sh(sd, a, .10); s_ = np.array(up0 * -math.sin(a) + fw * math.cos(a)) * [sd, 1, 1]; petal(b, dn + s_ * .10 * a + n * (.05 + .14 * (m == 4)), n, ln * (1 - .05 * abs(a)), wd, p.S2, curl=-.13, cup=-.30, lift=.06, thick=.0035, rib=p.S1, ribr=.0028, rows=14)
        for i in range(5): a = (i - 2) * .42; b = on_sh(sd, -.03, a, .112); n = out_sh(sd, a, .5); q = np.linspace(0, 1, 9)[:, None]; C = b + (dn * .10 + n * .055) * q + np.array(out_sh(sd, a)) * .030 * np.sin(q * 2.4); tube(C, .0024, p.S5, "thread", 5, 5); lathe([(0, -.010), (.0055, -.004), (.0060, .004), (0, .010)], p.S5, C[-1], unit(np.cross(dn, n)), 8, "anther")
        P = np.array([on_sh(sd, -.055 + .012 * math.cos(x), x, .100) for x in np.linspace(-1.9, 1.9, 33)]); tube(P, .0085, p.S1, "rim", 8, 7)
    # crossed collar, sash, sun clasp
    for sd in (1, -1): lapel(sd, .62, -.26, 1.520, 1.090, .040, .012 + .004 * (sd > 0), p.S4, p.S1)
    collar(1.480, 1.618, .010, p.M2, p.S1, .010)
    th = np.linspace(-np.pi, np.pi, 73); zz = np.linspace(1.185, 1.062, 9); P = np.stack([skin(th[None], np.array([z]), .020 + .004 * math.sin(math.pi * q), False)[0] for z, q in zip(zz, np.linspace(0, 1, 9))]); P[..., 2] += .006 * np.sin(th * 2 + np.linspace(0, 5, 9)[:, None]); slab(P, .005, p.M2, "sash", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(th[None] * 2.5), np.linspace(.95, .55, 9)[:, None]), -1), np.broadcast_to(nr(th), P.shape)); [tube(P[e], .0052, p.S1, "rim", 7, 9) for e in (0, 4, -1)]
    c = on_body(0., 1.125, .040); lathe([(.030, -.006), (.032, 0), (.024, .006), (0, .007)], p.S1, c, (0, -1, 0), 24); lathe([(.017, .006), (.011, .014), (0, .017)], p.S5, c, (0, -1, 0), 16, "sun")
    for i in range(12): a = TAU * i / 12; o = np.array([math.cos(a), 0, math.sin(a)]); petal(c + o * .027 - Y_ * .002, o, -Y_, .034 + .010 * (i % 2), .0085, p.S2, curl=.1, cup=.2, thick=.002, rows=6, cols=5)
    for sd in (1, -1):                                              # cords with seed heads at the hip
        for x, L in ((.50, .230), (.66, .170)): b = on_body(sd * x, 1.075, .036); q = np.linspace(0, 1, 12)[:, None]; C = b - Z_ * L * q + nr(np.array(sd * x)) * .030 * q; tube(C, .0030, p.S1, "cord", 6, 9); lathe([(0, .012), (.008, .004), (.011, -.012), (.006, -.026), (0, -.034)], p.S5, C[-1], seg=10, part="seed")
    end(target=(0, .02, 1.02), dist=3.4)
elif which == "hands":
    for m, ln, wd, off, k0 in ((5, .150, .040, .010, .040), (4, .120, .036, .020, .040)):          # petals open from the wrist up the arm
        for i in range(m): a = (i - (m - 1) / 2) * (.74 if m == 5 else .74); d = S.OUT * math.cos(a) + S.SIDE * math.sin(a); c = S.W + S.UP * k0; b = np.array(c + d * ((reach(c, d) or .045) + off)); petal(b, np.array(S.UP) + np.array(d) * .22, np.array(d), ln, wd, p.M1, curl=-.10, cup=-.35, thick=.0032, rib=p.S1, ribr=.0024)
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -2.8, -2.8 + TAU * 3.0, .055, .200, .0190, .003, p.S4, 200, .0032, .0018)
    for k0 in (.030, .048): P, dd = coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0060, .010, p.S1)
    c = S.W + S.UP * .040; b = np.array(c + S.OUT * ((reach(c, S.OUT) or .04) + .022)); lathe([(.016, -.006), (.0175, 0), (.0125, .005), (0, .005)], p.S1, b, S.OUT, 18); lathe([(.0110, .004), (.0075, .010), (0, .012)], p.S5, b, S.OUT, 14, "stone")
    for i in range(3):                                              # a narrow petal along the back of the hand
        h = on_hand(.012, (i - 1) * .020, .006)
        if h: petal(h[0], -np.array(S.UP) + np.array(S.SIDE) * (i - 1) * .22, h[1], .070 - .012 * abs(i - 1), .0120, p.S2, curl=.05, cup=-.3, thick=.0022, rows=8, cols=5)
    end()
elif which == "feet":
    coil(shin_ax(.455, .115), S.Y, S.X, -2.8, -2.8 + TAU * 5.0, .05, .93, .0260, .004, p.S4, 300, .0032, .0022)
    for i in range(5): a = (i - 2) * .62; d = S.Y * math.cos(a) + S.X * math.sin(a); c = Vector((-.153, .062, .235)); b = np.array(c + d * ((reach(c, d) or .06) + .021)); petal(b, Z_ + np.array(d) * .16, np.array(d), .200 - .020 * abs(i - 2), .036, p.M1, curl=-.12, cup=-.35, thick=.0032, rib=p.S1, ribr=.0024)
    for z in (.232, .214): coil(shin_ax(z, z - .01), S.Y, S.X, -math.pi, math.pi, 0, 0, .0070, .010, p.S1)
    c = Vector((-.153, .062, .224)); b = np.array(c + S.Y * ((reach(c, S.Y) or .06) + .024)); lathe([(.015, -.006), (.0165, 0), (.012, .005), (0, .005)], p.S1, b, S.Y, 18); lathe([(.0105, .004), (.007, .009), (0, .011)], p.S5, b, S.Y, 14, "stone")
    for i in range(3): y0, y1 = -.020 - .046 * i, -.080 - .044 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.15 - .1 * i, .005 + .002 * (2 - i), p.M1, 6, 17, belly=.002, rimr=.0026, thick=.0035, drop=.016)
    end()
elif which == "legs":
    for k0 in (.02, -.14): coil(thigh_ax(0, 1), S.F, S.S, -2.6, -2.6 + TAU * 2.4, k0, k0 - .12, .0200, .004, p.S4, 150, .0032, .0022)
    for k0 in (.36, .05): coil(thigh_ax(0, 1), S.F, S.S, -math.pi, math.pi, k0, k0, .0075, .010, p.S1)
    for i in range(5): a = (i - 2) * .60 + .25; d = S.F * math.cos(a) + S.S * math.sin(a); c = S.KNEE + (S.HIP - S.KNEE) * .38; b = np.array(c + d * ((reach(c, d) or .08) + .010)); petal(b, -np.array(S.D) + np.array(d) * .10, np.array(d), .190 - .02 * abs(i - 2), .046, p.M1, curl=-.10, cup=-.30, thick=.0032, rib=p.S1, ribr=.0024)
    end()
elif which == "staff":
    shaft(-.62, .50, .0138, p.S2, .008, vs=1.6); grip(-.105, .105, .0180, p.S3, flat=1.0, turns=12, sway=.008); lathe([(0, -.740), (.007, -.700), (.014, -.660), (.0190, -.640), (.0185, -.615), (.0145, -.606)], p.S1, seg=14)
    q = np.linspace(0, 1, 70); tube(np.stack([.0165 * np.cos(q * 21), .008 * np.sin((.12 + .36 * q) * 3.1) + .0165 * np.sin(q * 21), .12 + .36 * q], -1), .0036, p.S4, "vine", 6, 8)                 # a stem climbs up the wood, with leaves
    for i in range(5): z = .17 + .070 * i; a = i * 2.3; d = np.array([math.cos(a), math.sin(a), 0]); petal(np.array([0, 0, z]) + d * .014, Z_ * .9 + d * .55, -d * .3 + Z_, .105, .0145, p.S4, curl=.30, cup=.25, thick=.0022, rows=10, cols=5)
    c = np.array([0, .008 * math.sin(.52 * 3.1), .520]); lathe([(.0145, -.040), (.024, -.028), (.019, -.012), (.030, .006), (.036, .024), (.026, .040), (0, .044)], p.S1, c)
    F_ = unit([0, -.62, .80]); e1 = X_; e2 = unit(np.cross(F_, e1)); b = c + Z_ * .040                                      # the flower looks forward and up
    for m, ln, wd, st, op in ((6, .245, .052, 0, 1.00), (6, .205, .040, .5, .72)):
        for i in range(m): a = TAU * (i + st) / m; o = e1 * math.cos(a) + e2 * math.sin(a); petal(b + o * .014, o * op + F_ * .80, F_ - o * .3, ln, wd, p.M1 if st == 0 else p.M2, curl=.30, cup=.32, thick=.0034, rib=p.S1, ribr=.0028, rows=18, wave=.002)
    stamen(b + F_ * .02, F_, X_, .165, .055, .0125, count=6); lathe([(.006, 0), (.0075, .10), (.0120, .190), (.0165, .205), (.010, .218), (0, .222)], p.S5, b, F_, 12, "pistil")
    a = np.linspace(0, TAU, 61); C = b + F_ * .120 + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * .268; tube(C, .0046, p.S5, "halo", 7, 4)                       # the free ring, held by six petal tips
    for sd, ln in ((1, .15), (-1, .20)): q = np.linspace(0, 1, 12); C = c + np.stack([sd * (.026 + .010 * np.sin(q * 3)), .010 + .006 * q, -.010 - ln * q], -1); tube(C, .0024, p.S1, "cord", 5, 9); lathe([(0, .010), (.007, .002), (.010, -.012), (0, -.032)], p.S5, C[-1], seg=10, part="seed")
    end(views=FACE_V, target=(0, -.05, .10), dist=3.5)
else:
    shaft(-.125, .300, .0108, p.S2, .006, .0008, 2.4); grip(-.070, .070, .0148, p.S3, flat=1.0, turns=9, sway=.006); lathe([(0, -.176), (.008, -.166), (.0125, -.150), (.0160, -.136), (.0150, -.122), (.011, -.116)], p.S1, seg=14)
    q = np.linspace(0, 1, 44); tube(np.stack([.0125 * np.cos(q * 15), .0125 * np.sin(q * 15), .085 + .20 * q], -1), .0026, p.S4, "vine", 6, 8)
    for i in range(3): z = .12 + .055 * i; a = i * 2.3; d = np.array([math.cos(a), math.sin(a), 0]); petal(np.array([0, 0, z]) + d * .010, Z_ * .9 + d * .5, -d * .3 + Z_, .066, .0100, p.S4, curl=.25, cup=.25, thick=.0018, rows=8, cols=5)
    c = np.array([0, 0, .310]); lathe([(.0110, -.030), (.018, -.020), (.014, -.008), (.021, .004), (.0225, .014), (0, .018)], p.S1, c, seg=16); lathe([(0, .010), (.0175, .030), (.0225, .058), (.0195, .092), (.0110, .122), (0, .142)], p.S5, c, seg=16, part="bud")
    for i in range(6): a = TAU * i / 6; d = np.array([math.cos(a), math.sin(a), 0]); petal(c + d * .016 + Z_ * .012, Z_ + d * .26, -d, .165, .0165, p.M1, curl=-.20 if i % 2 else .02, cup=.35, thick=.0024, rib=p.S1, ribr=.0018, rows=14, cols=7)
    for i in range(4): a = TAU * (i + .5) / 4; d = np.array([math.cos(a), math.sin(a), 0]); petal(c + d * .018 + Z_ * .004, Z_ * .35 + d, Z_, .060, .0120, p.S4, curl=.45, cup=.25, thick=.0020, rows=8, cols=5)
    end(views=FACE_V, target=(0, 0, .16), dist=1.7)
