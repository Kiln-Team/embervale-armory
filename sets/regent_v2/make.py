"""Blender (headless): the Drowned Regent: the armour of a king whose palace sank: old gold gone green, ribs of mother-of-pearl, red coral, pearls:
make.py -- helm|chest|hands|feet|legs|shield|mace. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
from kit3 import coral as coral_1, scallop as scallop_1
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which); coral = (lambda *a, **k: coral_1(*a, **{"rows": 4, "sides": 5, **k})) if which == "chest" else coral_1; scallop = (lambda *a, **k: scallop_1(*a, **{"rs": 4, **k})) if which == "chest" else scallop_1

if which == "helm":
    dark_inside(p.S3, off=-.014); AW = 1.30; low = lambda a: np.where(np.abs(a) < AW, 1.800 + .012 * (np.abs(a) / AW) ** 2, 1.586 + (1.812 - 1.586) * np.exp(-((np.abs(a) - AW) / .10) ** 2)); skull(low, .010, p.M1, rows=22, cols=81, keel=.006)
    # the visor: a fan of mother-of-pearl ribs that opens upward from the chin, its points stand before the eyes like a grille
    cols, rb = 113, 8; a = np.linspace(-1, 1, cols); f = np.cos(a * rb * np.pi); k = np.linspace(0, 1, 20)[:, None]; A_ = a[None] * (.90 + (AW + .24 - .90) * np.clip(k * 3.0, 0, 1) ** .8); top = 1.772 + .013 * f - .016 * np.abs(a) ** 2; bot = 1.556 + .036 * np.abs(a) ** 1.3; Zv = bot[None] + (top - bot)[None] * k
    P = head(A_, Zv, .017 + .0105 * f[None] * k ** .5 + .006 * np.sin(np.pi * k), .040 * np.sin(np.pi * (.25 + .60 * (1 - k)))); slab(P, .006, p.M2, "visor", np.stack(np.broadcast_arrays(.5 + .48 * a[None], .98 - .96 * k), -1), hn(P)); tube(hoop(P), .0040, p.S1, "rim", 6, 8)
    lathe([(0, -.004), (.020, 0), (.022, .008), (.012, .016), (0, .018)], p.S1, head(np.array(0.), np.array(1.580), .020, .02), (0, -1, -.35), 14); pearl(head(np.array(0.), np.array(1.580), .040, .02), .0125, p.S5)
    for sd in (1, -1):                                              # the eyes, two lights behind the grille
        x = np.linspace(.13, .66, 13); P = np.stack([head(sd * x, 1.7845 + e * .0060 * np.sin(np.pi * np.clip((x - .10) / .58, 0, 1)) ** .6 + .022 * (x - .3), .006, .016) for e in (1, .4, -.4, -1)]); face(P, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 13)[None], (4, 13)), np.broadcast_to(np.linspace(.8, .2, 4)[:, None], (4, 13))), -1), hn(P), "eye")
    zz = np.linspace(1.812, 1.690, 12); q = np.linspace(0, 1, 12); loft(head(0 * zz, zz, .024 + .008 * np.sin(q * np.pi), .034), X_, -Y_, .0115 * np.interp(q, [0, .5, .85, 1], [1.2, .8, 1.1, .2]), .0070, p.S1, "nose", 6, 8)
    k = np.linspace(-1, 1, 33); P = np.stack([head(k * AW, 1.806 + e - .012 * np.exp(-(k / .16) ** 2) + .010 * np.abs(k), .016 + o, .016) for e, o in ((.012, 0), (.006, .009), (-.004, .011), (-.010, .004))]); slab(P, .004, p.S1, "brow", None, hn(P))
    # the crown: a gold ring with pearls, five plain points, coral that has grown through it
    a = np.linspace(-np.pi, np.pi, 81); ZB = lambda x: 1.822 + .012 * np.cos(x); P = np.stack([head(a, ZB(a) + e, .018 + o) for e, o in ((.016, 0), (.008, .005), (-.008, .005), (-.016, 0))]); slab(P, .005, p.S1, "band", None, hn(P))
    for i in range(18): x = -np.pi + TAU * i / 18; pearl(head(np.array(x), np.array(ZB(x)), .025), .0072 if i % 3 else .0098, p.S5 if i % 3 == 0 else p.M2, 10)
    for x, L in ((0, .175), (.62, .130), (-.62, .130), (1.25, .105), (-1.25, .105), (1.95, .090), (-1.95, .090)):
        b = head(np.array(x), np.array(ZB(x) + .012), .019); o = nr(np.array(x)); q = np.linspace(0, 1, 10); C = b + (Z_ + o * .20) * (L * q)[:, None] + o * (.018 * np.sin(q * np.pi))[:, None]; w = .024 * np.interp(q, [0, .35, .62, .8, 1], [1, .62, .95, .62, .06]); leafy(C, unit(np.cross(Z_, o)) * w[:, None], o, p.S1, "point", cup=.12, thick=.005, cols=7); pearl(C[-1] + Z_ * .004, .0110, p.S5 if x == 0 else p.M2, 10)
    for sd in (1, -1):
        for i, (x, L, r_, o_, dp) in enumerate(((1.62, .165, .0210, .85, 3), (2.45, .120, .0170, .70, 3), (.95, .095, .0140, .55, 2), (2.05, .110, .0150, 1.4, 2))): b = head(np.array(sd * x), np.array(ZB(x) + .002), .010); o = nr(np.array(sd * x)); coral(b, o * o_ + Z_ + Y_ * .22, L * (1 if sd > 0 or i else .72), r_, p.S2, 11 * i + (3 if sd > 0 else 40), dp, .58, Z_)
        beads(sag(head(np.array(sd * 1.30), np.array(1.790), .024), head(np.array(sd * 2.9), np.array(1.760), .024), .050) * [1, 1, 1] + nr(np.array(sd * 2.0)) * (.030 * np.sin(np.linspace(0, np.pi, 17)))[:, None], .0050, p.M2, 2.2, p.S1)
        barnacles(head(np.array(sd * 1.75), np.array(1.690), .012), nr(np.array(sd * 1.75)), .0095, p.S4, 7, 2.6, 5 + sd); barnacles(head(np.array(sd * 2.6), np.array(1.640), .012), nr(np.array(sd * 2.6)), .0085, p.S4, 5, 2.4, 15 + sd)
    b = head(np.array(math.pi), np.array(1.790), .020); scallop(b, unit([0, .30, 1]), (0, -1, .30), .300, p.M2, 1.22, 11, .10, -.06, .007, 15, p.S1, .0058, .040, p.S1, fine=8); scallop(b + [0, .012, -.004], unit([0, .30, 1]), (0, 1, -.30), .290, p.M1, 1.20, 11, .12, .06, .005, 12, p.S1, .0040, .040, fine=6)      # a king's halo: a great shell behind the crown
    lathe([(.034, -.004), (.036, .008), (.026, .020), (0, .024)], p.S1, b + [0, .014, .012], (0, 1, .2), 18)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.84), dist=2.7)
elif which == "chest":
    z = np.linspace(1.480, 1.110, 17); k = np.linspace(0, 1, 17)
    for m in (0, math.pi): plate(1.32 - .12 * np.sin(np.pi * k), z, .018 + .034 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.M1, mid=m, keel=.012, drop=.018, cols=27)
    for sd in (1, -1):
        plate(np.full(12, .40), np.linspace(1.400, 1.110, 12), .012, p.S4, mid=sd * 1.57, cols=9, narrow=True)
        for z_ in (1.35, 1.24, 1.14): band(np.concatenate([skin(np.array([[x]]), np.array([z_]), .040, False)[0] for x in sd * np.linspace(1.12, 2.02, 9)]), nr(sd * np.linspace(1.12, 2.02, 9)), .011, p.S3); stud(on_body(sd * 1.16, z_, .048), nr(np.array(sd * 1.16)), .0070, p.S1, 9)
    # the open shell on the breast, the pearl in it, coral behind
    h = on_body(0, 1.215, .058)
    for i in range(4): g = math.radians(28 + 41 * i); coral(on_body(.18 * math.cos(g), 1.30 + .02 * math.sin(g), .040), (math.cos(g) * 1.1, -.35, math.sin(g) * .9), .105 + .014 * (i % 2), .0150, p.S2, 60 + i, 2, .5)
    scallop(h + [0, .004, .010], Z_, -Y_, .245, p.M2, 1.12, 9, .20, -.10, .006, 13, p.S1, .0038, .035, p.M2, fine=8); scallop(h + [0, -.006, -.002], unit([0, -.62, -1]), unit([0, -1, .62]), .118, p.M2, 1.10, 9, .26, 0, .005, 10, p.S1, .0032, .04)
    lathe([(.044, -.004), (.050, .004), (.044, .012), (.036, .010)], p.S1, h + [0, -.036, .052], (0, -1, .25), 20); pearl(h + np.array([0, -.054, .058]), .0460, p.S5, 22)
    for sd in (1, -1):
        for j, (z0, dr) in enumerate(((1.452, .070), (1.440, .120))): beads(np.array([on_body(sd * x, z0 - .02 * j - dr * 4 * (x / .95) * (1 - x / .95) if x < .95 else z0 - .02 * j, .058 + .006 * j) for x in np.linspace(.10, .95, 15)]), .0086 - .001 * j, p.M2, 2.15, p.S1)
        stud(on_body(sd * .95, 1.446, .050), nr(np.array(sd * .95)), .0140, p.S1, 12); barnacles(on_body(sd * .72, 1.165, .046), nr(np.array(sd * .72)), .0110, p.S4, 5, 2.4, 30 + sd); coral(on_body(sd * .98, 1.150, .040), nr(np.array(sd * .98)) * .6 + Z_, .050, .0085, p.S2, 80 + sd, 2, .6)
    # kelp-green cloth that moves, a ring of shells over its root, pearls on strings
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.090, .960, .004, p.S4, .004, .003, 9)
    soft_panel(0, .42, 1.090, .430, .024, p.S4, .050, .010, 4, pin=5, point=.09, grow=0, cols=11, turn=True)
    for sd in (1, -1): soft_panel(sd * 1.12, .70, 1.090, .490, .020, p.S4, .062, .018, 5, pin=7, grow=0, cols=13, turn=True); soft_panel(sd * 2.48, .66, 1.090, .440, .020, p.S4, .062, .016, 5, pin=6, grow=0, cols=13, free=.12, turn=True)
    for i, (z_, R_, X) in enumerate(((.985, .150, (.62, 1.16, 1.70, 2.22)), (1.070, .165, (.40, .92, 1.44, 1.96)))):
        for sd in (1, -1):
            for j, x in enumerate(X): y = np.array(sd * x); scallop(on_body(sd * x, z_, .040 + .020 * i), unit(nr(y) * (.26 - .06 * i) - Z_), nr(y), R_, p.M1 if (j + i) % 2 else p.M2, .66, 5, .16, 0, .004, 6, p.S1, .0042, .05, rib=.034, fine=4, rs=4)
    for x, L in ((.30, .150), (.16, .205), (-.20, .175), (-.34, .120)):
        n_ = nr(np.array(x))
        def string_(P, n_=n_, big=L > .17): t = np.linspace(0, 1, len(P)); q = np.linspace(0, 1, max(int(L / .0165), 5)); C = np.stack([np.interp(q, t, P[:, a]) for a in range(3)], -1); tube(C, .0016, p.S1, "thread", 5, 12); [pearl(c, .0074, p.M2, 8) for c in C[1:-1]]; e = P[-1]; d_ = unit(P[-1] - P[0]); lathe([(0, -.006), (.012, .002), (.010, .010)], p.S1, e, d_, 12); pearl(e + d_ * .018, .0165 if big else .0135, p.S5, 12)
        soft.swing(on_body(x, 1.074, .074), -Z_ + n_ * .14, L, 4, string_)
    z = np.linspace(1.636, 1.475, 9); T = np.broadcast_to(np.linspace(-np.pi, np.pi, 57), (9, 57)); P = skin(T, z, .026, False) + nr(T) * (.020 * np.linspace(1, 0, 9) ** 2)[:, None, None]; slab(P, .006, p.M1, "gorget", None, nr(T)); tube(P[0], .0062, p.S1, "rim", 8, 10); beads(P[3] + nr(T[3]) * .008, .0088, p.M2, 2.2)
    for sd in (1, -1):                                              # shoulders: gold lames, a great shell that opens up and out, a reef on it
        lames(sd, ((.190, .295, .104, .120, 1.70), (.115, .225, .116, .134, 1.80), (-.085, .150, .080, .152, 1.95)), p.M1, rim=.0058); D1 = np.array(d1) * [sd, 1, 1]
        for t_, a_, R_, w_ in ((.090, 0, .315, 1.16), (.050, .85, .215, 1.0), (.050, -.85, .215, 1.0)): b = on_sh(sd, t_, a_, .134); o = out_sh(sd, a_); scallop(b, unit(o * .85 - D1 * .62 + Z_ * .10), unit(D1 + o * .55), R_, p.M2, w_, 9 if a_ == 0 else 7, .22, .04, .006, 9, p.S1, .0054, .040, rib=.034)
        for i, (t_, a_, L, r_, dp) in enumerate(((.105, .10, .145, .0215, 3), (.095, -.55, .115, .0170, 2), (.095, .58, .115, .0170, 2), (.165, -.25, .080, .0135, 2), (.165, .35, .080, .0135, 2))): coral(on_sh(sd, t_, a_, .134), unit(out_sh(sd, a_, .75) + Z_ * .35), L, r_, p.S2, 120 + i + 9 * (sd > 0), dp, .62, Z_)
        pearl(on_sh(sd, .118, 0, .168), .0290, p.S5, 14); barnacles(on_sh(sd, .180, .85, .122), out_sh(sd, .85), .0100, p.S4, 6, 2.4, 140 + sd); barnacles(on_sh(sd, .180, -.95, .122), out_sh(sd, -.95), .0100, p.S4, 6, 2.4, 150 + sd)
        beads(np.array([on_sh(sd, .272 + .040 * math.sin((x + 1.3) / 2.6 * np.pi), x, .112) for x in np.linspace(-1.3, 1.3, 17)]), .0082, p.M2, 2.2, p.S1)
    P, n = belt(1.095, .036, .024, p.S3); c = P[40] + n[40] * .004; scallop(c - [0, .002, .036], Z_, -Y_, .082, p.M2, 1.05, 7, .24, 0, .005, 9, p.S1, .0036, .04)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.18), dist=3.4)
elif which == "hands":
    wrap(arm_ax(.235, .030), S.OUT, S.SIDE, 0, 1.95, .012, p.M1, 14, 27, belly=.010, drop=.010); U = np.array(S.UP); O = np.array(S.OUT); D_ = np.array(S.SIDE)
    at_ = lambda t, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .05) + o)))(S.W + S.UP * t, S.OUT * math.cos(s) + S.SIDE * math.sin(s)); dir_ = lambda s: O * math.cos(s) + D_ * math.sin(s)
    scallop(at_(.050, 0, .020), unit(U + O * .20), O, .255, p.M2, .74, 7, .10, -.10, .005, 12, p.S1, .0036, .04)
    for i, (t, s, L) in enumerate(((.185, .75, .080), (.150, -.80, .074), (.110, .70, .058))): coral(at_(t, s, .014), dir_(s) * .8 + U, L, .0125, p.S2, i, 2, .6)
    pearl(at_(.058, 0, .032), .0135, p.S5); barnacles(at_(.090, -.85, .016), dir_(-.85), .0080, p.S4, 5, 2.4, 4); coil(arm_ax(.240, .240), S.OUT, S.SIDE, -math.pi, math.pi, 0, 1, .0075, .018, p.S1); hand_lames(4, p.M1, .024)
    h = on_hand(.035, 0, .010)
    if h: scallop(h[0] + U * .022, unit(-U + h[1] * .1), h[1], .058, p.M2, .75, 5, .18, 0, .003, 8, p.S1, .0024, .04)
    end()
elif which == "feet":
    wrap(shin_ax(.395, .130), S.Y, S.X, math.pi, 1.45, .012, p.M1, 12, 21, belly=.004); wrap(shin_ax(.430, .115), S.Y, S.X, 0, 1.75, .018, p.M1, 14, 27, belly=.010, drop=.014, keel=.010); sh = lambda z, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .06) + o)))(Vector((-.153, .062, z)), S.Y * math.cos(s) + S.X * math.sin(s)); dr = lambda s: np.array(S.Y * math.cos(s) + S.X * math.sin(s))
    scallop(sh(.215, 0, .036), unit(Z_ + dr(0) * .16), dr(0), .215, p.M2, .70, 7, .10, -.10, .005, 12, p.S1, .0036, .04); [scallop(sh(.245, s, .022), unit(Z_ + dr(s) * .34), dr(s), .165, p.M2, .68, 5, .12, -.08, .005, 10, p.S1, .0034, .04) for s in (1.15, -1.15)]
    pearl(sh(.222, 0, .052), .0145, p.S5)
    for i, (z, s, L) in enumerate(((.245, .60, .070), (.225, -.62, .076), (.190, .35, .054))): coral(sh(z, s, .024), dr(s) * .9 + Z_, L, .0120, p.S2, i, 2, .6)
    barnacles(sh(.165, -.45, .028), dr(-.45), .0085, p.S4, 7, 2.6, 3)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .013, p.M1, 9, 27, belly=.006, rimr=.0046)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .010 + .0045 * (3 - i), p.M1, 6, 21, belly=.004, rimr=.0042, thick=.006)
    lathe([(.050, -.016), (.050, .000), (.045, .014), (.031, .025), (.013, .030), (0, .0305)], p.M2, (-.179, -.172, .042), (-.10, -1, -.10), 18)
    barnacles((-.200, -.085, .092), (-.3, -.1, 1), .0070, p.S4, 5, 2.6, 8); end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.15, .010, p.M1, 6, 19, drop=.004); knee(p.M1); end()
elif which == "shield":                                             # a giant clam in a gold frame, a pearl where its halves would close
    CY, CZ = .150, -.12; H0 = np.array([.080, CY, CZ - .560]); WD = 1.22; P = scallop(H0, Z_, X_, 1.060, p.M1, WD, 8, .125, .02, .012, 27, None, 0, .030, None, .024, .016, 10, .375); tube(P[-1] + X_ * .002, .0105, p.S1, "rim", 7, 7); [tube(P[:, e], .0100, p.S1, "rim", 7, 6) for e in (0, -1)]
    Q = P.copy(); Q[..., 0] -= .036; face(Q, np.stack(put(p.S4, np.broadcast_to(np.linspace(.02, .98, Q.shape[1])[None], Q.shape[:2]), np.broadcast_to(np.linspace(.98, .02, Q.shape[0])[:, None], Q.shape[:2])), -1), np.broadcast_to(-X_, Q.shape), "back")
    scallop(H0 + [.040, 0, -.012], Z_, X_, .440, p.M1, 1.25, 7, .22, .02, .008, 16, p.S1, .0070, .030, None, .034, .02, 8, .62); lathe([(.074, -.010), (.082, .004), (.072, .016), (.058, .014)], p.S1, H0 + [.115, 0, .125], (1, 0, .1), 26); pearl(H0 + np.array([.138, 0, .128]), .064, p.S5, 26)
    lathe([(.050, -.030), (.062, -.010), (.058, .012), (.030, .030), (0, .034)], p.S1, H0 + [.030, 0, -.012], (1, 0, 0), 18)
    f = lambda r_, a_: P[int(round(r_ * 26)), int(round((a_ / .56 + 1) / 2 * 1.0 * (P.shape[1] - 1)))]
    for i, (r_, a_, L, w) in enumerate(((.96, .40, .105, .0170), (.90, .51, .085, .0140), (.97, -.46, .080, .0140), (.62, -.54, .085, .0145), (.46, .52, .070, .0125), (.99, .16, .060, .0110))): b = f(r_, a_); coral(b - X_ * .004, unit([.55, a_ * 1.6, .75]), L, w, p.S2, 200 + i, 3 if i < 4 else 2, .60)
    for i, (r_, a_) in enumerate(((.80, -.38), (.72, .30), (.55, -.25), (.93, -.10), (.50, .36))): barnacles(f(r_, a_) + X_ * .002, X_, .0175, p.S2 if i == 9 else p.M2, 8, 2.8, 210 + i)
    for sd in (1, -1): beads(sag(f(.88, sd * .50) + X_ * .020, H0 + [.110, sd * .070, .250], .070, 23) + X_ * (.030 * np.sin(np.linspace(0, np.pi, 23)))[:, None], .0105, p.S5 if sd > 5 else p.M2, 2.15, p.S1)
    shield_back(CY, CZ, .078); end(views=SHIELD_V, target=(.06, CY, CZ + .02), dist=3.3)
else:                                                               # a ship's anchor: its flukes strike, a stump of chain at the pommel
    grip(-.115, .110, .0180, p.S3, flat=1.05, turns=12); lathe([(.0150, -.112), (.024, -.124), (.024, -.140), (.014, -.150), (0, -.152)], p.S1); shaft(.095, .560, .0165, p.M1, 0, .0010, 1.2)
    for i in range(4): c = np.array([0, 0, -.176 - .044 * i]); e = (X_, Y_)[i % 2]; q = np.linspace(0, TAU, 21); tube(c + Z_ * (.030 * np.sin(q))[:, None] + e * (.0165 * np.cos(q))[:, None], .0058, p.S1, "link", 7, 5)
    lathe([(.0165, .112), (.030, .124), (.026, .140), (.034, .152), (.0165, .166)], p.S1); Yq = np.linspace(-.150, .150, 17); loft(np.stack([0 * Yq, 0 * Yq, .215 + .012 * (Yq / .15) ** 2], -1), Z_, Y_, .0001 + .0145 * (1 - .25 * np.abs(Yq / .15)), .0145, p.M1, "stock", 3, 10) if False else None
    Xq = np.linspace(-.125, .125, 17); loft(np.stack([Xq, 0 * Xq, 0 * Xq + .205], -1), Z_, Y_, .0140 * (1 - .22 * np.abs(Xq / .125)), .0120, p.M1, "stock", 3, 10); [pearl((sd * .134, 0, .205), .0190, p.S1, 14) for sd in (1, -1)]
    th = np.linspace(-1.30, 1.30, 41); R = .235; C = np.stack([0 * th, R * np.sin(th), .735 - R * np.cos(th) + .075], -1); T = unit(np.gradient(C, axis=0)); w = np.interp(np.abs(th), [0, .5, 1.0, 1.3], [.034, .028, .020, .014]); loft(C, X_, np.cross(T, X_), .0190 * np.interp(np.abs(th), [0, 1.3], [1.15, .7]), w, p.M1, "arms", 4, 12, .7); lathe([(.036, -.022), (.044, 0), (.036, .022)], p.S1, (0, 0, .560), (0, 0, 1), 18)
    for sd in (1, -1):                                              # the flukes: broad barbed blades
        t_ = sd * 1.18; b = np.array([0, R * math.sin(t_), .810 - R * math.cos(t_)]); d = unit([0, sd * math.cos(1.18) * .75 + sd * .20, math.sin(1.18)]); inn = unit(np.cross(d, X_) * -sd); k = np.linspace(0, 1, 12); C2 = b - d * .070 + d * (.215 * k)[:, None] + inn * (.016 * np.sin(k * np.pi))[:, None]; W = .062 * np.interp(k, [0, .22, .40, .75, 1], [.25, .95, 1, .50, .03])
        for x, wd in ((.0062, 1), (-.0062, 1)): leafy(C2 + X_ * x * 0, np.cross(d, X_) * W[:, None] * wd, X_ * np.sign(x), p.M1, "fluke", cup=-.05, thick=.012, cols=9) if x > 0 else None
        tube(np.concatenate([C2 + np.cross(d, X_) * W[:, None], (C2 - np.cross(d, X_) * W[:, None])[::-1]]), .0042, p.S1, "rim", 6, 9)
    scallop((.018, 0, .515), Z_, X_, .105, p.M2, .95, 7, .22, 0, .005, 10, p.S1, .0034, .04); scallop((-.018, 0, .515), Z_, -X_, .105, p.M2, .95, 7, .22, 0, .005, 10, p.S1, .0034, .04); [pearl((s * .036, 0, .530), .0170, p.S5, 16) for s in (1, -1)]
    for i, (c, d, L) in enumerate((((0, .10, .590), (.6, .5, .8), .046), ((0, -.09, .585), (-.7, -.3, .8), .042), ((0, .015, .300), (.8, .4, .5), .036), ((0, -.012, .430), (-.8, -.3, .6), .036))): coral(c, d, L, .0085, p.S2, 30 + i, 2, .6)
    barnacles((.018, .015, .380), (1, .3, 0), .0080, p.S4, 5, 2.2, 3); barnacles((0, .165, .650), (.9, .5, -.2), .0085, p.S4, 6, 2.2, 4); end(views=EDGE_V, target=(0, 0, .28), dist=2.6)
