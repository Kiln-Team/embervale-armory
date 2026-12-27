"""Blender (headless): the Bonepicker, a vulture: a mantle of soot and rust feathers, a bronze beak over the brow, bone talons with embers in their
roots: make.py -- helm|chest|hands|feet|legs|glaive|khopesh. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "helm":
    dark_inside(p.S3); skull(lambda a: 1.800 - .125 * sm(np.abs(a), .75, 1.55), .012, p.M1, keel=.012)
    # the beak: from the crown forward and down over the nose, hooked
    q = np.linspace(0, 1, 26); y = -.050 - .232 * np.sin(q * 1.75) ** .9 + .030 * q ** 5; z = 1.868 + .012 * np.sin(q * 3) - .205 * q ** 2.6; C = np.stack([0 * q, y, z], -1); T = unit(np.gradient(C, axis=0)); up_ = unit(np.cross(T, -X_)); up_ *= np.sign(up_[:3].sum(0) @ np.array([0, -.3, 1.0])); w = .078 * (1 - q) ** .62 + .0020; h = .036 * (1 - q) ** .55 + .003; loft(C - up_ * h[:, None] * .5, X_, up_, w, h, p.M1, "beak", .9, 20, .95)
    tube(C + up_ * h[:, None] * .52, .0062 * (1 - .6 * q), p.S1, "rim", 7, 8)
    for sd in (1, -1):
        i = np.arange(2, 25); tube(C[i] + X_ * (sd * w[i] * .99)[:, None] - up_[i] * (h[i] * .55)[:, None], .0042 * (1 - .5 * q[i]), p.S1, "rim", 6, 8); j = 13; tube(C[j] + np.array([sd * w[j] * .93, 0, 0]) + up_[j] * h[j] * (-.15) + T[j] * np.linspace(-.016, .016, 7)[:, None], .0042 * np.sin(np.linspace(.3, 2.84, 7)), p.S3, "nostril", 6, 8)
        e = np.array([sd * .066, -.208, 1.856]); d = unit([sd * .80, -.50, .25]); lathe([(.0205, -.004), (.0225, .003), (.0175, .008), (.0150, .006), (0, .006)], p.S1, e, d, 20); lathe([(.0148, .005), (.0100, .011), (0, .0135)], p.S5, e, d, 16, "eye")
        a = np.linspace(.30, 1.62, 21); k = np.linspace(0, 1, 11)[:, None]; hi = 1.726 + .046 * sm(a, .6, 1.4); lo = 1.612 + .022 * np.sin(a * 2); P = head(sd * a[None], hi[None] * (1 - k) + lo[None] * k, .010 + .004 * k, .020); slab(P, .0055, p.M1, "plate", part_uv(11, 21, .2, .36), hn(P)); tube(hoop(P), .0040, p.S1, "rim", 6, 8)      # cheek plates; the mouth stays open and dark
    n_ = 0
    for row in range(8):                                            # feathers: a crest that lies back over the crown, longer to the nape
        k = row / 7; m = 7 + 2 * (row % 2)
        for a in np.linspace(-1, 1, m):
            n_ += 1; el = 1.15 + 1.75 * (1 - k); wide = .62 + .50 * (1 - k); x = a * wide; b = np.array([.122 * math.sin(x) * (.72 + .28 * (1 - k)), -.150 * math.cos(el) * math.cos(x * .6), ZC + (TOP + .012) * math.sin(el) * math.cos(x * .75) if el < np.pi else ZC]); n = unit(b - [0, 0, ZC - .02]); d = unit(np.array([.30 * a, 1.0, -.30 - .5 * (1 - k)]) - n * .2)
            feather(b + n * .008, d, n + [0, 0, .3], .095 + .060 * (1 - k) + .025 * rng.random(), .0165, p.M2 if row < 5 else p.S4, n_, .10, .05 * a, .20 + .26 * k)
    for row in range(4):                                            # a ruff round the neck
        m = 25; 
        for i in range(m):
            a = np.pi + (i + .5 * (row % 2) - m / 2) * 2 * 2.25 / m; n = np.array([math.sin(a), -math.cos(a), 0]); b = np.array([0, .012, 1.565 + .032 * row]) + n * np.array([.112, .124, 1]) * (1.10 - .035 * row); feather(b, np.array([0, 0, -1.0]) + n * .62, n + [0, 0, .5], .088, .0150, p.M2 if row < 2 else p.S4, 900 + 40 * row + i, .10, 0, .05)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))])
elif which == "chest":
    inv = S.shirt.matrix_world.inverted()                            # bare upper arms are the game's skin: the sleeves shrink away under the mantle and the bracers cover the rest
    seed = [0]
    def row(m0, m1, z, off, ln, wd, cnt, place, lean=0.0, out_=.30):
        for a in np.linspace(m0, m1, cnt): seed[0] += 1; a = a + rng.normal(0, .012); b = on_body(a, z + rng.normal(0, .004), off); n = nr(np.array(a)); feather(b, np.array([0, 0, -1.0]) + n * out_ + np.array([math.cos(a), math.sin(a), 0]) * lean, n + [0, 0, .35], ln * rng.uniform(.9, 1.1), wd, place, seed[0], .10, 0, .03)
    # hide cuirass with bone ribs laced over it
    z = np.linspace(1.360, 1.120, 14); k = np.linspace(0, 1, 14); plate(1.30, z, .014 + .010 * np.sin(np.pi * k), p.S3, cols=25, drop=.02); plate(1.30, z, .014 + .010 * np.sin(np.pi * k), p.S3, mid=math.pi, cols=25, drop=.02)
    for i in range(5):
        for sd in (1, -1): q = np.linspace(0, 1, 22); a = sd * (.05 + 1.30 * q); zz = 1.340 - .044 * i + .030 * q ** 1.6; C = np.concatenate([skin(np.array([[x]]), np.array([y]), .034, False)[0] for x, y in zip(a, zz)]); tusk(C, .0110, p.S2, p.S1, 9, .8, .4, side=(0, 0, 1))
    # the skirt: long feathers in three rows, rags under them
    zs = np.linspace(1.075, .620, 22); k = np.linspace(0, 1, 22)[:, None]
    for m, hf in ((.78, .66), (-.78, .66), (2.36, .78), (-2.36, .78)): s = np.linspace(-1, 1, 21); T = np.broadcast_to(m + hf * s[None], (22, 21)); P = skin(T, zs, .008); n = nr(T); P = P + n * (k ** 1.1 * (.020 + .010 * np.sin(T * 9)))[..., None]; P[..., 2] += k * (.030 * np.sin(s * 9 + m) + .02 * s ** 2); slab(P, .0035, p.S4, "rag", None, n)
    for r_, (z, off, ln, wd, cnt) in enumerate(((1.030, .030, .330, .029, 24), (1.055, .036, .240, .027, 26), (1.075, .042, .150, .025, 26))): row(.42, 2 * np.pi - .42, z, off, ln, wd, cnt, p.M1 if r_ < 2 else p.M2, 0, .16)
    # the mantle: rows of feathers from the shoulders' point in to the neck
    for sd in (1, -1):
        for i, t in enumerate(np.linspace(.205, -.115, 9)):
            c = 12 - (i > 6)
            for a in np.linspace(-1.75, 1.75, c) + .06 * (i % 2):
                seed[0] += 1; r = .088 + .016 * math.exp(-((t - .02) / .07) ** 2); b = on_sh(sd, t, a, r); n = out_sh(sd, a, .10); d = np.array(d1) * [sd, 1, 1]; feather(b, d + n * .20 + np.array([0, 0, -.25]), n, (.185 - .010 * i) * rng.uniform(.92, 1.1), .0235, p.M1 if i < 5 else p.M2, seed[0], .16, 0, .07)
    for r_, (z, off, ln, cnt) in enumerate(((1.390, .020, .150, 27), (1.425, .024, .140, 27), (1.462, .026, .125, 26), (1.495, .024, .105, 24), (1.525, .020, .085, 22))): row(-np.pi, np.pi * (1 - 2 / cnt), z, off, ln, .0225, cnt, p.M1 if r_ < 2 else p.M2, 0, .34)
    # a collar of leather with talons hung on it, embers at their roots
    th = np.linspace(-np.pi, np.pi, 61); z = np.linspace(1.605, 1.520, 6); P = skin(np.broadcast_to(th, (6, 61)), z, .012, False); slab(P, .005, p.S3, "collar", None, np.broadcast_to(nr(th), P.shape)); tube(P[0], .0048, p.S1, "rim", 7, 9)
    for i, a in enumerate(np.linspace(-.95, .95, 7)):
        b = on_body(a, 1.462 - .040 * math.cos(a * 1.3), .062); n = nr(np.array(a)); L = .100 - .022 * abs(i - 3); q = np.linspace(0, 1, 14)[:, None]; tusk(b - Z_ * L * q + n * (.020 * np.sin(q * 2.6)), .0140, p.S2, p.S1, 10, .8); lathe([(0, -.012), (.0110, -.008), (.0120, 0), (.0070, .010), (0, .013)], p.S5, b + Z_ * .010, seg=10, part="ember")
    P = np.concatenate([on_body(a, 1.476 - .040 * math.cos(a * 1.3), .060)[None] for a in np.linspace(-1.5, 1.5, 41)]); tube(P, .0050, p.S3, "cord", 6, 9)
    belt(1.100, .040, .017, p.S3); P, n = belt(1.066, .046, .017, p.S3); c = P[40] + n[40] * .006; lathe([(.030, 0), (.030, .006), (.022, .010), (0, .010)], p.S1, c, n[40], 8)
    for sd in (1, -1): q = np.linspace(0, 1, 14); tusk(c + n[40] * .010 + np.stack([sd * (.006 + .046 * np.sin(q * 2.0)), -.004 * q, .030 - .066 * q], -1), .0110, p.S2, None, 9, .8)
    end()
elif which == "hands":
    for k0 in (.020, .205): P, dd = coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .010, .006, p.S3)
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -2.8, -2.8 + TAU * 3.4, .035, .190, .0170, .004, p.S4, 200, .0032, .0018); wrap(arm_ax(.185, .045), S.OUT, S.SIDE, 0, .95, .013, p.M1, 10, 17, belly=.004, keel=.006, drop=.008)
    for i, t in enumerate((.165, .125, .085)):                      # three talons lie back along the arm, an ember under each
        c = S.W + S.UP * t; b = np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .020)); q = np.linspace(0, 1, 16)[:, None]; tusk(b + np.array(S.OUT) * (.058 * np.sin(q * 1.5)) + np.array(S.UP) * (.075 * q ** 1.6), .0130, p.S2, p.S1, 10, .8); lathe([(0, -.006), (.0150, 0), (.0110, .010), (0, .012)], p.S5, b - np.array(S.OUT) * .004, S.OUT, 12, "ember")
    n_ = 0
    for a in np.linspace(-1.75, 1.75, 13):                          # feathers stand from the cuff over the elbow
        n_ += 1; d = S.OUT * math.cos(a) + S.SIDE * math.sin(a); c = S.W + S.UP * .185; b = np.array(c + d * ((reach(c, d) or .055) + .008)); feather(b, np.array(S.UP) + np.array(d) * .30, np.array(d), .120 + .03 * math.cos(a), .0175, p.M2, n_, .08, 0, .05)
    hand_lames(2, p.M1, .030); end()
elif which == "feet":
    coil(shin_ax(.455, .115), S.Y, S.X, -2.8, -2.8 + TAU * 5.4, .06, .93, .0240, .004, p.S4, 300, .0032, .0022); wrap(shin_ax(.440, .180), S.Y, S.X, 0, .95, .016, p.M1, 12, 21, belly=.006, drop=.03, keel=.012)
    for z in (.40, .20): coil(shin_ax(z, z - .01), S.Y, S.X, -math.pi, math.pi, 0, 0, .0080, .014, p.S3)
    n_ = 0
    for a in np.linspace(-2.6, 2.6, 17): n_ += 1; d = S.Y * math.cos(a) + S.X * math.sin(a); c = Vector((-.153, .062, .440)); b = np.array(c + d * ((reach(c, d) or .06) + .012 + .018 * (abs(a) < 1.1))); feather(b, np.array([0, 0, -1.0]) + np.array(d) * .32, np.array(d) + Z_ * .3, .105, .0170, p.M2, n_, .1, 0, .05)
    for i in range(3): y0, y1 = .000 - .050 * i, -.052 - .048 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.45, .006 + .002 * (2 - i), p.M1, 5, 17, belly=.002, rimr=.0028, thick=.004)
    for s in (-.034, 0, .034):                                      # talons over the toes
        h = S.half.ray_cast(Vector((-.176 + s, -.150, .15)), Vector((0, 0, -1)), .2)
        if h[0]: b = np.array(h[0]) + [0, 0, .006]; q = np.linspace(0, 1, 14)[:, None]; tusk(b + np.array([s * .25, -.066, 0]) * q + Z_ * (.022 * np.sin(q * 2.9) - .020 * q ** 2), .0135, p.S2, p.S1, 10, .8)
    end()
elif which == "legs":
    for k0 in (.80, .52): coil(thigh_ax(0, 1), S.F, S.S, -math.pi, math.pi, k0, k0, .0120, .010, p.S3)
    n_ = 0
    for r_, k0 in enumerate((.40, .54, .68)):
        for a in np.linspace(-.6, 1.9, 9 - r_ % 2): n_ += 1; d = S.F * math.cos(a) + S.S * math.sin(a); c = S.KNEE + (S.HIP - S.KNEE) * k0; b = np.array(c + d * ((reach(c, d) or .08) + .008 + .002 * r_)); feather(b, -np.array(S.D) + np.array(d) * .16, np.array(d) + Z_ * .3, .130, .0220, p.M2, n_, .08, 0, .03)
    r0 = knee(p.M1, 1.1, .056); b = np.array(S.KNEE + S.F * (r0 + .012)); q = np.linspace(0, 1, 14)[:, None]; tusk(b + np.array(S.F) * .040 * np.sin(q * 1.6) - np.array(S.D) * (.050 * q ** 1.5), .0170, p.S2, p.S1, 10, .8); coil(thigh_ax(0, 1), S.F, S.S, -2.6, -2.6 + TAU * 2.6, -.30, -.12, .0200, .004, p.S4, 150, .0032, .0022); end()
elif which == "glaive":
    shaft(-.36, .86, .0165, p.S2, .006); [grip(a, b, .0205, p.S3, flat=1.15, turns=9, sway=.006) for a, b in ((-.11, .12), (.34, .52))]; lathe([(.017, -.385), (.026, -.372), (.024, -.350), (.018, -.335)], p.S1); q = np.linspace(0, 1, 16)[:, None]; tusk(-Z_ * (.380 + .105 * q) + Y_ * .030 * q ** 2, .0200, p.S4, p.S1, 12)
    k = np.linspace(0, 1, 54); z = .800 + .720 * k; ed = -.046 - .172 * np.sin(np.pi * np.clip(k * .80 + .06, 0, 1)) + .010 * k + .262 * k ** 3.2; bk = .036 - .024 * np.sin(k * 3.0) + .150 * k ** 2.6; ed = np.minimum(ed, bk - .001); blade(ed, bk, np.stack([z, z + .035 * k], -1), p.M1, .0060, .34)
    for i in range(3): kk = .20 + .21 * i; j = int(kk * 53); c = np.array([0, bk[j] - .002, z[j]]); q = np.linspace(0, 1, 14)[:, None]; tusk(c + Y_ * (.085 - .012 * i) * np.sin(q * 1.5) + Z_ * (.060 * q ** 1.7), .0165 - .002 * i, p.S4, p.S1, 10, .55)       # hooks along the back, like the fingers of a wing
    for s in (1, -1): i = np.arange(4, 46); tube(np.stack([0 * i + s * .0066, ed[i] + (bk[i] - ed[i]) * .74, z[i]], -1), .0030 * np.interp(i, [4, 46], [1, .4]), p.S5, "glow", 6, 6)
    lathe([(.019, .700), (.030, .712), (.027, .735), (.034, .770), (.030, .800), (.022, .820)], p.S1); loft(np.stack([0 * np.arange(6), 0 * np.arange(6) - .004, np.linspace(.785, .860, 6)], -1), X_, Y_, .0135, .048 * np.array([.7, 1, 1.05, 1, .9, .6]), p.S1, "socket", 5)
    for i in range(16): a = TAU * i / 16; d = np.array([math.cos(a), math.sin(a), 0]); feather(np.array([0, 0, .715 + .012 * (i % 2)]) + d * .024, -Z_ + d * .22, d, .150 + .05 * rng.random(), .0150, p.M2, i, .12, 0, .04)
    for i in range(4): a = 1.2 + .5 * i; d = np.array([math.cos(a), math.sin(a), 0]); feather(np.array([0, 0, .700]) + d * .024, -Z_ + d * .10, d, .260 - .02 * i, .0180, p.M2, 40 + i, .06, 0, .02)
    end(views=EDGE_V, target=(0, 0, .52), dist=4.2)
else:                                                                # a khopesh: straight from the hand, then a sickle with its edge outside
    s_ = np.linspace(0, 1, 60); y = np.where(s_ < .32, 0, 0) + .0 * s_; z = np.zeros(60); ang = np.interp(s_, [0, .30, .42, .92, 1], [0, 0, .62, -1.05, -1.25]); st = .70 / 59; y = -np.cumsum(np.sin(ang)) * st; z = .085 + np.cumsum(np.cos(ang)) * st; C = np.stack([0 * y, y, z], -1); T = unit(np.gradient(C, axis=0)); E_ = np.cross(T, X_); E_ *= np.sign(-E_[:, 1:2] + 1e-9)
    w = np.interp(s_, [0, .28, .45, .75, .93, 1], [.0135, .0145, .030, .034, .024, .0015]); q = np.array([0, .14, .34, .7, 1]); t_ = .0062 * np.array([.05, .5, 1, 1, .9]); tp = np.interp(s_, [0, .9, 1], [1, .9, .15])
    for x in (1, -1): grid(np.stack([C + E_ * (w * (1 - 2 * a))[:, None] + X_ * (x * b * tp)[:, None] for a, b in zip(q, t_)]), np.stack([np.stack([np.array(put(p.M1, .01 + .98 * a, .02 + .96 * v)) for v in s_]) for a in q]), "blade", x > 0)
    grid(np.stack([C - E_ * w[:, None] + X_ * (x * t_[-1] * tp)[:, None] for x in (1, -1)]), np.stack([np.stack([np.array(put(p.M1, .97, .02 + .96 * v)) for v in s_])] * 2), "blade", True)
    for x in (1, -1): i = np.arange(4, 50); tube(C[i] - E_[i] * (w[i] * .42)[:, None] + X_ * (x * .0064), .0024, p.S5, "glow", 6, 6)
    j = 22; q = np.linspace(0, 1, 14)[:, None]; tusk(C[j] - E_[j] * w[j] - E_[j] * .050 * np.sin(q * 1.5) + T[j] * .045 * q ** 1.6, .0130, p.S4, p.S1, 10, .6)
    grip(-.075, .066, .0145, p.S3, flat=1.3, turns=10); lathe([(.015, .066), (.024, .072), (.027, .080), (.022, .090), (.012, .096)], p.S1); q = np.linspace(0, 1, 16)[:, None]; tusk(-Z_ * (.078 + .050 * np.sin(q * 2.2)) - Y_ * (.075 * q ** 1.4), .0175, p.S4, p.S1, 12)
    for i in range(12): a = TAU * i / 12; d = np.array([math.cos(a), math.sin(a), 0]); feather(np.array([0, 0, -.070]) + d * .016, -Z_ + d * .35 + Y_ * .4, d, .080 + .03 * rng.random(), .0095, p.M2, i, .10, 0, .04)
    end(views=EDGE_V, target=(0, -.02, .30), dist=2.4)
