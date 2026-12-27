"""Blender (headless): the Oasis Warden, the farmer of zone 4: a wound turban in white and saffron with a tuft of palm leaves and two drops of water, a
striped tunic under a palm-green apron, water flasks, a pruning hook: make.py -- hat|chest|hands|feet|legs. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel


def yoke(r): [panel(m, hf, 1.085, .960, .004, r, .004, .003, 9) for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84))]
def ribbon(place, hw):
    """a sash's end that swings: a band along its joints"""
    def f(P): n = nr(np.array(math.atan2(P[0][0], -(P[0][1] - .02)))); t = np.linspace(0, 1, 14); C = np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, k]) for k in range(3)], -1); band(C, np.broadcast_to(n, C.shape), hw, place, "ribbon", thick=.004)
    return f
def hang(a, z, off, L, n, draw, lean=.10): m = nr(np.array(float(a))); soft.swing(on_body(a, z, off), -Z_ + m * lean, L, n, draw)
which = sys.argv[-1]; p = begin(ME, which)


def drop(c, r, d=(0, 0, 1)): lathe([(0, -1.0 * r), (.62 * r, -.80 * r), (.95 * r, -.25 * r), (.85 * r, .25 * r), (.45 * r, .85 * r), (.14 * r, 1.45 * r), (0, 1.6 * r)], p.S5, c, d, 14, "drop")


def flask(a_, z, off, R, H_, place):
    """a round water flask on a strap"""
    b = on_body(a_, z, off + R * .55); n = nr(np.array(a_)); lathe([(0, -.55 * R), (.62 * R, -.52 * R), (.95 * R, -.28 * R), (R, 0), (.95 * R, .28 * R), (.62 * R, .52 * R), (0, .55 * R)], place, b, n, 22, "flask"); ring(b, n, R * 1.0, .0050, p.S3, n=33); lathe([(.012, 0), (.013, .016), (.016, .020), (.016, .028), (.009, .032), (.010, .042), (0, .044)], p.S1, b + Z_ * R * .95, seg=12)
    drop(b + n * R * .54 - Z_ * R * .10, R * .24, (0, 0, 1)); return b, n


if which == "hat":
    skull(lambda a: 1.822 - .130 * sm(np.abs(a), 1.0, 1.75), .008, p.M1, rim=None, fold=.003)
    a = np.linspace(-np.pi, np.pi, 89)
    for i, (z0, rx, ry, r1, tl, tw, place) in enumerate(((1.826, .128, .158, .0230, .14, .8, p.M1), (1.850, .137, .166, .0260, -.13, 1.4, p.S2), (1.878, .137, .164, .0275, .12, 2.6, p.M1), (1.905, .124, .150, .0275, -.12, .3, p.M1), (1.930, .102, .125, .0265, .11, 1.9, p.S2), (1.950, .074, .092, .0255, -.09, 2.9, p.M1), (1.963, .042, .053, .0250, .06, 1.0, p.M1))):
        C = np.stack([rx * np.sin(a), -ry * np.cos(a) - .002, z0 + tl * .13 * np.cos(a + tw)], -1); T = unit(np.gradient(C, axis=0)); n = unit(np.stack([np.sin(a), -np.cos(a), .25 + .16 * i + 0 * a], -1)); u_ = np.cross(T, n); q = np.linspace(0, TAU, 13); R = r1 * (1 + .12 * np.sin(a * 4 + i * 2) + .05 * np.sin(a * 11 + i)); G = np.stack([C + n * (R * .72 * math.cos(x) * (1 + .10 * math.sin(3 * x)))[:, None] + u_ * (R * 1.10 * math.sin(x))[:, None] for x in q], 1); G[-1] = G[0]
        grid(G, np.stack([np.stack([np.array(put(place, .03 + .94 * j / 12, .02 + .96 * (1 - abs(1 - 2 * k)))) for j in range(13)]) for k in np.linspace(0, 1, 89)]), "roll")
    lathe([(.052, -.020), (.050, .000), (.036, .014), (.018, .022), (0, .024)], p.S2, (0, .000, 1.966), seg=20)
    # the clasp in front with a drop of water, palm leaves behind it
    c = np.array([.166 * math.sin(.42), -.196 * math.cos(.42), 1.866]); o = unit([math.sin(.42), -math.cos(.42), .20]); lathe([(.027, -.008), (.029, .002), (.021, .008), (.016, .005), (0, .007)], p.S1, c, o, 20); drop(c + o * .009 - Z_ * .002, .0125, (0, -.1, 1))
    for i, (an, ln, wd) in enumerate(((-.50, .150, .017), (-.22, .200, .020), (.06, .225, .021), (.36, .195, .019), (.66, .145, .016))):
        d = unit([math.sin(an) + .15, -.05 + .30 * abs(an), math.cos(an)]); b = c + d * .012 - o * (.006 + .003 * i); k = np.linspace(0, 1, 16); C = b + d * (ln * k)[:, None] + np.array([.10 * (an + .1), .55, -.35]) * (ln * .55 * k ** 2.2)[:, None]; T = unit(np.gradient(C, axis=0)); s_ = unit(np.cross(T, -o)); tube(C, .0024 * (1 - .7 * k), p.S1, "rib", 5, 8)
        for j in range(2, 16):
            for sg in (1, -1): L = wd * 2.6 * math.sin(math.pi * min(.18 + .80 * j / 16, 1)) ** .7; dl = unit(T[j] * 1.1 + s_[j] * sg * .9); m = np.linspace(0, 1, 5); Q = C[j] + dl * (L * m)[:, None] - np.array(o) * -.004 * m[:, None] ** 2; w = unit(np.cross(dl, -o)); hw = .0052 * np.array([.5, 1, .9, .55, .05]); G = np.stack([Q - w * hw[:, None], Q + w * hw[:, None]], 1); nn = np.broadcast_to(-np.array(o) * -1, G.shape); U_ = np.stack(put(p.M2, np.broadcast_to(np.array([.1, .9])[None], (5, 2)), np.broadcast_to((.95 - .9 * m)[:, None], (5, 2))), -1); face(G, U_, nn, "leaf"); face(G - nn * .0005, U_, -nn, "leaf")
    q = np.linspace(0, 1, 28); C = np.stack([-.085 - .045 * q ** 1.2, .110 + .070 * np.sin(q * 1.5), 1.862 - .330 * q], -1); n = unit(np.stack([-.45 + 0 * q, 1 + 0 * q, .1 + .1 * q], -1)); S_ = unit(np.cross(n, unit(np.gradient(C, axis=0)))); s = np.linspace(-1, 1, 13); w = .030 + .034 * q; G = C[:, None] + S_[:, None] * (s[None] * w[:, None])[..., None] + n[:, None] * (.010 * np.sin(s[None] * 5 + 4 * q[:, None]))[..., None]; slab(G, .004, p.S4, "tail", np.stack(np.broadcast_arrays(.5 + .47 * s[None], .97 - .94 * q[:, None]), -1), np.broadcast_to(n[:, None], G.shape))
    for x in np.linspace(-.9, .9, 7): b = C[-1] + S_[-1] * w[-1] * x; tube(np.stack([b, b - Z_ * .016, b - Z_ * .034 + Y_ * .003]), .0020, p.S2, "tassel", 5, 6)
    # a string of beads across the brow, a drop at each temple
    x = np.linspace(-1.15, 1.15, 23); B_ = head(x, 1.808 + .010 * np.cos(x * 2), .026); [lathe([(0, -.0052), (.0050, -.002), (.0050, .002), (0, .0052)], p.S1 if i % 3 else p.S3, c_, (1, 0, 0), 9, "bead") for i, c_ in enumerate(B_)]
    for sd in (1, -1): b = head(np.array(sd * 1.42), np.array(1.800), .030); tube(np.stack([b, b - Z_ * .020, b - Z_ * .040]), .0016, p.S1, "wire", 5, 6); drop(b - Z_ * .060, .0115); ring(b - Z_ * .042, (0, 1, 0), .0050, .0014, p.S1, n=13, sides=5)
    cowl(p.S4, drop=.006, wide=.98)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, 0, 1.79), dist=2.2)
elif which == "chest":
    COL = collar(1.480, 1.605, .010, p.M1, p.S1, .008)
    yoke(p.M1); [soft_panel(sd * 1.12, .66, 1.085, .520, .018, p.M1, .056, .018, 5, pin=4, grow=0, cols=13) for sd in (1, -1)]; [soft_panel(sd * 2.46, .68, 1.085, .500, .018, p.M1, .056, .018, 5, pin=4, grow=0, cols=13, free=.12) for sd in (1, -1)]
    soft_panel(0, .46, 1.085, .500, .016, p.M2, .050, .008, 4, pin=4, point=.08, grow=0, cols=11)
    s, k = np.linspace(-1, 1, 21), np.linspace(0, 1, 16)[:, None]; T = s[None] * (.30 + .30 * k ** .8); P = skin(np.broadcast_to(T, (16, 21)), np.linspace(1.400, 1.085, 16), .018, False); slab(P, .005, p.M2, "bib", np.stack(np.broadcast_arrays(.5 + .47 * s[None], .98 - .35 * k), -1), nr(np.broadcast_to(T, (16, 21)))); tube(hoop(P), .0034, p.S1, "hem", 5, 6)
    for sd in (1, -1): brace(sd, abs(on_body(sd * .27, 1.385, 0)[0]), 1.385, 1.115, .0150, .010, p.S3, over=(COL,)); stud(on_body(sd * .27, 1.385, .028), nr(np.array(sd * .27)), .010, p.S1, 12)
    b = on_body(0, 1.300, .030); drop(b - Y_ * .004, .020); ring(b - Y_ * .001 + Z_ * .004, (0, -1, 0), .036, .0036, p.S1)                                                      # a drop on the breast
    for i in range(6): a = np.pi * (-.10 + 1.2 * i / 5); o = np.array([math.cos(a), 0, math.sin(a)]); petal(b + Z_ * .004 + o * .038, o, -Y_, .034, .0070, p.M2, curl=.1, cup=.2, thick=.002, rows=6, cols=5)
    th = np.linspace(-np.pi, np.pi, 73); zz = np.linspace(1.165, 1.062, 9); P = np.stack([skin(th[None], np.array([z]), .034 + .005 * math.sin(math.pi * q), False)[0] for z, q in zip(zz, np.linspace(0, 1, 9))]); P[..., 2] += .007 * np.sin(th * 2 + np.linspace(0, 5, 9)[:, None]); slab(P, .005, p.S2, "sash", np.stack(np.broadcast_arrays(np.linspace(.03, .97, 9)[:, None], .5 + .47 * np.sin(th[None] * 2.5)), -1), np.broadcast_to(nr(th), P.shape))
    hang(.80, 1.075, .050, .350, 6, ribbon(p.S2, .028)); hang(.98, 1.075, .056, .270, 5, ribbon(p.S2, .025))
    B_, n_ = belt(1.095, .0150, .036, p.S3); ring(B_[40] + n_[40] * .004, n_[40], .022, .0040, p.S1, .018)
    flask(-1.05, 1.000, .040, .062, .1, p.S3); flask(1.70, 1.010, .040, .050, .1, p.S3)
    q = np.linspace(-1, 1, 11)                                       # a bag of dates, a bag of seed
    for a_, wx, hz, dep in ((-1.75, .044, .058, .032), (2.35, .040, .050, .028)): b = on_body(a_, 1.015, .040 + dep); n = nr(np.array(a_)); t = np.array([math.cos(a_), math.sin(a_), 0]); w_ = np.interp(q, [-1, -.8, 0, .55, .72, .82, 1], [.35, .85, 1.05, .80, .42, .46, .62]); loft(b + Z_ * (hz * q)[:, None], t, n, wx * w_, dep * w_, p.S4, "bag", 4, 14, .7); ring(b + Z_ * hz * .72, Z_, wx * .44, .0035, p.S1, dep * .40 + .004)
    a_ = -2.50; b = on_body(a_, 1.060, .058); t = np.array([math.cos(a_), math.sin(a_), 0]); q = np.linspace(0, 1, 9); C = b + Z_ * (.080 - .230 * q)[:, None]; tube(C, .0115 + .002 * np.sin(q * 7), p.S3, "handle", 9, 5); q = np.linspace(0, 1, 26); an = 2.9 * q; C = C[0] + Z_ * (.030 + .130 * np.minimum(q * 1.6, 1) + .050 * np.sin(np.clip(q * 1.6 - 1, 0, 1) * 3.4))[:, None] + t * (.090 * (1 - np.cos(np.clip(q * 1.6 - 1, 0, 1) * 2.8)) * .6)[:, None]; T_ = unit(np.gradient(C, axis=0)); n = nr(np.array(a_)); sd_ = unit(np.cross(T_, n)); hw = .0135 * np.interp(q, [0, .1, .7, 1], [.7, 1, 1, .05]); G = C[:, None] + sd_[:, None] * (np.linspace(-1, 1, 5)[None] * hw[:, None])[..., None]; slab(G, .0028, p.S1, "blade", None, np.broadcast_to(n, G.shape))        # the pruning hook
    for sd in (1, -1):                                              # loose sleeves with a saffron band, a scarf's fold on the shoulder
        for t_, hw in ((.150, .016), (.185, .007)): P = np.array([on_sh(sd, t_, x, .088) for x in np.linspace(-np.pi, np.pi, 41)]); band(P, np.array([out_sh(sd, x) for x in np.linspace(-np.pi, np.pi, 41)]), hw, p.S2)
    brace(1, -.125, 1.110, 1.150, .0130, .026, p.S3, xs=.150, xb=-.120, over=(COL,))      # the strap of the flask, across the breast
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end()
elif which == "hands":
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -2.8, -2.8 + TAU * 4.4, .012, .215, .0175, .004, p.S4, 250, .0032, .0022); G = wrap(arm_ax(.170, .050), S.OUT, S.SIDE, 0, 1.15, .013, p.M1, 10, 19, belly=.004, drop=.010, rimr=.0028)
    for k0 in (.070, .150): coil(arm_ax(0, 1), S.OUT, S.SIDE, -math.pi, math.pi, k0, k0, .0085, .020, p.S2)
    c = S.W + S.UP * .110; b = np.array(c + S.OUT * ((reach(c, S.OUT) or .05) + .022)); lathe([(.017, -.004), (.018, .002), (.012, .006), (0, .006)], p.S1, b, S.OUT, 16); drop(b + np.array(S.OUT) * .005, .0085, S.UP)
    end()
elif which == "feet":
    coil(shin_ax(.460, .115), S.Y, S.X, -2.8, -2.8 + TAU * 6.0, .05, .93, .0225, .004, p.S4, 340, .0032, .0024)
    for z in (.440, .150): coil(shin_ax(z, z - .010), S.Y, S.X, -math.pi, math.pi, 0, 1, .0110, .011, p.S2)
    for sg in (1, -1): coil(shin_ax(.420, .130), S.Y, S.X, -2.9 * sg, (-2.9 + TAU * 1.9) * sg, .02, .98, .0065, .013, p.S3, 160)          # crossed sandal straps
    for y in (.040, -.020, -.075, -.120): coil(foot_ax(y, y - .02), S.Z, S.X, -1.75, 1.75, 0, .4, .0105, .004, p.S3, 30)
    end()
else:
    for k0, k1, n_ in ((.02, -.22, 2.6),): coil(thigh_ax(0, 1), S.F, S.S, -2.6, -2.6 + TAU * n_, k0, k1, .0210, .004, p.S4, 150, .0032, .0022)
    coil(thigh_ax(0, 1), S.F, S.S, -math.pi, math.pi, .06, .06, .0100, .012, p.S2); coil(thigh_ax(0, 1), S.F, S.S, -math.pi, math.pi, -.24, -.24, .0090, .012, p.S2)
    G = wrap(thigh_ax(.70, .46), S.F, S.S, .6, .52, .009, p.M2, 8, 13, belly=.003, drop=.004, rimr=.0022); end()
