"""Blender (headless): the Stonecoil Sentinel, dark bronze in the claws of fossil ribs, coiled shells with light in their seams:
make.py -- helm|chest|hands|feet|legs|shield|mace. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "helm":
    dark_inside(p.S3)
    skull(lambda a: np.where(np.abs(a) < 1.25, 1.798 - .012 * np.exp(-(a / .25) ** 2), 1.798 - .150 * sm(np.abs(a), 1.25, 1.9)), .012, p.M1, keel=.010)
    for sd in (1, -1):                                              # the cheeks: they meet the nasal and leave the eyes and a line down the mouth
        a = np.linspace(.13, 1.50, 23); k = np.linspace(0, 1, 13)[:, None]; hi = 1.768 - .018 * np.exp(-((a - .50) / .34) ** 2) + .046 * sm(a, .85, 1.5); lo = 1.592 + .050 * (a / 1.5) ** 1.5; P = head(sd * a[None], hi[None] * (1 - k) + lo[None] * k, .012 + .004 * k, .030); slab(P, .006, p.M1, "plate", part_uv(13, 23, .2, .36), hn(P)); tube(hoop(P), .0042, p.S1, "rim", 6, 8)
    k = np.linspace(0, 1, 12); C = head(0 * k, 1.812 - .112 * k, .019, .012 + .020 * k); loft(C, X_, Y_, .010 + .006 * k ** 2, .006, p.S1, "nasal", 6, 10)
    a = np.linspace(-1.35, 1.35, 41); P = head(a, 1.802 - .010 * np.exp(-(a / .25) ** 2), .016, .012); tube(P, .0078 * (1 - .45 * np.abs(a) / 1.35), p.S1, "brow", 8, 8)
    for i in range(4): a = np.linspace(np.pi - 1.55 + .06 * i, np.pi + 1.55 - .06 * i, 35); r = np.linspace(0, 1, 6)[:, None]; P = head(a[None], 1.690 - i * .034 - .050 * r + 0 * a[None], .016 + .006 * i + .014 * r); slab(P, .0055, p.M1, "plate", part_uv(6, 35, .3, .36), hn(P)); tube(hoop(P), .0036, p.S1, "rim", 5, 8)
    for sd in (1, -1): ammonite(head(np.array(sd * 1.62), np.array(1.790), .034) + [0, .012, .006], (sd, -.16, .10), (0, -.75, -.62), .108, p.M2, turns=3.2, deep=.62, ribs=15, hand=sd, rim=p.S1, glow=p.S5, bulge=.22)
    n_ = 9                                                          # a crest of fossil spines from the brow to the nape
    for i in range(n_):
        a = -.05 + 2.55 * i / (n_ - 1); b = np.array([0, -.160 * math.cos(a), ZC + (TOP + .012) * max(math.sin(a), -.5)]); d = unit([0, -math.cos(a) * .7 + .62, max(math.sin(a), .1) + .25]); L = .050 + .060 * math.sin(math.pi * (i + 1.0) / (n_ + .6)); k = np.linspace(0, 1, 12)[:, None]; tusk(b + d * L * k + np.array([0, .45, -.10]) * L * k ** 2, .0135, p.S2, p.S1, 10, .62)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))])
elif which == "chest":
    z = np.linspace(1.470, 1.150, 20); k = np.linspace(0, 1, 20)
    plate(1.18 - .16 * np.sin(np.pi * k), z, .016 + .026 * np.sin(np.pi * np.clip(.10 + .80 * k, 0, 1)), p.M1, keel=.016, drop=.020, cols=31); plate(1.22 - .16 * np.sin(np.pi * k), z, .016 + .028 * np.sin(np.pi * np.clip(.10 + .80 * k, 0, 1)), p.M1, mid=math.pi, keel=.012, drop=.020, cols=31)
    for i in range(6):                                              # ribs: from the spine round the side to the breast, their tips turned in
        for sd in (1, -1):
            q = np.linspace(0, 1, 30); a = sd * (np.pi - .10 - (2.50 - .10 * abs(i - 1.5)) * q); zz = 1.440 - .049 * i - .030 * np.sin(np.pi * q) - .012 * i * q + .020 * q ** 3; C = np.concatenate([skin(np.array([[x]]), np.array([y]), .046 + .010 * math.sin(math.pi * t) - .012 * t ** 6, False)[0] for x, y, t in zip(a, zz, q)]); tusk(C, .0150 - .0008 * i, p.S2, None, 10, .85, .42, side=(0, 0, 1))
    for i in range(7): b = on_body(np.pi, 1.475 - .050 * i, .050); tusk(b + np.array([0, 1.0, .12]) * np.linspace(0, .066 - .004 * abs(i - 2), 10)[:, None] - np.array([0, 0, .5]) * (np.linspace(0, .2, 10) ** 2)[:, None], .0200, p.S2, None, 8, .75, .55)      # the spine
    c = on_body(0, 1.340, .070); ammonite(c, (0, -1, .06), (0, 0, 1), .076, p.M2, turns=3.2, deep=.55, ribs=14, glow=p.S5, rim=p.S1, bulge=.20); turned([(.060, -.030), (.094, -.022), (.096, -.012), (.088, -.006), (.082, -.010), (0, -.012)], 'rim', p.S1, at(c, (0, -1, .06)), 32)
    for i in range(3): a = 1.190 - i * .046; [plate(np.full(8, 1.44), np.linspace(a, a - .064, 8), .012 + .004 * i + .010 * np.linspace(0, 1, 8), p.M1, mid=m, drop=.014, narrow=True) for m in (0, math.pi)]
    for m, hf, z1 in ((0, .30, .66), (.66, .28, .72), (-.66, .28, .72), (1.30, .28, .74), (-1.30, .28, .74), (1.95, .28, .72), (-1.95, .28, .72), (2.72, .36, .66), (-2.72, .36, .66)):      # strips of linen under the lames
        s = np.linspace(-1, 1, 11); zs = np.linspace(1.075, z1, 18); q = np.linspace(0, 1, 18)[:, None]; T = np.broadcast_to(m + hf * s[None], (18, 11)); P = skin(T, zs, .012); n = nr(T); P = P + n * (q ** 1.2 * (.024 + .008 * np.sin(s * 5 + 3 * m)))[..., None]; slab(P, .004, p.S4, "strip", None, n)
    for i in range(3):
        a = 1.072 - i * .068
        for m, hf in ((0, .50), (.98, .40), (-.98, .40), (1.85, .40), (-1.85, .40), (math.pi, .82)): plate(np.full(6, hf * (1 - .06 * i)), np.linspace(a, a - .086, 6), .024 + .008 * i + .012 * np.linspace(0, 1, 6), p.M1, mid=m, drop=.018, cols=13, hang=True, narrow=True)
    z = np.linspace(1.612, 1.470, 9); T = np.broadcast_to(np.linspace(-np.pi, np.pi, 57), (9, 57)); P = skin(T, z, .026, False) - nr(T) * (.010 * np.sin(np.linspace(0, np.pi, 9)))[:, None, None]; slab(P, .006, p.M1, "plate", None, nr(T)); [tube(P[e], .0060, p.S1, "rim", 7, 10) for e in (0, -1)]
    for sd in (1, -1):
        lames(sd, ((.190, .260, .096, .100, 1.70), (.120, .205, .104, .110, 1.80), (.030, .140, .108, .124, 1.90), (-.070, .070, .080, .134, 1.80)), p.M1)
        ammonite(on_sh(sd, .020, .05, .124), out_sh(sd, .05, .75), np.array([sd * -.35, -1.0, .1]), .138, p.M2, turns=3.3, deep=.60, ribs=17, hand=-sd, glow=p.S5, rim=p.S1, bulge=.26)
        for a in (-1.15, 1.15): b = on_sh(sd, .055, a, .118); d = out_sh(sd, a, .2); q = np.linspace(0, 1, 14)[:, None]; tusk(b + d * (.075 * q) + np.array([0, 0, .070]) * q ** 2, .0170, p.S2, p.S1, 10, .75)
    P, n = belt(1.085, .036, .021, p.S3); c = P[40] + n[40] * .004; turned([(.036, 0), (.036, .006), (.028, .010), (.022, .008), (0, .012)], "rim", p.S1, at(c, n[40]), 20); ammonite(c + n[40] * .010, n[40], (0, 0, 1), .025, p.M2, turns=2.6, deep=.6, ribs=10, sides=8, bulge=.2)
    end()
elif which == "hands":
    for i, (t0, t1, o) in enumerate(((.105, .030, .004), (.155, .085, .008), (.225, .135, .013))): wrap(arm_ax(t0, t1), S.OUT, S.SIDE, 0, 2.0 - .05 * i, o, p.M1, belly=.004, drop=.010, keel=.004)
    c = S.W + S.UP * .180; ammonite(np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .026)), S.OUT, S.UP, .038, p.M2, turns=3.0, deep=.6, ribs=13, sides=10, glow=p.S5, rim=p.S1, bulge=.2)
    for i, s in enumerate((-.9, 0, .9)):                            # three ribs lie along the forearm and point over the elbow
        d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); c = S.W + S.UP * .205; b = np.array(c + d * ((reach(c, d) or .05) + .014)); q = np.linspace(0, 1, 12)[:, None]; tusk(b + np.array(S.UP) * .075 * q + np.array(d) * (.016 * q + .012 * q ** 2), .0105, p.S2, p.S1, 9, .8)
    hand_lames(3, p.M1); end()
elif which == "feet":
    wrap(shin_ax(.395, .130), S.Y, S.X, math.pi, 1.50, .012, p.M1, 12, 21, belly=.004); wrap(shin_ax(.430, .125), S.Y, S.X, 0, 1.72, .016, p.M1, 14, 27, belly=.008, drop=.016, keel=.012)
    for sd in (-1, 1):                                              # a pair of ribs clasps the shin
        for z in (.33, .255, .18): q = np.linspace(0, 1, 16); A_ = sd * (2.1 - 1.75 * q); tusk(np.array([np.array(Vector((-.153, .062, z - .020 * t)) + (S.Y * math.cos(a) + S.X * math.sin(a)) * ((reach(Vector((-.153, .062, z - .020 * t)), S.Y * math.cos(a) + S.X * math.sin(a)) or .06) + .030)) for a, t in zip(A_, q)]), .0100, p.S2, None, 9, .85, .45, side=(0, 0, 1))
    c = Vector((-.153, .062, .420)); ammonite(np.array(c + S.Y * ((reach(c, S.Y) or .06) + .034)), (0, -1, .12), (0, 0, 1), .046, p.M2, turns=3.1, deep=.6, ribs=13, sides=10, glow=p.S5, rim=p.S1, bulge=.2)
    for i in range(5): y0, y1 = .010 - .040 * i, -.046 - .037 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, (1.45, 1.5, 1.5, 1.45, 1.35)[i], .004 + .0016 * (4 - i), p.M1, 5, 17, belly=.002, rimr=.0028, thick=.004)
    end()
elif which == "legs":
    wrap(thigh_ax(.60, .14), S.F, S.S, .35, 1.45, .009, p.M1, 12, 25, belly=.006, drop=.012, keel=.006); wrap(thigh_ax(.76, .50), S.F, S.S, .35, 1.35, .016, p.M1, 7, 23, drop=.010)
    for k0, k1, o, w in ((.20, .02, .012, 1.25), (-.02, -.17, .010, 1.15)): wrap(thigh_ax(k0, k1), S.F, S.S, .10, w, o, p.M1, 6, 19, drop=.004)
    r0 = knee(p.M1); ammonite(np.array(S.KNEE + S.F * (r0 + .018)), S.F, S.D, .034, p.M2, turns=2.8, deep=.55, ribs=12, sides=10, glow=p.S5, rim=p.S1, bulge=.2); end()
elif which == "shield":
    CY, CZ, HW, HH = .165, -.10, .335, .500; a = np.linspace(0, TAU, 57); r = np.linspace(0, 1, 13)[:, None]; bx = lambda y, z: .118 - .85 * (y - CY) ** 2 - .16 * (z - CZ) ** 2
    prof = lambda a_: 1 + .06 * np.cos(3 * a_ + np.pi / 2 * 3)                                       # broad above, narrower below
    for off, place, sg in ((0, p.M1, 1), (-.022, p.S4, -1)):
        y = CY + HW * r * np.cos(a[None]) * prof(a[None]); z = CZ + HH * r * np.sin(a[None]); P = np.stack([bx(y, z) + off + (.016 * (1 - r ** 6) if sg > 0 else 0), y, z], -1); uv = np.stack(put(place, .5 + .485 * r * np.cos(a[None]), .5 + .485 * r * np.sin(a[None])), -1); face(P, np.broadcast_to(uv, P.shape[:2] + (2,)), np.broadcast_to(X_ * sg, P.shape), "disc")
        if sg > 0: edge = P[-1]
    tube(edge - [.010, 0, 0], .0150, p.S1, "rim", 9, 5)
    ammonite((.176, CY - .055, CZ - .010), (1, 0, .02), (0, .25, 1), .395, p.M2, turns=3.5, deep=.50, ribs=16, hand=-1, glow=p.S5, rim=p.S1, bulge=.10, sides=18)
    for i in range(9):                                              # ribs grown round the lower half, their tips over the shell
        b_ = -np.pi * (.02 + .96 * i / 8); q = np.linspace(0, 1, 16); rr = 1.04 - .34 * q; y = CY + HW * rr * np.cos(b_) * prof(b_); z = CZ + HH * rr * np.sin(b_); tusk(np.stack([bx(y, z) - .010 + .070 * np.sin(np.pi * q * .72), y, z], -1), .0190, p.S2, p.S1, 10, .8, .5)
    for i in range(5): b_ = np.pi * (.22 + .14 * i); y, z = CY + HW * .90 * np.cos(b_) * prof(b_), CZ + HH * .90 * np.sin(b_); stud((bx(y, z) + .008, y, z), (1, 0, 0), .0130, p.S1, 12)
    shield_back(CY, CZ, .100); end(views=SHIELD_V, target=(.06, CY, -.10), dist=2.9)
elif which == "mace":
    shaft(-.155, .50, .0155, p.S2); grip(-.130, .110, .0200, p.S3, flat=1.05, turns=13); lathe([(0, -.205), (.014, -.200), (.026, -.184), (.029, -.168), (.022, -.150), (.017, -.140)], p.M1); ammonite((0, 0, -.176), (0, -1, 0), (0, 0, -1), .034, p.S4, turns=2.6, deep=1.7, ribs=11, sides=10)
    for z in (.30, .325): lathe([(.016, z - .008), (.0235, z - .004), (.0235, z + .004), (.016, z + .008)], p.S1)
    lathe([(.016, .400), (.026, .412), (.024, .432), (.040, .452), (.046, .470), (.030, .478)], p.M1, seg=20); lathe([(.030, .690), (.046, .698), (.042, .716), (.026, .730), (.018, .752), (0, .790)], p.M1, seg=20); lathe([(0, .490), (.026, .505), (.036, .545), (.040, .585), (.036, .625), (.026, .668), (0, .685)], p.S5, seg=20, part="lamp")
    for i in range(7):                                              # seven fossil ribs as flanges round a heart of light
        a = TAU * i / 7 - np.pi / 2; d = np.array([math.cos(a), math.sin(a), 0]); q = np.linspace(0, 1, 26); R_ = .034 + .068 * np.sin(np.pi * np.clip(q * .93 + .02, 0, 1)) ** .8; C = d * R_[:, None] + Z_ * (.455 + .262 * q)[:, None]; s = np.cross(Z_, d); w = .0135 + .0065 * np.sin(np.pi * q); loft(C, unit(np.cross(s, unit(np.gradient(C, axis=0)))), s, .0160 + .013 * np.sin(np.pi * q), w, p.M2, "bone", 3.4, 10)
        c = C[13]; tusk(c + d * np.linspace(0, .046, 10)[:, None] + Z_ * (.012 * np.linspace(0, 1, 10) ** 2)[:, None], .0165, p.M2, None, 9, .8, .7)
    for z, r in ((.470, .047), (.700, .050)): ring((0, 0, z), Z_, r, .0060, p.S1)
    end(views=EDGE_V, target=(0, 0, .30), dist=2.4)
