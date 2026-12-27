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
    for sd in (1, -1):
        for i, (a_, zz, L, r_, back, out) in enumerate(((.42, 1.868, .085, .0155, .25, .30), (.85, 1.862, .125, .0200, .45, .42), (1.32, 1.846, .180, .0250, .70, .52), (1.85, 1.835, .235, .0290, .85, .50), (2.45, 1.825, .200, .0270, 1.00, .30), (1.55, 1.795, .120, .0190, .95, .85), (2.15, 1.772, .110, .0180, 1.25, .60))):
            c = head(np.array(sd * a_), np.array(zz), .006); d = unit([sd * out, back, 1.0 if i < 5 else .45]); cluster(c, hn(c), d, L, r_, p.M2, 4 if i < 5 else 3, .42, 10 * i + (sd > 0))
        for i in range(7): a_ = sd * (.25 + .27 * i); c = head(np.array(a_), np.array(1.606 if i > 4 else 1.594 + .004 * (i > 2) - .012 * (i < 2)), .012 if i < 5 else .008, .022 if i < 5 else 0); crystal(c, (.10 * math.sin(a_), -.16 * math.cos(a_), -1), .052 + .030 * ((i * 5) % 3) / 2, .0078, p.M2, 60 + i, 5, .35)
    crystal(head(np.array(0.), np.array(1.830), .020), (0, -.42, 1), .080, .0160, p.S5, 5, 6); cluster(head(np.array(0.), np.array(1.838), .010), (0, -1, .3), (0, -.10, 1), .120, .017, p.M2, 4, .6, 91)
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
    for sd in (1, -1):                                              # ice creeps down the plate
        for i, (x, z_, L) in enumerate(((.34, 1.245, .058), (.18, 1.195, .052), (.52, 1.285, .050), (.62, 1.395, .046), (.42, 1.415, .055))): b = on_body(sd * x, z_, .050); cluster(b, nr(np.array(sd * x)), unit(np.array([sd * x * 1.2, -.75, (z_ - 1.33) * 7])), L, .0120, p.M2, 3, .7, 50 + i + 9 * (sd > 0))
    for i, z_ in enumerate((1.455, 1.385, 1.310, 1.235, 1.165)): b = on_body(math.pi, z_, .050); cluster(b, (0, 1, 0), (0, 1, .75 - .1 * i), .115 - .013 * i, .0230 - .002 * i, p.M2, 5, .55, 70 + i)                        # the spine
    panel(0, .46, 1.095, .520, .030, p.S2, .034, .008, 3, hem=p.S1, edge=p.S3, cols=17, point=.05); panel(np.pi, .62, 1.095, .500, .026, p.S2, .044, .010, 5, hem=p.S1, edge=p.S3, cols=19)
    for m in (1.12, -1.12, 1.95, -1.95): panel(m, .50, 1.090, .600, .014, p.S2, .034, .012, 7, cols=15)
    for i in range(4):
        a = 1.085 - i * .080
        for m, hf in ((.88, .44), (-.88, .44), (1.75, .44), (-1.75, .44)): Q_ = plate(np.full(6, hf * (1 - .04 * i)), np.linspace(a, a - .098, 6), .028 + .008 * i + .012 * np.linspace(0, 1, 6), p.M1, mid=m, drop=.014, cols=13, hang=True, narrow=True); [crystal(P_[-1, e] + Z_ * .012, unit(N_[-1, e] * .12 - Z_), .058 + .022 * (e % 3) / 2, .0100, p.M2, 200 + e, 5, .4) for P_, N_ in [Q_] for e in (2, 6, 9) if i == 3]
    # the fur collar and the gorget in it
    z = np.linspace(1.630, 1.475, 9); T = np.broadcast_to(np.linspace(-np.pi, np.pi, 57), (9, 57)); P = skin(T, z, .026, False) + nr(T) * (.016 * np.linspace(1, 0, 9) ** 2)[:, None, None]; slab(P, .006, p.M1, "gorget", None, nr(T)); tube(P[0], .0062, p.S1, "rim", 8, 10)
    for j, (z_, off, ln, cnt) in enumerate(((1.490, .050, .085, 84), (1.515, .054, .085, 80), (1.540, .054, .080, 74), (1.565, .048, .070, 64))): a = np.linspace(-np.pi, np.pi, cnt, False) + .07 * j; b = np.concatenate([skin(np.array([[x]]), np.array([z_]), off, False)[0] for x in a]); fur(b, nr(a), unit(nr(a) * .60 - Z_ * .80), ln, .0125, p.S4, 400 + 90 * j, .35)
    for sd in (1, -1):                                              # shoulders: three plates, a glacier's front on the uppermost
        lames(sd, ((.190, .272, .096, .106, 1.65), (.115, .215, .106, .120, 1.75), (-.085, .150, .074, .152, 1.95)), p.M1, rim=.0058)
        for i, (t, a_, L, r_) in enumerate(((.030, 0, .185, .0300), (.075, -.50, .140, .0250), (.070, .52, .135, .0240), (-.010, -.30, .135, .0230), (-.012, .34, .120, .0220), (.110, .02, .125, .0220), (.050, -1.05, .095, .0190), (.050, 1.05, .090, .0190))): b = on_sh(sd, t, a_, .136); cluster(b, out_sh(sd, a_), unit(out_sh(sd, a_, .30) + Z_ * .45), L, r_, p.M2, 5, .50, 100 + i + 20 * (sd > 0))
        for i in range(5): a_ = -1.2 + .6 * i; crystal(on_sh(sd, .262, a_, .104), unit(np.array(d1) * [sd, 1, 1] + out_sh(sd, a_) * .15 - Z_ * .25), .055 + .02 * (i % 2), .0095, p.M2, 150 + i, 5, .4)
    P, n = belt(1.095, .034, .024, p.S3); c = P[40] + n[40] * .004; lathe([(.046, 0), (.046, .008), (.038, .013), (.030, .008), (0, .008)], p.S1, c, n[40], 6); crystal(c, n[40], .030, .024, p.S5, 7, 6, .4)
    end(target=(0, .02, 1.14), dist=3.3)
elif which == "hands":
    wrap(arm_ax(.235, .030), S.OUT, S.SIDE, 0, 1.95, .012, p.M1, 14, 27, belly=.010, drop=.010); wrap(arm_ax(.245, .200), S.OUT, S.SIDE, 0, 1.75, .026, p.M1, 5, 25, belly=.003)
    U = np.array(S.UP); O = np.array(S.OUT); D_ = np.array(S.SIDE)
    for i, (t, s, L) in enumerate(((.190, 0, .085), (.150, -.35, .070), (.140, .35, .070), (.105, 0, .060), (.170, .80, .050), (.170, -.80, .050))): c = S.W + S.UP * t; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); b = np.array(c + d * ((reach(c, d) or .05) + .022)); cluster(b, np.array(d), unit(np.array(d) * .75 + U), L, .0125, p.M2, 4, .5, i)
    a = np.linspace(-np.pi, np.pi, 40, False); b, nn = [], []
    for x in a: c = S.W + S.UP * .222; d = S.OUT * math.cos(x) + S.SIDE * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .055) + .004))); nn.append(list(d))
    fur(np.array(b), np.array(nn), U, .044, .0095, p.S4, 20, .28)
    hand_lames(4, p.M1, .024)
    for i, s in enumerate((-.027, -.009, .009, .027)):
        h = on_hand(.080, s, .008)
        if h: crystal(h[0], unit(h[1] - U * .55), .030, .0078, p.M2, 30 + i, 6); 
    h = on_hand(.035, 0, .010)
    if h: crystal(h[0], h[1], .012, .013, p.S5, 5, 6, .4)
    end()
elif which == "feet":
    wrap(shin_ax(.395, .130), S.Y, S.X, math.pi, 1.45, .012, p.M1, 12, 21, belly=.004); wrap(shin_ax(.440, .115), S.Y, S.X, 0, 1.75, .018, p.M1, 14, 27, belly=.010, drop=.014, keel=.010)
    for i, (z, s, L) in enumerate(((.395, 0, .095), (.360, -.55, .078), (.360, .55, .078), (.310, 0, .062), (.265, .30, .050), (.270, -.34, .050))): c = Vector((-.153, .062, z)); d = S.Y * math.cos(s) + S.X * math.sin(s); b = np.array(c + d * ((reach(c, d) or .06) + .030)); cluster(b, np.array(d), unit(np.array(d) * .60 + Z_), L, .0140, p.M2, 4, .5, i)
    a = np.linspace(-np.pi, np.pi, 48, False); b, nn = [], []
    for x in a: c = Vector((-.153, .062, .440)); d = S.Y * math.cos(x) + S.X * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .07) + .026))); nn.append(list(d))
    fur(np.array(b), np.array(nn), -Z_, .060, .0110, p.S4, 20, .45)
    for i in range(4): y0, y1 = .010 - .044 * i, -.050 - .042 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, (1.45, 1.5, 1.5, 1.4)[i], .005 + .002 * (3 - i), p.M1, 5, 17, belly=.002, rimr=.0030, thick=.004)
    for i in range(3): crystal((-.180 + .018 * (i - 1), -.150, .046), (.25 * (i - 1), -.8, .7), .030, .0090, p.M2, 40 + i, 6)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .14), S.F, S.S, .35, 1.50, .010, p.M1, 12, 25, belly=.008, drop=.010); wrap(thigh_ax(.78, .52), S.F, S.S, .35, 1.40, .019, p.M1, 7, 23, drop=.010)
    for k0, k1, o, w in ((.20, .02, .012, 1.25), (-.02, -.17, .010, 1.15)): wrap(thigh_ax(k0, k1), S.F, S.S, .10, w, o, p.M1, 6, 19, drop=.004)
    r0 = knee(p.M1); c = np.array(S.KNEE + S.F * (r0 + .010)); D_ = np.array(S.D); F = np.array(S.F); s_ = np.array(S.S); cluster(c + D_ * .012, F, unit(F * .8 + D_), .062, .0150, p.M2, 5, .6, 3); crystal(c - D_ * .010, F, .024, .0120, p.S5, 6, 6, .5)
    for i, s in enumerate((-.4, .35, 1.1)): c = S.KNEE + (S.HIP - S.KNEE) * .50; d = S.F * math.cos(s) + S.S * math.sin(s); cluster(np.array(c + d * ((reach(c, d) or .08) + .022)), np.array(d), unit(np.array(d) * .6 + D_), .060, .0125, p.M2, 3, .5, 20 + i)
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
