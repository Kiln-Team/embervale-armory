"""Blender (headless): the Amberback Bulwark, a stag beetle: hammered copper, branching jaws over the brow, wing cases for shoulders, light held in
amber, indigo cloth: make.py -- helm|chest|hands|feet|legs. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def path(K_, n):
    """a smooth line through the points K_"""
    K_ = np.asarray(K_, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K_, axis=0), axis=1))]; x = np.linspace(0, t[-1], n * 4); C = np.stack([np.interp(x, t, K_[:, a]) for a in range(3)], -1); f = np.ones(2 * (n // 2) + 1); f /= f.sum(); m = len(f) // 2
    E_ = np.concatenate([2 * C[0] - C[m:0:-1], C, 2 * C[-1] - C[-2:-m - 2:-1]]); C = np.stack([np.convolve(E_[:, a], f, "valid") for a in range(3)], -1); return C[np.linspace(0, len(C) - 1, n).astype(int)]


def case(c, along, n, L, W, H, place, ribs=3, rimr=.0058, hook=.0):
    """a wing case: a long dome from c along `along`, n = up out of its back, narrow at the end, ribs down its length"""
    t = unit(np.asarray(along, float)); n = np.asarray(n, float); n = unit(n - t * n.dot(t)); s = np.cross(t, n); v = np.linspace(0, 1, 25)[:, None]; u = np.linspace(-1, 1, 27)[None]; w = np.sin(np.pi * np.clip(.16 + .80 * v ** .82, 0, 1)) ** .62; h = H * np.sin(np.pi * np.clip(.20 + .68 * v, 0, 1)) ** .8
    at_ = lambda u, v, w, h, o=0.0: np.asarray(c, float) + t * (L * v)[..., None] + s * (W * w * u)[..., None] + n * ((h + o) * np.sqrt(np.clip(1 - (u * .97) ** 2, 0, 1)) - hook * v ** 3)[..., None]
    v2, u2 = np.broadcast_arrays(v, u); w2, h2 = np.broadcast_to(w, v2.shape), np.broadcast_to(h, v2.shape); P = at_(u2, v2, w2, h2); N = np.broadcast_to(n, P.shape) * .6 + s * u2[..., None] * .8; slab(P, .007, place, "case", np.stack([.5 + .47 * u2, .97 - .94 * v2], -1), N); tube(hoop(P), rimr, p.S1, "rim", 7, 8)
    for x in np.linspace(-.62, .62, ribs): i = slice(2, 23); q = v[i, 0]; tube(at_(x + 0 * q, q, w[i, 0], h[i, 0], .002), .0048 * np.sin(np.linspace(.25, np.pi - .2, 21)) ** .5, place, "rib", 6, 8)
    return P


def amber(c, n, r, up=Z_, claws=4, fly=False):
    """a lump of amber in a copper ring with claws"""
    n = unit(np.asarray(n, float)); e = unit(np.asarray(up, float) - n * n.dot(up)); s = np.cross(e, n); lathe([(r * 1.10, -.30 * r), (r * 1.30, -.10 * r), (r * 1.26, .16 * r), (r * 1.02, .22 * r)], p.S1, c, n, 28); lathe([(r * 1.02, .06 * r), (r * .94, .34 * r), (r * .66, .58 * r), (r * .30, .70 * r), (0, .73 * r)], p.S5, c, n, 24, "amber")
    for i in range(claws): a = TAU * (i + .5) / claws; o = e * math.cos(a) + s * math.sin(a); k = np.linspace(0, 1, 8)[:, None]; tusk(c + o * r * (1.18 - .52 * k ** 1.3) + n * r * (.10 + .62 * np.sin(k * 1.7)), r * .13, p.S1, None, 7)
    if fly:                                                         # something small sleeps in it
        z = lambda x, y: c + e * r * y + s * r * x + n * r * (.755 - .52 * (x * x + y * y)); q = np.linspace(-.34, .30, 11); tube(np.array([z(0, y) for y in q]), r * .085 * np.sin(np.linspace(.35, np.pi - .15, 11)), p.S3, "fly", 7, 8)
        for sg in (1, -1): [tube(np.array([z(sg * .05, y), z(sg * .24, y + b), z(sg * .40, y + 2.4 * b)]), r * .018, p.S3, "leg", 5, 5) for y, b in ((.14, .08), (.0, -.02), (-.12, -.09))]


if which == "helm":
    dark_inside(p.S3)
    skull(lambda a: np.where(np.abs(a) < 1.15, 1.802 - .010 * np.exp(-(a / .25) ** 2), 1.802 - .160 * sm(np.abs(a), 1.15, 1.8)), .012, p.M1, keel=.006)
    for sd in (1, -1):
        # the skull's cap: two polished halves with a seam between them
        a = np.linspace(.03, 1.50, 21); k = np.linspace(0, 1, 15)[:, None]; P = head(sd * a[None], 1.822 + .070 * k * np.cos(a[None] * .55), .022 + .004 * np.sin(np.pi * k), .010); slab(P, .0055, p.M2, "cap", part_uv(15, 21, .3, .4), hn(P)); tube(hoop(P), .0042, p.S1, "rim", 6, 8)
        a = np.linspace(.05, 1.42, 25); k = np.linspace(0, 1, 13)[:, None]; hi = 1.752 + .026 * (a / 1.42) ** 1.5; lo = 1.588 + .064 * (a / 1.42) ** 1.5; P = head(sd * a[None], hi[None] * (1 - k) + lo[None] * k, .014 + .012 * np.sin(np.pi * k), .032); slab(P, .006, p.M1, "cheek", part_uv(13, 25, .2, .4), hn(P)); tube(hoop(P), .0046, p.S1, "rim", 6, 8)
        for i in range(3): a_ = .28 + .20 * i; k = np.linspace(0, 1, 7); tube(head(sd * (a_ + .06 * k), 1.690 - .046 * k, .030, .030), .0052 * np.sin(np.linspace(.3, 2.9, 7)) ** .6, p.S3, "breath", 6, 6)
        # eyes: faceted lumps of amber at the temples
        c = head(np.array(sd * 1.02), np.array(1.788), .020); o = unit([sd * .95, -.62, .10]); lathe([(.034, -.012), (.037, .000), (.031, .008)], p.S1, c, o, 22); lathe([(.031, .002), (.027, .015), (.016, .024), (0, .027)], p.S5, c, o, 16, "eye")
        # the jaws of a stag beetle: out, forward and up, then in, with two tines on the inner side
        b = head(np.array(sd * .52), np.array(1.846), .010); C = path(b + np.array([[0, 0, 0], [sd * .060, -.085, .045], [sd * .118, -.150, .140], [sd * .128, -.165, .245], [sd * .070, -.180, .340], [sd * .008, -.190, .378]]), 30); tusk(C, .0330, p.S2, p.S1, 14, .78, .42, side=(0, 1, 0))
        for j, L in ((12, .085), (19, .060)): k = np.linspace(0, 1, 10)[:, None]; tusk(C[j] + np.array([-sd * .95, -.05, .40]) * L * k + Z_ * L * .5 * k ** 2, .0170 if j < 15 else .0135, p.S2, None, 9, .8)
        k = np.linspace(0, 1, 7)[:, None]; C2 = path(head(np.array(sd * .86), np.array(1.835), .018) + np.array([[0, 0, 0], [sd * .070, -.050, .010], [sd * .125, -.120, .000], [sd * .165, -.165, .030]]), 16); tube(C2, .0048, p.S3, "feeler", 7, 8)      # feelers with fans of plates at the end
        for i in range(4): e = C2[-1 - i]; tusk(e + np.array([sd * .045, -.012, .040 - .012 * i]) * k, .0085, p.S5 if i == 0 else p.S2, None, 7, .5)
    amber(head(np.array(0.), np.array(1.852), .026, .012), (0, -1, .45), .026)
    a = np.linspace(-1.15, 1.15, 37); tube(head(a, 1.806 - .012 * np.exp(-(a / .25) ** 2), .018, .014), .0085 * (1 - .4 * np.abs(a) / 1.15), p.S1, "brow", 8, 8)
    for i in range(4): a = np.linspace(np.pi - 1.55 + .05 * i, np.pi + 1.55 - .05 * i, 35); r = np.linspace(0, 1, 6)[:, None]; P = head(a[None], 1.695 - i * .036 - .054 * r + 0 * a[None], .016 + .008 * i + .016 * r); slab(P, .0055, p.M1, "nape", part_uv(6, 35, .3, .36), hn(P)); tube(hoop(P), .0040, p.S1, "rim", 5, 8)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, -.04, 1.86), dist=2.4)
elif which == "chest":
    z = np.linspace(1.470, 1.150, 20); k = np.linspace(0, 1, 20)
    for m in (0, math.pi): plate(1.26 - .14 * np.sin(np.pi * k), z, .016 + .044 * np.sin(np.pi * np.clip(.12 + .78 * k, 0, 1)), p.M1, mid=m, keel=.010, drop=.020, cols=33)
    # the breast shield: one broad polished plate from shoulder to shoulder, the amber under it
    for m, w_ in ((0, 1.22), (math.pi, 1.15)): k = np.linspace(0, 1, 9); plate(w_ - .22 * k ** 2, np.linspace(1.505, 1.392, 9), (.026 if m else .046) + (.010 if m else .024) * np.sin(np.pi * np.clip(.15 + .7 * k, 0, 1)), p.M2, mid=m, keel=.012, drop=.026, cols=33, rim=.0062)
    c = on_body(0, 1.318, .072); amber(c, (0, -1, .08), .068, claws=6, fly=True)
    for sd in (1, -1):                                              # ribs like the seams of a wing case, down the belly
        for i in range(3): q = np.linspace(0, 1, 15); C = np.array([on_body(sd * (.36 + .22 * i + .06 * math.sin(math.pi * t)), 1.370 - .195 * t, .040 + .026 * math.sin(math.pi * (.15 + .7 * t))) for t in q]); tube(C, .0060 * np.sin(np.linspace(.3, np.pi - .2, 15)) ** .6, p.S1, "seam", 7, 8)
    for i in range(3): a = 1.190 - i * .044; [plate(np.full(8, 1.44), np.linspace(a, a - .062, 8), .016 + .005 * i + .010 * np.linspace(0, 1, 8), p.M1, mid=m, drop=.014, narrow=True) for m in (0, math.pi)]
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.085, .960, .004, p.S4, .004, .003, 9)
    soft_panel(0, .42, 1.085, .440, .024, p.S4, .050, .010, 4, pin=6, point=.09, grow=0, cols=11, turn=True)
    for sd in (1, -1): soft_panel(sd * 1.12, .70, 1.085, .500, .020, p.S4, .062, .018, 5, pin=7, grow=0, cols=13, turn=True); soft_panel(sd * 2.48, .66, 1.085, .450, .020, p.S4, .062, .016, 5, pin=6, grow=0, cols=13, free=.12, turn=True)
    for i in range(3):
        a = 1.074 - i * .072
        for m, hf in ((.94, .46), (-.94, .46), (1.86, .43), (-1.86, .43)): plate(np.full(6, hf * (1 - .08 * i)), np.linspace(a, a - .092, 6), .034 + .013 * i + .018 * np.linspace(0, 1, 6), p.M2 if i == 2 else p.M1, mid=m, drop=.030, cols=15, hang=True, narrow=True)
    for x, L in ((.28, .120), (-.24, .175), (-.40, .115)):           # drops of amber on cords
        n_ = nr(np.array(x))
        def drop(P, n_=n_): e = P[-1]; q = unit(P[-1] - P[0]); tube(np.linspace(P[0], e, 13), .0034, p.S3, "cord", 5, 12); lathe([(0, -.008), (.012, -.002), (.013, .006), (0, .010)], p.S1, e, q, 12); lathe([(.007, .006), (.0165, .024), (.0200, .040), (.0150, .056), (0, .064)], p.S5, e, q, 14, "drop")
        soft.swing(on_body(x, 1.070, .068), -Z_ + n_ * .14, L, 4, drop)
    z = np.linspace(1.630, 1.480, 9); T = np.broadcast_to(np.linspace(-np.pi, np.pi, 57), (9, 57)); P = skin(T, z, .030, False) + nr(T) * (.018 * np.linspace(1, 0, 9) ** 2)[:, None, None]; slab(P, .007, p.M1, "gorget", None, nr(T)); [tube(P[e], .0068, p.S1, "rim", 8, 10) for e in (0, -1)]
    for sd in (1, -1):
        lames(sd, ((.225, .320, .106, .120, 1.70), (.150, .260, .118, .136, 1.80), (.060, .195, .126, .148, 1.90), (-.085, .120, .088, .152, 1.95)), p.M1, rim=.0058)
        # a pair of wing cases over each shoulder, the upper one half open
        t_ = unit(np.array(d1) * [sd, 1, 1]); up = out_sh(sd, 0, 0)
        case(on_sh(sd, -.085, .08, .108), t_ * .985 + unit(up) * .10, up, .360, .150, .092, p.M2, 3, .0068, .030); case(on_sh(sd, -.080, .05, .176), t_ * .87 + unit(up) * .46, up, .300, .108, .052, p.M2, 2, .0060)
        b = on_sh(sd, -.072, .0, .205); amber(b, unit(unit(up) + np.array([0, -.75, 0])), .026)
    P, n = belt(1.085, .038, .022, p.S3); c = P[40] + n[40] * .006; amber(c, n[40], .026)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.16), dist=3.3)
elif which == "hands":
    for i, (t0, t1, o) in enumerate(((.105, .030, .010), (.165, .080, .018))): wrap(arm_ax(t0, t1), S.OUT, S.SIDE, 0, 2.05, o, p.M1, belly=.004, drop=.010, keel=.004)
    wrap(arm_ax(.268, .125), S.OUT, S.SIDE, 0, 2.15, .028, p.M2, 9, 29, belly=.012, drop=.016, rimr=.0062)
    c = S.W + S.UP * .200; amber(np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .040)), np.array(S.OUT), .024, np.array(S.UP))
    for s in (-.75, .75): d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); c = S.W + S.UP * .215; b = np.array(c + d * ((reach(c, d) or .05) + .028)); q = np.linspace(0, 1, 12)[:, None]; tusk(b + np.array(S.UP) * .105 * q + np.array(d) * (.020 * q + .055 * q ** 2), .0165, p.S2, p.S1, 10, .8)
    hand_lames(4, p.M1, .024); end()
elif which == "feet":
    wrap(shin_ax(.395, .130), S.Y, S.X, math.pi, 1.50, .012, p.M1, 12, 21, belly=.004); wrap(shin_ax(.440, .110), S.Y, S.X, 0, 1.80, .020, p.M1, 14, 29, belly=.012, drop=.018, keel=.010, rimr=.0050); wrap(shin_ax(.478, .350), S.Y, S.X, 0, 2.05, .038, p.M2, 8, 29, belly=.010, drop=.026, rimr=.0062)
    for sd in (-1, 1):                                              # a beetle's shin: spurs on both sides
        for z in (.325, .250, .175): c = Vector((-.153, .062, z)); d = S.Y * .35 + S.X * sd; d.normalize(); b = np.array(c + d * ((reach(c, d) or .06) + .026)); k = np.linspace(0, 1, 9)[:, None]; tusk(b + np.array(d) * .042 * k - Z_ * .030 * k ** 1.6, .0135, p.S2, p.S1, 9)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .013, p.M1, 9, 27, belly=.006, rimr=.0046)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .010 + .0045 * (3 - i), p.M1, 6, 21, belly=.004, rimr=.0042, thick=.006)
    lathe([(.050, -.016), (.050, .000), (.045, .014), (.031, .025), (.013, .030), (0, .0305)], p.M2, (-.179, -.172, .042), (-.10, -1, -.10), 18)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.15, .010, p.M1, 6, 19, drop=.004)
    r0 = knee(p.M2); amber(np.array(S.KNEE + S.F * (r0 + .020)), np.array(S.F), .017, -np.array(S.D)); end()
