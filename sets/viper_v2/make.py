"""Blender (headless): the Sunscale Viper: a cobra's head over a wrapped face, its hood spread behind, a coat of green and gold scales with a pale banded
belly, a snake coiled on the left shoulder: make.py -- hood|chest|hands|feet|legs|bow|fang. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def snake(C, r, back, place=None, n=14, vs=2.2, flat=.88):
    """a snake's body along C; back = the way its back faces (per point or one); its belly bands lie opposite"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); b = np.broadcast_to(np.asarray(back, float), C.shape); b = unit(b - T * (b * T).sum(1)[:, None]); s = np.cross(T, b); q = np.linspace(0, TAU, n + 1); r = np.broadcast_to(r, len(C)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] * vs; v = L % 2; v = np.where(v < 1, v, 2 - v)
    grid(np.stack([C[i] + (s[i] * np.cos(q)[:, None] + b[i] * flat * np.sin(q)[:, None]) * r[i] for i in range(len(C))]), np.stack([np.stack([np.array(put(place or p.M2, .02 + .96 * j / n, .01 + .98 * x)) for j in range(n + 1)]) for x in v]), "snake"); return T[-1], b[-1]


def snakehead(b, d, up, L, open_=0.0, tongue=True, fangs=True, eye=None):
    """a viper's head at b, looking along d: broad at the jaw, eyes, fangs"""
    d, up = unit(d), np.asarray(up, float); up = unit(up - d * up.dot(d)); s = np.cross(d, up); k = np.linspace(0, 1, 15); w = L * np.interp(k, [0, .16, .34, .62, .86, 1], [.17, .27, .34, .25, .17, .03]); h = L * np.interp(k, [0, .2, .42, .7, .9, 1], [.14, .19, .20, .15, .10, .02]); C = np.array(b) + d * (L * k)[:, None] + up * (L * .05 * np.sin(k * 3))[:, None]; q = np.linspace(0, TAU, 17); g = lambda f: np.stack([C[i] + s * (w[i] * np.cos(q))[:, None] + up * (np.where(np.sin(q) > 0, h[i], h[i] * f) * np.sin(q))[:, None] for i in range(15)])
    grid(g(.42), np.stack([np.stack([np.array(put(p.M2, .02 + .96 * j / 16, .02 + .60 * L * x + .3)) for j in range(17)]) for x in k]), "head")
    if open_:                                                       # the lower jaw
        dj = unit(d - up * open_); K2 = np.array(b) + dj * (L * .92 * k)[:, None] - up * L * .07; G = np.stack([K2[i] + s * (w[i] * .86 * np.cos(q))[:, None] + up * (h[i] * .34 * np.sin(q))[:, None] for i in range(15)]); grid(G, np.stack([np.stack([np.array(put(p.S2, .04 + .92 * j / 16, .03 + .9 * x)) for j in range(17)]) for x in k]), "jaw")
    for sg in (1, -1):
        c = C[7] + s * sg * w[7] * .80 + up * h[7] * .62; e = unit(s * sg + up * .35 + d * .3); lathe([(0, -.05 * L), (.052 * L, -.02 * L), (.050 * L, .02 * L), (0, .042 * L)], eye or p.S5, c, e, 12, "eye"); tusk(C[4] + s * sg * w[4] * .72 + up * h[4] * .82 + (d * L * .42)[None] * np.linspace(0, 1, 10)[:, None] + up * L * .05 * np.sin(np.linspace(0, 3, 10))[:, None] - s * sg * L * .05 * np.linspace(0, 1, 10)[:, None], .034 * L, p.S1, None, 7, .8, .5)
        if fangs: f = np.linspace(0, 1, 9)[:, None]; tusk(C[12] + s * sg * w[12] * .55 - up * h[12] * .2 - up * (.24 * L * f) - d * (.06 * L * f ** 2), .024 * L, p.S2, None, 7)
    if tongue: f = np.linspace(0, 1, 12); [tube(C[-1] - up * L * .05 + d * (L * .34 * f)[:, None] + s * (sg * L * .07 * np.clip(f - .55, 0, 1) ** 1.5 * 3)[:, None] - up * (L * .06 * np.sin(f * 4))[:, None], .010 * L * (1 - .6 * f), p.S5, "tongue", 5, 6) for sg in (1, -1)]


if which == "hood":
    dark_inside(p.S3)
    # the face: cloth wound to under the eyes, two slits of light
    s, r = np.linspace(-1.75, 1.75, 57), np.linspace(0, 1, 26)[:, None]; z = 1.752 - .165 * r; P = head(s[None], z, .006 + .006 * np.sin(np.pi * r), .022); P = P + hn(P) * (.0050 * np.abs(np.sin(r * 9.0 + s[None] * .9)))[..., None]; slab(P, .004, p.S4, "scarf", np.stack(np.broadcast_arrays(np.linspace(.02, .98, 57)[None], .97 - .94 * r), -1), hn(P)); tube(P[0], .0052, p.S4, "roll", 7, 8)
    for sd in (1, -1): t = np.linspace(-1, 1, 13); O = head(sd * (.37 + .20 * t), 1.772 + .009 * t, -.004); tube(O, .0062 * (1 - .8 * t ** 2), p.S5, "eye", 7, 5)
    a = np.linspace(1.15, TAU - 1.15, 51); k = np.linspace(0, 1, 16)[:, None]; P = head(a[None], 1.845 - .245 * k, .012); slab(P, .006, p.M1, "nape", None, hn(P)); [tube(P[:, e], .0045, p.S1, "rim", 6, 8) for e in (0, -1)]
    cowl(p.S4, hem=p.S1, off=.002)
    # the cobra's head: over the crown and out past the brow
    k = np.linspace(0, 1, 34); y = .150 - .425 * k; w_ = np.interp(k, [0, .12, .30, .50, .66, .80, .92, 1], [.070, .116, .138, .150, .136, .098, .062, .012]); h_ = np.interp(k, [0, .10, .28, .48, .66, .80, .92, 1], [.040, .086, .122, .118, .092, .068, .046, .010]); zb = 1.806 + .006 * np.sin(k * 3) + .016 * k ** 2
    for _ in range(3): w_[1:-1] = .5 * w_[1:-1] + .25 * (w_[:-2] + w_[2:]); h_[1:-1] = .5 * h_[1:-1] + .25 * (h_[:-2] + h_[2:])
    q = np.linspace(-.12, np.pi + .12, 33); ridge = 1 + .05 * np.exp(-((q - np.pi / 2) / .10) ** 2) ; G = np.stack([np.stack([w_[i] * np.cos(q), y[i] + 0 * q, zb[i] + h_[i] * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .85 * ridge], -1) for i in range(34)])
    N_ = unit(G - np.stack([0 * y, y, zb - .02], -1)[:, None]); slab(G, .007, p.M1, "cobra", np.stack(np.broadcast_arrays(np.linspace(.04, .96, 33)[None], .97 - .92 * k[:, None]), -1), N_); lip = np.concatenate([G[2:, 0], G[2:, -1][::-1]]); tube(lip, .0062, p.S1, "lip", 7, 9)
    under = np.stack([np.stack([w_[i] * .96 * np.linspace(1, -1, 9), y[i] + 0 * np.linspace(0, 1, 9), zb[i] - .004 + 0 * np.linspace(0, 1, 9)], -1) for i in range(20, 34)]); face(under, np.stack(put(p.S2, np.broadcast_to(np.linspace(.05, .95, 9)[None], (14, 9)), np.broadcast_to(np.linspace(.9, .1, 14)[:, None], (14, 9))), -1), np.broadcast_to(-Z_, under.shape), "palate")
    for sd in (1, -1):
        i = 21; c = np.array([sd * w_[i] * .86, y[i], zb[i] + h_[i] * .52]); e = unit([sd, -.45, .25]); lathe([(0, -.014), (.0190, -.008), (.0200, 0), (.0150, .008), (0, .012)], p.S5, c, e, 18, "eye"); ring(c + e * .002, e, .0205, .0040, p.S1, n=25); ps = np.linspace(-1, 1, 9); tube(c + e * .0118 + Z_ * (.0135 * ps)[:, None], .0032 * (1 - ps ** 2) + .0002, p.S3, "pupil", 6, 4)
        g = np.linspace(0, 1, 16); j = 12 + g * 17; f = lambda A_: np.interp(j, range(34), A_); tusk(np.stack([sd * f(w_) * (.74 - .12 * g), f(y), f(zb) + f(h_) * (.80 + .05 * np.sin(g * 3))], -1), .0120 * np.sin(np.linspace(.12, np.pi * .9, 16)) ** .7, p.S1, None, 9, .7, .02)              # the brows
        g = np.linspace(0, 1, 12)[:, None]; b = np.array([sd * .052, -.222, 1.818]); tusk(b + np.array([0, -.012, -.135]) * g + np.array([0, .040, 0]) * g ** 2.2, .0165, p.S2, p.S1, 10, .9)                                                          # the fangs, clear of the eyes
        for m, (yy, ln) in enumerate(((-.165, .026), (-.130, .020))): b = np.array([sd * np.interp(-yy, -y, w_) * .90, yy, 1.808]); tusk(b + np.array([0, 0, -ln]) * g, .0060, p.S2, None, 7)
        c = np.array([sd * .024, -.262, np.interp(.262, -y, zb + h_ * .55)]); lathe([(.0065, 0), (.004, .002), (0, .001)], p.S3, c, (sd * .4, -1, .5), 8)
    # its hood, spread behind the head
    kz = np.linspace(0, 1, 34); z = 2.060 - .560 * kz; hw = 1.48 * np.interp(kz, [0, .08, .22, .38, .55, .75, .90, 1], [.040, .110, .215, .272, .262, .185, .095, .045]); s = np.linspace(-1, 1, 41)
    for _ in range(4): hw[1:-1] = .5 * hw[1:-1] + .25 * (hw[:-2] + hw[2:])
    X = s[None] * hw[:, None]; Y = .172 + .012 * np.sin(kz * 3)[:, None] - .62 * np.abs(X) ** 1.75 + .018 * np.exp(-(X / .045) ** 2) - .035 * np.exp(-(kz[:, None] / .10) ** 2); G = np.stack([X, Y, np.broadcast_to(z[:, None], X.shape) - .10 * X ** 2], -1); nb = unit(np.stack([1.4 * X, 1 + 0 * X, .1 + 0 * X], -1))
    face(G + nb * .006, np.stack(put(p.M1, .5 + .47 * s[None] * np.ones((34, 1)), np.broadcast_to(.97 - .94 * kz[:, None], X.shape)), -1), nb, "back"); face(G - nb * .006, np.stack(put(p.M2, .06 + .88 * (.5 + .5 * X / .41), np.broadcast_to(.97 - .94 * kz[:, None], X.shape)), -1), -nb, "front"); tube(np.concatenate([G[:, 0], G[-1, 1:-1], G[::-1, -1], G[0, ::-1][1:]]), .0120, p.S1, "rim", 8, 6)
    for i in range(7): j = 6 + i * 3; x = np.linspace(.115, .80 - .03 * i, 13) * hw[j]; [tube(np.stack([sg * x, np.interp(sg * x, X[j], Y[j]) - .0085, z[j] - .10 * x ** 2 - .012 * (x / hw[j]) ** 2], -1), .0056 * np.sin(np.linspace(.2, np.pi - .1, 13)) ** .6, p.S5, "band", 6, 6) for sg in (1, -1)]
    f = lambda x_, z_: .172 + .012 * np.sin((2.060 - z_) / .56 * 3) - .62 * np.abs(x_) ** 1.75 + .018 * np.exp(-(x_ / .045) ** 2) + .010          # a serpent's eye on its back
    t = np.linspace(-1, 1, 25)
    for sg in (1, -1):
        for o, m, r_ in ((.098, 1.0, .0085), (.152, 1.28, .0050)): x, zz = sg * o * (1 - t ** 2) ** .9, 1.800 + .128 * m * t; tube(np.stack([x, f(x, zz), zz - .10 * x ** 2], -1), r_, p.S5, "mark", 7, 6)
        for j in range(3): g = np.linspace(0, 1, 9); x, zz = sg * (.188 + .080 * g), 1.800 + (j - 1) * (.058 + .040 * g); tube(np.stack([x, f(x, zz), zz - .10 * x ** 2], -1), .0056 * (1 - .8 * g), p.S5, "mark", 6, 6)
    tube(np.stack([0 * t, f(0 * t, 1.800 + .092 * t) - .003, 1.800 + .092 * t], -1), .0190 * (1 - t ** 2) ** .8 + .0004, p.S5, "slit", 8, 6)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .25))], target=(0, 0, 1.82), dist=2.6)
elif which == "chest":
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.085, .960, .004, p.S4, .004, .003, 9)
    soft_panel(0, .40, 1.085, .440, .022, p.S4, .044, .008, 3, pin=4, point=.08, grow=0, cols=11)
    for sd in (1, -1): soft_panel(sd * 1.10, .70, 1.085, .500, .020, p.M1, .060, .018, 5, pin=7, point=.10, grow=0, cols=13, turn=True); soft_panel(sd * 2.46, .66, 1.085, .450, .020, p.M1, .060, .016, 5, pin=6, point=.08, grow=0, cols=13, free=.12, turn=True)
    for i in range(3):
        a = 1.078 - i * .068
        for m, hf in ((1.00, .46), (-1.00, .46), (1.90, .42), (-1.90, .42)): plate(np.full(6, hf * (1 - .08 * i)), np.linspace(a, a - .088, 6), .030 + .010 * i + .014 * np.linspace(0, 1, 6), p.M1, mid=m, drop=.032, cols=15, hang=True, narrow=True)
    z = np.linspace(1.500, 1.110, 24); k = np.linspace(0, 1, 24)
    plate(1.45 - .10 * np.sin(np.pi * k), z, .014 + .012 * np.sin(np.pi * np.clip(.10 + .80 * k, 0, 1)), p.M1, cols=37); plate(1.55 - .10 * np.sin(np.pi * k), z, .014 + .012 * np.sin(np.pi * np.clip(.10 + .80 * k, 0, 1)), p.M1, mid=math.pi, cols=37)
    for i in range(9): a = 1.505 - .046 * i; hf = .40 + .05 * math.sin(i / 8 * math.pi) - .012 * i; plate(np.full(6, hf), np.linspace(a, a - .060, 6), .030 + .010 * math.sin((i + 1) / 10 * math.pi) + .007 * np.linspace(0, 1, 6), p.S2, keel=.006, drop=.012, cols=17, rim=.0030, narrow=True)                                # the pale belly
    for i in range(8): a = 1.505 - .046 * i; s = np.linspace(-.30, .30, 15); o_ = .043 + .010 * math.sin((i + 1) / 10 * math.pi); C = np.concatenate([skin(np.array([[x]]), np.array([a - .056 - .010 * math.cos(x * 4)]), o_, False)[0] for x in s]); tube(C, .0032 * np.sin(np.linspace(.15, np.pi - .15, 15)) ** .5, p.S5, "seam", 5, 6)
    collar(1.480, 1.625, .014, p.S4, p.S1, .014)
    P, n = belt(1.095, .026, .020, p.S3); P2, _ = belt(1.050, .013, .026, p.S3, .008); c = P[40] + n[40] * .006 + Z_ * .035; snakehead(c, -Z_ * 1.0, n[40], .105, tongue=False)
    for x, L in ((.30, .120), (-.26, .180), (-.42, .125)):            # vials of venom on chains
        n_ = nr(np.array(x))
        def vial(P, n_=n_): e = P[-1]; q = unit(P[-1] - P[0]); tube(np.linspace(P[0], e, 13), .0032, p.S1, "chain", 5, 12); lathe([(0, -.008), (.010, -.004), (.011, .008), (.007, .012)], p.S1, e, q, 12); lathe([(.007, .010), (.0165, .024), (.0175, .044), (.012, .062), (0, .068)], p.S5, e, q, 14, "vial"); tusk(e + q * .064 + q * np.linspace(0, .034, 6)[:, None], .0060, p.S2, None, 7)
        soft.swing(on_body(x, 1.070, .062), -Z_ + n_ * .14, L, 4, vial)
    # the right shoulder: three scaled plates; the left: a snake wound round it, its head raised
    lames(-1, ((.200, .300, .100, .116, 1.70), (.120, .240, .112, .134, 1.80), (.030, .170, .120, .152, 1.90), (-.085, .110, .090, .160, 1.95)), p.M1, rim=.0060)
    for a_ in (-.75, 0, .75): b = on_sh(-1, .020, a_, .148); g = np.linspace(0, 1, 11)[:, None]; tusk(b + out_sh(-1, a_, .10) * .110 * g + Z_ * .050 * g ** 2, .0220, p.S2, p.S1, 10, .85)
    lames(1, ((.150, .235, .096, .104, 1.60), (-.060, .185, .078, .110, 1.80)), p.M1, rim=.0044)
    k = np.linspace(0, 1, 90); A_ = -2.1 + k * TAU * 2.35; t_ = .235 - .230 * k ** 1.05; R = .140 + .008 * np.sin(k * 3) + .016 * k; C = np.array([on_sh(1, t, a, r) for t, a, r in zip(t_, A_, R)]); bk = np.array([out_sh(1, a) for a in A_]); rr = .044 * np.interp(k, [0, .30, .85, 1], [.12, .75, 1, .80])
    e = C[-1]; g = np.linspace(0, 1, 16)[1:, None]; rise = e + (C[-1] - C[-2]) / np.linalg.norm(C[-1] - C[-2]) * .070 * np.sin(g * 1.9) + (unit([.45, -.10, 1.0]) * .185) * g ** 1.3; C = np.concatenate([C, rise]); bk = np.concatenate([bk, unit(bk[-1] * (1 - g) + np.array([.25, .8, .35]) * g)]); rr = np.r_[rr, np.linspace(.0350, .0300, 15)]; T_, b_ = snake(C, rr, bk); snakehead(C[-1] - np.array([0, 0, .004]), (.30, -1.0, -.10), Z_, .205, .40)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.18), dist=3.4)
elif which == "hands":
    wrap(arm_ax(.235, .035), S.OUT, S.SIDE, 0, 1.75, .010, p.M1, 14, 27, belly=.006, drop=.024, keel=.004)
    q = np.linspace(0, 1, 70); A_ = -2.4 + q * TAU * 2.1; KZ = .205 - .165 * q; C = []; B_ = []
    for a, t in zip(A_, KZ): d = S.OUT * math.cos(a) + S.SIDE * math.sin(a); c = S.W + S.UP * t; C.append(np.array(c + d * (np.clip(reach(c, d) or .05, .035, .075) + .030))); B_.append(np.array(d))
    C = np.array(C)
    for _ in range(6): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:])
    snake(C, .0165 * np.interp(q, [0, .4, 1], [.15, .9, 1]), np.array(B_), vs=4, n=10); h = on_hand(.020, 0, .010)
    if h: snakehead(C[-1], np.array(h[0]) - C[-1] - np.array(S.UP) * .05, h[1], .092, tongue=False)
    hand_lames(3, p.M1, .026); end()
elif which == "feet":
    wrap(shin_ax(.385, .130), S.Y, S.X, math.pi, 1.45, .010, p.S3, 12, 21, belly=.004); wrap(shin_ax(.445, .120), S.Y, S.X, 0, 1.45, .014, p.M1, 15, 25, belly=.008, drop=.020, keel=.010)
    for i in range(7): z = .425 - .042 * i; wrap(shin_ax(z, z - .054), S.Y, S.X, 0, .46 - .02 * i, .040 - .0012 * i, p.S2, 5, 13, drop=.010, rimr=.0026, belly=.002)
    for i in range(6): z = .425 - .042 * i; x = np.linspace(-.32, .32, 9); C = np.array([np.array(Vector((-.153, .062, z - .050 - .006 * math.cos(a * 4))) + (S.Y * math.cos(a) + S.X * math.sin(a)) * ((reach(Vector((-.153, .062, z - .05)), S.Y * math.cos(a) + S.X * math.sin(a)) or .06) + .0470 - .0012 * i)) for a in x]); tube(C, .0030 * np.sin(np.linspace(.2, np.pi - .2, 9)) ** .5, p.S5, "seam", 5, 6)
    for z in (.400, .200): coil(shin_ax(z, z - .008), S.Y, S.X, .62, TAU - .62, 0, 1, .0090, .022, p.S3)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.M1, 9, 27, belly=.006, rimr=.0046); wrap(shin_ax(.470, .390), S.Y, S.X, 0, 2.1, .034, p.M1, 7, 27, belly=.006, drop=.024, rimr=.0055)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .010 + .0045 * (3 - i), p.M1, 6, 21, belly=.004, rimr=.0042, thick=.006)
    lathe([(.050, -.016), (.050, .000), (.045, .014), (.031, .025), (.013, .030), (0, .0305)], p.S2, (-.179, -.172, .042), (-.10, -1, -.10), 18)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.15, .010, p.M1, 6, 19, drop=.004); knee(p.M1); end()
elif which == "bow":
    bl = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); it = np.interp
    yk = [0, .06, .12, .20, .30, .40, .50, .58, .64, .69, .735, .775, .80]; zk = [.004, .000, -.010, -.006, .016, .050, .108, .174, .228, .262, .272, .256, .226]; y = np.concatenate([np.linspace(0, .60, 34), np.linspace(.615, .80, 18)]); z = it(y, yk, zk)
    for _ in range(6): z[1:-1] = .5 * z[1:-1] + .25 * (z[:-2] + z[2:])
    rr = it(y, [0, .07, .12, .20, .45, .66, .80], [.0150, .0165, .0255, .0250, .0205, .0150, .0125])
    for sd in (1, -1):
        C = bl(np.stack([0 * y, sd * y, z], -1)); T = unit(np.gradient(C, axis=0)); e2 = np.cross(T, np.broadcast_to(X_, C.shape)); e2 *= np.sign(e2[:, 1:2] + 1e-9); i = np.arange(4, len(y)); T_, b_ = snake(C[i], rr[i], -e2[i], vs=2.6, flat=.95); snakehead(C[-1] - T[-1] * .012, T[-1], -e2[-1], .125, .30, tongue=True)
        for x in (1, -1): i = np.arange(8, 42); tube(C[i] + X_ * (x * rr[i] * .98)[:, None] + e2[i] * (rr[i] * .15)[:, None], .0024, p.S5, "glow", 5, 5)
        for at_, w_ in ((.100, .014), (.400, .009), (.655, .008)): j = np.linspace(at_ - w_, at_ + w_, 5); Cj, Ej = (np.stack([it(j, y, M[:, k]) for k in range(3)], -1) for M in (C, e2)); o = np.array([.8, 1, 1, 1, .8]); loft(Cj, np.broadcast_to(X_, Cj.shape), Ej, (it(j, y, rr) + .0040) * o, (it(j, y, rr) + .0035) * o, p.S1, "gold", 9)
        q = np.linspace(0, 1, 40); j = .13 + .24 * q; Cj, Ej = (np.stack([it(j, y, M[:, k]) for k in range(3)], -1) for M in (C, e2)); a = q * 15 * sd; R = it(j, y, rr) + .0065; tube(Cj + X_ * (R * np.cos(a))[:, None] + Ej * (R * np.sin(a))[:, None], .0066 * np.interp(q, [0, .2, 1], [1, 1, .25]), p.S4, "thin snake", 8, 5)
    g = np.linspace(-.078, .078, 24); Cg = bl(np.stack([0 * g, g, it(abs(g), y, z)], -1)); bump = 1 + .05 * np.cos(g / .078 * 4.7); loft(Cg, X_, Y_, .0170 * bump, .0225 * bump, p.S3, "grip", 6.2)
    zs = .262; yn = .69; g = np.linspace(-yn, yn, 21); S_ = bl(np.stack([0 * g, g, np.full(21, zs - .012)], -1)); S_[0], S_[-1] = (bl(np.array([0, s * yn, it(yn, y, z) + .004])) for s in (-1, 1)); tube(S_, .0021, p.S2, "string", 6, 6); q = np.abs(g) < .07; tube(S_[q], .0036, p.S3, "string", 6, 14)
    end(views=[("front", (1, .02, .02)), ("tq", (.8, .8, .15)), ("side", (.05, 1, .02)), ("back", (.6, -1, .15))], target=(0, -.10, 0), dist=3.6)
else:
    # a fang as a blade, held in a viper's mouth
    k = np.linspace(0, 1, 40); st = .390 / 39; ang = np.interp(k, [0, .30, .70, 1], [-.12, .06, .36, .52]); y_ = -np.cumsum(np.sin(ang)) * st; z = .105 + np.cumsum(np.cos(ang)) * st; C = np.stack([0 * k, y_, z], -1); T = unit(np.gradient(C, axis=0)); E_ = np.cross(T, X_); E_ *= np.sign(-E_[:, 1:2] + 1e-9); hw = np.interp(k, [0, .10, .35, .65, .88, 1], [.0180, .0215, .0225, .0185, .0095, .0004]); q = np.array([0, .16, .42, .80, 1]); t_ = .0070 * np.array([.05, .5, 1, 1, .8]); tp = np.interp(k, [0, .85, 1], [1, .85, .15])
    for x in (1, -1): grid(np.stack([C + E_ * (hw * (1 - 2 * a))[:, None] + X_ * (x * b * tp)[:, None] for a, b in zip(q, t_)]), np.stack([np.stack([np.array(put(p.M1, .01 + .98 * a, .02 + .96 * v)) for v in k]) for a in q]), "blade", x > 0); i = np.arange(2, 33); tube(C[i] - E_[i] * (hw[i] * .30)[:, None] + X_ * (x * .0066), .0026 * np.interp(np.linspace(0, 1, 31), [0, .7, 1], [1, .9, .2]), p.S5, "venom", 6, 6)
    grid(np.stack([C - E_ * hw[:, None] + X_ * (x * t_[-1] * tp)[:, None] for x in (1, -1)]), np.stack([np.stack([np.array(put(p.M1, .97, .02 + .96 * v)) for v in k])] * 2), "blade", True)
    snakehead((0, .010, .050), (0, .10, 1), (0, 1, 0), .105, tongue=False, fangs=False); snakehead((0, -.006, .050), (0, -.22, 1), (0, -1, 0), .082, tongue=False, fangs=False, eye=p.S1); grip(-.062, .052, .0128, p.S3, flat=1.30, turns=9); g = np.linspace(0, 1, 30); a = g * 7.2; R = .030 * (1 - .75 * g); C2 = np.stack([0 * g + .010 * g, .030 * (1 - 1 * np.cos(a) * (1 - .75 * g)) - .0, -.060 - .020 * g ** .3 - R * np.sin(a)], -1); C2 = C2 - C2[0] + np.array([0, 0, -.058]); snake(C2, .0135 * (1 - .82 * g), (1, 0, 0), n=10, vs=5); end(views=EDGE_V, target=(0, -.02, .18), dist=1.7)
