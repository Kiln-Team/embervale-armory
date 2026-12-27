"""Blender (headless): the Tuskreaver's second version: a berserker under a boar's hide: great tusks, a crest of bristles, hammered copper, red cloth that moves:
make.py -- helm|chest|hands|feet|legs. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def horn(c, d0, d1_, L, r_, rim=True, n=15):
    """a tusk from c that sets out along d0 and ends along d1_"""
    t = np.linspace(0, 1, n)[:, None]; tusk(np.array(c) + L * (unit(np.array(d0, float)) * (t - .5 * t ** 2) + unit(np.array(d1_, float)) * (.5 * t ** 2)) * 1.25, r_, p.S5, p.S1 if rim else None, 11, .82, .62)


def ring_fur(pts, nn, d, ln, wd, seed, lift=.4): fur(np.array(pts), np.array(nn), d, ln, wd, p.S4, seed, lift)


if which == "helm":
    dark_inside(p.S3, off=-.012); AW = 1.08
    low = lambda a: np.where(np.abs(a) < AW, 1.792 + .010 * (np.abs(a) / AW) ** 2, 1.600 + .202 * np.exp(-((np.abs(a) - AW) / .10) ** 2)); skull(low, .012, p.M1, rows=22, cols=81, keel=.010)
    # the snout: a copper jaw that juts out, teeth along it, two great tusks and two small
    a, k = np.linspace(-1.20, 1.20, 45), np.linspace(0, 1, 13)[:, None]; z = 1.722 - .012 * (a[None] / 1.2) ** 2 - .128 * k; P = head(a[None], z, .016, .060 * np.sin(np.pi * (.25 + .50 * k))); slab(P, .007, p.M1, "jaw", None, hn(P)); tube(hoop(P), .0055, p.S1, "rim", 6, 8)
    for i in range(9): x = (i - 4) * .20; b = head(np.array(x), np.array(1.716), .012, .046); horn(b, Z_, Z_ + [0, -.2, 0], .030 + .006 * (i % 2), .0062, False, 6)
    a = np.linspace(-AW, AW, 33); P = np.stack([head(a, z_, -.002, .010) for z_ in np.linspace(1.800, 1.712, 6)]); face(P, np.stack(put(p.S3, np.broadcast_to(np.linspace(.05, .95, 33)[None], (6, 33)), np.broadcast_to(np.linspace(.9, .1, 6)[:, None], (6, 33))), -1), hn(P), "dark")
    a = np.linspace(-1.15, 1.15, 45); P = np.stack([head(a, 1.806 + e + .016 * np.abs(a) ** 1.2 - .016 * np.exp(-(a / .20) ** 2), .016 + o, .024) for e, o in ((.022, .000), (.012, .014), (-.004, .019), (-.014, .010))]); slab(P, .006, p.M1, "brow", None, hn(P)); tube(P[-1], .0045, p.S1, "rim", 6, 8)
    for sd in (1, -1):
        t = np.linspace(-1, 1, 11); O = head(sd * (.42 + .20 * t), 1.768 + .016 * t, .004, .012); tube(O, .0085 * (1 - .75 * t ** 2), p.S2, "eye", 7, 5)
        b = head(np.array(sd * .74), np.array(1.640), .034, .02); horn(b, (sd * .85, -.75, .05), (-sd * .05, -.05, 1), .330, .0300)
        b = head(np.array(sd * .42), np.array(1.640), .040, .05); horn(b, (sd * .30, -.95, .20), (sd * .10, -.10, 1), .130, .0165)
        for x, zz in ((1.12, 1.70), (1.12, 1.64), (.95, 1.832)): stud(head(np.array(sd * x), np.array(zz), .026), hn(head(np.array(sd * x), np.array(zz))), .0075, p.S1, 9)
        # ears of hide, laid back
        b = head(np.array(sd * 1.65), np.array(1.862), .010); petal(b, unit(np.array([sd * .75, .55, .75])), unit(np.array([sd * .5, -.8, .3])), .120, .034, p.M2, curl=-.20, cup=.50, thick=.004)
    # the crest: bristles from the brow over the head and down the neck
    z1 = np.linspace(1.840, 1.900, 7); z2 = np.linspace(1.900, 1.640, 19); A0_, B0_ = head(np.zeros(7), z1, .012), head(np.full(19, np.pi), z2, .012); q_ = np.linspace(0, 1, 8)[1:-1, None]; mid_ = A0_[-1] * (1 - q_) + B0_[0] * q_; mid_[:, 2] += (.014 * np.sin(np.pi * q_))[:, 0]; C = np.concatenate([A0_, mid_, B0_]); nn = unit(hn(C) + [0, .10, .25]); L = np.interp(np.arange(32), [0, 7, 17, 31], [.090, .185, .200, .120])
    for j, (dx, ln) in enumerate(((0, 1.0), (.013, .90), (-.013, .90), (.026, .72), (-.026, .72))):
        for i in range(0, 32): fur(C[i:i + 1] + [dx, 0, 0], unit(nn[i:i + 1] + [dx * 14, 0, 0]), unit(nn[i] + np.array([dx * 9, .45, .10])), L[i] * ln, .0200, p.S4, 50 * j + i, 1.0)
    # hide hanging at the neck
    for j, (zz, ln) in enumerate(((1.625, .110), (1.650, .100))): a = np.linspace(1.25, TAU - 1.25, 46) + .04 * j; b = head(a, np.full(46, zz), .014); fur(b, hn(b), -Z_ + 0, ln, .0170, p.S4, 400 + 60 * j, .30)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.80), dist=2.6)
elif which == "chest":
    # hammered copper over breast and belly, in broad bands
    for m in (0, math.pi):
        for i, (z0, z1, hf, o) in enumerate(((1.215, 1.110, 1.30, .020), (1.310, 1.195, 1.24, .028), (1.470, 1.290, 1.12, .036))): kk = np.linspace(0, 1, 9); plate(hf - .06 * np.sin(np.pi * kk), z0 + (z1 - z0) * kk, o + .010 * np.sin(np.pi * kk), p.M1, mid=m, keel=.008, drop=.016, cols=29)
        for i, (z_, o) in enumerate(((1.215, .040), (1.310, .048))): [stud(on_body(m + x, z_ - .012, o), nr(np.array(m + x)), .0085, p.S1, 9) for x in (-1.0, -.62, .62, 1.0)]
    # the skirt: red cloth in long strips, edge to edge; short hide over the hips
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.085, .960, .004, p.M2, .004, .003, 9)
    soft_panel(0, .42, 1.085, .430, .026, p.M2, .046, .012, 4, point=.10, grow=0, cols=11)
    for sd in (1, -1): soft_panel(sd * 1.12, .70, 1.085, .560, .024, p.M2, .058, .018, 5, point=.05, pin=6, grow=0, cols=13); soft_panel(sd * 2.48, .66, 1.085, .470, .024, p.M2, .058, .016, 5, point=.05, grow=0, cols=13, free=.12)
    for sd in (1, -1):
        for m, z1, o_ in ((1.85, .830, .034), (1.05, .800, .040)):
            P, N_ = panel(sd * m, .40, 1.085, z1, o_, p.S3, .036, .004, 3, cols=11, rows=12, point=.03, thick=.006)
            for j, ln in ((2, .110), (5, .115), (8, .120), (11, .125)): fur(P[j], N_[j], -Z_ + 0, ln, .0200, p.S4, 100 + 40 * j + int(m * 9) + 7 * (sd > 0), .16)
    P, n = belt(1.095, .046, .038, p.S3); belt(1.136, .008, .044, p.S1); belt(1.054, .008, .044, p.S1); c = P[40] + n[40] * .006
    lathe([(.066, -.002), (.068, .008), (.052, .020), (.044, .012), (0, .016)], p.M1, c, n[40], 22, "buckle"); ring(c + n[40] * .012, n[40], .060, .0060, p.S1)
    for sd in (1, -1): horn(c + [sd * .030, -.016, -.030], (sd, -.25, -.35), (sd * .10, -.20, 1), .125, .0150)
    # a string of teeth on the breast, each on a chain of its own
    for i in range(7):
        a_ = (i - 3) * .15; b = on_body(a_, 1.405 - .050 * math.cos(a_ * 2.2), .060); nn_ = nr(np.array(a_)); L_ = .075 + .022 * (3 - abs(i - 3)) / 3
        def tooth(P, nn_=nn_): e = P[-1]; q = unit(P[-1] - P[0]); tube(np.linspace(P[0], P[0] + (e - P[0]) * .4, 5), .0030, p.S3, "cord", 5, 8); tusk(np.linspace(P[0] + (e - P[0]) * .30, e, 9) + nn_ * (.008 * np.sin(np.linspace(0, np.pi, 9)))[:, None], .0100, p.S5, p.S1, 8)
        soft.swing(b, -Z_ + nn_ * .12, L_, 3, tooth)
    q = np.linspace(-1, 1, 33); P = np.concatenate([on_body(x * .95, 1.408 - .055 * math.cos(x * 1.55) + .055 * abs(x) ** 3, .060)[None] for x in q]); tube(P, .0062, p.S3, "cord", 7, 12)
    # the mantle: the boar's hide over both shoulders, high behind the neck
    for j, (z_, off, ln, cnt) in enumerate(((1.400, .050, .170, 52), (1.432, .060, .170, 55), (1.462, .068, .165, 55), (1.492, .072, .155, 55), (1.520, .072, .140, 54), (1.548, .066, .120, 52), (1.572, .056, .092, 46))):
        a = np.linspace(-np.pi, np.pi, cnt, False) + .07 * j; a = a[np.abs(a) > (1.50, 1.25, 1.0, .72, .42, 0, 0)[j]]; a = a[np.abs(a) < (2.0, 2.15, 2.3, 2.5, 4, 4, 4)[j]]; b = np.concatenate([skin(np.array([[x]]), np.array([z_]), off, False)[0] for x in a]); fur(b, nr(a), unit(nr(a) * .60 - Z_ * .80), ln, .0265, p.S4, 400 + 90 * j, .32)
    a = np.linspace(np.pi - 1.5, np.pi + 1.5, 40); b = np.concatenate([on_body(x, 1.560, .050)[None] for x in a]); fur(b, nr(a), unit(nr(a) * .55 + Z_), .150, .0190, p.S4, 1200, .5); collar(1.470, 1.600, .016, p.M2, p.S3, .010)
    for sd in (1, -1):                                              # shoulders: copper under hide; the left carries a boar's skull with its tusks, the right a row of tusks
        lames(sd, ((.180, .280, .106, .118, 1.65), (.085, .215, .118, .140, 1.80), (-.090, .130, .092, .152, 1.95)), p.M1, rim=.0062)
        for j, (t, ln) in enumerate(((.205, .105), (.262, .100))): a = np.linspace(-1.7, 1.7, 26); fur(np.array([on_sh(sd, t, x, .128 - .012 * j) for x in a]), np.array([out_sh(sd, x) for x in a]), unit(np.array(d1) * [sd, 1, 1] + 0), ln, .0190, p.S4, 1300 + 40 * j + (sd > 0), .22)
        a = np.linspace(-1.9, 1.9, 34); fur(np.array([on_sh(sd, -.055, x, .118) for x in a]), np.array([out_sh(sd, x) for x in a]), unit(np.array(d1) * [sd, 1, 1] + 0), .125, .0200, p.S4, 1400 + (sd > 0), .55)
        if sd > 0:                                                  # the skull looks out along the arm
            D = unit(np.array(d1) * [1, 1, 1] + Z_ * .30); U_ = unit(out_sh(1, 0) - D * out_sh(1, 0).dot(D)); W_ = np.cross(U_, D); o = on_sh(1, -.010, 0, .165); k = np.linspace(0, 1, 15)
            loft(o + D * (.265 * k)[:, None] + U_ * (.030 * np.sin(np.pi * k) - .020 * k)[:, None], W_, U_, np.interp(k, [0, .12, .35, .55, .8, 1], [.030, .070, .080, .052, .042, .030]), np.interp(k, [0, .12, .35, .55, .8, 1], [.022, .050, .052, .036, .030, .022]), p.S2, "skull", 2, 18)
            for s_ in (1, -1):
                lathe([(.019, .004), (.017, -.004), (0, -.007)], p.S1, o + D * .105 + U_ * .046 + W_ * s_ * .050, unit(U_ * .6 + W_ * s_ + D * .3), 12, "eye"); horn(o + D * .195 + W_ * s_ * .040 - U_ * .002, W_ * s_ * .9 + D * .75, U_ + D * .10 - W_ * s_ * .12, .300, .0270)
                horn(o + D * .235 + W_ * s_ * .026, W_ * s_ * .5 + D, U_ + D * .3, .110, .0135)
        else:
            for i, (t, a_, L, r_) in enumerate(((.020, 0, .270, .0290), (.030, -.62, .215, .0250), (.030, .62, .215, .0250), (.120, -.30, .150, .0200), (.120, .34, .150, .0200))): b = on_sh(sd, t, a_, .148); horn(b, out_sh(sd, a_, .75), out_sh(sd, a_ * .3) * .4 + Z_, L, r_)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.14), dist=3.3)
elif which == "hands":
    U = np.array(S.UP); O = np.array(S.OUT); wrap(arm_ax(.235, .030), S.OUT, S.SIDE, 0, 1.95, .012, p.M1, 14, 27, belly=.012, drop=.012, rimr=.0050)
    for k0 in (.190, .125, .060): coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0080, .030, p.S3)
    for i, (t, L, r_) in enumerate(((.195, .210, .0230), (.130, .150, .0190), (.065, .100, .0155))): c = S.W + S.UP * t; b = np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .024)); horn(b, O + U * .15, U + O * .25, L, r_)
    for j_, (t, ln) in enumerate(((.250, .085), (.235, .080))):
        a = np.linspace(-np.pi, np.pi, 34, False) + .09 * j_; b, nn = [], []
        for x in a: c = S.W + S.UP * t; d = S.OUT * math.cos(x) + S.SIDE * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .055) + .012))); nn.append(list(d))
        ring_fur(b, nn, -U, ln, .0180, 20 + 40 * j_, .5)
    hand_lames(3, p.M1, .026); end()
elif which == "feet":
    wrap(shin_ax(.440, .110), S.Y, S.X, 0, 1.55, .020, p.M1, 14, 27, belly=.012, drop=.018, keel=.012, rimr=.0052)
    for z in (.350, .210): coil(shin_ax(z, z - .001), S.Y, S.X, -math.pi, math.pi, 0, 1, .0100, .036, p.S3)
    for i, (z, L, r_) in enumerate(((.395, .170, .0210), (.285, .115, .0170))): c = Vector((-.153, .062, z)); b = np.array(c + S.Y * ((reach(c, S.Y) or .06) + .034)); horn(b, np.array(S.Y) + Z_ * .1, Z_ + np.array(S.Y) * .15, L, r_)
    for j_, (z, ln, a0) in enumerate(((.470, .130, 0), (.445, .125, 0), (.380, .130, 1.65), (.310, .130, 1.65), (.240, .120, 1.65))):
        a = np.linspace(a0, TAU - a0, 40 if a0 == 0 else 24, False) + .07 * j_; b, nn = [], []
        for x in a: c = Vector((-.153, .062, z)); d = S.Y * math.cos(x) + S.X * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .07) + (.030 if a0 == 0 else .010)))); nn.append(list(d))
        ring_fur(b, nn, -Z_ + 0, ln, .0200, 20 + 50 * j_, .30 if a0 else .50)
    wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, .012, p.S3, 9, 27, belly=.006, rimr=.0045)
    for i in range(4): y0, y1 = .030 - .052 * i, -.040 - .050 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.85, .008 + .0035 * (3 - i), p.M1, 6, 21, belly=.004, rimr=.0040, thick=.006)
    lathe([(.047, -.016), (.046, .000), (.041, .012), (.029, .021), (.012, .026), (0, .0265)], p.M1, (-.179, -.172, .040), (-.10, -1, -.10), 18)
    for s_ in (1, -1): horn((-.179 + s_ * .030, -.170, .038), (s_ * .5, -1, .1), (-s_ * .1, -.55, .9), .075, .0110)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.S3, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    r0 = knee(p.M1); F, D_, s_ = np.array(S.F), np.array(S.D), np.array(S.S); c = np.array(S.KNEE + S.F * (r0 + .008)); ring(c - F * .002, F, .034, .0050, p.S1)
    for x in (1, -1): horn(c + s_ * x * .016, F + s_ * x * .5, -D_ + F * .5, .085, .0130)
    end()
