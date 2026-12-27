"""Blender (headless): the Glacierheart Warden: grey steel that a glacier has grown over, white fur, a heart of blue light in the ice:
make.py -- helm|chest|hands|feet|legs|shield|mace. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)

if which == "helm":
    dark_inside(p.S3, off=-.014); AW = 1.25; ZS0, ZS1 = 1.757, 1.786
    low = lambda a: np.where(np.abs(a) < AW, ZS1 + .012 * np.clip(np.abs(a) / AW, 0, 1) ** 2, 1.592 + (ZS1 + .012 - 1.592) * np.exp(-((np.abs(a) - AW) / .10) ** 2)); P, n = skull(low, .010, p.M1, rows=22, cols=81, keel=.008)
    # the visor: a prow of steel with breaths cut in it, a slit above it
    a, k = np.linspace(-AW - .10, AW + .10, 45), np.linspace(0, 1, 15)[:, None]; z = ZS0 + .010 * np.abs(a[None] / AW) ** 2 - (.178 + .030 * np.exp(-(a[None] / .35) ** 2)) * k; P = head(a[None], z, .013 + .004 * np.sin(np.pi * k), .040 * np.sin(np.pi * (.30 + .55 * k))); slab(P, .006, p.M1, "visor", None, hn(P)); tube(hoop(P), .0048, p.S1, "rim", 6, 8)
    a = np.linspace(-AW, AW, 33); P = np.stack([head(a, z_, .001, .012) for z_ in np.linspace(ZS1 + .008, ZS0 - .008, 5)]); face(P, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 33)[None], (5, 33)), np.broadcast_to(np.linspace(.85, .15, 5)[:, None], (5, 33))), -1), hn(P), "glow")
    for sd in (1, -1):
        for i in range(4): x = sd * (.30 + .17 * i); zz = np.linspace(1.712 - .004 * i, 1.655, 6); tube(head(0 * zz + x, zz, .0185, .038), .0030, p.S3, "breath", 6, 7)
        for x, zz, o_ in ((1.18, 1.735, .018), (1.18, 1.66, .021), (1.18, 1.61, .019), (2.2, 1.62, .010), (2.2, 1.70, .010)): stud(head(np.array(sd * x), np.array(zz), o_), hn(head(np.array(sd * x), np.array(zz))), .0062, p.S1, 9)
    k = np.linspace(-1.0, 1.0, 25); a = np.linspace(-AW - .05, AW + .05, 41); P = np.stack([head(a, ZS1 + .010 + e - .010 * np.exp(-(a / .22) ** 2), .014 + o, .016) for e, o in ((.022, .002), (.012, .012), (0, .016), (-.006, .008))]); slab(P, .004, p.S1, "brow", None, hn(P))
    zz = np.linspace(1.812, 1.896, 9); loft(np.concatenate([head(np.zeros(9), zz, .014, .010), head(np.full(6, np.pi), np.linspace(1.898, 1.78, 6), .014)]), X_, unit(hn(np.concatenate([head(np.zeros(9), zz), head(np.full(6, np.pi), np.linspace(1.898, 1.78, 6))]))), .0100, .0060, p.S1, "keel", 8, 8)
    # the glacier: a crown that grows up and back, higher behind
    for i, (zz, a_, L, r_, back) in enumerate(((1.885, 0, .200, .0400, .45), (1.900, np.pi, .300, .0480, .95), (1.850, np.pi, .250, .0440, 1.45), (1.790, np.pi, .170, .0360, 1.9))): c = head(np.array(a_), np.array(zz), .000); crystal(c, (0, back, 1.0), L, r_, p.M2, 3 + i, 6, .60)
    for sd in (1, -1):
        for i, (a_, zz, L, r_, back, out) in enumerate(((.95, 1.868, .150, .0320, .75, .55), (1.75, 1.850, .235, .0390, 1.00, .62), (2.35, 1.800, .165, .0330, 1.35, .50))): c = head(np.array(sd * a_), np.array(zz), .002); crystal(c, (sd * out, back, 1.0), L, r_, p.M2, 11 * i + (sd > 0), 6, .60)
    crystal(head(np.array(0.), np.array(1.830), .020), (0, -.42, 1), .080, .0160, p.S5, 5, 6)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.80), dist=2.3)
elif which == "chest":
    z = np.linspace(1.480, 1.110, 22); k = np.linspace(0, 1, 22)
    for m in (0, math.pi): plate(1.32 - .12 * np.sin(np.pi * k), z, .018 + .034 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.M1, mid=m, keel=.014, drop=.018, cols=33)
    for sd in (1, -1):
        plate(np.full(12, .40), np.linspace(1.400, 1.110, 12), .012, p.S2, mid=sd * 1.57, cols=9, narrow=True)
        for z_ in (1.35, 1.24, 1.14): band(np.concatenate([skin(np.array([[x]]), np.array([z_]), .040, False)[0] for x in sd * np.linspace(1.12, 2.02, 9)]), nr(sd * np.linspace(1.12, 2.02, 9)), .011, p.S3); stud(on_body(sd * 1.16, z_, .048), nr(np.array(sd * 1.16)), .0070, p.S1, 9)
        for x, z_ in ((.30, 1.452), (.62, 1.452), (.55, 1.150), (.95, 1.160)): stud(on_body(sd * x, z_, .042), nr(np.array(sd * x)), .0066, p.S1, 9)
    # the heart: ice that has broken through the breastplate, light in its middle
    c = on_body(0, 1.330, .062); lathe([(.050, -.004), (.034, .012), (0, .020)], p.S5, c, (0, -1, 0), 14, "heart"); q = np.random.default_rng(4)
    for i, (g_, L, r_) in enumerate(((78, .150, .0230), (112, .118, .0200), (48, .100, .0180), (150, .092, .0190), (18, .078, .0180), (262, .165, .0240), (292, .120, .0200), (232, .112, .0190), (325, .080, .0180), (195, .082, .0170), (95, .070, .0260), (275, .080, .0270), (170, .055, .0220), (350, .052, .0220))):
        a_ = math.radians(g_); o = np.array([math.cos(a_), 0, math.sin(a_)]); b = on_body(.20 * o[0], 1.330 + .030 * o[2], .046); crystal(b, unit(o + np.array([0, -.30 - .35 * (i > 9) - .12 * (i % 3), 0])), L, r_, p.M2, i, 6)
    for i in range(6): a_ = TAU * i / 6 + .3; crystal(c + np.array([.014 * math.cos(a_), 0, .014 * math.sin(a_)]), (math.cos(a_) * .55, -1, math.sin(a_) * .55), .044, .0095, p.S5 if i % 2 else p.M2, 40 + i, 6)
    for i, z_ in enumerate((1.455, 1.385, 1.310, 1.235, 1.165)): b = on_body(math.pi, z_, .050); cluster(b, (0, 1, 0), (0, 1, .75 - .1 * i), .115 - .013 * i, .0230 - .002 * i, p.M2, 5, .55, 70 + i)                        # the spine
    panel(0, .46, 1.095, .520, .030, p.S2, .034, .008, 3, hem=p.S1, edge=p.S3, cols=17, point=.05); panel(np.pi, .62, 1.095, .500, .026, p.S2, .044, .010, 5, hem=p.S1, edge=p.S3, cols=19)
    for m in (1.12, -1.12, 1.95, -1.95): panel(m, .50, 1.090, .600, .014, p.S2, .034, .012, 7, cols=15)
    for i in range(5):
        a = 1.085 - i * .088
        for m, hf in ((.88, .44), (-.88, .44), (1.75, .44), (-1.75, .44)): Q_ = plate(np.full(6, hf * (1 + .01 * i)), np.linspace(a, a - .108, 6), (.030 + .021 * i + .024 * np.linspace(0, 1, 6)), p.M1, mid=m, drop=.018, cols=13, hang=True, narrow=True)
    # the fur collar and the gorget in it
    z = np.linspace(1.630, 1.475, 9); T = np.broadcast_to(np.linspace(-np.pi, np.pi, 57), (9, 57)); P = skin(T, z, .026, False) + nr(T) * (.016 * np.linspace(1, 0, 9) ** 2)[:, None, None]; slab(P, .006, p.M1, "gorget", None, nr(T)); tube(P[0], .0062, p.S1, "rim", 8, 10)
    for j, (z_, off, ln, cnt) in enumerate(((1.440, .058, .150, 78), (1.468, .064, .145, 78), (1.495, .068, .135, 76), (1.520, .068, .120, 74), (1.545, .064, .105, 70), (1.568, .056, .085, 64))): a = np.linspace(-np.pi, np.pi, cnt, False) + .07 * j; a = a[(np.abs(a) > (1.05, .80, .45, 0, 0, 0)[j]) & (np.abs(a) < (2.25, 2.25, 2.35, 2.5, 4, 4)[j])]; b = np.concatenate([skin(np.array([[x]]), np.array([z_]), off, False)[0] for x in a]); fur(b, nr(a), unit(nr(a) * .55 - Z_ * .85), ln, .0165, p.S4, 400 + 90 * j, .30)
    for sd in (1, -1):                                              # shoulders: three plates, a glacier's front on the uppermost
        lames(sd, ((.225, .325, .112, .128, 1.70), (.150, .262, .126, .148, 1.80), (.065, .195, .138, .170, 1.90), (-.110, .120, .100, .190, 2.05)), p.M1, rim=.0075)
        for i, (t, a_, L, r_, up) in enumerate(((.045, 0, .330, .0620, .95), (-.030, -.25, .230, .0500, 1.6), (.050, -.62, .235, .0500, .75), (.050, .62, .245, .0520, .75), (.120, .05, .200, .0440, .35))): b = on_sh(sd, t, a_, .150); crystal(b, unit(out_sh(sd, a_, .25) + Z_ * up), L, r_, p.M2, 100 + i + 20 * (sd > 0), 6, .62)
    P, n = belt(1.095, .040, .034, p.S3); c = P[40] + n[40] * .004; lathe([(.062, 0), (.062, .010), (.052, .017), (.040, .010), (0, .010)], p.S1, c, n[40], 6); crystal(c, n[40], .036, .034, p.S5, 7, 6, .4)
    end(target=(0, .02, 1.14), dist=3.3)
elif which == "hands":
    wrap(arm_ax(.235, .030), S.OUT, S.SIDE, 0, 1.95, .012, p.M1, 14, 27, belly=.010, drop=.010); wrap(arm_ax(.245, .200), S.OUT, S.SIDE, 0, 1.75, .026, p.M1, 5, 25, belly=.003)
    U = np.array(S.UP); O = np.array(S.OUT); D_ = np.array(S.SIDE)
    wrap(arm_ax(.262, .120), S.OUT, S.SIDE, 0, 2.05, .034, p.M1, 9, 27, belly=.004, drop=.018, rimr=.0055)
    for i, (t, L, r_) in enumerate(((.118, .105, .0250), (.080, .070, .0190))): c = S.W + S.UP * t; d = S.OUT; b = np.array(c + d * ((reach(c, d) or .05) + .030)); crystal(b, unit(np.array(d) * .70 + U), L, r_, p.M2, i, 6, .60)
    a = np.linspace(-np.pi, np.pi, 40, False); b, nn = [], []
    for x in a: c = S.W + S.UP * .222; d = S.OUT * math.cos(x) + S.SIDE * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .055) + .004))); nn.append(list(d))
    fur(np.array(b), np.array(nn), U, .070, .0140, p.S4, 20, .45)
    hand_lames(4, p.M1, .024)
    for i, s in enumerate((-.027, -.009, .009, .027)):
        h = on_hand(.080, s, .008)
        if h: crystal(h[0], unit(h[1] - U * .55), .030, .0078, p.M2, 30 + i, 6); 
    h = on_hand(.035, 0, .010)
    if h: crystal(h[0], h[1], .012, .013, p.S5, 5, 6, .4)
    end()
elif which == "feet":
    wrap(shin_ax(.420, .120), S.Y, S.X, math.pi, 1.50, .016, p.M1, 12, 23, belly=.006); wrap(shin_ax(.455, .105), S.Y, S.X, 0, 1.85, .024, p.M1, 14, 29, belly=.014, drop=.020, keel=.016, rimr=.0052)
    for i, (z, L, r_) in enumerate(((.400, .175, .0330), (.330, .120, .0270), (.265, .085, .0220))): c = Vector((-.153, .062, z)); d = S.Y; b = np.array(c + d * ((reach(c, d) or .06) + .040)); crystal(b, unit(np.array(d) * .55 + Z_), L, r_, p.M2, i, 6, .60)
    for j_, (z, ln) in enumerate(((.462, .120), (.445, .105))):
        a = np.linspace(-np.pi, np.pi, 44, False) + .07 * j_; b, nn = [], []
        for x in a: c = Vector((-.153, .062, z)); d = S.Y * math.cos(x) + S.X * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .07) + .034))); nn.append(list(d))
        fur(np.array(b), np.array(nn), unit(-Z_ + 0), ln, .0165, p.S4, 20 + j_, .50)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .014, p.M1, 9, 27, belly=.006, rimr=.0045)                                                     # the heel is closed
    for i in range(5): y0, y1 = .040 - .046 * i, -.026 - .046 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, (1.75, 1.85, 1.9, 1.95, 2.0)[i], .010 + .0035 * (4 - i), p.M1, 6, 21, belly=.004, rimr=.0042, thick=.006)
    lathe([(.0480, -.030), (.0485, .000), (.0455, .011), (.036, .020), (.018, .0255), (0, .0265)], p.M1, (-.180, -.189, .040), (-.10, -1, -.12), 22)                  # the toe
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .14), S.F, S.S, .35, 1.50, .010, p.M1, 12, 25, belly=.008, drop=.010); wrap(thigh_ax(.78, .52), S.F, S.S, .35, 1.40, .019, p.M1, 7, 23, drop=.010)
    for k0, k1, o, w in ((.20, .02, .012, 1.25), (-.02, -.17, .010, 1.15)): wrap(thigh_ax(k0, k1), S.F, S.S, .10, w, o, p.M1, 6, 19, drop=.004)
    r0 = knee(p.M1); c = np.array(S.KNEE + S.F * (r0 + .010)); D_ = np.array(S.D); F = np.array(S.F); s_ = np.array(S.S); crystal(c + D_ * .012, unit(F * .8 + D_), .120, .0280, p.M2, 3, 6, .6); crystal(c - D_ * .010, F, .024, .0120, p.S5, 6, 6, .5)
    end()
elif which == "shield":
    CY, CZ, HW, HH = .150, -.12, .325, .570; K_ = np.linspace(0, 1, 33); s = np.linspace(-1, 1, 25); wd = lambda k: np.interp(k, [0, .10, .22, .60, .82, 1], [.30, .62, .86, 1.0, .92, .66]); bx = lambda y: .118 - .85 * (y * HW) ** 2
    Y = s[None] * wd(K_)[:, None]; Zz = (-1 + 2 * K_[:, None]) - .10 * (1 - s[None] ** 2) * (1 - K_[:, None]) ** 3 + .06 * (1 - np.abs(s[None])) * K_[:, None] ** 5
    for off, place, sg in ((0, p.M1, 1), (-.026, p.S4, -1)):
        P = np.stack([bx(Y) + off, CY + HW * Y, CZ + HH * Zz], -1); face(P, np.stack(put(place, .5 + .48 * Y, .5 + .47 * np.clip(Zz, -1.03, 1.03)), -1), np.broadcast_to(X_ * sg, P.shape), "body")
        if sg > 0: E_ = hoop(P)
    tube(E_ - [.012, 0, 0], .0190, p.M2, "frame", 9, 5); tube(E_ + [.004, 0, 0], .0085, p.S1, "rim", 7, 7)
    for zz in (.78, -.46): k = (zz + 1) / 2; w_ = float(wd(k)); y = np.linspace(-w_, w_, 25); loft(np.stack([bx(y) + .008, CY + HW * y, CZ + HH * (zz + .05 * np.cos(y * 3))], -1), Z_, X_, .026, .0090, p.M2, "band", 3, 8); [stud((bx(v) + .016, CY + HW * v, CZ + HH * (zz + .05 * math.cos(v * 3))), (1, 0, 0), .0125, p.S1, 10) for v in w_ * np.array([-.88, -.45, .45, .88])]
    q = np.random.default_rng(8)
    for i in range(26):                                             # ice that has burst over the frame
        e = E_[(int(i * len(E_) / 26) + 3) % len(E_)]; o = unit(e - np.array([e[0], CY, CZ + .05])); big = .6 + .8 * max(o[2], 0) + .25 * abs(o[1]); cluster(e - o * .012 + [.006, 0, 0], X_, unit(o + X_ * q.uniform(.15, .55)), (.085 + .05 * (i % 3 == 0)) * big * q.uniform(.6, 1.3), .0210 * (.7 + .3 * big), p.S2, 4, .5, i)
    for i, (y, zz, L) in enumerate(((-.66, .56, .10), (.64, .50, .11), (.70, -.20, .08), (-.72, -.10, .085), (-.40, -.76, .08), (.36, -.80, .08))): cluster((bx(y) - .004, CY + HW * y, CZ + HH * zz), X_, unit([.9, y, zz * .7]), L, .026, p.S2, 5, .75, 60 + i, sit=-.1)
    shield_back(CY, CZ, .090); end(views=SHIELD_V, target=(.06, CY, CZ + .02), dist=3.3)
elif which == "mace":
    shaft(-.150, .430, .0140, p.S2, .0); grip(-.120, .110, .0185, p.S3, flat=1.05, turns=12); lathe([(0, -.200), (.016, -.194), (.024, -.180), (.024, -.166), (.017, -.150), (.015, -.142)], p.S1); crystal((0, 0, -.190), (0, 0, -1), .050, .0140, p.M2, 3, 6)
    for z in (.16, .30): lathe([(.0145, z - .008), (.0215, z - .004), (.0215, z + .004), (.0145, z + .008)], p.S1)
    Z = .520; C_ = np.array([0, 0, Z]); lathe([(.015, .405), (.030, .420), (.026, .436), (.040, .452), (.036, .470)], p.S1); lathe([(max(.050 * math.cos(x), 0), Z + .050 * math.sin(x)) for x in np.linspace(-1.5, np.pi / 2, 13)], p.S5, seg=18, part="heart")
    for i in range(4): a_ = np.pi * i / 4; q = np.linspace(-1.2, np.pi + 1.2, 25); o = np.stack([np.cos(q) * math.cos(a_), np.cos(q) * math.sin(a_), np.sin(q)], -1); loft(C_ + o * .056, np.cross(o, unit(np.cross(o[0], o[8]))), o, .0085, .0045, p.M1, "cage", 8, 8)
    g = (1 + 5 ** .5) / 2; m = 26
    for i in range(m):
        zz = 1 - 2 * (i + .5) / m; a_ = TAU * i / g; o = np.array([math.sqrt(1 - zz * zz) * math.cos(a_), math.sqrt(1 - zz * zz) * math.sin(a_), zz])
        if zz < -.80: continue
        big = 1 + .35 * max(-o[1], 0) + .55 * max(zz, 0); crystal(C_ + o * .036, o + Z_ * .10, .098 * big, .0165, p.M2, i, 6, .5)
    crystal(C_ + Z_ * .03, Z_, .215, .0230, p.M2, 77, 6, .55); [cluster((0, 0, .440), (math.cos(x), math.sin(x), 0), unit([math.cos(x) * .8, math.sin(x) * .8, -.8]), .050, .010, p.M2, 3, .5, 80 + int(x)) for x in (0, 2, 4)]
    end(views=EDGE_V, target=(0, 0, .22), dist=2.4)
