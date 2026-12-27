"""Blender (headless): the Nightglass Headsman: an executioner in knapped volcanic glass, a broken crown of shards, violet cloth:
make.py -- helm|chest|hands|feet|legs|axe|sword. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def shard(c, d, ln, r, seed=0, n=None, place=None, glow=False): crystal(c, d, ln, r, place or p.M1, seed, 5, .42, .5, .42, .80, "shard", up=n)
def eye(c, n, w, h, lids=True):
    """a buckle that looks back: a violet iris under two steel lids"""
    n = unit(n); up = unit(np.array([0, 0, 1.]) - n * n[2]); s = np.cross(up, n); q = np.linspace(-1, 1, 21); c = np.array(c); lathe([(h * .85, -.002), (h * .80, h * .22), (h * .45, h * .42), (0, h * .48)], p.S5, c, n, 18, "iris"); loft(c + n * h * .52 + up * (h * .55 * np.linspace(-1, 1, 7))[:, None], s, n, h * .10 * np.array([.1, .6, 1, 1.2, 1, .6, .1]), h * .05, p.S3, "slit", 8, 8)
    for sg in (1, -1): y = sg * h * (1 - q ** 2) ** .8; slab(np.stack([c + s * (w * q)[:, None] + up * (y * f + 0)[:, None] + n * o for f, o in ((1.45, 0), (1.15, h * .34), (.72, h * .50))]), .003, p.S1, "lid", None, np.broadcast_to(n, (3, 21, 3)))
    for sg in (1, -1): stud(c + s * sg * w * 1.02, n, h * .22, p.S1, 8)


if which == "helm":
    # the hood: heavy cloth to a point that falls back
    a = np.linspace(-np.pi, np.pi, 73); k = np.linspace(0, 1, 30)[:, None]; f_ = np.exp(-(np.abs(a) / .95) ** 4)[None]; low = 1.835 * f_ + 1.588 * (1 - f_); top = ZC + TOP * .9995; z = top - (top - low) * k ** 1.25; P = head(a[None], z, .013); n = hn(P); P = P + n * ((np.sin(a[None] * 5 + 5 * k) * .005 + np.sin(a[None] * 9 - 6 * k) * .0025) * k)[..., None]; P[0] = P[0].mean(0); pk = np.exp(-(k / .20) ** 2)[..., None]; P = P + np.array([0, .045, .060]) * pk + np.array([0, .030, 0]) * pk ** 3; slab(P, .006, p.M2, "hood", np.stack(np.broadcast_arrays(.5 + .47 * a[None] / np.pi, .985 - .97 * k), -1), n); tube(P[-1], .0052, p.S3, "rim", 7, 9); cowl(p.M2, hem=p.S3); dark_inside(p.S3, off=-.012)
    # the mask: one great flake of glass with two cuts for the eyes, down to a beak-like point
    def mask(a, z, o=0.0): return head(a, np.maximum(z, 1.560), .010 + o, .034 * np.clip(1 - np.abs(np.asarray(z) - 1.70) / .22, 0, 1) + .006) * [1, 1, 0] + np.stack(np.broadcast_arrays(0 * np.asarray(a, float), 0 * np.asarray(a, float), z), -1)
    for sd in (1, -1):
        A_ = np.linspace(0, 1, 8)
        for z0, z1, w0, w1, rows, sd_ in ((lambda x: 1.858 - .020 * x, lambda x: 1.792 + .020 * x - .012 * (x < .1), 1.05, 1.12, 5, 1), (lambda x: 1.764 + .022 * x, lambda x: 1.520 + .105 * x ** .8, 1.12, .92, 9, 2)):
            kk = np.linspace(0, 1, rows)[:, None]; aa = sd * A_[None] * (w0 + (w1 - w0) * kk); zz = z0(A_)[None] * (1 - kk) + z1(A_)[None] * kk; P = mask(aa, zz); UV = np.stack(np.broadcast_arrays(.5 + sd * .46 * A_[None], (.98 - .40 * kk) if sd_ == 1 else (.56 - .54 * kk)), -1); facets(P, UV, hn(P), p.M1, .0036, 5 + sd_)
            b = hoop(P); tube(b, .0032, p.S1, "rim", 5, 8)
        t = np.linspace(-1, 1, 11); O = mask(sd * (.46 + .30 * t), 1.783 + .012 * t, -.004); tube(O, .0072 * (1 - .75 * t ** 2), p.S5, "eye", 7, 5)
        for i, (x, zz) in enumerate(((.30, 1.655), (.45, 1.640), (.38, 1.605), (.25, 1.615))): q = np.linspace(-1, 1, 5); tube(mask(sd * (x + .05 * q), zz + .010 * q, .003), .0024 * np.array([.3, 1, 1.2, 1, .3]), p.S5, "cut", 5, 5)
    # the broken crown: shards that stand free behind the head, held by a steel band
    a = np.linspace(-1.70, 1.70, 41); P = np.stack([head(np.pi + a, 1.800 + .040 * np.cos(a) + e, .028 + o) for e, o in ((.012, 0), (.005, .004), (-.005, .004), (-.012, 0))]); slab(P, .004, p.S1, "band", None, hn(P))
    for i, (x, L, r_) in enumerate(((0, .360, .066), (-.44, .300, .058), (.44, .240, .058), (-.90, .330, .056), (.90, .170, .050), (-1.36, .190, .046), (1.36, .240, .046))):
        c = head(np.array(np.pi + x), np.array(1.800 + .040 * math.cos(x)), .040); d = unit([-.95 * math.sin(x), .62, 1.0 + .2 * math.cos(x)]); m = unit(c - np.array([0, 0, c[2]])); shard(c - d * .018, d, L, r_, i, None); shard(c - d * .010 + m * .006, unit(d + m * .5), L * .38, r_ * .62, 40 + i); lathe([(.010, -.004), (.011, .006), (0, .011)], p.S1, c, m, 8)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.82), dist=2.5)
elif which == "chest":
    z = np.linspace(1.470, 1.115, 16); k = np.linspace(0, 1, 16)
    plate(1.30 - .10 * np.sin(np.pi * k), z, .012 + .016 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.S4, mid=0, drop=.010, cols=31, rimof=p.S3); plate(1.36 - .10 * np.sin(np.pi * k), z, .012 + .014 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.S4, mid=math.pi, drop=.010, cols=31, rimof=p.S3)
    # glass flakes in rows, laid like a crow's feathers, bigger towards the middle; the breast ones open to a lit break
    for m0 in (0, math.pi):
        for j, (z_, cnt) in enumerate(((1.200, 4), (1.300, 3), (1.400, 4))):      # few and great: they read as glass from afar
            for i in range(cnt): x = (i - (cnt - 1) / 2) * .56; mid_ = math.exp(-(x / .6) ** 2); b = on_body(m0 + x, z_ + .040 + .012 * mid_, .044 + .006 * j); nn = nr(np.array(m0 + x)); d = unit(-Z_ + nn * .20 + nr(np.array(m0 + x + 1.57)) * x * .20); shard(b, d, .190 + .030 * mid_, .078, 31 * j + i, nn)
    c = on_body(0, 1.405, .062)
    for i, (g, L) in enumerate(((90, .130), (38, .100), (142, .100), (270, .190), (318, .120), (222, .120))): a_ = math.radians(g); o = np.array([math.cos(a_), 0, math.sin(a_)]); shard(c + o * .014 - Y_ * .012, unit(o + [0, -.34, 0]), L, .040, 200 + i)
    lathe([(.040, -.002), (.030, .022), (0, .034)], p.S5, c - Y_ * .012, (0, -1, 0), 7, "heart")
    for sd in (1, -1):                                              # two straps of the executioner's harness
        lapel(sd, .55, .62, 1.480, 1.120, .020, .046, p.S3); [stud(on_body(sd * (.56 + .015 * i), 1.44 - .075 * i, .056), nr(np.array(sd * .58)), .0075, p.S1, 8) for i in range(5)]
    # the skirt: long violet cloth, edge to edge, that moves; over each hip leather with three great flakes
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.090, .960, .004, p.M2, .004, .003, 9)
    soft_panel(0, .38, 1.090, .400, .030, p.M2, .044, .010, 4, point=.12, grow=0)
    for sd in (1, -1): soft_panel(sd * 1.09, .71, 1.090, .500, .026, p.M2, .060, .020, 5, point=-.06, pin=8, grow=0, cols=13); soft_panel(sd * 2.47, .67, 1.090, .380, .026, p.M2, .060, .018, 5, point=-.07, grow=0, cols=13, free=.12)
    for sd in (1, -1):
        for m, z1, o_ in ((1.95, .800, .040), (1.18, .770, .046)): P, N_ = panel(sd * m, .42, 1.085, z1, o_, p.S4, .036, .003, 3, edge=p.S3, cols=9, rows=12, point=.05, thick=.006); shard(P[1, 4] + N_[1, 4] * .010, unit(N_[4, 4] * .16 - Z_), .300, .086, 340 + int(m * 9), N_[4, 4])
        b = skin(np.array([[sd * 1.56]]), np.array([1.075]), .066)[0, 0]; shard(b, unit(nr(np.array(sd * 1.56)) * .22 - Z_), .240, .070, 360 + sd, nr(np.array(sd * 1.56)))
    P, n = belt(1.105, .060, .040, p.S3); belt(1.158, .010, .046, p.S1); belt(1.052, .010, .046, p.S1); eye(P[40] + n[40] * .008, n[40], .100, .056)
    for i in range(5, 78, 6):
        if abs(i - 40) > 8: stud(P[i] + n[i] * .004, n[i], .0095, p.S1, 8)
    # the neck: a high collar of upright flakes over cloth
    collar(1.480, 1.612, .016, p.M2, p.S3, .012)
    for i in range(7): a_ = np.pi + (i - 3) * .52; up = abs(i - 3) / 3; shard(on_body(a_, 1.490, .040), unit(Z_ + nr(np.array(a_)) * .66), .230 - .090 * up, .054, 400 + i, nr(np.array(a_)))
    for sd in (1, -1):                                              # shoulders: leather under great flakes; the left like a broken wing, the right an axe rest
        lames(sd, ((.150, .245, .098, .106, 1.6), (-.060, .185, .082, .134, 1.85)), p.S4, rim=.0046); big = 1.0 if sd > 0 else .66
        if sd > 0: W_ = ((.030, -.10, .560, .088, .62), (.060, -.62, .430, .080, .50), (.080, .42, .360, .074, .34), (.125, -.22, .330, .072, .10), (.020, -1.15, .280, .064, .55))      # the broken wing
        else: W_ = ((.060, 0, .210, .074, .10), (.075, -.75, .180, .066, .05), (.075, .75, .170, .066, .05))
        for i, (t, a_, L, r_, up) in enumerate(W_): b = on_sh(sd, t, a_, .122); shard(b, unit(out_sh(sd, a_, .30) + Z_ * up), L, r_, 500 + i + 20 * (sd > 0), out_sh(sd, a_))
        for i in range(3): a_ = -.80 + .80 * i; shard(on_sh(sd, .120, a_, .134), unit(np.array(d1) * [sd, 1, 1] + out_sh(sd, a_) * .26), .200, .070, 560 + i, out_sh(sd, a_))
        a = np.linspace(-1.5, 1.5, 21); band(np.array([on_sh(sd, .030, x, .136) for x in a]), np.array([out_sh(sd, x) for x in a]), .012, p.S1)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.14), dist=3.4)
elif which == "hands":
    U = np.array(S.UP); wrap(arm_ax(.235, .030), S.OUT, S.SIDE, 0, 1.75, .010, p.S4, 12, 23, belly=.006, drop=.010)
    for k0 in (.185, .120, .050): coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0085, .016, p.S3)
    for j, (t, L) in enumerate(((.225, .150), (.155, .135), (.090, .110))):
        for s in ((0,) if j else (-.62, .62)) if j != 1 else (-.5, .5): c = S.W + S.UP * t; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); nn = np.array(d); shard(np.array(c + d * ((reach(c, d) or .05) + .024)), unit(-U + nn * .16), L, .050, 10 * j + int(s * 4), nn)
    c = S.W + S.UP * .200; b = np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .016)); shard(b, unit(np.array(S.OUT) * .50 + U), .230, .048, 70, np.array(S.SIDE))
    for i, s in enumerate((-.028, -.009, .009, .028)):
        for j, t in enumerate((.030, .062)):
            h = on_hand(t + .022 * j, s, .005)
            if h: shard(h[0], unit(h[1] * .30 - U), .040, .0105, 90 + 4 * j + i, h[1])
    end()
elif which == "feet":
    wrap(shin_ax(.430, .110), S.Y, S.X, 0, 2.2, .010, p.S4, 14, 27, belly=.004, drop=.010)
    for z in (.405, .280, .160): coil(shin_ax(z, z - .001), S.Y, S.X, -math.pi, math.pi, 0, 1, .0095, .018, p.S3)
    for j, (z, L, r_) in enumerate(((.415, .190, .066), (.310, .165, .060), (.215, .130, .052))): c = Vector((-.153, .062, z)); d = S.Y; nn = np.array(d); shard(np.array(c + d * ((reach(c, d) or .06) + .026)), unit(-Z_ + nn * .16), L, r_, 10 * j, nn)
    for i, s in enumerate((-.95, .95)): c = Vector((-.153, .062, .385)); d = S.Y * math.cos(s) + S.X * math.sin(s); nn = np.array(d); shard(np.array(c + d * ((reach(c, d) or .06) + .022)), unit(-Z_ + nn * .18), .200, .056, 60 + i, nn)
    c = Vector((-.153, .062, .420)); shard(np.array(c + S.Y * ((reach(c, S.Y) or .06) + .024)), unit(np.array(S.Y) * .42 + Z_), .200, .054, 80, np.array(S.Y))
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.S4, 9, 27, belly=.006, rimr=.0045)                                                     # the heel is closed
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .008 + .0035 * (3 - i), p.S4, 6, 21, belly=.004, rimr=.0040, thick=.006)
    for i in range(3): shard((-.185 + .020 * (i - 1), -.135, .040), (.22 * (i - 1), -1, .28), .062, .0140, 95 + i, (0, 0, 1))
    lathe([(.047, -.016), (.046, .000), (.041, .012), (.029, .021), (.012, .026), (0, .0265)], p.S4, (-.179, -.172, .040), (-.10, -1, -.10), 18)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S4, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    D_ = np.array(S.D)
    r0 = knee(p.S4); c = np.array(S.KNEE + S.F * (r0 + .008)); F = np.array(S.F); s_ = np.array(S.S)
    for i, (x, y, L) in enumerate(((0, -1, .120), (.8, -.4, .080), (-.8, -.4, .080))): shard(c, unit(D_ * y + s_ * x + F * .50), L, .040, 50 + i, F)
    lathe([(.014, 0), (.010, .014), (0, .019)], p.S5, c + F * .008, F, 7, "light"); end()
elif which == "axe":
    shaft(-.640, .640, .0165, p.S2, .010, vs=1.2); grip(-.125, .125, .0215, p.S3, flat=1.05, turns=14, sway=.010); grip(-.520, -.330, .0205, p.S3, flat=1.05, turns=11, sway=.010); lathe([(0, -.735), (.012, -.720), (.024, -.690), (.027, -.665), (.020, -.640), (.017, -.630)], p.S1, seg=8); shard((0, 0, -.715), (0, 0, -1), .105, .018, 1, (1, 0, 0))
    for z in (.18, .25, .37): lathe([(.017, z - .010), (.0255, z - .005), (.0255, z + .005), (.017, z + .010)], p.S1, seg=8)
    Z = .500; t = np.linspace(-1, 1, 21); ed = np.stack([0 * t, -.300 + .085 * t ** 2 - .020 * (t < 0) * np.abs(t), Z + .010 + .330 * t - .045 * (t < 0) * np.abs(t)], -1); bk = np.stack([0 * t, -.050 - .030 * np.abs(t) ** 1.5, Z + .095 * t], -1); knapped(ed, bk, p.M1, .0190, 6, .0032, 3, wave=.012)
    t = np.linspace(-1, 1, 9); ed = np.stack([0 * t, .190 - .10 * np.abs(t) ** 1.4, Z + .015 + .100 * t], -1); bk = np.stack([0 * t, .040 + 0 * t, Z + .070 * t], -1); knapped(ed, bk, p.M1, .0170, 4, .0030, 5, wave=.008)
    loft(np.stack([0 * t, 0 * t, Z + .135 * t], -1), X_, Y_, .024 * np.array([.75, .9, 1, 1, 1, 1, 1, .9, .75]), .050 * np.array([.5, .8, 1, 1.1, 1.1, 1.1, 1, .8, .5]), p.S1, "socket", 4, 12, .6)
    for sg in (1, -1): eye((sg * .024, 0, Z), (sg, 0, 0), .050, .028); [loft(np.stack([sg * (.021 - .006 * q), -.040 - .110 * q, Z + s * (.050 + .100 * q)], -1), Z_, X_, .0110 * (1 - .8 * q), .0060 * (1 - .5 * q), p.S1, "claw", 6, 8) for s in (1, -1) for q in [np.linspace(0, 1, 9)]]; tube(np.stack([sg * .0195 + 0 * t, -.150 - .035 * (1 - t ** 2), Z + .008 + .185 * t], -1), .0036 * (1.1 - np.abs(t)), p.S5, "vein", 5, 6)
    for i, (d, L) in enumerate((((0, -.10, 1), .220), ((0, -.55, 1), .120), ((0, .50, 1), .130))): shard((0, .0, Z + .115), d, L, .026, 20 + i, (1, 0, 0))
    q = np.linspace(0, 1, 9)
    for i in range(3): a_ = 2.1 * i; tube(np.stack([.024 * np.cos(a_) + .010 * np.sin(q * 3 + i), .024 * np.sin(a_) + .03 * q ** 2, .345 - (.10 + .03 * i) * q], -1), .0042 * (1 - .4 * q), p.M2, "rag", 5, 4)
    end(views=EDGE_V, target=(0, -.03, .06), dist=3.6)
else:                                                               # the sword: a steel spine with teeth of glass on both sides
    lathe([(0, -.185), (.014, -.178), (.021, -.160), (.019, -.140), (.012, -.128)], p.S1, seg=8); shard((0, 0, -.176), (0, 0, -1), .045, .012, 1, (1, 0, 0)); shaft(-.135, .060, .0120, p.S2); grip(-.120, .055, .0150, p.S3, flat=1.25, turns=11)
    q = np.linspace(-1, 1, 21); loft(np.stack([0 * q, .115 * q, .074 + .030 * np.abs(q) ** 2.2], -1), X_, Z_, .0150 * (1 - .5 * np.abs(q)), .0125 * (1 - .45 * np.abs(q)), p.S1, "guard", 6, 10); [shard((0, sg * .108, .100), (0, sg * .8, .7), .060, .013, 5 + sg, (1, 0, 0)) for sg in (1, -1)]; [eye((sg * .013, 0, .078), (sg, 0, 0), .034, .019) for sg in (1, -1)]
    z = np.linspace(.080, .860, 15); loft(np.stack([0 * z, 0 * z, z], -1), X_, Y_, .0085 * np.linspace(1, .55, 15), .0215 * np.linspace(1, .60, 15), p.S1, "spine", 1.3, 10, .6)
    for sg in (1, -1):
        tube(np.stack([sg * .0088 * np.linspace(1, .56, 15), 0 * z, z], -1)[1:-1], .0026, p.S5, "vein", 5, 6)
        for i in range(8): z0 = .125 + .088 * i; L = .092 - .003 * i; W_ = (.066 - .0035 * i) * (1 + .10 * (i % 2)); t = np.linspace(0, 1, 7); ed = np.stack([0 * t, sg * (.014 + W_ * np.interp(t, [0, .25, .62, 1], [.35, .86, 1.0, .15])), z0 - .018 + (L + .024) * t], -1); bk = np.stack([0 * t, sg * (.012 + 0 * t), z0 + L * t * .92], -1); knapped(ed, bk, p.M1, .0085, 4, .0016, 40 + i + 10 * (sg > 0), wave=.004)
        [stud((sg * .0085 * (1 - .05 * i), 0, .150 + .088 * i), (sg, 0, 0), .0055, p.S1, 7) for i in range(0, 8, 2)]
    shard((0, 0, .835), (0, 0, 1), .185, .034, 60, (1, 0, 0)); end(views=EDGE_V, target=(0, 0, .36), dist=2.9)
