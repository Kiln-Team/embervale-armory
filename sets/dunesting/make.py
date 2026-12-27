"""Blender (headless): the Dunesting Reaver, a scorpion: amber-black shell plates, a tail that grows from the nape and hangs its sting over the brow,
pincers on the shoulders, saffron cloth: make.py -- helm|chest|hands|feet|legs|stinger|claw. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)


def path(K_, n):
    """a smooth line through the points K_"""
    K_ = np.asarray(K_, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K_, axis=0), axis=1))]; x = np.linspace(0, t[-1], n * 4); C = np.stack([np.interp(x, t, K_[:, a]) for a in range(3)], -1); f = np.ones(2 * (n // 2) + 1); f /= f.sum(); m = len(f) // 2
    E_ = np.concatenate([2 * C[0] - C[m:0:-1], C, 2 * C[-1] - C[-2:-m - 2:-1]]); C = np.stack([np.convolve(E_[:, a], f, "valid") for a in range(3)], -1); return C[np.linspace(0, len(C) - 1, n).astype(int)]


def tail(K_, m, r0, r1, side=(1, 0, 0), sting=.13, bulb=1.35, hook=(0, 0, -1), place=None, light=True):
    """a scorpion's tail through the points K_: m joints that swell and narrow, light in the seams, a bulb and a hooked sting"""
    n = m * 12 + 1; C = path(K_, n); T = unit(np.gradient(C, axis=0)); e1 = unit(np.broadcast_to(side, C.shape) - T * (T @ np.asarray(side, float))[:, None]); e2 = np.cross(T, e1)
    for i in range(m):
        j = np.arange(i * 12, i * 12 + 13); q = np.linspace(0, 1, 13); r = (r0 + (r1 - r0) * i / max(m - 1, 1)) * (.70 + .36 * np.sin(np.pi * np.clip(q * .92 + .06, 0, 1)) ** .6 + .10 * q); D = C[j] + T[j] * (.10 * r0 * (q - .5))[:, None]; loft(D, e1[j], e2[j], r, r * .88, place or p.M2, "joint", 3.0, 14, .85)
        for s in (1, -1): b = D[10] + e2[j][10] * r[10] * .62 * -1 + e1[j][10] * s * r[10] * .55; tusk(b + (T[j][10] * .8 - e2[j][10] * .8 + e1[j][10] * s * .5) * np.linspace(0, r[10] * .75, 6)[:, None], r[10] * .22, p.S2, None, 7)
        if light and i: ring(C[j][0], T[j][0], r[0] * .90, r[0] * .15, p.S5, r[0] * .82, up=e1[j][0], n=19, sides=6)
    t, u = T[-1], -e2[-1]; R = r1 * bulb; q = np.linspace(0, 1, 13); B_ = C[-1] + t * (R * 2.3 * q)[:, None]; rr = R * np.sin(np.pi * np.clip(.10 + .80 * q, 0, 1)) ** .7; loft(B_, e1[-1], e2[-1], rr, rr * 1.05, p.S5 if light else p.M2, "bulb", 4, 16, 1.0)
    for a in np.linspace(0, TAU, 7)[:-1]: d = e1[-1] * math.cos(a) + e2[-1] * math.sin(a); tube(B_ + d * (rr * 1.03)[:, None], R * .13 * np.sin(np.pi * np.clip(q * .9 + .05, 0, 1)), p.S2, "vein", 6, 8)
    k = np.linspace(0, 1, 16)[:, None]; b = B_[-2]; h = unit(hook); tusk(b + t * sting * .55 * np.sin(k * 1.7) + h * sting * k ** 1.7, R * .62, p.S2, p.S1, 12, .85, .75); return B_[-1]


def claw(b, d, n, L, w, place=None, open_=.30, teeth=5, glow=True):
    """a pincer at b along d; n = its flat side"""
    d, n, = unit(d), unit(n); s = np.cross(d, n); q = np.linspace(0, 1, 20); place = place or p.M2; rr = w * np.sin(np.pi * np.clip(.12 + .72 * q, 0, 1)) ** .6; P0 = b + d * (L * .52 * q)[:, None] + s * (w * .15 * np.sin(q * 3))[:, None]; loft(P0, s, n, rr, rr * .60, place, "palm", 4, 16, .9)
    for sg, l, r_ in ((1, .62, .46), (-1, .56, .36)):
        k = np.linspace(0, 1, 18); c = b + d * L * .44 + s * sg * w * .42; C = c + d * (L * l * k)[:, None] + s * (sg * w * (.95 * np.sin(np.pi * k ** .8) * (.6 + open_) - .42 * k ** 2 + .10))[:, None]; tusk(C, w * r_, place, None, 12, .62, .55, side=n)
        for i in range(teeth): j = 3 + int(i * 12 / teeth); f = w * r_ * (1 - j / 17) ** .55 * .85; tusk(C[j] - s * sg * f * .7 - s * sg * np.linspace(0, w * .16, 5)[:, None], w * .075, p.S2, None, 6)
    if glow: j = 9; ring(b + d * L * .43, d, w * .84, w * .075, p.S5, w * .55, up=n, n=25)




if which == "helm":
    dark_inside(p.S3)
    skull(lambda a: np.where(np.abs(a) < 1.05, 1.800 + .010 * np.abs(a), 1.800 - .165 * sm(np.abs(a), 1.05, 1.7)), .012, p.M1, keel=.012)
    for i in range(4): a = np.linspace(-1.25 + .10 * i, 1.25 - .10 * i, 33); k = np.linspace(0, 1, 6)[:, None]; zt = 1.812 + .024 * i; P = head(a[None], np.minimum(zt + .030 * k - .020 * np.exp(-(a / .30) ** 2)[None] * (1 - k), ZC + TOP * .97), .026 - .003 * i - .008 * k, .012); slab(P, .005, p.M2, "brow", part_uv(6, 33, .25, .4), hn(P)); tube(P[0], .0036, p.S1, "rim", 6, 8)      # the shell's rings over the brow
    # the face: two mouth plates with teeth, a slit of eyes with four lights
    for sd in (1, -1):
        a = np.linspace(.04, 1.45, 25); k = np.linspace(0, 1, 13)[:, None]; hi = 1.742 + .030 * (a / 1.45) ** 1.4; lo = 1.600 + .058 * (a / 1.45) ** 1.6; P = head(sd * a[None], hi * (1 - k) + lo * k, .014 + .012 * np.sin(np.pi * k), .026); slab(P, .006, p.M1, "cheek", part_uv(13, 25, .2, .4), hn(P)); tube(hoop(P), .0042, p.S1, "rim", 6, 8)
        for i in range(2): a_ = .72 + .34 * i; k = np.linspace(0, 1, 9); C = head(sd * (a_ + .05 * k), 1.735 - .075 * k, .030 + .004 * i, .02); tusk(C, .0085, p.S5, None, 8, .6)
        k = np.linspace(0, 1, 16); b = head(np.array(sd * .55), np.array(1.640), .020); tusk(b + np.stack([sd * (.020 * np.sin(k * 3.0) - .040 * k ** 1.5), -.052 * np.sin(k * 1.9), -.062 * k], -1), .0165, p.M2, p.S1, 12, .8, .6)                             # the jaws
        for i in range(2): c = head(np.array(sd * (.24 + .30 * i)), np.array(1.772 + .004 * i), -.002); lathe([(0, -.010), (.0135 - .003 * i, -.004), (.0125 - .003 * i, .004), (0, .009)], p.S5, c, unit([sd * math.sin(.3 + .3 * i), -1, 0]), 14, "eye"); ring(c + [0, -.002, 0], unit([sd * math.sin(.3 + .3 * i), -1, 0]), .0145 - .003 * i, .0026, p.S1, n=17)
        for i in range(3): a_ = sd * (1.75 + .42 * i); b = head(np.array(a_), np.array(1.800 - .02 * i), .016); o = unit(b - [0, .02, 1.72]); tusk(b + o * np.linspace(0, .062 - .010 * i, 9)[:, None] + np.array([0, .035, .016]) * np.linspace(0, 1, 9)[:, None] ** 2, .0125, p.S2, p.S1, 10)
    for i in range(3): a = np.linspace(np.pi - 1.35, np.pi + 1.35, 31); k = np.linspace(0, 1, 6)[:, None]; P = head(a[None], 1.680 - i * .036 - .052 * k + 0 * a[None], .016 + .007 * i + .014 * k); slab(P, .0055, p.M1, "nape", part_uv(6, 31, .3, .4), hn(P)); tube(hoop(P), .0036, p.S1, "rim", 5, 8)
    tail([(0, .125, 1.770), (0, .190, 1.850), (0, .205, 1.950), (0, .150, 2.035), (0, .050, 2.070), (0, -.045, 2.050)], 7, .036, .023, sting=.105, hook=(0, -.45, -1)); lathe([(.052, -.010), (.054, .004), (.044, .012), (.034, .014)], p.S1, (0, .128, 1.775), (0, .75, .7), 20)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.84), dist=2.3)
elif which == "chest":
    z = np.linspace(1.480, 1.330, 10); k = np.linspace(0, 1, 10)
    for m in (0, math.pi): plate(1.22 - .06 * k, z, .016 + .020 * np.sin(np.pi * np.clip(.2 + .6 * k, 0, 1)), p.M1, mid=m, keel=.018, drop=.024, cols=33)
    for i in range(5):                                              # rings of shell down the belly and the back, light between them
        a = 1.352 - .054 * i
        for m, hf in ((0, 1.18 - .05 * i), (math.pi, 1.22 - .04 * i)): plate(np.full(7, hf), np.linspace(a, a - .070, 7), .024 - .002 * i + .010 * np.linspace(0, 1, 7), p.M2 if i % 2 == 0 else p.M1, mid=m, keel=.008, drop=.016, cols=25, narrow=True)
        if i < 4: s = np.linspace(-.55 + .05 * i, .55 - .05 * i, 23); C = np.concatenate([skin(np.array([[x]]), np.array([a - .052 - .016 * math.cos(x * 1.4)]), .0335 - .002 * i, False)[0] for x in s]); n = nr(s); C += n * (.008 * np.maximum(1 - np.abs(s) / 1.1, 0) ** 1.6)[:, None]; tube(C, .0052 * np.sin(np.linspace(.12, np.pi - .12, 23)) ** .5, p.S5, "seam", 6, 6)
    for i in range(6): b = on_body(np.pi, 1.455 - .058 * i, .052 - .003 * i); k = np.linspace(0, 1, 9)[:, None]; tusk(b + np.array([0, .050 - .003 * i, .016]) * k - np.array([0, 0, .030]) * k ** 2, .0170, p.S2, p.S1, 9, .75)
    c = on_body(0, 1.420, .056); lathe([(.034, -.010), (.036, 0), (.028, .008), (.022, .006), (0, .008)], p.S1, c, (0, -1, .1), 8); lathe([(.021, .006), (.015, .014), (0, .018)], p.S5, c, (0, -1, .1), 14, "stone")
    for sd in (1, -1): claw(c + np.array([sd * .034, .002, -.004]), (sd * 1.0, .12, .10), (0, -1, 0), .115, .030, glow=False, teeth=4)
    # saffron: a wide sash, wound; a skirt of strips and a tail cloth behind
    for m in (.55, -.55, 1.20, -1.20, 1.90, -1.90, 2.60, -2.60): panel(m, .40, 1.085, .600 - .05 * (abs(m) > 2), .012, p.S4, .036, .012, 7, cols=13, notch=.012, hem=p.S1)
    panel(0, .32, 1.085, .560, .030, p.S4, .036, .005, 3, hem=p.S1, edge=p.S1, cols=13, point=.08)
    for i in range(4):
        a = 1.078 - i * .070
        for m, hf in ((.90, .38), (-.90, .38), (1.68, .40), (-1.68, .40), (2.55, .44), (-2.55, .44)): plate(np.full(6, hf * (1 - .07 * i)), np.linspace(a, a - .088, 6), .026 + .009 * i + .014 * np.linspace(0, 1, 6), p.M2 if i % 2 else p.M1, mid=m, drop=.026, cols=13, hang=True, narrow=True)
    th = np.linspace(-np.pi, np.pi, 73); zz = np.linspace(1.135, 1.050, 8); P = np.stack([skin(th[None], np.array([z]), .036 + .004 * math.sin(math.pi * q), False)[0] for z, q in zip(zz, np.linspace(0, 1, 8))]); P[..., 2] += .007 * np.sin(th * 2 + np.linspace(0, 5, 8)[:, None]); slab(P, .005, p.S4, "sash", np.stack(np.broadcast_arrays(np.linspace(.03, .97, 8)[:, None], .5 + .47 * np.sin(th[None] * 2.5)), -1), np.broadcast_to(nr(th), P.shape)); Q_, n = belt(1.095, .040, .012, p.S3); lathe([(.026, 0), (.026, .006), (.018, .010), (0, .009)], p.S1, Q_[40] + n[40] * .004, n[40], 8)
    z = np.linspace(1.632, 1.470, 9); T = np.broadcast_to(np.linspace(-np.pi, np.pi, 57), (9, 57)); P = skin(T, z, .028, False) + nr(T) * (.014 * np.linspace(1, 0, 9) ** 2)[:, None, None]; slab(P, .006, p.M1, "gorget", None, nr(T)); [tube(P[e], .0060, p.S1, "rim", 7, 10) for e in (0, -1)]
    for sd in (1, -1):                                              # shoulders: rings of shell, and a pincer that reaches up and out
        lames(sd, ((.190, .262, .094, .104, 1.60), (.125, .212, .102, .114, 1.70), (.050, .150, .108, .126, 1.80), (-.075, .085, .074, .136, 1.90)), p.M1, p.M2, rim=.0048)
        for i, t in enumerate((.076, .143, .206)): x = np.linspace(-1.25, 1.25, 25); C = np.array([on_sh(sd, t + .016 * math.cos(a_), a_, .1275 - .0095 * i) for a_ in x]); tube(C, .0046 * np.sin(np.linspace(.15, np.pi - .15, 25)) ** .5, p.S5, "seam", 6, 6)
        b = on_sh(sd, .000, -.10, .118); lathe([(.052, -.010), (.054, .004), (.042, .014), (.030, .016)], p.S1, b, out_sh(sd, -.10, .1), 18); claw(b, unit(out_sh(sd, -.1, .15) + np.array([sd * .30, -.25, .15])), np.array(fw) * [sd, 1, 1] + np.array([0, -.2, 0]), .185, .050)
        for a_ in (-1.1, 1.0): b = on_sh(sd, .010, a_, .120); k = np.linspace(0, 1, 10)[:, None]; tusk(b + out_sh(sd, a_, .1) * .070 * k + Z_ * .030 * k ** 2, .0165, p.S2, p.S1, 10)
    end()
elif which == "hands":
    for i, (t0, t1, o) in enumerate(((.098, .028, .005), (.150, .080, .009), (.200, .132, .013), (.248, .184, .017))): wrap(arm_ax(t0, t1), S.OUT, S.SIDE, 0, 1.95 - .05 * i, o, p.M1 if i % 2 else p.M2, belly=.004, drop=.012, keel=.005)
    for t in (.092, .144, .196): c = S.W + S.UP * t; x = np.linspace(-1.1, 1.1, 17); C = np.array([np.array(c - S.UP * .010 * math.cos(a) + (S.OUT * math.cos(a) + S.SIDE * math.sin(a)) * ((reach(c, S.OUT * math.cos(a) + S.SIDE * math.sin(a)) or .05) + .017)) for a in x]); tube(C, .0040 * np.sin(np.linspace(.15, np.pi - .15, 17)) ** .5, p.S5, "seam", 6, 6)
    for i in range(3): c = S.W + S.UP * (.085 + .055 * i); b = np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .018)); k = np.linspace(0, 1, 9)[:, None]; tusk(b + np.array(S.OUT) * .040 * k + np.array(S.UP) * .040 * k ** 1.5, .0110, p.S2, p.S1, 9)
    hand_lames(4, p.M2, .024); end()
elif which == "feet":
    wrap(shin_ax(.385, .130), S.Y, S.X, math.pi, 1.45, .011, p.M1, 12, 21, belly=.004)
    for i in range(5): z = .445 - .066 * i; wrap(shin_ax(z, z - .086), S.Y, S.X, 0, 1.70, .024 - .003 * i, p.M2 if i % 2 else p.M1, 6, 25, belly=.004, drop=.018, keel=.010)
    for i in range(4): z = .372 - .066 * i; x = np.linspace(-.9, .9, 17); C = []; [C.append(np.array(Vector((-.153, .062, z - .014 * math.cos(a))) + (S.Y * math.cos(a) + S.X * math.sin(a)) * ((reach(Vector((-.153, .062, z)), S.Y * math.cos(a) + S.X * math.sin(a)) or .06) + .034 - .003 * i))) for a in x]; tube(np.array(C), .0042 * np.sin(np.linspace(.15, np.pi - .15, 17)) ** .5, p.S5, "seam", 6, 6)
    for sg in (.55, -.55): c = Vector((-.153, .062, .425)); d = S.Y * math.cos(sg) + S.X * math.sin(sg); b = np.array(c + d * ((reach(c, d) or .06) + .012)); k = np.linspace(0, 1, 9)[:, None]; tusk(b + np.array(d) * .040 * k + Z_ * .055 * k ** 1.4, .0130, p.S2, p.S1, 9)
    for i in range(5): y0, y1 = .010 - .040 * i, -.046 - .037 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, (1.45, 1.5, 1.5, 1.45, 1.35)[i], .004 + .0016 * (4 - i), p.M1 if i % 2 else p.M2, 5, 17, belly=.002, rimr=.0028, thick=.004)
    end()
elif which == "legs":
    for i, (k0, k1) in enumerate(((.80, .56), (.62, .38), (.44, .20))): wrap(thigh_ax(k0, k1), S.F, S.S, .35, 1.35, .018 - .004 * i, p.M2 if i % 2 else p.M1, 7, 23, drop=.016, keel=.006)
    for k0, k1, o, w in ((.22, .02, .010, 1.25), (-.02, -.17, .010, 1.15)): wrap(thigh_ax(k0, k1), S.F, S.S, .10, w, o, p.M2, 6, 19, drop=.004)
    coil(thigh_ax(0, 1), S.F, S.S, -2.6, -2.6 + TAU * 2.2, -.20, -.42, .0210, .004, p.S4, 140, .0032, .0022)
    r0 = knee(p.M1); b = np.array(S.KNEE + S.F * (r0 + .012)); k = np.linspace(0, 1, 9)[:, None]; tusk(b + np.array(S.F) * .045 * k + np.array(S.D) * .030 * k ** 2, .0170, p.S2, p.S1, 10); [tube(b + np.array(S.S) * sg * np.linspace(.020, .046, 7)[:, None] - np.array(S.F) * (.016 * np.linspace(0, 1, 7) ** 2)[:, None] - np.array(S.F) * .004, .0050 * np.sin(np.linspace(.3, 2.9, 7)), p.S5, "seam", 6, 6) for sg in (1, -1)]
    end()
elif which == "stinger":
    # a great sword: a long sting of dark shell, both edges sharp, light down its middle, the tail wound as its guard
    k = np.linspace(0, 1, 60); z = .215 + 1.235 * k; w = np.interp(k, [0, .04, .10, .22, .45, .68, .84, .94, 1], [.036, .066, .060, .056, .070, .090, .072, .034, .001]); sw = .020 * np.sin(k * np.pi * 1.0) - .055 * k ** 3; blade(sw - w, sw + w, z, p.M2, thick=.0110, bevel=.42, both=True, tip=.80)
    for sg in (1, -1):
        i = np.arange(3, 50); loft(np.stack([np.full(47, sg * .0100), sw[i], z[i]], -1), Y_, X_, w[i] * np.interp(k[i], [0, .7, 1], [.36, .26, .10]), .0055, p.M1, "ridge", 1.4, 10, .8)
        for j in range(6): a0 = 6 + j * 7; i = np.arange(a0, a0 + 6); tube(np.stack([np.full(6, sg * .0160), sw[i], z[i]], -1), .0066 * np.sin(np.linspace(.5, np.pi - .5, 6)), p.S5, "seam", 7, 6)
    for j in range(5):                                              # barbs on both edges near the hilt
        for e in (1, -1): i = 8 + j * 6; q = np.linspace(0, 1, 9)[:, None]; b = np.array([0, sw[i] + e * w[i] * .85, z[i]]); tusk(b + np.array([0, e, .35]) * .038 * q + Z_ * .022 * q ** 2, .0125, p.S2, None, 9, .55, side=X_)
    grip(-.235, .125, .0165, p.S3, flat=1.25, turns=22); lathe([(.0165, .125), (.030, .134), (.034, .150), (.030, .185), (.034, .205), (.022, .222)], p.S1, seg=18)
    for e in (1, -1): claw(np.array([0, e * .022, .168]), (0, e, .22), (1, 0, 0), .165, .032, teeth=4)
    tail([(0, 0, -.235), (0, .004, -.290), (0, .020, -.345)], 3, .024, .018, sting=.065, hook=(0, 1, .1)); end(views=EDGE_V, target=(0, 0, .55), dist=4.2)
elif which == "claw":
    # a one-hand blade: a pincer's long finger, hooked forward, with a short second finger
    k = np.linspace(0, 1, 48); ang = np.interp(k, [0, .30, .70, 1], [-.16, -.05, .22, .62]); st = .640 / 47; y_ = -np.cumsum(np.sin(ang)) * st; z = .090 + np.cumsum(np.cos(ang)) * st; C = np.stack([0 * k, y_, z], -1); T = unit(np.gradient(C, axis=0)); E_ = np.cross(T, X_); E_ *= np.sign(-E_[:, 1:2] + 1e-9); hw = np.interp(k, [0, .06, .25, .5, .75, .92, 1], [.020, .030, .036, .044, .036, .016, .0006]); q = np.array([0, .16, .42, .80, 1]); t_ = .0085 * np.array([.05, .5, 1, 1, .8]); tp = np.interp(k, [0, .85, 1], [1, .85, .15])
    for x in (1, -1):
        grid(np.stack([C + E_ * (hw * (1 - 2 * a))[:, None] + X_ * (x * b * tp)[:, None] for a, b in zip(q, t_)]), np.stack([np.stack([np.array(put(p.M2, .01 + .98 * a, .02 + .96 * v)) for v in k]) for a in q]), "blade", x > 0); i = np.arange(3, 40); tube(C[i] - E_[i] * (hw[i] * .30)[:, None] + X_ * (x * .0080), .0036, p.S5, "seam", 6, 6)
        i = np.arange(0, 42); tube(C[i] - E_[i] * (hw[i] * .86)[:, None] + X_ * (x * .0050), .0052 * np.interp(np.linspace(0, 1, 42), [0, .8, 1], [1, .8, .2]), p.M1, "spine", 7, 7)
    grid(np.stack([C - E_ * hw[:, None] + X_ * (x * t_[-1] * tp)[:, None] for x in (1, -1)]), np.stack([np.stack([np.array(put(p.M2, .97, .02 + .96 * v)) for v in k])] * 2), "blade", True)
    for j in range(5): i = 13 + 5 * j; q = np.linspace(0, 1, 8)[:, None]; tusk(C[i] - E_[i] * hw[i] * .9 + (-E_[i] + T[i] * .5) * .030 * (1 - .10 * j) * q, .0100, p.S2, None, 8, .6, side=X_)
    q = np.linspace(0, 1, 22); F_ = np.stack([0 * q, -.030 - .085 * np.sin(q * 2.2) + .020 * q, .085 + .235 * q], -1); tusk(F_, .0200, p.M1, p.S1, 12, .5, .6, side=X_); [tusk(F_[j] + np.array([0, .8, .4]) * np.linspace(.004, .026, 6)[:, None], .0062, p.S2, None, 7, .7, side=X_) for j in (6, 10, 14)]     # the second finger
    grip(-.075, .060, .0150, p.S3, flat=1.25, turns=10); lathe([(.015, .058), (.028, .064), (.034, .078), (.030, .094), (.018, .102)], p.S1, seg=18); tail([(0, 0, -.075), (0, .004, -.105), (0, .014, -.135)], 2, .021, .017, sting=.050, hook=(0, 1, .1)); end(views=EDGE_V, target=(0, 0, .28), dist=2.5)
