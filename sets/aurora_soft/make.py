"""Blender (headless): the Aurora Cantor: a singer of the high snow: white robe, a silver face without a mouth, rods of ice like an organ's pipes with the
northern light hanging between them: make.py -- hood|chest|hands|feet|legs|staff|wand. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which); ICE = p.S2


def curtain(A_, B_, n, wave=.012, folds=5, seed=0, rows=7, place=None, bend=0.0):
    """light between two lines of points: A_ its bright lower edge, B_ the upper; it swings along n"""
    A_, B_ = np.asarray(A_, float), np.asarray(B_, float); m = len(A_); k = np.linspace(0, 1, rows)[:, None, None]; s = np.linspace(0, 1, m); w = (np.sin(s * TAU * folds + seed) + .4 * np.sin(s * TAU * folds * 2.3 + seed * 2)); G = A_[None] * (1 - k) + B_[None] * k + np.broadcast_to(n, A_.shape)[None] * (wave * w[None] * (.35 + .65 * k[..., 0]))[..., None] + np.broadcast_to(n, A_.shape)[None] * (bend * k[..., 0] ** 2)[..., None]
    UV = np.stack(np.broadcast_arrays((.03 + .94 * s)[None], .97 - .94 * k[..., 0]), -1); slab(G, .0024, place or p.S5, "curtain", UV, np.broadcast_to(np.broadcast_to(n, A_.shape)[None], G.shape))


def rod(c, d, ln, r, seed=0, cap=True):
    """one pipe: ice in a silver foot"""
    d = unit(d); crystal(c, d, ln, r, ICE, seed, 6, .90, .15, 1.0, .92, "rod")
    if cap: lathe([(r * 1.18, -r * .8), (r * 1.35, -r * .3), (r * 1.35, r * .9), (r * 1.12, r * 1.4)], p.S1, c, d, 12); ring(np.array(c) + d * ln * .46, d, r * 1.13, r * .16, p.S1, n=17, sides=6, up=(.1, .9, .2))


if which == "hood":
    a = np.linspace(-np.pi, np.pi, 81); k = np.linspace(0, 1, 32)[:, None]; f_ = np.exp(-(np.abs(a) / .92) ** 4)[None]; low = 1.842 * f_ + 1.590 * (1 - f_); z = ZC + TOP * .9995 - (ZC + TOP * .9995 - low) * k ** 1.25; P = head(a[None], z, .013); n = hn(P); P = P + n * ((np.sin(a[None] * 5 + 4 * k) * .0045 + np.sin(a[None] * 11 - 3 * k) * .0018) * k)[..., None]; P[0] = P[0].mean(0); slab(P, .006, p.M1, "hood", np.stack(np.broadcast_arrays(.5 + .47 * a[None] / np.pi, .985 - .97 * k), -1), n); tube(P[-1], .0060, p.S1, "rim", 7, 9)
    cowl(p.M1, hem=p.S1); dark_inside(p.S3, off=-.016)
    # the face: silver, calm, eyes nearly shut, no mouth
    zz = np.linspace(1.852, 1.612, 34); s = np.linspace(-1, 1, 39); W_ = np.interp(zz, [1.612, 1.625, 1.66, 1.72, 1.80, 1.852], [.20, .40, .68, .88, .96, .92])[:, None]; a = s[None] * W_; Z_g = np.broadcast_to(zz[:, None], a.shape); g = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
    nose = .034 * np.exp(-(np.abs(a) / .125) ** 2.2) * np.interp(Z_g, [1.700, 1.712, 1.725, 1.80, 1.83], [0, .85, 1, .30, .12]); sock = -.020 * np.exp(-(((np.abs(a) - .36) / .22) ** 2 + ((Z_g - 1.776) / .017) ** 2)); lid = .0125 * np.exp(-(((np.abs(a) - .36) / .17) ** 2 + ((Z_g - 1.772) / .010) ** 2)); brow = .010 * np.exp(-(((np.abs(a) - .36) / .30) ** 2 + ((Z_g - 1.803 - .008 * np.cos((np.abs(a) - .36) * 5)) / .009) ** 2)); chee = .010 * np.exp(-(((np.abs(a) - .46) / .22) ** 2 + ((Z_g - 1.728) / .026) ** 2)); chin = .011 * np.exp(-((a / .22) ** 2 + ((Z_g - 1.640) / .020) ** 2))
    P = head(a, Z_g, .003, .010) + hn(head(a, Z_g)) * (sock + lid + brow + chee + chin)[..., None] + np.array([0, -1, 0]) * nose[..., None]; slab(P, .005, p.M2, "face", None, hn(P)); tube(hoop(P), .0040, p.S1, "rim", 6, 9)
    for sd in (1, -1):
        t = np.linspace(-1, 1, 13); O = lambda dz, o: head(sd * (.36 + .175 * t), 1.7655 + .0055 * t ** 2 + dz, .0072 + o, .010); tube(O(0, 0), .0032 * (1 - .8 * t ** 2), p.S5, "eye", 6, 5)
        for i in range(3): q = np.linspace(0, 1, 9); tube(head(sd * (.30 + .10 * i) + 0 * q, 1.750 - (.060 + .02 * (i == 1)) * q, .0135 - .0045 * q, .010), .0020 * (1 - .6 * q), p.S5, "tear", 5, 5)       # three lines of light under each eye
    # a diadem, and the fan of pipes behind the head
    a = np.linspace(-1.10, 1.10, 41); P = np.stack([head(a, 1.852 + e + .016 * np.exp(-(a / .30) ** 2), .020 + o) for e, o in ((.011, 0), (.005, .004), (-.005, .004), (-.011, 0))]); slab(P, .004, p.S1, "band", None, hn(P)); crystal(head(np.array(0.), np.array(1.858), .022), (0, -.45, 1), .085, .0135, ICE, 1, 6); [crystal(head(np.array(sd * x), np.array(1.856), .022), (sd * .3, -.35, 1), L, .0100, ICE, i, 6) for i, (x, L) in enumerate(((.24, .055), (.48, .038))) for sd in (1, -1)]
    C_ = np.array([0, .128, 1.800]); cnt = 13; th = np.linspace(-1.62, 1.62, cnt); Ls = np.array([.185, .230, .262, .300, .330, .352, .372, .352, .330, .300, .262, .230, .185]); D_ = np.stack([np.sin(th), .16 + 0 * th, np.cos(th)], -1); q = np.linspace(-1.75, 1.75, 41); arc = lambda R, y=0: C_ + np.stack([np.sin(q), .16 + y + 0 * q, np.cos(q)], -1) * R; loft(arc(.128), Y_, np.stack([np.sin(q), 0 * q, np.cos(q)], -1), .0110, .0070, p.S1, "bow", 6, 8); loft(arc(.112), Y_, np.stack([np.sin(q), 0 * q, np.cos(q)], -1), .0060, .0050, p.S1, "bow", 6, 8)
    for i in range(cnt): rod(C_ + D_[i] * .128, D_[i], Ls[i] - .06, .0092, 10 + i)
    q = np.linspace(-1.60, 1.60, 81); R1 = np.interp(q, th, Ls) + .035 + .018 * np.sin(q * 11); O = np.stack([np.sin(q), .16 + 0 * q, np.cos(q)], -1); curtain(C_ + O * .160 + [0, .016, 0], C_ + O * R1[:, None] + [0, .016, 0], Y_, .0100, 9, 1.0, 9, bend=.03)
    for sd in (1, -1): b = head(np.array(sd * 2.35), np.array(1.80), .014); q = np.linspace(0, 1, 7)[:, None]; e = C_ + np.array([sd * .10, .02, .02]); tube(b + (e - b) * q, .0060, p.S1, "arm", 7, 8)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .04, 1.84), dist=2.7)
elif which == "chest":
    # a short stiff yoke under the belt, everything below it is cloth, edge to edge; the panels under the cloak are held close
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.075, .965, .004, p.S4, .004, .003, 9)
    for m in (.62, -.62): soft_panel(m, .18, 1.080, .430, .026, p.S4, .040, .010, 7, grow=0, cols=7)
    for m, hf, z1, o_ in ((1.30, .50, .470, .024), (-1.30, .50, .470, .024), (2.24, .44, .430, .028), (-2.24, .44, .430, .028)): soft_panel(m, hf, 1.080, z1, o_, p.M1, .054, .014, 7, point=.05, grow=0, cols=11, free=1 if abs(m) < 1.8 else .12)
    soft_panel(np.pi, .46, 1.085, .400, .030, p.M1, .054, .008, 3, point=.06, cols=11, grow=0, free=.12)
    # the stole: two bands of light from the shoulders to below the knee, each ends in small rods
    for sd in (1, -1):
        lapel(sd, .46, .26, 1.500, 1.110, .042, .030, p.M2, p.S1); soft_panel(sd * .225, .205, 1.085, .425, .032, p.M2, .042, .005, 4, grow=0, point=.02)
    for i, (z1, o_, pl) in enumerate(((1.330, .018, p.S4), (1.395, .028, p.M1))):
        a = np.linspace(-np.pi, np.pi, 97); k = np.linspace(0, 1, 13)[:, None]; low = z1 - .040 * np.cos(a * 2) * (np.cos(a) > 0) - .030 * np.exp(-((np.abs(a) - np.pi) / .5) ** 2); T = np.broadcast_to(a, (13, 97)); Z_r = 1.545 + (low[None] - 1.545) * k; zl = np.linspace(1.545, z1 - .06, 14); R_ = [skin(a[None], np.array([z_]), o_ + .010, False)[0] for z_ in zl]; G = np.zeros((13, 97, 3))
        for c_ in range(97): Q = np.array([x[c_] for x in R_]); G[:, c_] = np.stack([np.interp(-Z_r[:, c_], -zl, Q[:, e]) for e in range(3)], -1)
        G = G + nr(T) * (.0045 * np.sin(a * 16)[None] * k)[..., None]; slab(G, .004, pl, "mantle", None, nr(T)); tube(G[-1], .0036, p.S1, "hem", 6, 6)
    collar(1.480, 1.632, .014, p.M2, p.S1, .026)
    c = on_body(0, 1.455, .060); crystal(c + [0, .004, .010], (0, -.25, -1), .085, .0165, p.S5, 2, 6); [crystal(c + [sd * .020 * i, 0, .012], (sd * .22 * i, -.25, -1), .075 - .016 * i, .0100, ICE, 3 + i, 6) for i in (1, 2) for sd in (1, -1)]; q = np.linspace(-1, 1, 21); loft(c + np.stack([.062 * q, -.006 + 0 * q, .018 - .012 * q ** 2], -1), Z_, Y_, .0080 * (1.1 - np.abs(q)), .0060, p.S1, "clasp", 6, 8)
    th = np.linspace(-np.pi, np.pi, 73); zz = np.linspace(1.172, 1.066, 9); P = np.stack([skin(th[None], np.array([z]), .026 + .004 * math.sin(math.pi * q), False)[0] for z, q in zip(zz, np.linspace(0, 1, 9))]); P[..., 2] += .005 * np.sin(th * 2 + np.linspace(0, 5, 9)[:, None]); slab(P, .005, p.S4, "sash", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(th[None] * 2.5), np.linspace(.95, .55, 9)[:, None]), -1), np.broadcast_to(nr(th), P.shape)); [tube(P[e], .0050, p.S1, "rim", 7, 9) for e in (0, -1)]
    for a_, L in ((.56, .20), (.72, .28), (-.58, .24), (-.76, .17)):      # singing rods on cords
        b = on_body(a_, 1.070, .046); n_ = nr(np.array(a_))
        def chime(P, k_=int(a_ * 50) + 60): e = P[-1]; tube(np.linspace(P[0], e, 13), .0026, p.S1, "cord", 6, 14); rod(e, unit(P[-1] - P[0]), .066, .0074, k_)
        soft.swing(b, -Z_ + n_ * .12, L, 4, chime)
    for sd in (1, -1):                                              # shoulders: white caps, an organ's pipes on a silver bow, light between them
        lames(sd, ((.095, .240, .100, .108, 1.75), (-.080, .130, .074, .124, 1.90)), p.M1, rim=.0050); A1 = np.linspace(-1.25, 1.25, 41); tb = .050; loft(np.array([on_sh(sd, tb, x, .140) for x in A1]), np.array(d1) * [sd, 1, 1], np.array([out_sh(sd, x) for x in A1]), .0110, .0070, p.S1, "bow", 6, 8)
        xs = np.linspace(-1.10, 1.10, 9); Lp = np.array([.075, .110, .150, .190, .225, .190, .150, .110, .075]) * 1.05; Dp = lambda x: unit(out_sh(sd, x, .34) + Z_ * .60)
        for i, x in enumerate(xs): rod(on_sh(sd, tb, x, .142), Dp(x), Lp[i], .0098, 70 + i)
        q = np.linspace(-1.12, 1.12, 49); b = np.array([on_sh(sd, tb, x, .150) for x in q]); Dq = np.array([Dp(x) for x in q]); off = np.array(d1) * [sd, 1, 1] * -.012; curtain(b + Dq * .020 + off, b + Dq * (np.interp(q, xs, Lp) + .012 + .014 * np.sin(q * 13))[:, None] + off, np.array(d1) * [sd, 1, 1], .0070, 6, 2.0, 7)
        for i in range(7): a_ = -1.35 + .45 * i; rod(on_sh(sd, .238, a_, .112), unit(np.array(d1) * [sd, 1, 1] * .8 + out_sh(sd, a_) * .10 - Z_ * .5), .045 + .014 * (i % 2), .0055, 90 + i)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.04), dist=3.5)
elif which == "hands":
    U = np.array(S.UP); O = np.array(S.OUT); D_ = np.array(S.SIDE); q = np.linspace(-np.pi, np.pi, 41); kk = np.linspace(0, 1, 14)     # a wide sleeve, longer below
    R = np.interp(kk, [0, .3, .7, 1], [.076, .078, .090, .108]); G = np.array([[np.array(S.W) + U * (.225 - .215 * k_ - .035 * k_ ** 2 * (1 - math.cos(x)) * .5) + (O * math.cos(x) + D_ * math.sin(x)) * (r_ * (1 + .05 * k_ * math.sin(x * 7 + 1)) + .012 * k_ * (1 - math.cos(x)) * .5) for x in q] for k_, r_ in zip(kk, R)]); nn = np.broadcast_to(np.array([O * math.cos(x) + D_ * math.sin(x) for x in q])[None], G.shape); slab(G, .004, p.M1, "sleeve", None, nn); tube(G[-1], .0044, p.S1, "hem", 7, 8); tube(G[0], .0050, p.S1, "hem", 7, 8); g2 = G[-3:] + nn[-3:] * .0022; slab(g2, .002, p.M2, "band", np.stack(np.broadcast_arrays(np.linspace(.02, .98, 41)[None], np.linspace(.6, .4, 3)[:, None]), -1), nn[-3:])
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -2.8, -2.8 + TAU * 1.6, .010, .070, .0150, .003, p.S4, 90, .0030, .0015)
    for i, t in enumerate((.180, .140, .100)): s_ = (i - 1) * 0; b = np.array(S.W) + U * t + O * (.064 + .008 * i); rod(b, unit(U * .9 + O * .55), .080 - .016 * i, .0070, 10 + i)
    for s_ in (-.022, 0, .022):
        h = on_hand(.050, s_, .005)
        if h: crystal(h[0], unit(h[1] * .22 - U), .036, .0075, p.S5 if s_ == 0 else ICE, 20 + int(s_ * 1000), 6)
    end()
elif which == "feet":
    coil(shin_ax(.455, .115), S.Y, S.X, -2.8, -2.8 + TAU * 5.0, .05, .93, .0260, .004, p.S4, 300, .0032, .0022); wrap(shin_ax(.440, .190), S.Y, S.X, 0, 1.25, .022, p.M1, 13, 23, belly=.006, drop=.045, keel=.006)
    for z in (.400, .250): coil(shin_ax(z, z - .008), S.Y, S.X, -math.pi, math.pi, 0, 1, .0060, .032, p.S1)
    for i, s_ in enumerate((-.62, -.31, 0, .31, .62)): c = Vector((-.153, .062, .398)); d = S.Y * math.cos(s_) + S.X * math.sin(s_); rod(np.array(c + d * ((reach(c, d) or .06) + .034)), unit(np.array(d) * .30 + Z_), (.055, .082, .108, .082, .055)[i], .0078, 10 + i)
    for i in range(3): y0, y1 = -.015 - .046 * i, -.078 - .044 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.20 - .1 * i, .005 + .002 * (2 - i), p.M1, 6, 17, belly=.002, rimr=.0026, thick=.0035, drop=.012)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.M1, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    for k0 in (.02, -.14): coil(thigh_ax(0, 1), S.F, S.S, -2.6, -2.6 + TAU * 2.4, k0, k0 - .12, .0200, .004, p.S4, 150, .0032, .0022)
    end()
elif which == "staff":
    shaft(-.62, .52, .0135, p.S4, .0, vs=1.6); grip(-.105, .105, .0175, p.S3, flat=1.0, turns=12); lathe([(0, -.700), (.010, -.690), (.018, -.660), (.0190, -.640), (.0185, -.612), (.0140, -.602)], p.S1, seg=14); crystal((0, 0, -.680), (0, 0, -1), .100, .0120, ICE, 1, 6)
    for z in (.17, .33, .47): lathe([(.0145, z - .012), (.021, z - .006), (.023, z), (.021, z + .006), (.0145, z + .012)], p.S1, seg=16)
    lathe([(.0145, .505), (.028, .520), (.022, .535), (.030, .552), (.020, .568), (0, .570)], p.S1); R = .235; C_ = np.array([.030, 0, .800]); a = np.linspace(-2.05, 2.15, 57); w = np.clip(np.cos(np.linspace(-1, 1, 57) * 1.50), .05, 1) ** .7      # a crescent moon, open to one side
    o = np.stack([-np.cos(a), 0 * a, np.sin(a)], -1); loft(C_ + o * R, Y_, o, .0105 * (.3 + .7 * w), .0250 * w + .002, p.S1, "moon", 5, 10); q = np.linspace(0, 1, 9); tube(np.stack([0 * q, 0 * q, .565 + .05 * q], -1), .0085, p.S1, "neck", 8, 8)
    top = lambda x: math.sqrt(max((R - .030) ** 2 - x * x, 0)); xs = np.linspace(-.165, .165, 8); Lr = (.150, .225, .290, .330, .345, .310, .255, .175)
    for i, x in enumerate(xs):                                      # each chime hangs on a thread and swings
        z1 = .800 + top(x) - .012; L1 = Lr[i] * (.80 + .06 * (i % 2)) - .040
        def chime(P, i=i, L1=L1): tube(np.linspace(P[0], P[-1], 7), .0020, p.S1, "thread", 5, 6); d_ = unit(P[-1] - P[0]); lathe([(.0030, -.004), (.0075, .002), (.0080, .010)], p.S1, P[-1], d_, 10); rod(tuple(P[-1] + d_ * .006), tuple(d_), L1, .0095, 20 + i)
        soft.swing((x + .030, 0, z1 + .022), (0, 0, -1), .062, 3, chime, joint=2)
    q = np.linspace(-.185, .185, 49); Z1 = np.array([.800 + top(x) for x in q]); L_ = np.interp(q, xs, Lr); [curtain(np.stack([q + .030, .012 * s_ + 0 * q, Z1 - L_ * f - .012 * np.sin(q * 60)], -1), np.stack([q + .030, .012 * s_ + 0 * q, Z1 + .004], -1), Y_, .0110, f_, s_ + 1.0, 9) for s_, f, f_ in ((1, .30, 4), (-1, .22, 5))]
    crystal((-.205, 0, .800), (-1, 0, .12), .090, .0170, ICE, 60, 6); crystal(C_ + np.array([0, 0, R]), (0, 0, 1), .150, .0190, ICE, 61, 6); [crystal(C_ + np.array([sd * .055, 0, R - .008]), (sd * .35, 0, 1), .080, .0120, ICE, 62 + sd, 6) for sd in (1, -1)]
    soft.save_weapon()
    end(views=FACE_V, target=(0, 0, .18), dist=3.7)
else:                                                               # a tuning fork: silver, ice grown along its tines, light between them
    lathe([(0, -.150), (.012, -.144), (.017, -.128), (.014, -.112), (.011, -.104)], p.S1, seg=14); crystal((0, 0, -.140), (0, 0, -1), .040, .0090, ICE, 1, 6); shaft(-.110, .110, .0105, p.S4, 0, .0006, 2.4); grip(-.072, .072, .0145, p.S3, flat=1.0, turns=9)
    lathe([(.0110, .092), (.020, .102), (.015, .114), (.021, .126), (.014, .140), (.010, .150)], p.S1, seg=16); q = np.linspace(-1, 1, 41); H = .300; f = np.clip((np.abs(q) - .30) / .70, 0, 1); b = np.clip(np.abs(q) / .30, 0, 1); C = np.stack([np.sign(q) * .038 * np.sin(b * np.pi / 2), 0 * q, .152 + .038 * (1 - np.cos(b * np.pi / 2)) + H * f], -1); T = unit(np.gradient(C, axis=0)); loft(C, Y_, np.cross(T, Y_), .0085, .0075, p.S1, "tine", 4, 10, .6)
    for sd in (1, -1): crystal((sd * .038, 0, .485), (sd * .10, 0, 1), .095, .0135, ICE, 5 + sd, 6); [crystal((sd * .042, 0, .270 + .055 * i), (sd * .75, (-1) ** i * .25, 1), .056 - .007 * (i % 3), .0095, ICE, 10 + i + 5 * sd, 6) for i in range(4)]; lathe([(.0120, -.006), (.0135, 0), (.0120, .006)], p.S1, (sd * .038, 0, .478), seg=12)
    z = np.linspace(.200, .480, 25); curtain(np.stack([-.030 + 0 * z, 0 * z, z], -1), np.stack([.030 + 0 * z, 0 * z, z], -1), Y_, .0060, 4, 0, 7); crystal((0, 0, .175), (0, 0, 1), .120, .0110, p.S5, 9, 6)
    end(views=FACE_V, target=(0, 0, .20), dist=1.9)
