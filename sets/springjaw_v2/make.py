"""Blender (headless): the Springjaw Trapper: a bear trap that walks: toothed iron jaws, springs, chains, tarred hide, embers behind the iron:
make.py -- helm|chest|hands|feet|legs|hatchet|trap. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def jaw(C, IN, N_, teeth=9, L=.040, h=.012, t=.0055, place=None, tooth=None, ends=.10, seed=0):
    """a trap's jaw: a flat iron bow along C, h high (along IN), teeth that point along IN; N_ = its face"""
    C = np.asarray(C, float); IN = np.broadcast_to(np.asarray(IN, float), C.shape); N_ = np.broadcast_to(np.asarray(N_, float), C.shape); loft(C, IN, N_, h, t, place or p.M1, "jaw", 4, 8, .45); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); rng = np.random.default_rng(seed)
    for i in range(teeth):
        u = s[-1] * (ends + (1 - 2 * ends) * (i + .5) / teeth); f = lambda A: np.array([np.interp(u, s, A[:, k]) for k in range(3)]); b, d, n = f(C), unit(f(IN)), unit(f(N_)); T = unit(np.cross(d, n)); w = min(s[-1] * (1 - 2 * ends) / teeth * .46, L * .42); ln = L * (1 + rng.uniform(-.12, .12)) * (1.15 if i % 2 == 0 else .85); q = np.array([-.25, .0, .55, 1.0]); loft(b + d * (h * .8 + ln * q)[:, None], T, n, w * np.array([1, 1, .52, .03]), t * np.array([.95, .9, .6, .06]), tooth or p.S2, "tooth", 2, 6, .55)


def spring(a, b, R, r, turns=7, place=None, flat=False):
    a, b = np.array(a, float), np.array(b, float); d = unit(b - a); s = unit(np.cross(d, Z_ if abs(d[2]) < .9 else X_)); u = np.cross(d, s); q = np.linspace(0, 1, turns * 12 + 1); th = q * turns * TAU; tube(a + (b - a) * q[:, None] + (s * np.cos(th)[:, None] + u * np.sin(th)[:, None]) * R, r, place or p.S1, "spring", 5, 8)


def chain(P, r, place=None, wire=.30):
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(s[-1] / (r * 1.45)), 2)
    for i in range(n):
        u = s[-1] * (i + .5) / n; f = lambda x: np.array([np.interp(x, s, P[:, k]) for k in range(3)]); c = f(u); d = unit(f(min(u + r * .3, s[-1])) - f(max(u - r * .3, 0))); e = unit(np.cross(d, X_ if abs(d[0]) < .8 else Y_)); e = e if i % 2 else np.cross(d, e); a = np.linspace(0, TAU, 13); tube(c + d * (r * np.cos(a))[:, None] + e * (r * .62 * np.sin(a))[:, None], r * wire * .72, place or p.S1, "link", 5, 5)


if which == "helm":
    dark_inside(p.S3, off=-.012); low = lambda a: np.where(np.abs(a) < .62, 1.800, 1.800 - .205 * np.clip((np.abs(a) - .62) / .30, 0, 1)); skull(low, .012, p.S4, rows=22, cols=89, rimr=.0) if False else skull(low, .012, p.S4, rows=22, cols=89)
    lit = lambda x, z, o: head(np.asarray(x, float), np.asarray(z, float), o, .030); a = np.linspace(-.86, .86, 41); k = np.linspace(0, 1, 14)[:, None]                       # the ember behind the jaws, and two lamps
    P = lit(np.broadcast_to(a * .92, (14, 41)), 1.795 + (1.590 - 1.795) * k, -.004); slab(P, .003, p.S3, "dark", None, hn(P))
    for sd in (1, -1):
        c = lit(sd * .34, 1.790, .022); n = unit(nr(np.array(sd * .30)) + Z_ * .05); lathe([(.030, -.018), (.034, .004), (.034, .016), (.027, .018), (.026, .008)], p.M1, c, n, 22); lathe([(.026, .006), (.018, .013), (0, .016)], p.S5, c, n, 18); s_ = unit(np.cross(Z_, n)); [tube(np.stack([c + n * .019 + (s_ * math.cos(g) + Z_ * math.sin(g)) * .029, c + n * .025, c + n * .019 - (s_ * math.cos(g) + Z_ * math.sin(g)) * .029]), .0024, p.S1, "bar", 5, 6) for g in (.785, 2.356)]; [stud(c + (s_ * math.cos(g) + Z_ * math.sin(g)) * .0315 + n * .015, n, .0036, p.S1, 6) for g in np.linspace(0, TAU, 9)[:-1]]
    q = np.linspace(-1, 1, 41); half = 1.18                          # two jaws close over the mouth: the upper under the eyes, the lower round the chin
    zU = 1.752 - .060 * np.abs(q) ** 2.2; zL = 1.600 + .080 * np.abs(q) ** 2.2; U = lit(q * half, zU, .036); L = lit(q * half, zL, .036); jaw(U, -Z_, hn(U), 7, .064, .0170, .0085, ends=.10, seed=1); jaw(L, Z_, hn(L), 8, .064, .0170, .0085, ends=.10, seed=2)
    P = lit(np.broadcast_to(np.linspace(-.72, .72, 25), (5, 25)), 1.676 + np.linspace(.040, -.040, 5)[:, None], .006); face(P, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 25)[None], (5, 25)), np.broadcast_to(np.linspace(.8, .2, 5)[:, None], (5, 25))), -1), hn(P), "ember")
    for sd in (1, -1):                                              # the hinge and its two springs
        h = lit(sd * half * 1.02, 1.678, .034); n = nr(np.array(sd * half)); lathe([(.030, -.014), (.034, 0), (.030, .012), (.014, .018), (0, .019)], p.M1, h, n, 18); stud(h + n * .018, n, .010, p.S1, 6); b = lit(sd * 2.05, 1.700, .040); spring(h - n * .000 + unit(b - h) * .030, b, .0150, .0042, 7); lathe([(.018, -.004), (.020, .004), (.010, .010), (0, .011)], p.S1, b, n * .3 + unit(b - h), 12)
    for x0, w0 in ((0, .016),): z = np.linspace(1.800, 1.945, 15); a_ = np.linspace(0, np.pi, 31); R = np.stack([0 * a_, -np.cos(a_), np.sin(a_)], -1); f_, k_ = head(np.array(0.0), np.array(1.80), .022), head(np.array(np.pi), np.array(1.80), .022); P = np.stack([0 * a_, (f_[1] + k_[1]) / 2 + (f_[1] - k_[1]) / 2 * np.sign(np.cos(a_)) * np.abs(np.cos(a_)) ** .86, 1.80 + .122 * np.sin(a_) ** .80], -1); band(P, unit(P - np.array([0, 0, 1.80])), w0, p.M1, "band", thick=.006); jaw(P[4:29], unit(P[4:29] - np.array([0, 0, 1.80])), np.broadcast_to(X_, P[4:29].shape), 9, .085, .010, .0085, ends=.03, seed=4)
    th = np.linspace(-np.pi, np.pi, 61); P = head(th, 1.822 + 0 * th, .018, .03 * 0); band(P, nr(th), .012, p.M1, "band", thick=.006); [stud(P[i] + nr(th[i]) * .004, nr(th[i]), .0052, p.S1, 6) for i in range(0, 60, 4) if abs(th[i]) > .75]
    fur(head(np.linspace(1.5, TAU - 1.5, 26), 1.640 + 0 * np.linspace(0, 1, 26), .016), nr(np.linspace(1.5, TAU - 1.5, 26)), -Z_, .075, .022, p.S4, 3, .45, .15)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .15)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .30))], target=(0, 0, 1.77), dist=2.0)
elif which == "chest":
    z = np.linspace(1.470, 1.120, 17); k = np.linspace(0, 1, 17)
    for m in (0, math.pi): plate(1.30 - .10 * np.sin(np.pi * k), z, .018 + .020 * np.sin(np.pi * np.clip(.1 + .8 * k, 0, 1)), p.S4, mid=m, keel=0, drop=.020, cols=31, rim=.0040)
    # over the breast a pair of jaws half shut on a lit grate
    on = lambda a_, z_, o: on_body(a_, min(max(z_, 1.10), 1.47), o); G = np.array([[on(a_, z_, .046) for a_ in np.linspace(-.52, .52, 15)] for z_ in np.linspace(1.395, 1.225, 9)]); face(G, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 15)[None], (9, 15)), np.broadcast_to(np.linspace(.9, .1, 9)[:, None], (9, 15))), -1), np.broadcast_to(-Y_, G.shape), "ember"); [tube(np.array([on(a_, z_, .052) for a_ in np.linspace(-.60, .60, 13)]), .0052, p.M1, "bar", 6, 7) for z_ in np.linspace(1.375, 1.245, 5)]
    q = np.linspace(-1, 1, 33)
    for sg in (1, -1): C = np.array([on(.90 * t, 1.310 + sg * (.128 * math.sqrt(max(1 - t * t, 0)) ** .8 + .014), .074) for t in q]); jaw(C, Z_ * -sg, np.array([nr(np.array(.90 * t)) for t in q]), 7, .066, .0185, .0100, ends=.07, seed=5 + sg)
    for sd in (1, -1): h = on(sd * .88, 1.310, .066); n = nr(np.array(sd * .88)); lathe([(.028, -.018), (.032, 0), (.028, .010), (.012, .016), (0, .017)], p.M1, h, n, 18); stud(h + n * .016, n, .009, p.S1, 6); [spring(on(sd * 1.02, 1.310 + s * .018, .058), on(sd * 1.42, 1.310 + s * .085, .056), .0120, .0036, 6) for s in (1, -1)]
    for a_, b_ in (((-1.0, 1.46), (.55, 1.12)),):                    # a strap of teeth over the back
        P = np.array([on_body(math.pi + a_[0] + (b_[0] - a_[0]) * t * 1.4, a_[1] + (b_[1] - a_[1]) * t, .046) for t in np.linspace(0, 1, 15)]); n = np.array([nr(np.array(math.pi + a_[0] + (b_[0] - a_[0]) * t * 1.4)) for t in np.linspace(0, 1, 15)]); band(P, n, .016, p.S3, thick=.006); [tusk(np.stack([P[i] + n[i] * .004, P[i] + n[i] * .010 - Z_ * .022, P[i] + n[i] * .006 - Z_ * .044]), .0085, p.S2) for i in range(1, 14, 2)]
    P = sag(on_body(math.pi - .75, 1.44, .062), on_body(math.pi + .85, 1.20, .062), .060, 21); P = np.array([on_body(math.atan2(c[0], -c[1]), c[2], .056) for c in P]); chain(P, .0135)
    # the skirt: strips of tarred hide, iron over the hips
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.080, .955, .004, p.M2, .004, .003, 9)
    soft_panel(0, .34, 1.080, .480, .026, p.S3, .040, .010, 3, point=.08, grow=0)
    for sd in (1, -1): soft_panel(sd * .68, .34, 1.080, .560, .024, p.M2, .050, .016, 3, point=-.05, grow=0); soft_panel(sd * 1.41, .39, 1.080, .500, .024, p.S4, .052, .014, 3, pin=6, point=.05, grow=0); soft_panel(sd * 2.47, .67, 1.080, .430, .024, p.M2, .058, .018, 5, point=-.05, grow=0, cols=13, free=.12)
    for m, wd, z1 in ((1.40, .42, .850), (-1.40, .42, .850)):
        P, N_ = panel(m, wd, 1.075, z1, .034, p.M1, .034, 0, 3, cols=17, rows=9, hem=None, edge=p.S1, point=0, thick=.006); jaw(P[-1] + N_[-1] * .004, -Z_, N_[-1], 7, .040, .012, .0062, ends=.05, seed=9); [stud(P[i, j] + N_[i, j] * .003, N_[i, j], .0060, p.S1, 6) for i in (1, 5) for j in (2, 8, 14)]
    P, n = belt(1.092, .032, .030, p.S3); [stud(P[i] + n[i] * .004, n[i], .0050, p.S1, 6) for i in range(0, 80, 5) if abs(i - 40) > 4]; c = P[40] + n[40] * .008; a = np.linspace(0, TAU, 25); tube(c + np.stack([.034 * np.cos(a), 0 * a, .030 * np.sin(a)], -1), .0062, p.S1, "buckle", 7, 6)
    for a_, L_ in ((.50, .110), (-.56, .150)):                      # two small traps swing at the belt
        n = nr(np.array(a_)); s_ = np.cross(Z_, n)
        def trap(P, n=n, s_=s_, a_=a_):
            e = P[-1]; q_ = unit(P[-1] - P[0]); chain(np.linspace(P[0], e, 13), .0095); c = e + q_ * .056; w_ = unit(np.cross(q_, n))
            for g0 in (0, math.pi): g = np.linspace(g0 + .15, g0 + math.pi - .15, 11); d = w_ * np.cos(g)[:, None] - q_ * np.sin(g)[:, None]; jaw(c + d * .056 + n * .004, -d, n, 5, .024, .0075, .0050, ends=.05, seed=11)
            lathe([(.018, -.003), (.019, .004), (0, .007)], p.S5, c, n, 12)
        soft.swing(on_body(a_, 1.082, .064), -Z_ + n * .16, L_, 4, trap)
    collar(1.470, 1.590, .016, p.S4, None, .030); fur(skin(np.linspace(-np.pi, np.pi, 40)[None], np.array([1.545]), .040, False)[0], nr(np.linspace(-np.pi, np.pi, 40)), -Z_ * .7 + nr(np.linspace(-np.pi, np.pi, 40)) * .6, .080, .026, p.S4, 5, .5, .2)
    for sd in (1, -1):                                              # on each shoulder a jaw stands open, its spring under it
        lames(sd, ((.150, .240, .098, .108, 1.65), (.070, .175, .108, .122, 1.75), (-.070, .110, .078, .140, 1.9)), p.M1, rim=.0046); D1 = np.array(d1) * [sd, 1, 1]
        big = 1.0 if sd > 0 else .68
        for t0, R, tilt, n, L in ((.120, .175 + .060 * big, .95, 7, .125 * big), (-.045, .165 + .060 * big, -.55, 7, .125 * big)):
            y = np.linspace(-1.35, 1.35, 33); O_ = np.array([out_sh(sd, x) for x in y]); C = np.array([on_sh(sd, t0 + (.050 * big * math.cos(x) if t0 > 0 else -.020 * math.cos(x)), x, .150 + (R - .150) * max(math.cos(x), 0) ** .7) for x in y]); IN = unit(O_ + D1 * tilt * (.55 if t0 > 0 else .35)); jaw(C, IN, unit(np.cross(np.gradient(C, axis=0), IN)), n, L, .0210, .0115, ends=.05, seed=20 + n)
        for y in (-1.42, 1.42): a_, b_ = on_sh(sd, -.045, y, .146), on_sh(sd, .100, y, .150); spring(a_, b_, .0135, .0040, 6); [lathe([(.022, -.010), (.025, 0), (.020, .010), (0, .014)], p.S1, c_, out_sh(sd, y), 14) for c_ in (a_, b_)]
        [stud(on_sh(sd, .150, y, .117), out_sh(sd, y), .0065, p.S1, 6) for y in np.linspace(-1.2, 1.2, 6)]
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.12), dist=3.3)
elif which == "hands":
    at_ = lambda t, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .05) + o)))(S.W + S.UP * t, S.OUT * math.cos(s) + S.SIDE * math.sin(s)); U, O, D_ = np.array(S.UP), np.array(S.OUT), np.array(S.SIDE); n_ = lambda s: O * math.cos(s) + D_ * math.sin(s)
    wrap(arm_ax(.235, .030), S.OUT, S.SIDE, 0, 2.2, .010, p.S4, 12, 27, belly=.004); wrap(arm_ax(.200, .070), S.OUT, S.SIDE, 0, .95, .022, p.M1, 9, 17, belly=.006)
    for sg in (1, -1): C = np.array([at_(.135 + .070 * math.cos(t) * 1.0, sg * (.98 + .12 * math.sin(t)), .030) for t in np.linspace(.0, math.pi, 13)]); jaw(C, np.array([n_(sg * 1.0) for _ in C]), np.broadcast_to(D_ * sg, C.shape) * -1 + O * .5, 5, .062, .0125, .0075, ends=.05, seed=30)
    spring(at_(.190, 0, .038), at_(.080, 0, .038), .0115, .0036, 7); [stud(at_(t, 0, .032), O, .013, p.S1, 8) for t in (.200, .070)]; hand_lames(4, p.M1, .024, None) if False else hand_lames(4, p.M1, .024)
    fur(np.array([at_(.232, s, .016) for s in np.linspace(-math.pi, math.pi, 18)]), np.array([n_(s) for s in np.linspace(-math.pi, math.pi, 18)]), U * .8 + O * 0, .045, .020, p.S4, 7, .5, .2); end()
elif which == "feet":
    sh = lambda z, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .06) + o)))(Vector((-.153, .062, z)), S.Y * math.cos(s) + S.X * math.sin(s)); dr = lambda s: np.array(S.Y * math.cos(s) + S.X * math.sin(s))
    wrap(shin_ax(.410, .120), S.Y, S.X, math.pi, 3.1, .010, p.S4, 14, 41, belly=.004); wrap(shin_ax(.400, .150), S.Y, S.X, 0, 1.10, .024, p.M1, 11, 19, belly=.006)
    s = np.linspace(-1.55, 1.55, 27); C = np.array([sh(.400 + .014 * math.cos(x), x, .034) for x in s]); jaw(C, unit(np.array([dr(x) * .45 for x in s]) + Z_), np.array([dr(x) for x in s]), 7, .078, .0140, .0080, ends=.04, seed=33); C = np.array([sh(.300 - .012 * math.cos(x), x * .8, .034) for x in s]); jaw(C, unit(np.array([dr(x * .8) * .5 for x in s]) - Z_), np.array([dr(x * .8) for x in s]), 6, .062, .0130, .0075, ends=.05, seed=34)
    spring(sh(.390, 1.62, .034), sh(.250, 1.62, .034), .0125, .0038, 7); spring(sh(.390, -1.62, .034), sh(.250, -1.62, .034), .0125, .0038, 7)
    for z in (.225, .160): P = np.array([sh(z, x, .022) for x in np.linspace(-math.pi, math.pi, 33)]); band(P, np.array([dr(x) for x in np.linspace(-math.pi, math.pi, 33)]), .011, p.S3)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.S4, 9, 27, belly=.006, rimr=.0045)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .008 + .0035 * (3 - i), p.M1, 6, 21, belly=.004, rimr=.0040, thick=.006)
    lathe([(.047, -.016), (.046, .000), (.041, .012), (.029, .021), (.012, .026), (0, .0265)], p.M1, (-.179, -.172, .040), (-.10, -1, -.10), 18)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S4, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    r0 = knee(p.M1); F, D_, s_ = np.array(S.F), np.array(S.D), np.array(S.S); c = np.array(S.KNEE + S.F * (r0 + .004)); g = np.linspace(.35, math.pi - .35, 13); d = s_ * np.cos(g)[:, None] - D_ * np.sin(g)[:, None]; jaw(c + d * .040, unit(-d + F * .3), F, 5, .034, .0085, .0060, ends=.05, seed=36); lathe([(.016, -.002), (.014, .008), (0, .012)], p.S5, c, F, 12); end()
elif which == "hatchet":                                            # the head is a trap's half jaw, its spring along the haft
    grip(-.115, .105, .0165, p.S3, flat=1.15, turns=12); lathe([(.0150, -.112), (.024, -.122), (.022, -.136), (.012, -.146), (0, -.148)], p.M1); shaft(.095, .470, .0140, p.S3, 0, .0008, 1.2); [lathe([(.0150, z), (.021, z + .008), (.0150, z + .016)], p.S1, seg=14) for z in (.104, .300)]; spring((0, 0, .125), (0, 0, .295), .0215, .0040, 8)
    c = np.array([0, 0, .420]); loft(np.stack([0 * np.linspace(0, 1, 5), 0 * np.linspace(0, 1, 5), np.linspace(.355, .490, 5)], -1), Y_, X_, .026, .0200, p.M1, "eye", 3, 10, .5); [stud((sg * .020, 0, z), (sg, 0, 0), .0085, p.S1, 6) for sg in (1, -1) for z in (.385, .460)]
    k = np.linspace(0, 1, 26); g = np.linspace(-1.15, 1.10, 26); E_ = np.stack([0 * g, .165 * np.cos(g) + .020, .425 + .150 * np.sin(g)], -1); I_ = np.stack([0 * g, .092 * np.cos(g * .9) + .010, .425 + .098 * np.sin(g)], -1); k5 = np.linspace(0, 1, 7)[:, None, None]; T_ = .0095 * np.interp(np.linspace(0, 1, 7), [0, .55, 1], [1, .85, .05])
    for sg in (1, -1): P = I_[None] * (1 - k5) + E_[None] * k5; P = P + X_ * sg * T_[:, None, None]; face(P, np.stack(put(p.M1, np.broadcast_to(np.linspace(.02, .98, 26)[None], (7, 26)), np.broadcast_to(np.linspace(.02, .98, 7)[:, None], (7, 26))), -1), np.broadcast_to(X_ * sg, P.shape), "blade")
    tube(I_, .0100, p.M1, "inner", 7, 7); [tube(np.stack([I_[e], E_[e]]), np.array([.0100, .0050]), p.M1, "end", 7, 6) for e in (0, -1)]; d = unit(E_ - np.array([0, .02, .425])); jaw(E_ - d * .010, d, np.broadcast_to(X_, E_.shape), 10, .030, .0060, .0050, ends=.02, seed=40); [tube(np.stack([np.array([0, .015, z0]), np.array([0, .100, z1])]), .0105, p.M1, "arm", 8, 6) for z0, z1 in ((.392, .355), (.455, .495))]
    lathe([(.030, -.008), (.034, .002), (.026, .010), (0, .012)], p.S5, (.012, .062, .425), X_, 16); lathe([(.030, -.008), (.034, .002), (.026, .010), (0, .012)], p.S5, (-.012, .062, .425), -X_, 16); lathe([(.036, -.006), (.039, .0), (.036, .006)], p.S1, (0, .062, .425), X_, 20); [tube(np.stack([np.array([0, .022, .425]), np.array([0, .030, .425])]), .010, p.S1, "stay", 6, 5)]
    tusk(np.array([[0, -.018, .425], [0, -.062, .432], [0, -.108, .418], [0, -.138, .388]]), .0170, p.S2, p.S1); tusk(np.array([[0, 0, .480], [0, .002, .520], [0, .0, .560]]), .0120, p.S2, p.S1); end(views=EDGE_V, target=(0, .02, .20), dist=2.0)
else:                                                               # the thrown trap, open and hungry; lies in the plane of X and Y
    a = np.linspace(0, TAU, 49); R = .165
    for g0 in (0, math.pi): g = np.linspace(g0 + .10, g0 + math.pi - .10, 31); d = np.stack([np.cos(g), np.sin(g), 0 * g], -1); jaw(d * R + Z_ * (.012 + .020 * np.sin(g - g0))[:, None], unit(Z_ * 1.0 - d * .45), unit(d + Z_ * .45), 11, .058, .0120, .0066, ends=.03, seed=50)
    tube(np.stack([R * .98 * np.cos(a), R * .98 * np.sin(a), 0 * a - .006], -1), .0088, p.M1, "base", 7, 8); [loft(np.stack([x * d[0], x * d[1], 0 * x - .010], -1), np.array([-d[1], d[0], 0]), Z_, .0170, .0050, p.M1, "bar", 3, 8, .4) for d in ((1, 0), (0, 1)) for x in [np.linspace(-R, R, 9)]]
    lathe([(.056, -.004), (.060, .006), (.052, .012), (.034, .013), (0, .013)], p.M1, (0, 0, 0), Z_, 26); lathe([(.036, .012), (.030, .020), (0, .024)], p.S5, (0, 0, 0), Z_, 20); [tube(np.array([[.040 * math.cos(g), .040 * math.sin(g), .014], [.022 * math.cos(g), .022 * math.sin(g), .027], [0, 0, .030]]), .0036, p.S1, "cage", 5, 6) for g in np.linspace(0, TAU, 7)[:-1]]
    for sd in (1, -1): lathe([(.026, -.012), (.029, 0), (.026, .012), (.012, .017), (0, .018)], p.M1, (sd * R * 1.02, 0, .004), (sd, 0, 0), 16); [spring((sd * (R + .018), s * .012, .002), (sd * (R + .100), s * .040, -.004), .0135, .0042, 6) for s in (1, -1)]; tube(np.array([[sd * (R + .100), .052, -.004], [sd * (R + .112), 0, -.004], [sd * (R + .100), -.052, -.004]]), .0072, p.M1, "end", 6, 7)
    chain(np.stack([-(R + .010) * np.sin(np.linspace(0, .1, 9)), -(R + np.linspace(.010, .130, 9)), -.006 + .010 * np.sin(np.linspace(0, 6, 9))], -1), .0150); end(views=[("front", (0, -1, .9)), ("tq", (.8, -.8, .7)), ("side", (0, -1, .1)), ("back", (.1, .1, -1))], target=(0, 0, .01), dist=1.4)
