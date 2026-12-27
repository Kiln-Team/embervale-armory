"""Blender (headless): the Dunewalker: a wound head cloth over a bronze mask with one line of light for the eyes, a crossed wrap coat, hawk feathers on
the left shoulder and bronze on the right: make.py -- hood|chest|hands|feet|legs|bow|kukri. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which); seed = [0]
def plumes(bs, d, n, ln, wd, place, lift=.05): seed[0] += 1; feather(bs, d, n, ln * rng.uniform(.9, 1.1), wd, place, seed[0], .10, 0, lift)


if which == "hood":
    dark_inside(p.S3)
    skull(lambda a: 1.812 - .180 * sm(np.abs(a), .95, 1.45), .010, p.M1, rim=None, fold=.003)
    # the head cloth: rolls of cloth laid round the head, each a little tilted against the last
    a = np.linspace(-np.pi, np.pi, 73)
    for i, (z0, tilt, roll, off, r1, place) in enumerate(((1.812, .10, .020, .020, .0215, p.M1), (1.836, -.12, -.016, .026, .0225, p.M1), (1.850, .13, .030, .021, .0225, p.S2), (1.868, -.10, -.028, .016, .0225, p.M1), (1.888, .12, .020, .004, .0215, p.M1), (1.900, -.08, .0, -.014, .0200, p.M1))):
        z = z0 + tilt * .10 * np.cos(a + .6 * i) + roll * np.sin(a) * .5; C = head(a, np.minimum(z, ZC + TOP * .985), off); T = unit(np.gradient(C, axis=0)); n = hn(C); u_ = np.cross(T, n); q = np.linspace(0, TAU, 13); R = r1 * (1 + .14 * np.sin(a * 4 + i * 2)); G = np.stack([C + n * (R * .62 * math.cos(x) * (1 + .10 * math.sin(3 * x)))[:, None] + u_ * (R * 1.05 * math.sin(x))[:, None] for x in q], 1); G[-1] = G[0]
        grid(G, np.stack([np.stack([np.array(put(place, .03 + .94 * j / 12, .02 + .96 * (1 - abs(1 - 2 * k)))) for j in range(13)]) for k in np.linspace(0, 1, 73)]), "roll")
    # the mask: from the head cloth's edge down to the chin, with a keel, and one long line of light
    s, r = np.linspace(-1.55, 1.55, 53), np.linspace(0, 1, 26)[:, None]; z = 1.818 - (.196 - .040 * (np.abs(s[None]) / 1.55) ** 2) * r; P = head(s[None], z, .006 + .006 * np.sin(np.pi * r), .030 * np.sin(np.pi * np.clip(r * .85 + .15, 0, 1))); slab(P, .0055, p.M2, "mask", None, hn(P)); tube(hoop(P), .0042, p.S1, "rim", 6, 8)
    x = np.linspace(-.92, .92, 45); zl = 1.768 + .010 * np.abs(x) ** 1.4; L = head(x, zl, .0155, .030 * .90); [tube(head(x, zl + e, .0150, .030 * .90), .0030, p.S1, "rim", 6, 8) for e in (-.0085, .0085)]; slab(np.stack([head(x, zl + e, .0128, .030 * .90) for e in (.0075, -.0075)]), .002, p.S5, "eyes", None, hn(np.stack([L, L])))
    for sd in (1, -1):
        for i in range(3): q = np.linspace(0, 1, 9); tube(head(sd * (.22 + .10 * i + .10 * q), 1.712 - .017 * i - .030 * q, .0150 + .000 * q, .024), .0028 * np.sin(np.linspace(.3, 2.84, 9)) + .0004, p.S3, "slit", 6, 8)
    k = np.linspace(0, 1, 14); tube(head(0 * k, 1.812 - .180 * k, .0145 + .004 * np.sin(np.pi * k), .030 * np.sin(np.pi * np.clip(k * .85 + .15, 0, 1))), .0040, p.S1, "keel", 7, 8)
    cowl(p.M1, off=.004)
    # the cloth's end, thrown back over the left shoulder, and hawk feathers in a clasp at the right temple
    q = np.linspace(0, 1, 26); C = np.stack([.070 + .055 * q ** 1.2, .135 + .075 * np.sin(q * 1.6), 1.860 - .400 * q], -1); n = unit(np.stack([.15 + 0 * q, 1 + 0 * q, .1 + .1 * q], -1)); S_ = unit(np.cross(n, unit(np.gradient(C, axis=0)))); s = np.linspace(-1, 1, 13); w = .040 + .035 * q; G = C[:, None] + S_[:, None] * (s[None] * w[:, None])[..., None] + n[:, None] * (.012 * np.sin(s[None] * 5 + 4 * q[:, None]))[..., None]; slab(G, .004, p.S2, "tail", None, np.broadcast_to(n[:, None], G.shape))
    c = head(np.array(-1.30), np.array(1.852), .044); lathe([(.030, -.004), (.032, .003), (.022, .010), (0, .013)], p.S1, c, (-1, -.35, .1), 18); lathe([(.010, .007), (.007, .012), (0, .014)], p.S5, c, (-1, -.35, .1), 12, "stone")
    for i in range(6): plumes(c + np.array([.006, .006 + .004 * i, .004]), np.array([-.42 + .05 * i, .95 - .13 * i, .30 + .26 * i]), np.array([-1, -.3, .2]), (.26, .32, .36, .35, .30, .24)[i], .0290, p.S4, .02)
    k = np.linspace(0, 1, 16); f_ = head(0 * k, 1.752 - .150 * k, .010, .030); loft(f_ + np.stack([0 * k, -.034 * np.sin(np.pi * np.clip(k * .80 + .12, 0, 1)) ** 1.2, 0 * k], -1), X_, unit(np.stack([0 * k, 0 * k - 1, .2 + 0 * k], -1)), .026 * (1 - k ** 2.2) + .0030, .044 * np.sin(np.pi * np.clip(k * .85 + .10, 0, 1)) + .004, p.M2, "beak", 3, 14, .7)
    end(views=[("front", (0, -1, .05)), ("tq", (-.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.75), dist=2.0)
elif which == "chest":
    # the coat: sand below, ochre over it, wrapped to the wearer's right
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.080, .955, .004, p.M1, .004, .003, 9)
    soft_panel(0, .40, 1.080, .400, .034, p.M2, .046, .012, 4, point=.08, grow=0, cols=11)
    for sd in (1, -1): soft_panel(sd * 1.10, .70, 1.080, .480, .022, p.M1, .060, .020, 5, point=-.05, grow=0, cols=13); soft_panel(sd * 2.47, .67, 1.080, .400, .022, p.M1, .060, .018, 5, point=-.05, grow=0, cols=13, free=.12)
    # the upper coat: two halves over the breast, the left one on top, and the back
    zs = np.linspace(1.530, 1.070, 22); k = np.linspace(0, 1, 22)[:, None]; s = np.linspace(0, 1, 27)[None]
    for sd, o_ in ((-1, .010), (1, .015)): T = sd * (1.62 - (1.62 - (.42 - .98 * k)) * s); P = skin(np.broadcast_to(T, (22, 27)), zs, o_ + 0, False); P = P + nr(np.broadcast_to(T, (22, 27))) * (.003 * np.sin(s * 14 + 9 * k))[..., None]; slab(P, .005, p.M1, "coat", np.stack(np.broadcast_arrays(.02 + .96 * s, .98 - .78 * k), -1), nr(np.broadcast_to(T, (22, 27)))); band(P[:, -1] + nr(T[:, -1]) * .002, nr(T[:, -1]), .013, p.S4, "sash", thick=.004, v=2)
    T = np.broadcast_to(np.linspace(1.55, TAU - 1.55, 33), (22, 33)); P = skin(T, zs, .012, False) + nr(T) * (.003 * np.sin(T * 9 + 6 * k))[..., None]; slab(P, .005, p.M1, "coat", np.stack(np.broadcast_arrays(np.linspace(.02, .98, 33)[None], .98 - .78 * k), -1), nr(T))
    collar(1.474, 1.612, .026, p.S4, p.S3, .010)
    # sash and belts, a strap slantwise with bronze plates and three small pouches
    th = np.linspace(-np.pi, np.pi, 73); zz = np.linspace(1.170, 1.060, 9); P = np.stack([skin(th[None], np.array([z]), .024 + .004 * math.sin(math.pi * q), False)[0] for z, q in zip(zz, np.linspace(0, 1, 9))]); P[..., 2] += .006 * np.sin(th * 2 + np.linspace(0, 5, 9)[:, None]); slab(P, .005, p.S4, "sash", np.stack(np.broadcast_arrays(np.linspace(.03, .97, 9)[:, None], .5 + .47 * np.sin(th[None] * 2.5)), -1), np.broadcast_to(nr(th), P.shape)); P, n = belt(1.105, .033, .014, p.S3); lathe([(.028, 0), (.028, .006), (.020, .010), (.014, .007), (0, .010)], p.S1, P[40] + n[40] * .003, n[40], 6)
    for x, L in ((-.60, .400), (-.80, .310)):
        n_ = nr(np.array(x)); s_ = unit(np.cross(Z_, n_))
        def tail(P, n_=n_, s_=s_, x=x): q = np.linspace(0, 1, 15); C = np.stack([np.interp(q * (len(P) - 1), range(len(P)), P[:, a]) for a in range(3)], -1); w = np.linspace(-1, 1, 5); G = C[:, None] + s_ * (w[None] * (.026 + .012 * q[:, None]))[..., None] + n_ * (.004 * np.sin(w[None] * 3 + 6 * q[:, None]))[..., None]; slab(G, .0035, p.S4, "tail", None, np.broadcast_to(n_, G.shape))
        soft.swing(on_body(x, 1.085, .062), -Z_ + n_ * .10, L, 5, tail)
    s = np.linspace(-1, 1, 65); th2 = s * np.pi; zz = 1.315 - .155 * np.sin(th2); Q_ = np.concatenate([skin(np.array([[a_]]), np.array([z_]), .026, False)[0] for a_, z_ in zip(th2, zz)]); band(Q_, nr(th2), .0190, p.S3)
    for i in range(25, 41, 3): n = nr(np.array(th2[i])); t = unit(Q_[i + 1] - Q_[i - 1]); b = np.cross(n, t); G = np.array([[Q_[i] + t * x * .0145 + b * y * .0150 + n * (.007 + .003 * (1 - x * x)) for x in (-1, -.5, 0, .5, 1)] for y in (-1, 0, 1)]); slab(G, .003, p.S5, "plate", part_uv(3, 5, .03, .2), np.broadcast_to(n, G.shape)); stud(Q_[i] + n * .011, n, .0045, p.S1, 8)
    for a_ in (-1.02, -1.30): b = on_body(a_, 1.052, .050); n = nr(np.array(a_)); t = np.array([math.cos(a_), math.sin(a_), 0]); q = np.linspace(-1, 1, 7); C = b + Z_ * (.034 * q)[:, None]; loft(C, t, n, .030 * np.array([.80, .98, 1, 1, .98, .95, .85]), .016 * np.array([.6, 1, 1.05, 1, .95, .85, .7]), p.S3, "pouch", 4, 12, .6); stud(b + n * .017 + Z_ * .012, n, .0060, p.S1, 8)
    # the left shoulder: hawk feathers in five rows; the right: three bronze plates over a cloth cap
    for i, t in enumerate(np.linspace(.205, -.060, 6)):
        for a_ in np.linspace(-1.70, 1.70, 9) + .10 * (i % 2): plumes(on_sh(1, t, a_, .096 + .018 * math.exp(-((t - .02) / .07) ** 2)), np.array(d1) + out_sh(1, a_) * .22 - Z_ * .2, out_sh(1, a_, .1), .190 - .008 * i, .0310, p.S2, .06)
    o = on_sh(1, .015, .10, .118); F_ = unit(np.array([.18, -1.0, .12]))                                                          # the wing: three rows, the longest feathers behind
    for row, (cnt, L0, L1, w_, y_) in enumerate(((9, .500, .300, .0400, .030), (8, .350, .220, .0360, .012), (7, .215, .150, .0330, -.006))):
        for i in range(cnt): x = i / (cnt - 1); g = math.radians(82 - 92 * x); d = np.array([math.cos(g), .30, math.sin(g)]); plumes(o + np.array([.030 * x, y_ + .003 * i, .030 - .060 * x]), d, F_, L0 + (L1 - L0) * x ** 1.3, w_, p.S2, .02)
    lathe([(.052, -.010), (.056, .004), (.040, .016), (0, .022)], p.S1, o + F_ * .020, F_, 24); lathe([(.024, .014), (.018, .026), (0, .031)], p.S5, o + F_ * .020, F_, 14)
    lames(-1, ((.190, .290, .106, .118, 1.60), (.090, .225, .118, .134, 1.75), (-.080, .140, .092, .148, 1.85)), p.S5, rim=.0058); c = on_sh(-1, .030, .1, .136); lathe([(.044, -.004), (.047, .006), (.032, .015), (0, .020)], p.S1, c, out_sh(-1, .1, .2), 20)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.14), dist=3.3)
elif which == "hands":
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -2.8, -2.8 + TAU * 4.2, .020, .215, .0165, .004, p.S4, 240, .0032, .0018); G = wrap(arm_ax(.215, .030), S.OUT, S.SIDE, 0, 1.45, .018, p.M1, 12, 19, belly=.005, keel=.007, drop=.010)
    for k0 in (.060, .175): P, dd = coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0085, .020, p.S3)
    c = S.W + S.UP * .118; b = np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .026)); q = np.linspace(-1, 1, 11)[:, None]; tube(b + np.array(S.UP) * .034 * q - np.array(S.OUT) * .003 * q ** 2, .0042 * (1 - .6 * np.abs(q[:, 0])), p.S5, "glow", 7, 5)
    for a_ in np.linspace(-1.9, 1.9, 11): d = S.OUT * math.cos(a_) + S.SIDE * math.sin(a_); c = S.W + S.UP * .195; plumes(np.array(c + d * ((reach(c, d) or .055) + .012)), np.array(S.UP) + np.array(d) * .34, np.array(d), .165, .0240, p.M2)
    hand_lames(2, p.M1, .030); end()
elif which == "feet":
    coil(shin_ax(.460, .115), S.Y, S.X, -2.8, -2.8 + TAU * 5.6, .05, .93, .0235, .004, p.S4, 330, .0032, .0022); wrap(shin_ax(.425, .200), S.Y, S.X, 0, 1.05, .015, p.M1, 12, 19, belly=.006, drop=.025, keel=.010)
    for z in (.385, .230): coil(shin_ax(z, z - .01), S.Y, S.X, -math.pi, math.pi, 0, 0, .0090, .022, p.S3)
    coil(shin_ax(.450, .425), S.Y, S.X, -math.pi, math.pi, 0, 1, .0190, .009, p.S2)
    for y in (.030, -.045, -.100): coil(foot_ax(y, y - .02), S.Z, S.X, -1.75, 1.75, 0, .4, .0115, .003, p.S3, 30)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.S3, 9, 27, belly=.006, rimr=.0040)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .008 + .0035 * (3 - i), p.M1 if i > 1 else p.S3, 6, 21, belly=.004, rimr=.0036, thick=.006)
    lathe([(.0480, -.024), (.0485, .000), (.0455, .011), (.036, .020), (.018, .0255), (0, .0265)], p.M1, (-.180, -.178, .040), (-.10, -1, -.12), 22)
    for a_ in np.linspace(.9, TAU - .9, 11): d = S.Y * math.cos(a_) + S.X * math.sin(a_); c = Vector((-.153, .062, .430)); plumes(np.array(c + d * ((reach(c, d) or .06) + .026)), -Z_ + np.array(d) * .20, np.array(d), .150, .0230, p.M2)
    end()
elif which == "legs":
    coil(thigh_ax(0, 1), S.F, S.S, -2.6, -2.6 + TAU * 2.6, .02, -.20, .0210, .004, p.S2, 150, .0032, .0022)
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    knee(p.M1, 1.05, .050, .012, .012); end()
elif which == "bow":
    bl = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); it = np.interp
    yk = [0, .06, .12, .20, .30, .40, .50, .58, .64, .69, .735, .775, .80]; zk = [.004, .000, -.006, .000, .018, .050, .108, .174, .228, .262, .268, .246, .218]; y = np.concatenate([np.linspace(0, .60, 30), np.linspace(.615, .80, 18)]); z = it(y, yk, zk)
    for _ in range(6): z[1:-1] = .5 * z[1:-1] + .25 * (z[:-2] + z[2:])
    wd = it(y, [0, .07, .10, .16, .45, .66, .76, .80], [.0140, .0150, .021, .0265, .0230, .0135, .0095, .0045]); th = it(y, [0, .07, .10, .16, .45, .66, .76, .80], [.019, .019, .023, .0135, .0105, .0085, .0080, .0035])
    for sd in (1, -1):
        C = bl(np.stack([0 * y, sd * y, z], -1)); T = unit(np.gradient(C, axis=0)); e1 = np.broadcast_to(X_, C.shape); e2 = np.cross(T, e1); e2 *= np.sign(e2[:, 1:2] + 1e-9); loft(C, e1, e2, wd, th, p.S2, "limb", 1.6)
        for j0, j1, o in ((5, 17, .0055), (15, 25, .0040), (23, 31, .0030)):                    # bronze plates over the limb's back, one under the next
            j = np.arange(j0, j1); m = len(j); s = np.linspace(-1, 1, 9); taper = np.sin(np.pi * np.clip(.16 + .80 * np.linspace(0, 1, m), 0, 1)) ** .4; G = C[j][:, None] + e1[j][:, None] * (s[None] * (wd[j] * 1.10 * taper)[:, None])[..., None] + e2[j][:, None] * ((th[j] + o)[:, None] + .004 * (1 - s[None] ** 2) - .009 * np.abs(s[None]) ** 3)[..., None]; slab(G, .0035, p.M1, "plate", None, np.broadcast_to(e2[j][:, None], G.shape)); tube(hoop(G), .0024, p.S1, "rim", 5, 8)
        for x in (1, -1): i = np.arange(6, 40); tube(C[i] + e1[i] * (x * wd[i] * 1.0)[:, None] - e2[i] * (th[i] * .25)[:, None], .0022, p.S5, "glow", 5, 5)
        for at_, w_ in ((.098, .013), (.625, .010), (.700, .007)): j = np.linspace(at_ - w_, at_ + w_, 5); Cj, Ej = (np.stack([it(j, y, M[:, k]) for k in range(3)], -1) for M in (C, e2)); o = np.array([.8, 1, 1, 1, .8]); loft(Cj, e1[:5], Ej, (it(j, y, wd) + .0045) * o, (it(j, y, th) + .0045) * o, p.S1, "bronze", 9)
        g = np.linspace(0, 1, 12)[:, None]; tusk(C[-6] + T[-6] * .075 * g + e2[-6] * .055 * g ** 1.6, .0105, p.M1, p.S1, 10, .7)              # a hooked bronze tip
        i = int(np.argmin(abs(y - .655)))
        for q in range(3): plumes(C[i] + e1[i] * (wd[i] * (q - 1)) - e2[i] * th[i], -Z_ + e1[i] * (q - 1) * .25 - e2[i] * .1, -e2[i], .120 - .02 * abs(q - 1), .0110, p.M2, .03)
    g = np.linspace(-.078, .078, 24); Cg = bl(np.stack([0 * g, g, it(abs(g), y, z)], -1)); bump = 1 + .05 * np.cos(g / .078 * 4.7); loft(Cg, X_, Y_, .0170 * bump, .0225 * bump, p.S3, "grip", 6.2)
    zs = .262; yn = .69; g = np.linspace(-yn, yn, 21); S_ = bl(np.stack([0 * g, g, np.full(21, zs - .012)], -1)); S_[0], S_[-1] = (bl(np.array([0, s * yn, it(yn, y, z) + .004])) for s in (-1, 1)); tube(S_, .0021, p.S4, "string", 6, 6); q = np.abs(g) < .07; tube(S_[q], .0036, p.S4, "string", 6, 14)
    end(views=[("front", (1, .02, .02)), ("tq", (.8, .8, .15)), ("side", (.05, 1, .02)), ("back", (.6, -1, .15))], target=(0, -.10, 0), dist=3.4)
else:
    k = np.linspace(0, 1, 40); st = .400 / 39; ang = np.interp(k, [0, .22, .42, .62, 1], [0, -.10, -.02, .46, .30]); y_ = -np.cumsum(np.sin(ang)) * st - .004; z = .075 + np.cumsum(np.cos(ang)) * st; C = np.stack([0 * k, y_, z], -1); T = unit(np.gradient(C, axis=0)); E_ = np.cross(T, X_); E_ *= np.sign(-E_[:, 1:2] + 1e-9); hw = np.interp(k, [0, .05, .25, .62, .82, 1], [.0150, .0170, .0180, .0330, .0270, .0006]); q = np.array([0, .16, .42, .80, 1]); t_ = .0058 * np.array([.05, .5, 1, 1, .9]); tp = np.interp(k, [0, .85, 1], [1, .9, .15])
    for x in (1, -1): grid(np.stack([C + E_ * (hw * (1 - 2 * a))[:, None] + X_ * (x * b * tp)[:, None] for a, b in zip(q, t_)]), np.stack([np.stack([np.array(put(p.M1, .01 + .98 * a, .02 + .96 * v)) for v in k]) for a in q]), "blade", x > 0); i = np.arange(3, 31); tube(C[i] - E_[i] * (hw[i] * .48)[:, None] + X_ * (x * .0056), .0020, p.S5, "glow", 5, 6)
    grid(np.stack([C - E_ * hw[:, None] + X_ * (x * t_[-1] * tp)[:, None] for x in (1, -1)]), np.stack([np.stack([np.array(put(p.M1, .97, .02 + .96 * v)) for v in k])] * 2), "blade", True)
    grip(-.062, .058, .0125, p.S3, flat=1.35, turns=9); lathe([(.013, .056), (.021, .061), (.024, .069), (.019, .078), (.010, .084)], p.S1); lathe([(.013, -.060), (.022, -.068), (.024, -.078), (.016, -.088), (0, -.092)], p.S1)
    for i in range(3): plumes(np.array([.004 * (i - 1), .010, -.082]), -Z_ + Y_ * .25 + X_ * .25 * (i - 1), X_ * (i - 1) + Y_, .095, .0095, p.M2, .02)
    end(views=EDGE_V, target=(0, -.02, .18), dist=1.7)
