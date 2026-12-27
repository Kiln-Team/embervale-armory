"""Blender (headless): the Lilypad Warden, the farmer of the ponds: a lily pad for a hat with a flower and a small frog on it, rolled-up blue jacket,
a rain cape of reed, a creel, a jar of fireflies: make.py -- hat|chest|hands|feet|legs. -> glb/, work/"""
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


def lily(c, up, r, seed=0):
    """a water lily: three whorls of petals, its heart lit"""
    up = unit(np.asarray(up, float)); s = unit(np.cross(up, (0, 1, .1))); t = np.cross(up, s); c = np.asarray(c, float)
    for w_, (cnt, el, L, wd) in enumerate(((9, .12, 1.0, .34), (8, .62, .86, .30), (6, 1.08, .64, .25))):
        for i in range(cnt): g = TAU * (i + .5 * (w_ % 2)) / cnt + seed; o = s * math.cos(g) + t * math.sin(g); d = o * math.cos(el) + up * math.sin(el); petal(c + o * r * .08, d, up * math.cos(el) - o * math.sin(el), r * L, r * wd, p.S2, curl=-.10, cup=.35, thick=.0016, rows=8, cols=5, sharp=.6)
    lathe([(r * .15, 0), (r * .19, r * .14), (r * .12, r * .24), (0, r * .26)], p.S5, c, up, 12); [tube(np.stack([c + (s * math.cos(g) + t * math.sin(g)) * r * .14, c + (s * math.cos(g) + t * math.sin(g)) * r * .22 + up * r * .30]), np.array([r * .020, r * .030]), p.S5, "stamen", 4, 5) for g in np.linspace(0, TAU, 12)[:-1]]


def frog(c, up, fwd, r):
    """a small green frog that sits and looks out"""
    up, f = unit(np.asarray(up, float)), np.asarray(fwd, float); f = unit(f - up * f.dot(up)); s = np.cross(up, f); c = np.asarray(c, float); G = lambda x, y, z: c + (s * x + f * y + up * z) * r
    q = np.linspace(-1, 1, 13); w_ = np.sqrt(np.clip(1 - np.abs(q) ** 2.4, .004, 1)); loft(np.array([G(0, .95 * x, .62 + .34 * x) for x in q]), s, unit(up - f * .35), r * .74 * w_ * np.interp(q, [-1, 0, .6, 1], [.8, 1, .96, .9]), r * .50 * w_, p.S4, "frog", 5, 14)
    for sg in (1, -1):
        e = G(sg * .42, .62, 1.12); pearl(e, r * .235, p.S4, 12, unit(s * sg + f * .5 + up * .3)); lathe([(r * .165, -.02 * r), (r * .150, .055 * r), (0, .095 * r)], p.S1, e + unit(s * sg * .8 + f * .75 + up * .2) * r * .17, unit(s * sg * .8 + f * .75 + up * .2), 12); lathe([(r * .080, 0), (r * .06, .035 * r), (0, .045 * r)], p.S3, e + unit(s * sg * .8 + f * .75 + up * .2) * r * .245, unit(s * sg * .8 + f * .75 + up * .2), 9)
        m = np.linspace(0, 1, 9); tube(np.array([G(sg * (.50 + .42 * math.sin(x * 2.8)), -.45 + .95 * x - .55 * x ** 2, .55 - .45 * x + .35 * math.sin(x * 3.1)) for x in m]), r * np.interp(m, [0, .3, 1], [.30, .26, .11]), p.S4, "leg", 8, 6); tube(np.array([G(sg * (.42 + .16 * x), .55 + .18 * x, .58 - .52 * x) for x in m]), r * (.15 - .05 * m), p.S4, "leg", 7, 6)
        [tube(np.stack([G(sg * .58, .73, .07), G(sg * (.58 + .20 * a), .73 + .24, .05)]), np.array([r * .06, r * .085]), p.S4, "toe", 5, 5) for a in (-1, 0, 1)]; [tube(np.stack([G(sg * .92, -.02, .08), G(sg * (.92 + .22 * a), .32, .05)]), np.array([r * .06, r * .09]), p.S4, "toe", 5, 5) for a in (-1, 0, 1)]
    x = np.linspace(-1, 1, 15); tube(np.array([G(.52 * a, 1.14 - .34 * a * a, .80 + .12 * a * a) for a in x]), r * .030, p.S3, "mouth", 5, 6)


if which == "hat":                                                  # a pad with its notch behind, the rim a little turned up, a crown under the flower
    a = np.linspace(-np.pi + .13, np.pi - .13, 97); k = np.linspace(0, 1, 20)[:, None]; R = .300 * (1 + .025 * np.sin(a * 5 + 1) + .018 * np.sin(a * 9)); r_ = .015 + (R[None] - .015) * k; z = 1.968 - .012 * k - .090 * np.clip((k - .30) / .5, 0, 1) ** 1.3 + .034 * np.clip((k - .80) / .20, 0, 1) ** 2 * 1.1 + .010 * np.sin(a[None] * 5 + .5) * k ** 2 + .006 * np.sin(a[None] * 11) * k ** 3; c0 = np.array([0, .018, 0]); T = a[None] * (1 - .06 * (1 - k))
    P = c0 + np.stack([r_ * np.sin(T), -r_ * np.cos(T), z + .012 * np.cos(T) * -k], -1); slab(P, .006, p.M1, "pad", np.stack(np.broadcast_arrays(.5 + .48 * a[None] / np.pi, .98 - .95 * k), -1), np.broadcast_to(Z_, P.shape), p.M2); tube(hoop(P), .0036, p.S4, "rim", 6, 8)
    for i in range(15): j = int(3 + i * 90 / 14); tube(P[2:-1, j] - Z_ * .0075, .0038 * (1.15 - k[2:-1, 0]), p.S4, "rib", 5, 8)
    th = np.linspace(-np.pi, np.pi, 49); q = np.linspace(0, 1, 7)[:, None]; H = head(np.broadcast_to(th, (7, 49)), 1.900 - .055 * q - .010 * np.cos(th)[None] * -q, .012); slab(H, .005, p.M2, "band", None, hn(H)); tube(H[-1], .0060, p.S3, "band", 6, 8)
    lily((.075, -.085, 1.950), (.35, -.75, 1), .098, .2); lily((.150, -.020, 1.925), (.9, -.25, 1), .052, .7); [petal(np.array([.105, -.070, 1.946]), d, (0, 0, 1), .070, .024, p.S4, curl=.2, cup=.2, thick=.002, rows=7, cols=5) for d in ((1, -.7, -.1), (-.2, -1, .0))]
    frog((-.105, -.085, 1.925), (-.12, -.15, 1), (-.35, -1, 0), .046)
    for sd in (1, -1): q = np.linspace(0, 1, 21); A0 = head(np.array(sd * 1.45), np.array(1.835), .012); B0 = np.array([sd * .010, -.075, 1.612]); C = A0 * (1 - q)[:, None] + B0 * q[:, None] + np.array([sd * .030, -.012, 0]) * np.sin(q * np.pi)[:, None]; tube(C, .0040, p.S3, "cord", 6, 9)
    pearl((0, -.080, 1.606), .0090, p.S1, 10); [tube(np.array([[0, -.080, 1.602], [x, -.088, 1.575], [x * 1.4, -.086, 1.545]]), .0032, p.S3, "cord", 5, 9) for x in (.008, -.010)]; end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .30)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .45))], target=(0, 0, 1.80), dist=2.8)
elif which == "chest":
    yoke(p.M1); soft_panel(0, .52, 1.085, .620, .016, p.M1, .046, .008, 4, pin=4, grow=0, cols=11); [soft_panel(sd * 1.17, .65, 1.085, .620, .016, p.M1, .046, .014, 5, pin=4, grow=0, cols=13) for sd in (1, -1)]; [soft_panel(sd * 2.48, .66, 1.085, .610, .016, p.M1, .046, .014, 5, pin=4, grow=0, cols=13, free=.12) for sd in (1, -1)]
    # the jacket: crossed in front, a dark band along the edge, sleeves rolled up
    a = np.linspace(-np.pi, np.pi, 81); zs = np.linspace(1.500, 1.075, 22); T = np.broadcast_to(a, (22, 81)); P = skin(T, zs, .012); slab(P, .005, p.M1, "jacket", None, nr(T)); lapel(1, .50, -.30, 1.505, 1.110, .026, .022, p.S3, None) if False else None
    for sd, x0, x1, o_ in ((-1, .46, -.34, .022), (1, .46, -.40, .030)): lapel(sd, x0, x1, 1.505, 1.110, .025, o_, p.S3, p.S4)
    P2, n2 = belt(1.090, .034, .026, p.S4); c = P2[40] + n2[40] * .008; [petal(c + X_ * sg * .006, (sg, -.1, .22 * (1 if sg > 0 else .6)), -Y_, .075, .026, p.S4, curl=.1, cup=.3, thick=.004, rows=8, cols=5) for sg in (1, -1)]; [band(np.stack([c - Z_ * .02 * y + X_ * sg * .012 * y - Y_ * .003 * y for y in np.linspace(0, 8, 9)]), np.broadcast_to(-Y_, (9, 3)), .015, p.S4, "tie", thick=.004) for sg in (1, -1)]
    # the rain cape: rows of reed over the shoulders and down the back
    rng = np.random.default_rng(8)
    for j, (z0, L, off) in enumerate(((1.400, .260, .036), (1.450, .230, .046), (1.500, .200, .056), (1.545, .165, .062))):
        cnt = 62 - 4 * j
        for i in range(cnt):
            x = -np.pi + TAU * (i + .5 * (j % 2)) / cnt; fr = math.cos(x)
            if fr > .72 - .10 * j and j < 3: continue
            L_ = L * (1.0 - .30 * max(fr, 0) + .55 * max(-fr, 0)) * rng.uniform(.86, 1.10); q = np.linspace(0, 1, 6); z_ = np.maximum(z0 - L_ * q, .6); C = np.array([skin(np.array([[x + .04 * rng.normal() * y]]), np.array([zz]), off + .020 * y, False)[0, 0] for zz, y in zip(z_, q)]); s = unit(np.cross(nr(np.array(x)), Z_)); leafy(C, s * (.0125 * np.interp(q, [0, .4, 1], [.75, 1, .12]))[:, None], nr(np.array(x)), p.M2, "reed", cup=.10, thick=.0025, cols=3)
    for z_, o_ in ((1.530, .074), (1.440, .062)): tube(np.array([skin(np.array([[x]]), np.array([z_]), o_, False)[0, 0] for x in (np.linspace(-np.pi, np.pi, 41) if z_ > 1.5 else np.linspace(.80, TAU - .80, 35))]), .0048, p.S3, "cord", 6, 9)
    C = np.concatenate([skin(np.array([[x]]), np.array([1.565]), .030, False)[0] for x in np.linspace(-np.pi, np.pi, 49)]); Tn = unit(np.gradient(C, axis=0)); N_ = nr(np.linspace(-np.pi, np.pi, 49)); loft(C, np.cross(Tn, N_), N_, .026, .015, p.S2, "scarf", 3, 10); b = on_body(.10, 1.545, .060); [petal(b, (sg * .8 + .2, -.3, -.8), -Y_, .095, .030, p.S2, curl=.1, cup=.2, thick=.004, rows=8, cols=5) for sg in (1, -1)]; lathe([(.017, -.008), (.020, .004), (.012, .012), (0, .013)], p.S2, b, (0, -1, .1), 12)
    # the creel on the left hip with a fish's tail out of it, the jar of fireflies on the right
    q = np.linspace(-1, 1, 11); m = n2[25]; b = P2[25] + m * .052 - Z_ * .085; t = unit(np.cross(Z_, m)); w_ = np.interp(q, [-1, -.7, 0, .7, 1], [.72, .92, 1.0, .86, .70]); loft(b + Z_ * (.078 * q)[:, None], t, m, .068 * w_, .046 * w_, p.S4, "creel", 5, 18, .8); [ring(b + Z_ * z_, Z_, .068 * s_, .0045, p.S3, .046 * s_) for z_, s_ in ((.078, .70), (.050, .88), (-.055, .92))]; lid = b + Z_ * .084; loft(lid + Z_ * np.array([-.004, .004, .010])[:, None], t, m, np.array([.056, .054, .030]), np.array([.038, .036, .020]), p.S4, "lid", 3, 16)
    f = lid + t * .030 + Z_ * .004; tube(np.stack([f - Z_ * .02, f + Z_ * .035 + t * .012, f + Z_ * .060 + t * .022]), np.array([.013, .008, .005]), p.S1, "fish", 7, 6); [petal(f + Z_ * .056 + t * .020, unit(Z_ + t * g), m, .046, .014, p.S1, curl=0, cup=.05, thick=.002, rows=6, cols=5) for g in (1.3, -.35)]
    J0 = P2[55] + n2[55] * .042; tube(np.stack([P2[55] + n2[55] * .010, J0]), .0036, p.S3, "strap", 6, 4)
    def jar(P): j_ = P[-1]; tube(np.stack([P[0], P[1], j_ + Z_ * .046]), .0030, p.S3, "strap", 6, 9); lathe([(0, -.044), (.026, -.042), (.031, -.030), (.031, .014), (.022, .026), (.021, .032)], p.S5, j_, seg=16); lathe([(.024, .030), (.025, .044), (.018, .048), (0, .049)], p.S4, j_, seg=14); [ring(j_ + Z_ * z_, Z_, .0322, .0022, p.S3) for z_ in (-.030, .012)]; [tube(np.stack([j_ + np.array([math.cos(g), math.sin(g), 0]) * .0335 + Z_ * z_ for z_ in (-.034, -.008, .016)]), .0018, p.S3, "net", 5, 9) for g in np.linspace(0, TAU, 7)[:-1]]
    soft.swing(J0, -Z_ + n2[55] * .06, .115, 4, jar)
    for i in (33, 47): b = P2[i] + n2[i] * .012; [petal(b - Z_ * .01, unit(-Z_ + X_ * g * .3 + n2[i] * .15), n2[i], .085, .018, p.S4, curl=.15, cup=.15, thick=.002, rows=7, cols=5) for g in (-1, 0, 1)]                                 # herbs in the belt
    for sd in (1, -1):                                              # the rolled sleeve above the elbow
        x = np.linspace(-np.pi, np.pi, 33); D1 = np.array(d1) * [sd, 1, 1]
        for t_, r_ in ((.255, .074), (.278, .077)): C = np.array([on_sh(sd, t_, y, r_) for y in x]); loft(C, np.broadcast_to(D1, C.shape), np.array([out_sh(sd, y) for y in x]), .0145, .0065, p.S3, "cuff", 6, 8)
        T_ = np.linspace(.000, .262, 9); G = np.array([[on_sh(sd, t_, y, np.interp(t_, [0, .1, .262], [.090, .086, .074])) for y in x] for t_ in T_]); slab(G, .004, p.M1, "sleeve", None, np.array([[out_sh(sd, y) for y in x]] * 9))
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end()
elif which == "hands":                                              # bare-fingered: wraps of cloth, a reed bracelet, a small flower
    coil(arm_ax(0, 1), S.OUT, S.SIDE, -2.8, -2.8 + TAU * 3.4, .015, .165, .0170, .003, p.M1, 150, .0030, .0018); [coil(arm_ax(t, t + .001), S.OUT, S.SIDE, -math.pi, math.pi, 0, 1, .0055, .009, p.S3) for t in (.172, .020)]; coil(arm_ax(.058, .056), S.OUT, S.SIDE, -math.pi, math.pi, 0, 1, .0095, .010, p.M2)
    o = np.array(S.OUT); c = S.W + S.UP * .058; b = np.array(c + S.OUT * ((reach(c, S.OUT) or .04) + .014)); lily(b, o, .030); [petal(b, unit(np.array(S.UP) * g + o * .3), o, .040, .013, p.S4, curl=.2, cup=.2, thick=.002, rows=6, cols=5) for g in (1, -1)]; end()
elif which == "feet":                                               # high waders of oiled hide, folded over, straw sandals under them
    wrap(shin_ax(.430, .110), S.Y, S.X, 0, math.pi * .995, .012, p.M2 if False else p.S3, 14, 41, belly=.005, rimr=None, thick=.006); wrap(shin_ax(.448, .345), S.Y, S.X, 0, math.pi * .995, .036, p.M1, 6, 41, belly=.008, rimr=.0036, thick=.006); [coil(shin_ax(z, z - .001), S.Y, S.X, -math.pi, math.pi, 0, 1, .0070, .020, p.S4) for z in (.330, .135)]
    wrap(foot_ax(.020, -.170), S.Z, S.X, 0, 1.50, .007, p.S3, 10, 21, belly=.004, rimr=None, thick=.005)
    for y_ in (-.040, -.090, -.140): coil(foot_ax(y_, y_ - .001), S.Z, S.X, -1.45, 1.45, 0, 1, .0075, .013, p.M2)
    c = Vector((-.153, .062, .395)); d = (S.Y * math.cos(.9) + S.X * math.sin(.9)).normalized(); b = np.array(c + d * ((reach(c, d) or .07) + .036)); lily(b, np.array(d), .032); end()
else:                                                               # trousers rolled to the knee, a patch, a cord at the waist
    [coil(thigh_ax(0, 1), S.F, S.S, -math.pi, math.pi, k_, k_, .0150, o_, p.M1) for k_, o_ in ((-.10, .012), (-.165, .015))]; wrap(thigh_ax(.70, .40), S.F, S.S, .50, .50, .008, p.S2, 8, 13, belly=.003, rimr=.0022); knee(p.S3, 1.05, .054, .009, .003); end()
