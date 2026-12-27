"""Blender (headless): the Moonjelly Tidesinger: a lit jellyfish for a hat, its arms hang round a veiled face, a robe from deep blue to rose:
make.py -- helm|chest|hands|feet|legs|staff|wand. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
import kit3 as k3, soft
from kit3 import *  # noqa
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def frame(ax): ax = unit(np.asarray(ax, float)); s = unit(np.cross(ax, (0, 1, 0)) if abs(ax[1]) < .9 else np.cross(ax, (1, 0, 0))); return ax, s, np.cross(ax, s)


def bell(c, ax, R, H, place, cols=65, rows=18, lobes=16, flare=.10, oval=1.0, under=None, thick=.004, wob=.02, seed=0):
    """a jellyfish's bell: c = the middle of its hem's level, ax = its up. Returns hem(x) = a point on the hem and the way out there"""
    ax, s, t = frame(ax); a = np.linspace(0, TAU, cols); k = np.linspace(.02, 1, rows)[:, None]; an = k * np.pi / 2 * 1.16; lob = np.cos(a * lobes)[None]; r = R * (np.sin(np.clip(an, 0, np.pi / 2)) + np.where(an > np.pi / 2, -.10 * (an - np.pi / 2) / .25, 0)) * (1 + flare * .5 * np.clip((k - .8) / .2, 0, 1) + .022 * lob * np.clip((k - .45) / .55, 0, 1) + wob * np.sin(a[None] * 3 + seed) * k); h = H * np.cos(an) - .055 * R * lob * np.clip((k - .85) / .15, 0, 1)
    P = np.asarray(c, float) + ax * h[..., None] + (s * np.cos(a)[None, :, None] + t * oval * np.sin(a)[None, :, None]) * r[..., None]; n = unit(ax * np.cos(an)[..., None] + (s * np.cos(a)[None, :, None] + t * np.sin(a)[None, :, None]) * np.sin(an)[..., None]); slab(P, thick, place, "bell", np.stack(np.broadcast_arrays(.02 + .96 * a[None] / TAU, .98 - .95 * k), -1), n)
    if under: k2 = np.linspace(.10, .93, 9)[:, None]; G = np.asarray(c, float) + ax * (H * .34 * (1 - k2 ** 2))[..., None] + (s * np.cos(a)[None, :, None] + t * oval * np.sin(a)[None, :, None]) * (R * k2)[..., None] + ax * (.018 * R * np.sin(a * lobes * 2)[None] * k2)[..., None]; face(G, np.stack(put(under, np.broadcast_to(.02 + .96 * a[None] / TAU, G.shape[:2]), np.broadcast_to(.95 - .8 * k2, G.shape[:2])), -1), np.broadcast_to(-ax, G.shape), "under")
    return lambda x, q=.93: (np.asarray(c, float) + (s * math.cos(x) + t * oval * math.sin(x)) * R * q, unit(s * math.cos(x) + t * math.sin(x)))


def arm(b, o, L, w, place, seed=0, down=(0, 0, -1), sway=.10, n=19, out=.0, flat=True, end_=None):
    """one of its arms: hangs from b, o = outwards; flat = a frilled ribbon, else a thread"""
    q = np.linspace(0, 1, n); down = np.asarray(down, float); s = unit(np.cross(down, o)); C = np.asarray(b, float) + down * (L * q)[:, None] + o * (out * L * np.sin(q * np.pi * .9))[:, None] + s * (sway * L * .35 * np.sin(q * 5.2 + seed * 1.9) * q)[:, None] + o * (sway * L * .30 * np.sin(q * 6.1 + seed * 1.1) * q)[:, None]
    if flat: strand(C, w * np.interp(q, [0, .12, .6, 1], [.55, 1, .72, .10]), o, place, .55, .0012, seed=seed)
    else: tube(C, w * np.interp(q, [0, 1], [1, .35]), place, "thread", 5, 6)
    if end_: pearl(C[-1], w * 1.9, end_, 8)
    return C


def swinging(b, o, L, w, place, seed=0, n=5, lean=.10, joint=None, **kw):
    """arm() on a chain: it hangs from b and leans outwards a little"""
    d = unit(-Z_ + np.asarray(o, float) * lean); soft.swing(b, d, L, n, lambda P: arm(P[0], o, L, w, place, seed, d, **kw), dict(damping=.35, dragCoefficient=.3), joint)


if which == "helm":
    dark_inside(p.S3, off=-.012, low=1.60); cowl(p.M1, .012, .93, -.006, p.S1); AW = .92; low = lambda a: np.where(np.abs(a) < AW, 1.846 - .02 * (np.abs(a) / AW) ** 2, 1.630 + (1.800 - 1.630) * np.exp(-((np.abs(a) - AW) / .16) ** 2)); skull(low, .012, p.M1, rows=20, cols=65)
    a = np.linspace(-.98, .98, 31); k = np.linspace(0, 1, 13)[:, None]; low_ = 1.585 + .030 * np.abs(a) + .010 * np.sin(a * 13); P = head(np.broadcast_to(a, (13, 31)), 1.758 + (low_[None] - 1.758) * k, .022 + .012 * k + .005 * np.sin(a[None] * 12 + 1) * k, .030 * np.sin(np.pi * np.clip(k + .2, 0, 1))); slab(P, .0025, p.S4, "veil", None, hn(P)); tube(P[0], .0035, p.S1, "rim", 6, 9); beads(P[-1] - Z_ * .003, .0048, p.S1, 2.6)          # the veil under the eyes
    for sd in (1, -1): x = np.linspace(.12, .56, 11); E_ = np.stack([head(sd * x, 1.792 + e * .0105 * np.sin(np.pi * np.clip((x - .08) / .52, 0, 1)) ** .7 + .012 * (x - .3), .004, .012) for e in (1, .4, -.4, -1)]); face(E_, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 11)[None], (4, 11)), np.broadcast_to(np.linspace(.8, .2, 4)[:, None], (4, 11))), -1), hn(E_), "eye")
    C0 = np.array([0, .012, 1.868]); hem = bell(C0, (0, -.06, 1), .232, .150, p.M2, 97, 22, 16, .12, .98, p.S2, .005)
    q = np.linspace(-1, 1, 65); zz = np.linspace(0, TAU, 65); beads(np.array([hem(x, .955)[0] - Z_ * .006 for x in zz]), .0052, p.S1, 3.4)
    for i in range(4): g = TAU * (i + .5) / 4; m = np.linspace(0, TAU, 25); c = C0 + np.array([math.cos(g) * .070, math.sin(g) * .070 - .012, .137]); tube(c + np.stack([np.cos(m) * .034 * (1 + .25 * np.cos(m - g)), np.sin(m) * .034 * (1 + .25 * np.cos(m - g)), -.020 * np.cos(m - g) - .004], -1), .0058, p.S5, "ring", 7, 6)                 # the four rings of its heart shine through the top
    for i in range(30):                                             # arms all round; before the face only short threads
        x = TAU * i / 30; b, o = hem(x, .90 - .10 * (i % 2)); front = -o[1]
        if front > .82: arm(b, o, .050 + .020 * (i % 2), .0020, p.S5, i, flat=False, end_=p.S5); continue
        side = max(0, (front - .2) / .62) if front > .2 else 0; L = (.340 if i % 2 else .255) * (1 - .45 * side) + .03 * math.sin(i * 2.4); arm(b, o, L, .0155 if i % 2 else .0028, p.S2 if i % 2 else p.S5, i, out=.05, flat=bool(i % 2), end_=None if i % 2 else p.S5)
    for i, x in enumerate((-2.55, -2.95, 2.95, 2.55, 3.14)): b = head(np.array(x), np.array(1.835), .055); arm(b, nr(np.array(x)), .300 + .03 * (i % 3), .0230, p.S2, 40 + i, out=.10)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .10)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.78), dist=2.9)
elif which == "chest":
    for m, hf in ((.80, .76), (-.80, .76), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.075, .965, .006, p.S4, .004, .004, 9)
    for m in (.54, -.54): soft_panel(m, .20, 1.080, .430, .030, p.S4, .046, .008, 7, grow=0, cols=7)          # edge to edge: layers of cloth do not stop at each other
    for m, hf, z1, o_ in ((1.24, .50, .470, .030), (-1.24, .50, .470, .030), (2.20, .46, .420, .034), (-2.20, .46, .420, .034)): soft_panel(m, hf, 1.080, z1, o_, p.M1, .058, .016, 7, point=-.05, cols=11, grow=0, free=1 if abs(m) < 1.8 else .12)
    soft_panel(0, .34, 1.085, .410, .034, p.M1, .040, .006, 3, point=.05, grow=0); soft_panel(np.pi, .48, 1.085, .380, .036, p.M1, .056, .010, 3, point=.06, cols=11, grow=0, free=.12)
    for i, (z0, z1, o_, pl) in enumerate(((1.420, 1.270, .018, p.M1), (1.545, 1.385, .030, p.M1))):          # two capes with a scalloped, pearled hem
        a = np.linspace(-np.pi, np.pi, 97); k = np.linspace(0, 1, 13)[:, None]; low = z1 + .018 * np.cos(a * 9) + .022 * np.cos(a); T = np.broadcast_to(a, (13, 97)); Z_r = z0 + (low[None] - z0) * k; zl = np.linspace(z0, z1 - .06, 14); R_ = [skin(a[None], np.array([z_]), o_ + .010, False)[0] for z_ in zl]; G = np.zeros((13, 97, 3))
        for c_ in range(97): Q = np.array([x[c_] for x in R_]); G[:, c_] = np.stack([np.interp(-Z_r[:, c_], -zl, Q[:, e]) for e in range(3)], -1)
        G = G + nr(T) * (.006 * np.cos(a * 9)[None] * k)[..., None]; slab(G, .004, pl, "cape", None, nr(T)); tube(G[-1], .0032, p.S1, "hem", 5, 6); [pearl(G[-1, 5 + 97 * 0 + int(j * 96 / 9)] - Z_ * .010 if 5 + int(j * 96 / 9) < 97 else G[-1, -1], .0075, p.S5, 8) for j in range(9)]
    collar(1.490, 1.640, .014, p.M1, p.S1, .030); beads(np.array([skin(np.array([[x]]), np.array([1.500]), .040, False)[0, 0] for x in np.linspace(-np.pi, np.pi, 41)]), .0075, p.S1, 2.3)
    # on the breast a small jelly of light, its arms over the robe
    c = on_body(0, 1.318, .064); hem = bell(c, (0, -.35, 1), .064, .058, p.M2, 41, 11, 9, .14, .8, p.S2, .003); Q_ = [x for x in np.linspace(0, TAU, 10)[:-1] if hem(x)[1][1] < .25]; [swinging(*hem(x, .75), .190 + .04 * (i % 3), .0105 if i % 2 else .0020, p.S2 if i % 2 else p.S5, i, 4, .04, flat=bool(i % 2), sway=.14) for i, x in enumerate(Q_[::2])]; [arm(*hem(x, .75), .080, .0105, p.S2, i, n=9, sway=.14) for i, x in enumerate(Q_[1::2])]
    lathe([(0, .068), (.010, .066), (.014, .058), (.010, .050)], p.S1, c, (0, -.35, 1), 12); [tube(sag(c + [sd * .006, -.012, .060], on_body(sd * .92, 1.440, .052), .018, 15), .0030, p.S1, "chain", 5, 6) for sd in (1, -1)]
    th = np.linspace(-np.pi, np.pi, 73); zz = np.linspace(1.165, 1.062, 9); P = np.stack([skin(th[None], np.array([z]), .024 + .004 * math.sin(math.pi * q), False)[0] for z, q in zip(zz, np.linspace(0, 1, 9))]); slab(P, .005, p.S4, "sash", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(th[None] * 2.5), np.linspace(.95, .55, 9)[:, None]), -1), np.broadcast_to(nr(th)[None], P.shape)); [tube(P[e] , .0036, p.S1, "rim", 5, 7) for e in (0, -1)]
    for sd in (1, -1):                                              # strings of pearls and arms at the hips
        for j, dr in enumerate((.055, .105)): beads(np.array([skin(np.array([[sd * x]]), np.array([1.062 - dr * math.sin((x - .30) / 1.15 * np.pi)]), .050 + .006 * j)[0, 0] for x in np.linspace(.30, 1.45, 15)]), .0062, p.S1, 2.5)
        for i, (x, L) in enumerate(((.46, .44), (.68, .52), (1.44, .40), (1.62, .50))): b = skin(np.array([[sd * x]]), np.array([1.066]), .052 + .022 * (x > 1))[0, 0]; swinging(b, nr(np.array(sd * x)), L, .0165 if i % 2 else .0026, p.S2 if i % 2 else p.S5, 7 * i + sd, 5, .10 + .08 * (x > 1), sway=.07, flat=bool(i % 2), end_=None if i % 2 else p.S5)
        lames(sd, ((.095, .240, .098, .106, 1.75),), p.M1, rim=.0036); D1 = np.array(d1) * [sd, 1, 1]; o = out_sh(sd, 0)      # shoulders: a bell on each, arms down the sleeve
        b = on_sh(sd, .040, 0, .128); hem = bell(b, unit(o * 1.0 + Z_ * .55 - D1 * .15), .148, .104, p.M2, 57, 15, 11, .14, 1.0, p.S2, .004, seed=sd); lathe([(.030, .100), (.022, .108), (.012, .112), (0, .113)], p.S1, b, unit(o * 1.0 + Z_ * .55 - D1 * .15), 14)
        for i in range(15):
            x = TAU * i / 15; b_, o_ = hem(x, .86)
            if np.dot(o_, D1) < -.25: continue
            if i in ((3, 8) if sd > 0 else (4, 11)): swinging(b_, unit(o_ + o * .6), .27, .0130 if i % 2 else .0024, p.S2 if i % 2 else p.S5, 60 + i, 4, .25, flat=bool(i % 2), end_=None if i % 2 else p.S5); continue
            arm(b_, unit(o_ + o * .6), (.250 if i % 2 else .200) * (1 - .25 * abs(o_[1])), .0130 if i % 2 else .0022, p.S2 if i % 2 else p.S5, 60 + i, unit(D1 * .75 - Z_ * .8), .10, flat=bool(i % 2), n=15, end_=None if i % 2 else p.S5)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show
    end(target=(0, .02, 1.04), dist=3.5)
elif which == "hands":
    U = np.array(S.UP); O = np.array(S.OUT); D_ = np.array(S.SIDE); q = np.linspace(-np.pi, np.pi, 49); kk = np.linspace(0, 1, 14)                   # a sleeve that opens like a bell, scalloped, arms from its mouth
    R = np.interp(kk, [0, .3, .7, 1], [.074, .078, .094, .122]); G = np.array([[np.array(S.W) + U * (.225 - .205 * k_ - .035 * k_ ** 2 * (1 - math.cos(x)) * .5 + .010 * k_ ** 3 * math.cos(x * 9)) + (O * math.cos(x) + D_ * math.sin(x)) * (r_ * (1 + .035 * k_ * math.cos(x * 9)) + .012 * k_ * (1 - math.cos(x)) * .5) for x in q] for k_, r_ in zip(kk, R)]); n = np.array([[O * math.cos(x) + D_ * math.sin(x) for x in q]] * 14)
    slab(G, .004, p.M1, "sleeve", None, n); tube(G[-1], .0032, p.S1, "hem", 6, 6); tube(G[0], .0030, p.S1, "hem", 6, 6)
    for i, j in enumerate(range(4, 46, 4)): arm(G[-1, j] - n[-1, j] * .008, n[-1, j], .085 + .035 * (i % 2), .0085 if i % 2 else .0018, p.S2 if i % 2 else p.S5, i, -U, .12, n=11, flat=bool(i % 2), end_=None if i % 2 else p.S5)
    beads(G[4, ::2] + n[4, ::2] * .006, .0056, p.S1, 2.4); h = on_hand(.045, 0, .006)
    if h: hem = bell(h[0], h[1], .024, .018, p.M2, 25, 7, 7, .1, 1.0, None, .002); [tube(np.array([h[0] + s_ * np.array(S.SIDE) * .5 - U * .01 * 0, h[0] - U * .030 + s_ * np.array(S.SIDE)]), .0020, p.S5, "thread", 5, 6) for s_ in (-.020, 0, .020)]
    end()
elif which == "feet":
    coil(shin_ax(.455, .115), S.Y, S.X, -2.8, -2.8 + TAU * 5.0, .05, .93, .0260, .004, p.S4, 300, .0032, .0022); wrap(shin_ax(.440, .190), S.Y, S.X, 0, 1.35, .022, p.M1, 13, 25, belly=.006, drop=.050, keel=.006); dr = lambda s: np.array(S.Y * math.cos(s) + S.X * math.sin(s)); sh = lambda z, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .06) + o)))(Vector((-.153, .062, z)), S.Y * math.cos(s) + S.X * math.sin(s))
    coil(shin_ax(.402, .394), S.Y, S.X, -math.pi, math.pi, 0, 1, .0060, .032, p.S1); b = sh(.372, 0, .034); hem = bell(b, unit(Z_ + dr(0) * .5), .050, .046, p.M2, 37, 10, 9, .14, .85, p.S2, .003); [arm(*hem(x, .7), .100 + .03 * (i % 2), .0075 if i % 2 else .0017, p.S2 if i % 2 else p.S5, i, n=11, flat=bool(i % 2)) for i, x in enumerate(np.linspace(0, TAU, 8)[:-1]) if np.dot(hem(x)[1], dr(0)) > -.2]
    for i in range(3): y0, y1 = -.015 - .046 * i, -.078 - .044 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, 1.20 - .1 * i, .005 + .002 * (2 - i), p.M1, 6, 17, belly=.002, rimr=.0026, thick=.0035, drop=.012)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.M1, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    r0 = knee(p.M1); F, D_ = np.array(S.F), np.array(S.D); c = np.array(S.KNEE + S.F * (r0 + .006)); bell(c - F * .004, F, .040, .024, p.M2, 33, 8, 9, .1, 1.0, None, .003); end()
elif which == "staff":                                              # a jelly that floats over the shaft in a ring of silver, its arms wound down the wood
    shaft(-.62, .50, .0135, p.S4, .006, vs=1.6); grip(-.105, .105, .0175, p.S3, flat=1.0, turns=12); lathe([(0, -.700), (.012, -.690), (.020, -.660), (.0190, -.640), (.0140, -.602)], p.S1, seg=14); pearl((0, 0, -.706), .0130, p.S5, 12)
    for z in (.17, .47): lathe([(.0145, z - .012), (.021, z - .006), (.023, z), (.021, z + .006), (.0145, z + .012)], p.S1, seg=16)
    q = np.linspace(0, 1, 33)                                       # a shepherd's crook of silver holds it by its top
    th = np.interp(q, [0, 1], [-.35, 3.35]); R_ = .205; C = np.stack([-R_ + .100 + R_ * np.cos(np.pi - th) * -1 * 1.0, 0 * q, .720 + R_ * 1.12 * np.sin(th)], -1); C = np.concatenate([[[0, 0, .485], [.010, 0, .530], [.055, 0, .590]], C]); tube(C, np.interp(np.linspace(0, 1, len(C)), [0, .5, 1], [.0140, .0120, .0050]), p.S1, "crook", 9, 6)
    e = C[-1]; m = np.linspace(0, 1, 23); tube(e + np.stack([.030 * (1 - np.cos(m * 6.5)) * (1 - .4 * m), 0 * m, -.030 * np.sin(m * 6.5) * (1 - .4 * m)], -1), .0050 * (1 - .5 * m), p.S1, "curl", 7, 6)
    top = np.array([C[:, 0].min() * .5 + C[:, 0].max() * .5, 0, C[:, 2].max()]); tube(np.array([top, top - Z_ * .020, top - Z_ * .042]), .0028, p.S1, "thread", 5, 6); c = top - Z_ * .175; hem = bell(c, Z_, .148, .128, p.M2, 81, 20, 14, .14, 1.0, p.S2, .005); lathe([(.0, .142), (.012, .140), (.020, .130), (.030, .122)], p.S1, c, (0, 0, 1), 14)
    for i in range(4): g = TAU * (i + .5) / 4; mm = np.linspace(0, TAU, 21); tube(c + np.stack([math.cos(g) * .048 + np.cos(mm) * .024, math.sin(g) * .048 + np.sin(mm) * .024, .117 - .010 * np.cos(mm - g) + 0 * mm], -1), .0046, p.S5, "ring", 6, 6)
    def arms(ws, n_, seed):                                         # what one chain carries: a frilled ribbon and thin threads of light beside it
        def draw(P):
            m = np.linspace(0, 1, 31); C = np.stack([np.interp(m * (len(P) - 1), range(len(P)), P[:, a_]) for a_ in range(3)], -1); s_ = unit(np.cross(Z_, n_))
            for w_, dx, r_ in ws: Q = C + s_ * (dx + .010 * np.sin(m * 9 + seed + dx * 200) * m)[:, None] + n_ * (.006 * np.sin(m * 7 + seed) * m)[:, None]; (strand(Q, w_ * np.interp(m, [0, .15, .7, 1], [.6, 1, .8, .12]), np.broadcast_to(n_, Q.shape), r_, .15) if r_ is p.S2 else tube(Q, w_ * (1 - .5 * m), r_, "thread", 5, 6))
        return draw
    for i in range(6): x = TAU * i / 6 + .2; b, o = hem(x, .84); n_ = unit(np.array([o[0], o[1], 0])); soft.swing(b, -Z_ + n_ * .12, .270 + .040 * math.sin(i * 2.1), 5, arms(((.0150, 0, p.S2), (.0028, .026, p.S5), (.0028, -.026, p.S5)), n_, i), joint=2)
    for i in range(3): g = TAU * i / 3; n_ = np.array([math.cos(g), math.sin(g), 0]); soft.swing(c + n_ * .032 + Z_ * .02, -Z_ + n_ * .05, .360, 5, arms(((.0230, 0, p.S2),), n_, 50 + i), joint=2)
    z = np.linspace(.490, .140, 61); g = np.linspace(0, TAU * 2.6, 61); strand(np.stack([.0185 * np.cos(g), .0185 * np.sin(g), z], -1), .0120 * np.interp(np.linspace(0, 1, 61), [0, .8, 1], [1, .8, .1]), np.stack([np.cos(g), np.sin(g), 0 * g], -1), p.S2, .15)
    soft.save_weapon()
    end(views=FACE_V, target=(0, 0, .22), dist=3.7)
else:                                                               # branched coral that holds a pearl
    lathe([(0, -.150), (.012, -.144), (.017, -.128), (.014, -.112), (.011, -.104)], p.S1, seg=14); shaft(-.110, .130, .0110, p.M2, .004, .0006, 2.4); grip(-.072, .072, .0145, p.S3, flat=1.0, turns=9); lathe([(.0110, .092), (.020, .102), (.016, .114), (.022, .126), (.012, .142)], p.S1, seg=16)
    q = np.linspace(0, 1, 17); tube(np.stack([.012 * np.sin(q * 5), .006 * np.sin(q * 4), .120 + .110 * q], -1), .0125 - .0015 * q, p.M2, "stem", 8, 8); c = np.array([0, 0, .318])
    for i in range(5): g = TAU * i / 5 + .3; o = np.array([math.cos(g), math.sin(g), 0]); m = np.linspace(0, 1, 13); C = np.array([0, 0, .215]) + o * (.062 * np.sin(m * 2.5))[:, None] * 1.0 + Z_ * (.175 * m)[:, None]; tube(C, .0088 - .0030 * m, p.M2, "branch", 7, 7); pearl(C[-1], .0070, p.M2, 8); coral(C[7], o * .9 + Z_ * .8, .036, .0054, p.M2, i, 1, .7); coral(C[3], o * 1.0 + Z_ * .1, .026, .0050, p.M2, i + 9, 1, .7)
    pearl(c, .0400, p.S5, 24); [arm(np.array([.014 * math.cos(g), .014 * math.sin(g), .112]), np.array([math.cos(g), math.sin(g), 0]), .100 + .03 * (i % 2), .0075 if i % 2 else .0016, p.S2 if i % 2 else p.S5, i, n=13, out=.16, flat=bool(i % 2), end_=None if i % 2 else p.S5) for i, g in enumerate(np.linspace(0, TAU, 7)[:-1])]; end(views=FACE_V, target=(0, 0, .12), dist=1.6)
