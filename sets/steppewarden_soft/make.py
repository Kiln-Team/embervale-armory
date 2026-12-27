"""Blender (headless): the Steppe Warden, the farmer of zone 3: a wide hat of pale plaited straw with a red band, hawk feathers and two bronze lanterns, a
bleached linen smock, a leather apron with pockets, seed bags and a sickle: make.py -- hat|chest|hands|feet|legs. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel


def yoke(r): [panel(m, hf, 1.085, .960, .004, r, .004, .003, 9) for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84))]
def ribbon(place, hw):
    """a sash's end that swings: a band along its joints"""
    def f(P): n = nr(np.array(math.atan2(P[0][0], -(P[0][1] - .02)))); t = np.linspace(0, 1, 14); C = np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, k]) for k in range(3)], -1); band(C, np.broadcast_to(n, C.shape), hw, place, "ribbon", thick=.004)
    return f
def hang(a, z, off, L, n, draw, lean=.10): m = nr(np.array(float(a))); soft.swing(on_body(a, z, off), -Z_ + m * lean, L, n, draw)
import hat_profile as H
which = sys.argv[-1]; p = begin(ME, which)


def pouch(a_, z, off, wx, hz, dep, place, tie=False):
    b = on_body(a_, z, off + dep); n = nr(np.array(a_)); t = np.array([math.cos(a_), math.sin(a_), 0]); q = np.linspace(-1, 1, 11); C = b + Z_ * (hz * q)[:, None]
    w_ = np.interp(q, [-1, -.8, 0, .55, .72, .82, 1], [.35, .85, 1.05, .80, .42, .46, .62] if tie else [.72, .95, 1, 1, .98, .95, .85]); loft(C, t, n, wx * w_, dep * w_, place, "pouch", 4, 14, .7)
    if tie: ring(b + Z_ * hz * .72, Z_, wx * .44, .0035, p.S3, wx * .40 * dep / wx + .004)
    else: stud(b + n * dep * 1.02 + Z_ * hz * .35, n, .0065, p.S1, 8)
    return b, n, t


if which == "hat":
    C0 = np.array([0, .010, 1.806]); tl = math.radians(-7); R_ = np.array([[1, 0, 0], [0, math.cos(tl), -math.sin(tl)], [0, math.sin(tl), math.cos(tl)]]); w_ = lambda Q: Q @ R_.T + C0
    def worn(a, r, z): k = sm(r, .13, .30); z = z + k * (.016 * np.cos(2 * a) + .006 + .006 * np.sin(3 * a + 1) + .003 * np.sin(7 * a + 2)); r = r * (1 + .012 * np.sin(2 * a + .5) + .005 * np.sin(5 * a)); return w_(np.stack([r * np.sin(a), -r * np.cos(a) * 1.06, z], -1))
    t = np.r_[np.linspace(0, H.EDGE - .06, 34), np.linspace(H.EDGE - .06, H.EDGE + .015, 15)[1:], np.linspace(H.EDGE + .015, 1, 13)[1:]]; a = np.linspace(-np.pi, np.pi, 109); r, z = H.at(t); sh = (len(t), len(a)); P = worn(np.broadcast_to(a, sh), np.broadcast_to(r[:, None], sh), np.broadcast_to(z[:, None], sh))
    grid(P, np.stack([np.stack([np.array(put(p.M1, .002 + .996 * j / 108, .998 - .996 * x)) for j in range(109)]) for x in t]), "hat")
    E_ = worn(a, np.full_like(a, .3135), np.full_like(a, -.056)); tube(E_, .0056, p.S1, "rim", 7, 9)
    for x in np.linspace(-np.pi, np.pi, 19)[:-1]: q = worn(np.array([x]), np.array([.292]), np.array([-.0435]))[0]; stud(q, (0, 0, 1), .0056, p.S1, 8)
    def on(a_, z, off): return worn(a_, np.interp(z, [0, .016, .040, .078, .118], [.134, .124, .112, .098, .078]) + off, z)
    G = np.stack([on(a, np.full_like(a, z_), .006 + .002 * math.sin(math.pi * k)) for z_, k in zip(np.linspace(.056, .012, 7), np.linspace(0, 1, 7))]); G[..., 2] += .003 * np.sin(a * 3)[None]; slab(G, .004, p.S2, "band", np.stack(np.broadcast_arrays(np.linspace(.03, .97, 7)[:, None], .5 + .47 * np.sin(a[None] * 2.5)), -1), np.broadcast_to(np.stack([np.sin(a), -np.cos(a), .3 + 0 * a], -1), G.shape))
    k0 = 2.35                                                       # the band's knot and two ends behind on the left
    for da, ln in ((-.10, .190), (.12, .155)): q = np.linspace(0, 1, 16); base = on(np.array([k0]), np.array([.034]), .012)[0]; d = np.array([math.sin(k0 + da), -math.cos(k0 + da), 0]); C = base + d * (ln * q)[:, None] + Z_ * (-.020 * q - .055 * q ** 2 + .010 * np.sin(q * 9))[:, None]; sd = np.array([d[1], -d[0], 0]); s = np.linspace(-1, 1, 7); G = C[:, None] + sd * (s[None] * (.009 + .016 * q)[:, None])[..., None]; n = np.broadcast_to(unit(Z_ + d * .3), G.shape); slab(G, .003, p.S2, "tail", None, n)
    lathe([(0, -.012), (.015, -.007), (.018, 0), (.015, .007), (0, .012)], p.S2, on(np.array([k0]), np.array([.034]), .014)[0], (math.sin(k0), -math.cos(k0), 0), 12)
    a1 = -1.15; c = on(np.array([a1]), np.array([.036]), .014)[0]; o = np.array([math.sin(a1), -math.cos(a1), .1]); lathe([(.019, -.004), (.020, .003), (.013, .007), (.008, .005), (0, .008)], p.S1, c, o, 18)
    for i, (ln, up, bk) in enumerate(((.250, .95, .55), (.205, .60, .85), (.160, 1.15, .15))): feather(c + o * .004 * i, np.array([-.30, bk, up]), unit(o + X_ * -.2), ln, .0210 - .002 * i, p.S4, i + 1, .14, 0, .03, rows=11)
    for i in range(9): x = a1 + .30 + rng.normal(0, .10); b = on(np.array([x]), np.array([.02]), .012)[0]; d = np.array([math.sin(x) * .8, -math.cos(x) * .8 + rng.normal(0, .2), 1.0]); q = np.linspace(0, 1, 8); L = rng.uniform(.07, .13); C = b + unit(d) * (L * q)[:, None] + np.array([math.sin(x), -math.cos(x), 0]) * (.02 * q ** 2)[:, None]; tube(C, .0011, p.S1, "stalk", 4, 5); lathe([(0, -.012), (.005, -.005), (.0055, .004), (0, .012)], p.S5 if i % 3 == 0 else p.S1, C[-1], unit(C[-1] - C[-2]), 7, "bud")       # a sprig of steppe grass
    for a2, L in ((.96, .046), (-.86, .034)):                       # the lanterns
        q = worn(np.array([a2]), np.array([.300]), np.array([-.054]))[0]; c = q - Z_ * (L + .052); tube(np.stack([q, q - Z_ * L]), .0013, p.S1, "wire", 5, 6); ring(c + Z_ * .054, (0, 1, 0), .007, .0014, p.S1, up=(0, 0, 1), n=15, sides=5)
        lathe([(0, .048), (.006, .046), (.010, .040), (.022, .030), (.0235, .026), (.018, .025)], p.S1, c, seg=6); lathe([(.018, -.026), (.0225, -.027), (.0225, -.032), (.010, -.036), (0, -.038)], p.S1, c, seg=6); lathe([(0, -.026), (.0135, -.024), (.0155, 0), (.0135, .024), (0, .026)], p.S5, c, seg=12, part="light")
        for i in range(6): x = TAU * i / 6; tube(np.array([c + np.array([.0195 * math.cos(x), .0195 * math.sin(x), h]) for h in (-.028, 0, .027)]), .0017, p.S1, "post", 5, 6)
    # the neckerchief: two folds round the neck, its corner on the breast
    cowl(p.M2, drop=.010, wide=.98); s, k = np.linspace(-1, 1, 21), np.linspace(0, 1, 16)[:, None]; a_ = s[None] * 1.02 * (1 - k) ** .85; zz = 1.520 - .165 * k - .020 * s[None] ** 2 * (1 - k); rr = .200 + .012 * np.sin(np.pi * k) + .004 * np.sin(s[None] * 9 + 6 * k); P = np.stack(np.broadcast_arrays(rr * np.sin(a_) * 1.12, .034 - rr * np.cos(a_) * .86, zz), -1); slab(P, .004, p.M2, "corner", np.stack(np.broadcast_arrays(.5 + .46 * s[None] * (1 - k), .40 - .38 * k), -1), np.broadcast_to(np.array([0, -1, .1]), P.shape))
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, 0, 1.76), dist=2.6)
elif which == "chest":
    COL = collar(1.480, 1.600, .010, p.M1, p.S3, .008)
    yoke(p.M1); [soft_panel(sd * 1.18, .56, 1.085, .560, .018, p.M1, .050, .016, 5, pin=4, grow=0, cols=13) for sd in (1, -1)]; [soft_panel(sd * 2.44, .70, 1.085, .540, .018, p.M1, .050, .016, 5, pin=4, grow=0, cols=13, free=.12) for sd in (1, -1)]
    # the apron: a bib, a long front, pockets
    s, k = np.linspace(-1, 1, 21), np.linspace(0, 1, 18)[:, None]; T = s[None] * (.40 + .42 * k ** .8); P = skin(np.broadcast_to(T, (18, 21)), np.linspace(1.400, 1.085, 18), .018, False); slab(P, .005, p.M2, "bib", np.stack(np.broadcast_arrays(.5 + .47 * s[None], .98 - .35 * k), -1), nr(np.broadcast_to(T, (18, 21)))); tube(hoop(P), .0032, p.S3, "hem", 5, 6)
    soft_panel(0, .62, 1.085, .500, .016, p.M2, .050, .006, 4, pin=9, grow=0, cols=13)
    for sd in (1, -1):
        brace(sd, abs(on_body(sd * .345, 1.385, 0)[0]), 1.385, 1.115, .0165, .010, p.S3, over=(COL,)); c = on_body(sd * .345, 1.385, .026); lathe([(.013, -.003), (.014, .002), (.009, .006), (0, .007)], p.S1, c, nr(np.array(sd * .345)), 14)
        T = sd * .31 + np.linspace(-.21, .21, 11); zz = np.linspace(.965, .810, 8); P = skin(np.broadcast_to(T, (8, 11)), zz, .026) + nr(np.broadcast_to(T, (8, 11))) * (.012 + .046 * (1.085 - zz[:, None]) / .5 + .014 * np.sin(np.pi * np.linspace(.15, 1, 8))[:, None] * np.cos(np.linspace(-1.4, 1.4, 11))[None])[..., None]; slab(P, .005, p.M2, "pocket", np.stack(np.broadcast_arrays(np.linspace(.1, .9, 11)[None], np.linspace(.3, .05, 8)[:, None]), -1), nr(np.broadcast_to(T, (8, 11)))); tube(P[0], .0040, p.S3, "hem", 5, 6); [stud(P[1, j], nr(np.array(T[j])), .0050, p.S1, 8) for j in (0, 10)]
    th = np.linspace(-np.pi, np.pi, 73); zz = np.linspace(1.160, 1.070, 8); P = np.stack([skin(th[None], np.array([z]), .034 + .004 * math.sin(math.pi * q), False)[0] for z, q in zip(zz, np.linspace(0, 1, 8))]); P[..., 2] += .005 * np.sin(th * 2 + np.linspace(0, 5, 8)[:, None]); slab(P, .005, p.S2, "sash", np.stack(np.broadcast_arrays(np.linspace(.03, .97, 8)[:, None], .5 + .47 * np.sin(th[None] * 2.5)), -1), np.broadcast_to(nr(th), P.shape))
    hang(.86, 1.075, .050, .330, 6, ribbon(p.S2, .030)); hang(1.02, 1.075, .056, .250, 5, ribbon(p.S2, .027))
    B_, n_ = belt(1.090, .0165, .036, p.S3); ring(B_[40] + n_[40] * .004, n_[40], .024, .0042, p.S1, .020)
    for a_, wx, hz, dep, tie, pl in ((-1.12, .046, .062, .030, True, p.S4), (-1.62, .040, .052, .028, True, p.S4), (1.66, .044, .044, .022, False, p.S3), (2.30, .036, .040, .020, False, p.S3)): pouch(a_, 1.020, .040, wx, hz, dep, pl, tie)
    # a sickle through the belt behind on the right, a coil of cord on the left hip
    a_ = -2.35; b = on_body(a_, 1.060, .058); t = np.array([math.cos(a_), math.sin(a_), 0]); q = np.linspace(0, 1, 9); C = b + Z_ * (.075 - .190 * q)[:, None]; tube(C, .0115 + .002 * np.sin(q * 7), p.S5, "handle", 9, 5); lathe([(.0135, -.008), (.0145, 0), (.0135, .008)], p.S1, C[0], seg=12)
    q = np.linspace(0, 1, 26); an = -.3 + 3.2 * q; C = C[0] + t * (.085 * (1 - np.cos(an)) - .004)[:, None] + Z_ * (.085 * np.sin(an) + .026)[:, None]; T_ = unit(np.gradient(C, axis=0)); n = nr(np.array(a_)); sd_ = unit(np.cross(T_, n)); hw = .013 * np.sin(np.pi * np.clip(.18 + .80 * q, 0, 1)) ** .7; G = C[:, None] + sd_[:, None] * (np.linspace(-1, 1, 5)[None] * hw[:, None])[..., None]; slab(G, .0028, p.S1, "blade", None, np.broadcast_to(n, G.shape))
    for i in range(4): c = on_body(2.75, 1.010, .062 + .004 * (i % 2)); ring(c, nr(np.array(2.75)), .044 - .003 * i, .0048, p.S4, .058 - .003 * i, n=29, sides=7)
    for sd in (1, -1):                                              # sleeves rolled up at the elbow, a red ribbon round the arm
        P = np.array([on_sh(sd, .150, x, .086) for x in np.linspace(-np.pi, np.pi, 41)]); band(P, np.array([out_sh(sd, x) for x in np.linspace(-np.pi, np.pi, 41)]), .014, p.S2)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end()
elif which == "hands":
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -2.8, -2.8 + TAU * 3.6, .020, .205, .0185, .004, p.S4, 210, .0032, .0018)
    G = wrap(arm_ax(.165, .045), S.OUT, S.SIDE, 0, 1.25, .012, p.M1, 10, 19, belly=.004, drop=.008, rimr=.0028)
    for k0 in (.066, .145): coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0080, .018, p.S3)
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, .196, .196, .0120, .012, p.S2)
    for i in range(3): c = S.W + S.UP * .105; d = S.OUT * math.cos((i - 1) * .55) + S.SIDE * math.sin((i - 1) * .55); stud(np.array(c + d * ((reach(c, d) or .05) + .021)), d, .0070, p.S1, 9)
    end()
elif which == "feet":
    coil(shin_ax(.460, .160), S.Y, S.X, -2.8, -2.8 + TAU * 5.0, .05, .93, .0235, .004, p.S4, 300, .0032, .0022)
    for z in (.420, .300, .190): coil(shin_ax(z, z - .012), S.Y, S.X, -math.pi, math.pi, 0, 0, .0085, .012, p.S3)
    coil(shin_ax(.450, .438), S.Y, S.X, -math.pi, math.pi, 0, 1, .0160, .010, p.S2)
    wrap(foot_ax(-.085, -.155), S.Z, S.X, 0, 1.35, .005, p.M1, 6, 17, belly=.003, rimr=.0028, thick=.004)
    for y in (.030, -.040): coil(foot_ax(y, y - .02), S.Z, S.X, -1.75, 1.75, 0, .4, .0105, .003, p.S3, 30)
    end()
else:
    wrap(thigh_ax(.22, -.16), S.F, S.S, 0, 1.25, .010, p.M1, 12, 21, belly=.006, drop=.012, rimr=.0030)
    for k0 in (.18, -.12): coil(thigh_ax(0, 1), S.F, S.S, -math.pi, math.pi, k0, k0, .0085, .018, p.S3)
    G = wrap(thigh_ax(.74, .52), S.F, S.S, .6, .50, .009, p.M2, 8, 13, belly=.003, drop=.004, rimr=.0022); end()                    # a sewn-on patch
