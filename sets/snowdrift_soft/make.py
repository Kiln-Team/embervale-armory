"""Blender (headless): the Snowdrift Warden, the farmer of the summits: a knitted jersey with roses, a sheepskin waistcoat, a cap with ear flaps and a bobble, a lantern:
make.py -- hat|chest|hands|feet|legs. -> glb/, work/"""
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


def puff(c, r, seed=0, n=150, ln=None):
    """a bobble: threads out of a ball on all sides"""
    i = np.arange(n); z = 1 - 2 * (i + .5) / n; a = i * 2.39996; o = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], -1); lathe([(max(r * .55 * math.cos(x), 0), r * .55 * math.sin(x)) for x in np.linspace(-1.57, 1.57, 9)], p.S4, c, seg=12); t = unit(np.cross(o, (.3, .2, 1))); fur(np.array(c) + o * r * .40, t, o, ln or r * .68, r * .17, p.S4, seed, .1, rows=4)


def braid(C, r, place, n=None):
    """three strands plaited along C"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); e1 = unit(np.cross(T, Y_ + .01)); e2 = np.cross(T, e1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; w = TAU / (r * 9)
    for i in range(3): f = L * w + i * TAU / 3; tube(C + e1 * (r * .75 * np.sin(f))[:, None] + e2 * (r * .45 * np.sin(2 * f))[:, None], r * .62, place, "braid", 7, 12)


def lantern(c, h=.090, r=.030):
    c = np.array(c); lathe([(r * .9, -.004), (r * 1.15, 0), (r * 1.15, .006), (r * .85, .010)], p.S1, c - Z_ * h * .5, seg=12); lathe([(r * .74, .008), (r * .80, h * .3), (r * .80, h * .62), (r * .70, h * .80)], p.S5, c - Z_ * h * .5, seg=12, part="light"); lathe([(r * 1.12, h * .80), (r * 1.15, h * .84), (r * .70, h * 1.0), (r * .34, h * 1.10), (r * .34, h * 1.18), (0, h * 1.20)], p.S1, c - Z_ * h * .5, seg=12)
    for i in range(6): a = TAU * i / 6; tube(c + np.stack([r * .92 * math.cos(a) + 0 * np.arange(5), r * .92 * math.sin(a) + 0 * np.arange(5), np.linspace(-h * .48, h * .32, 5)], -1), .0022, p.S1, "bar", 5, 9)
    ring(c + Z_ * (h * .78), (0, -1, .1), .014, .0020, p.S1, n=17, sides=6)


if which == "hat":
    AW = 1.05; low = lambda a: np.where(np.abs(a) < .80, 1.836, 0) + np.where(np.abs(a) >= .80, 1.836 - .150 * np.exp(-((np.abs(a) - 1.50) / .34) ** 4) - .058 * sm(np.abs(a), 1.7, 2.3), 0)
    P, n = skull(low, .012, p.M1, rows=22, cols=97, rim=None, thick=.008); tube(P[-1], .0058, p.S2, "hem", 7, 6)
    # the turned-up brim of sheepskin, the lining of the flaps
    a = np.linspace(-np.pi, np.pi, 73); z0 = 1.838 - .040 * sm(np.abs(a), 1.6, 2.5); G = np.stack([head(a, z0 + e, .014 + o) for e, o in ((-.004, -.002), (-.010, .004), (0, .009), (.022, .010), (.040, .006), (.046, -.002))]); slab(G, .005, p.M2, "brim", None, hn(G))
    for j, (e, o) in enumerate(((.040, .008), (.030, .011), (.019, .012), (.008, .012), (-.003, .009))): b = np.linspace(-np.pi, np.pi, 78, False) + .04 * j; zb = 1.838 - .040 * sm(np.abs(b), 1.6, 2.5) + e; Q = head(b, zb, .013 + o); m = hn(Q); fur(Q, m, unit(np.stack([.35 * np.cos(b), .35 * np.sin(b), .55 - .27 * j + 0 * b], -1)), .027, .0095, p.S4, 100 * j, .42)
    for sd in (1, -1):
        b = np.linspace(1.10, 1.90, 13); Q = head(sd * b, low(b) + .010, .012); fur(Q, hn(Q), np.array([0, 0, -1.]), .030, .0095, p.S4, 500 + sd, .35)
        t = np.linspace(0, 1, 30); b0 = head(np.array(sd * 1.50), np.array(1.690), .018); C = b0 + np.stack([sd * (.012 * np.sin(t * 3)), -.050 * t ** 1.4, -.185 * t], -1); braid(C, .0095, p.S2); puff(C[-1] - Z_ * .016, .021, 7 + sd, 60)
    lathe([(.030, -.010), (.026, .004), (.014, .012), (0, .012)], p.S2, (0, 0, ZC + TOP + .010), seg=14); puff((0, .004, ZC + TOP + .050), .056, 1, 240)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, 0, 1.79), dist=2.1)
elif which == "chest":
    yoke(p.M1); soft_panel(0, .52, 1.085, .600, .012, p.M1, .046, .008, 4, pin=6, grow=0, cols=11); [soft_panel(sd * 1.17, .65, 1.085, .600, .012, p.M1, .046, .014, 5, pin=6, grow=0, cols=13) for sd in (1, -1)]; [soft_panel(sd * 2.48, .66, 1.085, .590, .012, p.M1, .046, .014, 5, pin=6, grow=0, cols=13, free=.12) for sd in (1, -1)]
    # the waistcoat: sheepskin, open in front, wool at every edge
    a = np.linspace(.42, TAU - .42, 71); zs = np.linspace(1.500, .930, 26); T = np.broadcast_to(a, (26, 71)); P = skin(T, zs, .026); n = nr(T); P = P + n * (.014 * np.linspace(0, 1, 26) ** 2)[:, None, None]; slab(P, .008, p.M2, "waistcoat", None, n)
    fur(P[-1][::1], n[-1][::1], -Z_, .050, .0130, p.S4, 10, .30); fur(P[-1][::2] + Z_ * .012, n[-1][::2], -Z_, .046, .0130, p.S4, 90, .45)
    for e in (0, -1):
        s = 1 if e == 0 else -1; q = np.linspace(0, 25, 44); C = np.stack([np.interp(q, range(26), P[:, e, i]) for i in range(3)], -1); nn = np.stack([np.interp(q, range(26), n[:, e, i]) for i in range(3)], -1); fur(C, nn, unit(np.stack([-s * np.ones(44), -.35 + 0 * q, -.45 + 0 * q], -1)), .044, .0125, p.S4, 200 + e, .45)
    for i, z_ in enumerate((1.330, 1.235, 1.140)):                      # toggles of horn on loops of cord
        for sd in (1, -1): x = np.linspace(.42, .10, 9); C = np.array([on_body(sd * y, z_, .036 + .004 * math.sin(j)) for j, y in enumerate(x)]); tube(C, .0032, p.S3, "loop", 6, 8); stud(on_body(sd * .50, z_, .040), nr(np.array(sd * .50)), .0100, p.S3, 10)
        b = on_body(0, z_, .042); q = np.linspace(-1, 1, 11); loft(b + np.stack([.034 * q, -.004 * (1 - q ** 2), .004 * q], -1), Z_, Y_, .0082 * (1.05 - .75 * np.abs(q) ** 2.5), .0072 * (1.05 - .75 * np.abs(q) ** 2.5), p.S1, "toggle", 10, 9)
    # a thick scarf: two turns, one end over the breast, one behind
    a = np.linspace(-np.pi, np.pi, 61)
    for j, (z_, off, r_, tl) in enumerate(((1.512, .034, .030, .012), (1.555, .030, .029, -.014), (1.592, .022, .024, .008))): C = np.concatenate([skin(np.array([[x]]), np.array([min(z_, 1.60)]), off, False)[0] for x in a]); C[:, 2] = z_ + tl * np.cos(a + j); T_ = unit(np.gradient(C, axis=0)); N_ = nr(a); loft(C, np.cross(T_, N_), N_, r_ * (1 + .07 * np.sin(a * 5 + j)), r_ * .72 * (1 + .07 * np.cos(a * 7 + j)), p.S2, "scarf", 1.6, 13, 1.0)
    for x0, z0_, L, off in ((-.52, 1.510, .300, .066),):
        k = np.linspace(0, 1, 20); C = np.array([on_body(x0 - .06 * y, max(z0_ - L * y, 1.12), off - .014 * y) for y in k]); C[:, 2] = z0_ - L * k; band(C, nr(np.full(20, x0)), .042, p.S2, "scarf", thick=.012, v=1.4); e = C[-1]; [tube(np.stack([e + X_ * x, e + X_ * x * 1.05 - Z_ * .022, e + X_ * x * 1.08 - Z_ * .046]), .0042, p.S2, "fringe", 5, 8) for x in np.linspace(-.036, .036, 7)]
    P2, n2 = belt(1.088, .0190, .044, p.S3); c = P2[40] + n2[40] * .004; ring(c, n2[40], .026, .0048, p.S1, .021)
    b = P2[52] + n2[52] * .040; tube(np.stack([P2[52] + n2[52] * .010, b + Z_ * .004]), .0040, p.S3, "strap", 6, 5); soft.swing(b, -Z_ + n2[52] * .10, .130, 4, lambda P: (tube(P[:3], .0030, p.S1, "chain", 5, 9), lantern(P[-1])))                                  # the lantern at the left hip
    q = np.linspace(-1, 1, 11)
    for i, wx, hz, dep in ((24, .050, .062, .034), (14, .042, .050, .030)): b = P2[i] - Z_ * .075 + n2[i] * (dep * .7); m = n2[i]; t = unit(np.cross(Z_, m)); w_ = np.interp(q, [-1, -.8, 0, .55, .72, .82, 1], [.35, .85, 1.05, .80, .42, .46, .62]); loft(b + Z_ * (hz * q)[:, None], t, m, wx * w_, dep * w_, p.M2, "bag", 4, 14, .7); ring(b + Z_ * hz * .72, Z_, wx * .44, .0040, p.S3, dep * .40 + .004)
    b = on_body(-2.45, 1.02, .075)                                      # a coil of rope
    for i in range(5): ring(b + nr(np.array(-2.45)) * (.007 * (i % 2)) + Z_ * (.003 * i), nr(np.array(-2.45)), .054 + .0065 * (i - 2), .0052, p.S3, .066 + .0065 * (i - 2), n=33, sides=7)
    for sd in (1, -1):                                              # wool at the armholes
        for j, t_ in enumerate((.090, .105)): x = np.linspace(-np.pi, np.pi, 40, False); fur(np.array([on_sh(sd, t_, y, .092) for y in x]), np.array([out_sh(sd, y) for y in x]), np.array(d1) * [sd, 1, 1], .050, .0130, p.S4, 300 + 60 * j + sd, .5)
        lames(sd, ((-.060, .110, .070, .106, 1.75),), p.M2, rim=.0030)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end()
elif which == "hands":
    a = np.linspace(-np.pi, np.pi, 41); kk = np.linspace(0, 1, 9); U, O, D_ = np.array(S.UP), np.array(S.OUT), np.array(S.SIDE)     # a knitted cuff turned over, wool along its edge
    R = np.array([.064, .070, .074, .076, .076, .075, .073, .070, .066]) ; G = np.array([[np.array(S.W) + U * (.190 - .120 * k) + (O * math.cos(x) + D_ * math.sin(x)) * r_ for x in a] for k, r_ in zip(kk, R)]); nn = np.broadcast_to(np.array([O * math.cos(x) + D_ * math.sin(x) for x in a])[None], G.shape); slab(G, .007, p.M1, "cuff", None, nn)
    for j in range(2): b = np.linspace(-np.pi, np.pi, 44, False) + .07 * j; m = np.array([O * math.cos(x) + D_ * math.sin(x) for x in b]); fur(np.array(S.W) + U * (.066 + .012 * j) + m * .066, m, -U, .040, .0110, p.S4, 40 * j, .5); fur(np.array(S.W) + U * (.190 - .008 * j) + m * .064, m, U, .034, .0105, p.S4, 400 + 40 * j, .5)
    end()
elif which == "feet":
    wrap(shin_ax(.420, .110), S.Y, S.X, 0, math.pi * .995, .012, p.M2, 14, 41, belly=.004, rimr=None, thick=.007)
    for j, z in enumerate((.425, .440, .452)):
        a = np.linspace(-np.pi, np.pi, 42, False) + .08 * j; b, nn = [], []
        for x in a: c = Vector((-.153, .062, z)); d = S.Y * math.cos(x) + S.X * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .07) + .020 - .004 * j))); nn.append(list(d))
        fur(np.array(b), np.array(nn), -Z_, .052, .0130, p.S4, 50 * j, .45)
    for sg in (1, -1): coil(shin_ax(.390, .130), S.Y, S.X, -2.6 * sg, (-2.6 + TAU * 2.0) * sg, .02, .98, .0068, .021, p.S3, 170)
    coil(shin_ax(.140, .130), S.Y, S.X, -math.pi, math.pi, 0, 1, .0120, .020, p.S2); wrap(foot_ax(.020, -.120), S.Z, S.X, 0, 1.50, .007, p.M2, 9, 19, belly=.003, rimr=.0028, thick=.005); end()
else:
    coil(thigh_ax(0, 1), S.F, S.S, -math.pi, math.pi, -.10, -.10, .0140, .010, p.S2); coil(thigh_ax(0, 1), S.F, S.S, -math.pi, math.pi, -.17, -.17, .0120, .009, p.M1)
    r0 = knee(p.M2, 1.10, .058, .010, .006); G = wrap(thigh_ax(.72, .44), S.F, S.S, .55, .50, .008, p.S2, 8, 13, belly=.003, rimr=.0022); end()
