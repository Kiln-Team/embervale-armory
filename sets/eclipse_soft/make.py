"""Blender (headless): the Eclipse Duelist: matt black plate with rays of gold, a black sun with its corona behind the head:
make.py -- helm|chest|hands|feet|legs|sword|wand. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def sun(c, n, up, r, rays=16, long=1.0, disc=None, a0=-math.pi, a1=math.pi, wavy=True, thick=.0040, place=None, flat=.16, seed=0, ring_=True):
    """a black sun: its disc, the ring of light at its edge, rays by turns straight and like flames; n = towards the one who looks, a0..a1 = where rays stand (0 = up)"""
    n = unit(np.asarray(n, float)); up = np.asarray(up, float); up = unit(up - n * up.dot(n)); s = np.cross(up, n); c = np.asarray(c, float); full = a1 - a0 > TAU - .01; x = np.linspace(a0, a1, rays + (1 if full else 0))[:-1 if full else None]
    for i, a in enumerate(x):
        d = up * math.cos(a) + s * math.sin(a); t = -up * math.sin(a) + s * math.cos(a); L = r * long * ((.95, .55)[i % 2] if wavy else .8) * (1 + .06 * math.sin(i * 2.3 + seed)); q = np.linspace(0, 1, 11); C = c + d * (r * .96 + L * q)[:, None] + t * ((r * .085 * np.sin(q * 7.5) * (1 - .4 * q)) if wavy and i % 2 == 0 else 0 * q)[:, None]
        leafy(C, t * (r * (.105 if i % 2 == 0 else .070) * np.interp(q, [0, .25, .7, 1], [1, .9, .5, .02]))[:, None], n, place or p.M2, "ray", cup=-.10, thick=thick, cols=5)
    if ring_:
        g = np.linspace(0, TAU, 9); sg = 56 if r > .05 else 36; lathe([(r * (1 + .050 * math.cos(q)), r * .050 * math.sin(q)) for q in g], p.S5, c, n, sg); lathe([(r * (1.075 + .026 * math.cos(q)), r * .026 * math.sin(q)) for q in g[::2]], p.S1, c - n * .001, n, sg)
        lathe([(r * .99, -r * .05), (r * .99, r * .015), (r * .80, r * flat * .75), (r * .45, r * flat), (0, r * flat * 1.05)], disc or p.M1, c, n, 40); lathe([(r * .99, 0), (0, r * .03)], disc or p.M1, c - n * r * .04, -n, 40)


def seam(P, r=.0026, place=None): tube(np.asarray(P, float), r * np.interp(np.linspace(0, 1, len(P)), [0, .15, .85, 1], [.2, 1, 1, .2]), place or p.S5, "seam", 5, 7)


if which == "helm":
    dark_inside(p.S3, off=-.012); low = lambda a: 1.592 + .024 * np.exp(-(np.abs(a) / .5) ** 2) * -1 + .012 * np.cos(a * 2); skull(low, .012, p.M1, rows=24, cols=89, keel=.016)
    a = np.linspace(-1.02, 1.02, 41); k = np.linspace(0, 1, 18)[:, None]; T_ = 1.905 - .060 * (np.abs(a) / 1.02) ** 1.5; B_ = 1.556 + .072 * (np.abs(a) / 1.02) ** 1.2; P = head(np.broadcast_to(a, (18, 41)), T_[None] + (B_ - T_)[None] * k, .020 + .008 * np.sin(np.pi * k), .030 + .020 * np.sin(np.pi * k)); slab(P, .005, p.M1, "mask", None, hn(P)); tube(hoop(P), .0040, p.S1, "rim", 6, 8)
    for sd in (1, -1):                                              # the eyes: two thin crescents; below them the face is blank, one ray of gold down its middle
        x = np.linspace(.13, .70, 15); q = np.linspace(0, 1, 15); E_ = np.stack([head(sd * x, 1.786 + .030 * q ** 1.6 + e * .0085 * np.sin(np.pi * q ** .8) ** .8 - .006 * np.sin(np.pi * q), .031, .050) for e in (1, .3, -.3)]); face(E_, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 15)[None], (3, 15)), np.broadcast_to(np.linspace(.8, .2, 3)[:, None], (3, 15))), -1), hn(E_), "eye"); [tube(E_[e], .0026, p.S1, "rim", 5, 7) for e in (0, -1)]
        for i, (x0, z0, z1) in enumerate(((.30, 1.755, 1.640), (.52, 1.765, 1.672), (.74, 1.775, 1.705))): z = np.linspace(z0, z1, 9); seam(head(np.full(9, sd * x0) * np.linspace(1, .80, 9), z, .031, .048), .0024)
    z = np.linspace(1.900, 1.590, 21); loft(head(0 * z, z, .026 + .008 * np.sin(np.pi * np.linspace(0, 1, 21)), .030 + .020 * np.sin(np.pi * np.linspace(0, 1, 21))), X_, -Y_, .0070 * np.interp(np.linspace(0, 1, 21), [0, .3, .45, 1], [.8, 1.3, .8, .15]), .0060, p.M2, "ray", 5, 8)
    for i, x in enumerate(np.linspace(-.92, .92, 9)): b = head(np.array(x), np.array(1.898 - .055 * (abs(x) / .92) ** 1.5), .022, .02); L = (.105 if i == 4 else .072 if i % 2 == 0 else .050); q = np.linspace(0, 1, 9); d = unit(Z_ + nr(np.array(x)) * .28); C = b + d * (L * q)[:, None]; leafy(C, unit(np.cross(d, nr(np.array(x)))) * (.0100 * np.interp(q, [0, .3, 1], [.8, 1, .03]))[:, None], nr(np.array(x)), p.M2, "crown", cup=-.1, thick=.004, cols=5)
    c = np.array([0, .175, 1.880]); sun(c, (0, -1, 0), Z_, .185, 22, .62, flat=.05); q = np.linspace(0, 1, 7)[:, None]; [tube(head(np.array(math.pi - sd * .35), np.array(z_), .004) * (1 - q) + (c + np.array([sd * .05, 0, z_ - 1.88])) * q, .0065, p.S1, "stay", 7, 8) for sd in (1, -1) for z_ in (1.83,)]
    for z_ in (1.700, 1.655, 1.610): a = np.linspace(1.35, TAU - 1.35, 41); seam(head(a, z_ + .010 * np.cos(a), .016), .0024)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .15)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .30))], target=(0, .06, 1.84), dist=2.8)
elif which == "chest":
    z = np.linspace(1.480, 1.110, 19); k = np.linspace(0, 1, 19)
    for m in (0, math.pi): plate(1.32 - .14 * np.sin(np.pi * k), z, .018 + .030 * np.sin(np.pi * np.clip(.14 + .78 * k, 0, 1)), p.M1, mid=m, keel=.014, drop=.026, cols=31)
    c = on_body(0, 1.335, .062); sun(c, (0, -1, .12), Z_, .062, 16, .85, flat=.22)
    for i, g in enumerate(np.linspace(-1.35, 1.35, 9)):              # long rays run out over the breastplate, thin as wire
        q = np.linspace(0, 1, 11); x = np.sin(g) * (.36 + .62 * q); zz = 1.335 + np.cos(g) * (.105 + .080 * q) * (1.1 if math.cos(g) < 0 else .9); seam(np.array([on_body(a_, min(max(z_, 1.13), 1.462), .062 - .010 * j / 10) for j, (a_, z_) in enumerate(zip(x, zz))]), .0032, p.S5 if i % 2 else p.S1)
    b = on_body(math.pi, 1.340, .068); sun(b, (0, 1, .1), Z_, .045, 12, .8, flat=.22)
    for sd in (1, -1):
        for z_ in (1.35, 1.25, 1.15): band(np.concatenate([skin(np.array([[x]]), np.array([z_]), .036, False)[0] for x in sd * np.linspace(1.08, 2.06, 9)]), nr(sd * np.linspace(1.08, 2.06, 9)), .010, p.S3); stud(on_body(sd * 1.10, z_, .046), nr(np.array(sd * 1.10)), .0066, p.S1, 8)
    # the coat: long tails split for a fencer, ivory within
    # cloth, edge to edge, sewn fast as far down as the plates over it reach (pin); the tails under the cloak are held close
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.085, .960, .004, p.S4, .004, .003, 9)
    for m in (.57, -.57): soft_panel(m, .43, 1.085, .430, .027, p.S4, .056, .018, 5, point=-.05, pin=4, grow=0, cols=11)
    for m in (1.40, -1.40): soft_panel(m, .40, 1.085, .540, .026, p.S3, .040, .012, 5, pin=8, grow=0)
    for m in (2.47, -2.47): soft_panel(m, .67, 1.085, .360, .027, p.S4, .056, .018, 5, point=-.05, grow=0, cols=13, free=.12)
    for m, wd, zs_ in ((1.38, .40, ((1.080, .930), (.955, .790))), (-1.38, .40, ((1.080, .930), (.955, .790))), (0, .26, ((1.080, .900),))):
        for i, (z0, z1) in enumerate(zs_): P, N_ = panel(m, wd - .04 * i, z0, z1, .032 + .010 * i, p.M1, .030, 0, 3, cols=13, rows=7, hem=p.S1, edge=p.S1, point=.050, thick=.006); [seam(P[1:-1, j] + N_[1:-1, j] * .003, .0024) for j in (4, 8)]
    collar(1.480, 1.640, .016, p.M1, p.S1, .034)
    for i, x in enumerate(np.linspace(1.0, TAU - 1.0, 11)): b = skin(np.array([[x]]), np.array([1.600]), .050, False)[0, 0] + Z_ * .030; q = np.linspace(0, 1, 7); d = unit(Z_ + nr(np.array(x)) * .5); L = .050 + .022 * (i % 2); leafy(b + d * (L * q)[:, None], unit(np.cross(d, nr(np.array(x)))) * (.0095 * np.interp(q, [0, .3, 1], [.9, 1, .03]))[:, None], nr(np.array(x)), p.M2, "ray", cup=-.1, thick=.0035, cols=5)
    for sd in (1, -1):                                              # the sword arm: a half sun stands on the shoulder; the other arm a drape of night
        lames(sd, ((.185, .272, .096, .106, 1.65), (.110, .210, .106, .120, 1.75), (-.085, .150, .076, .146, 1.95)), p.M1, rim=.0050); D1 = np.array(d1) * [sd, 1, 1]; o = out_sh(sd, 0)
        for t_ in (.040, .090, .245): seam(np.array([on_sh(sd, t_, x, np.interp(t_, [0, .1, .25], [.142, .150, .112])) for x in np.linspace(-1.2, 1.2, 17)]), .0030)
        if sd < 0: sun(on_sh(sd, .045, 0, .150), unit(D1 + o * .35), unit(o + Z_ * .35), .098, 13, .95, a0=-1.75, a1=1.75, flat=.18); sun(on_sh(sd, .160, 0, .150), unit(D1 + o * .5), unit(o + Z_ * .2), .050, 9, .8, a0=-1.6, a1=1.6, flat=.2, ring_=False)
        else:
            x = np.linspace(-1.5, 1.5, 29); q = np.linspace(0, 1, 14)[:, None]; T_ = -.050 + (.300 + .070 * np.cos(x)[None]) * q; G = np.array([[on_sh(sd, T_[i, j], x[j], np.interp(T_[i, j], [-.05, .1, .37], [.128, .166, .150]) + .006 * math.sin(x[j] * 9) * q[i, 0]) for j in range(29)] for i in range(14)]); slab(G, .004, p.S4, "drape", np.stack(np.broadcast_arrays(np.linspace(.02, .98, 29)[None], .98 - .96 * q), -1), np.array([[out_sh(sd, y) for y in x]] * 14)); tube(G[-1], .0034, p.S1, "hem", 5, 7); sun(on_sh(sd, -.020, 0, .142), unit(o - D1 * .2), D1 * -1, .036, 12, .8, flat=.25)
    P, n = belt(1.092, .040, .030, p.S3); c = P[40] + n[40] * .006; sun(c, -Y_, Z_, .026, 12, .75, flat=.25)
    for a_, L in ((.52, .11), (.66, .17), (.80, .13)):              # small suns on chains
        b = on_body(a_, 1.072, .052); n_ = nr(np.array(a_))
        def charm(P, n_=n_): e = P[-1]; q = unit(P[-1] - P[0]); tube(np.linspace(P[0], e, 13), .0026, p.S1, "chain", 5, 14); sun(e + q * .016, n_, Z_, .016, 8, .7, flat=.3)
        soft.swing(b, -Z_ + n_ * .15, L, 4, charm)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.08), dist=3.4)
elif which == "hands":
    O, D_, U = np.array(S.OUT), np.array(S.SIDE), np.array(S.UP); at_ = lambda t, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .05) + o)))(S.W + S.UP * t, S.OUT * math.cos(s) + S.SIDE * math.sin(s))
    wrap(arm_ax(.240, .030), S.OUT, S.SIDE, 0, 1.85, .012, p.M1, 14, 27, belly=.010, drop=.014, keel=.006); [seam(np.array([at_(t, s * (1 + 1.2 * (t - .05)), .025) for t in np.linspace(.055, .215, 9)]), .0028) for s in (-.62, -.32, .32, .62)]; sun(at_(.200, 0, .026), unit(O + U * .1), U, .030, 12, .9, flat=.25); hand_lames(4, p.M1, .023); h = on_hand(.030, 0, .010)
    if h: sun(h[0], h[1], U, .014, 10, .8, flat=.3)
    end()
elif which == "feet":
    dr = lambda s: np.array(S.Y * math.cos(s) + S.X * math.sin(s)); sh = lambda z, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .06) + o)))(Vector((-.153, .062, z)), S.Y * math.cos(s) + S.X * math.sin(s)); wrap(shin_ax(.400, .130), S.Y, S.X, math.pi, 1.45, .012, p.M1, 12, 21, belly=.004); wrap(shin_ax(.445, .120), S.Y, S.X, 0, 1.70, .018, p.M1, 14, 27, belly=.009, drop=.040, keel=.014)
    sun(sh(.400, 0, .040), unit(dr(0) + Z_ * .1), Z_, .030, 9, 1.0, a0=-1.7, a1=1.7, flat=.25); [seam(np.array([sh(z, s * (1 - .5 * (.38 - z) / .22), .032) for z in np.linspace(.370, .165, 9)]), .0028) for s in (-.75, -.38, .38, .75)]
    for i in range(4): y0, y1 = .010 - .044 * i, -.050 - .042 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, (1.45, 1.5, 1.5, 1.4)[i], .005 + .002 * (3 - i), p.M1, 5, 17, belly=.002, rimr=.0030, thick=.004, drop=.008)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.M1, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    F, D_, s_ = np.array(S.F), np.array(S.D), np.array(S.S); A_ = S.HIP - S.KNEE
    wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.15, .010, p.M1, 6, 19, drop=.004); r0 = knee(p.M1); sun(np.array(S.KNEE + S.F * (r0 + .010)), F, D_, .026, 12, .95, flat=.28); end()
elif which == "sword":                                              # a narrow black blade with a line of light down it, the black sun its guard
    grip(-.105, .070, .0145, p.S3, flat=1.2, turns=13); lathe([(.0135, -.102), (.022, -.110), (.018, -.120), (.010, -.126)], p.S1, seg=16); sun((0, 0, -.146), X_, Z_ * -1, .017, 10, .7, flat=.35); lathe([(.0145, .062), (.022, .070), (.018, .082)], p.S1, seg=16)
    c = np.array([0, 0, .140]); sun(c, X_, Z_, .062, 20, .95, flat=.20, thick=.006); lathe([(.061, .000), (.048, .009), (.026, .0125), (0, .013)], p.M1, c - X_ * .002, (-1, 0, 0), 32)
    k = np.linspace(0, 1, 40); z = .165 + .800 * k; w_ = np.interp(k, [0, .04, .10, .60, .90, .975, 1], [.020, .030, .0245, .0215, .0190, .0090, .0004]); blade(-w_, w_, z, p.M1, .0072, .30, True)
    for x in (1, -1): q = np.linspace(.02, .90, 26); tube(np.stack([x * np.interp(q, [0, 1], [.0074, .0052]), 0 * q, .165 + .800 * q], -1), .0024 * (1.15 - .6 * q), p.S5, "light", 5, 6); [seam(np.stack([x * .0060 + 0 * m, sg * (.004 + .014 * m), .165 + .8 * (t + .045 * m)], -1), .0013, p.S1) for t in np.linspace(.08, .74, 8) for sg in (1, -1) for m in [np.linspace(0, 1, 5)]]
    end(views=EDGE_V, target=(0, 0, .42), dist=3.0)
else:                                                               # a sundial on a stem, its gnomon throws light instead of shade
    lathe([(0, -.150), (.012, -.144), (.017, -.128), (.014, -.112), (.011, -.104)], p.S1, seg=14); shaft(-.110, .165, .0105, p.M1, 0, .0006, 2.4); grip(-.072, .072, .0145, p.S3, flat=1.0, turns=9); lathe([(.0110, .092), (.020, .102), (.015, .114), (.021, .126), (.012, .140)], p.S1, seg=16)
    c = np.array([0, 0, .275]); a = np.linspace(0, TAU, 49); [tube(c + np.stack([0 * a, r_ * np.cos(a), r_ * np.sin(a)], -1), t_, pl, "ring", 7, 8) for r_, t_, pl in ((.092, .0068, p.M2), (.074, .0026, p.S5))]
    for i in range(12): g = TAU * i / 12; d = np.array([0, math.cos(g), math.sin(g)]); L = .052 if i % 3 == 0 else .030; q = np.linspace(0, 1, 7); leafy(c + d * (.094 + L * q)[:, None], np.cross(d, X_) * (.0085 * np.interp(q, [0, .3, 1], [1, .8, .03]))[:, None], X_, p.M2, "ray", cup=0, thick=.006, cols=5); tube(np.stack([c + d * .078, c + d * .088]), .0022, p.S1, "hour", 5, 6)
    sun(c, X_, Z_, .034, 14, .75, flat=.55, thick=.004); lathe([(.0335, 0), (.026, .012), (.014, .018), (0, .019)], p.M1, c, (-1, 0, 0), 28); [tube(np.stack([c + np.array([0, sg * .036, 0]), c + np.array([0, sg * .090, 0])]), .0026, p.S1, "axle", 5, 6) for sg in (1, -1)]; tube(np.stack([np.array([0, 0, .150]), np.array([0, 0, .184])]), .0100, p.S1, "neck", 8, 6); end(views=EDGE_V, target=(0, 0, .13), dist=1.6)
