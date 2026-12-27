"""Blender (headless): the Flameguard, the first keepers of the flame altars: soot-black iron with bronze edges over quilted cloth, a helm that hides the face, one grate of coals on the left shoulder:
make.py -- helm|chest|hands|feet|legs. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
from sculpt import *  # noqa
import kit3 as k3, soft, flame
from soft import soft_panel
which = sys.argv[-1]; OUT_ = ME if which != "hands" else os.path.join(ME, "glove", "cuff"); p = begin(OUT_, which); rnd = np.random.default_rng(11)


_end = end
def end(**k): _end(**{"size": int(os.environ.get("PX", 700)), **k})


def frame(n, up): n = unit(n); up = np.asarray(up, float); up = unit(up - n * up.dot(n)); return n, up, np.cross(up, n)
def rivet(c, n, r, place=None): lathe([(r * 1.12, -.0012), (r * 1.10, r * .22), (r * .92, r * .30), (r * .86, r * .52), (r * .50, r * .82), (0, r * .90)], place or p.S1, c, n, 7, "stud")
def resample(C, n): C = np.asarray(C, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, L[-1], n), L, C[:, i]) for i in range(3)], -1)


def slot(c, n, d, ln, hw, r=.0022, bend=.25, dark=None, rimp=None):
    """a breath cut into a plate, shaped like a small flame: dark, with a raised lip"""
    n, d, s = frame(n, d); q = np.linspace(0, TAU, 25); k = .5 - .5 * np.cos(q); w = hw * np.sin(np.pi * np.clip(k, 0, 1) ** .70) ** .85 * np.sign(np.sin(q)); O = np.array(c) + d * (ln * (k - .42))[:, None] + s * (w + bend * hw * np.sin(k * 4.6))[:, None]
    tube(O + n * r * .25, r, rimp or p.S2, "lip", 6, 9); m = O.mean(0); face(np.stack([O + n * .0006, np.broadcast_to(m + n * .0006, O.shape)]), np.stack(put(dark or p.S3, np.full((2, 25), .5), np.full((2, 25), .5)), -1), np.broadcast_to(n, (2,) + O.shape), "dark")


def buckle(c, n, d, w, h, r=.0030, tongue=True):
    """a bronze frame across a strap that runs along d"""
    n, d, s = frame(n, d); q = np.linspace(0, TAU, 25); x, y = [np.sign(f) * np.abs(f) ** .45 for f in (np.cos(q), np.sin(q))]; c = np.array(c); tube(c + s * (w * x)[:, None] + d * (h * y)[:, None] + n * r * .8, r, p.S1, "buckle", 7, 9); tube(np.stack([c - s * w * .9 + n * r * .4, c + s * w * .9 + n * r * .4]), r * .8, p.S1, "buckle", 6, 9)
    if tongue: tube(np.stack([c + n * r * .8, c + d * h * .5 + n * r * 1.9, c + d * h * 1.02 + n * r * 1.7]), r * .70, p.S1, "buckle", 6, 9)


def quilt(P, n, r, cu, cv, puff=.0060, uv=(.04, .56, .04, .96), kind="diamond", hem=None, part="quilt"):
    """a padded cloth over the grid P: cu, cv = how many cells across and along"""
    a, b = P.shape[:2]; u, v = np.meshgrid(np.linspace(0, 1, b), np.linspace(0, 1, a)); s = lambda x: np.abs(np.sin(np.pi * x)); h = np.minimum(s(u * cu + v * cv), s(u * cu - v * cv)) ** .55 if kind == "diamond" else s(u * cu) ** .85
    Q = P + n * (puff * h)[..., None]; m = lambda x: 1 - np.abs(x % 2 - 1); U_ = np.stack(put(r, uv[0] + (uv[1] - uv[0]) * m(u * 1.98), uv[2] + (uv[3] - uv[2]) * m(v * .99)), -1); face(Q, U_, n, part)
    if hem: [tube(Q[e] + n[e] * .0008, .0034, hem, "hem", 6, 6) for e in (0, -1)]
    return Q


if which == "helm":
    K_ = .020
    def H(a, z, off=0.0, keel=1.0): return head(a, z, off, K_ * keel)
    liner(p.S3, .097, .118, .134)
    ab = lambda a: np.abs((np.asarray(a, float) + np.pi) % TAU - np.pi)
    brow = lambda a: 1.777 + .020 * sm(ab(a), .02, .50) - .062 * sm(ab(a), .70, 1.45) - .036 * sm(ab(a), 1.6, 2.6)
    slit = lambda a: .0128 * sm(ab(a), .02, .13) * (1 - .55 * sm(ab(a), .30, .68)) * (1 - sm(ab(a), .66, .74)) - .016 * sm(ab(a), .70, .82) - .014 * (1 - sm(ab(a), .0, .07))
    # the skull: two halves, beaten, meeting under the band
    for sd in (1, -1):
        a = sd * np.linspace(0, np.pi, 41); k = np.linspace(0, 1, 24)[:, None]; top = ZC + TOP * .9993; z = top - (top - brow(a)[None]) * k ** 1.45; P = H(a[None], z, .0085, sm(k, 0, .8)); P[0] = P[0].mean(0); fl = .0022 * np.sin(a * 6)[None] ** 2 * sm(k, .15, .6) * (1 - sm(k, .8, 1)); P = P + hn(P) * fl[..., None]; armour(P, p.M1, thick=.005, bevel=.0010, part="skull", uv=np.stack(np.broadcast_arrays(np.linspace(.02, .47, 41)[None] + .25 * (1 - sd), .98 - .95 * k), -1))
    # the brow: a band of bronze that comes down as the nose
    a = np.linspace(-np.pi, np.pi, 121); wd = .0190 + .010 * np.exp(-(a / .16) ** 2); k = np.array([-.10, .06, .5, .94, 1.10])[:, None]; o = np.array([.0095, .0135, .0148, .0135, .0095])[:, None]; P = H(a[None], brow(a)[None] - .002 + wd[None] * (1 - k), o); slab(P, .003, p.S1, "brow", np.stack(np.broadcast_arrays(.02 + .96 * (1 - np.abs((np.linspace(0, 6, 121)) % 2 - 1))[None], .9 - .8 * k), -1), hn(P)); [tube(H(a, brow(a) - .002 + wd * x, .0125), .0024, p.S1, "rim", 6, 9) for x in (.04, .96)]
    for x in np.arange(.42, 3.1, .315):
        for sd in (1, -1): q = H(np.array(sd * x), brow(sd * x) + .0078, .0145); rivet(q, hn(q), .0046, p.S2)
    zz = np.linspace(1.800, 1.700, 17); k = np.linspace(0, 1, 17); w = np.interp(k, [0, .2, .5, .85, 1], [.0150, .0085, .0075, .0105, .0015]); C = H(0 * zz, zz, .0055 + .0030 * np.sin(k * np.pi)); loft(C, X_, unit(np.array([0, -1., .12])), w, .0110, p.S1, "nose", 6, 10, 1.0)
    # the face: one plate with a keel, the eyes a gap under the brow
    a = np.linspace(-1.32, 1.32, 61); k = np.linspace(0, 1, 26)[:, None]; zt = brow(a) - slit(a) - .002; low = 1.628 - .034 * np.exp(-(a / .36) ** 2) + .030 * sm(ab(a), .75, 1.32); z = zt[None] + (low - zt)[None] * k; ck = .0045 * np.exp(-((ab(a)[None] - .56) / .20) ** 2) * np.exp(-((k - .28) / .18) ** 2); P = H(a[None], z, .0035 + .0045 * np.sin(np.pi * k) + ck - .006 * sm(k, .72, 1) * np.exp(-(ab(a)[None] / .9) ** 2), 1.15); FACE, fn_ = armour(P, p.M2, part="face", thick=.004, bevel=.0010); tube(np.concatenate([P[:, 0], P[-1, 1:-1], P[::-1, -1]]) + 0, .0036, p.S1, "rim", 7, 9)
    i = np.where(ab(a) < .72)[0]; tube(P[0, i] + fn_[0, i] * .0012, .0026, p.S2, "lip", 7, 9)
    def on(a_, z_, o=0.0):                                          # a point of the face plate
        j = np.interp(a_, a, range(61)); zc = P[:, int(round(j)), 2]; i_ = np.interp(z_, zc[::-1], np.arange(26)[::-1]); i0, j0 = min(int(i_), 24), min(int(j), 59); f, g = i_ - i0, j - j0; mix = lambda G: (G[i0, j0] * (1 - f) + G[i0 + 1, j0] * f) * (1 - g) + (G[i0, j0 + 1] * (1 - f) + G[i0 + 1, j0 + 1] * f) * g; n = unit(mix(fn_)); return mix(P) + n * o, n
    for sd in (1, -1):
        for x, z_, L, t in ((.20, 1.668, .040, .10), (.345, 1.673, .046, .18), (.50, 1.680, .038, .28), (.635, 1.690, .026, .36)): c, n = on(sd * x, z_, .0003); slot(c, n, (sd * t, 0, 1), L * 1.12, .0052, .0020, bend=.35 * sd, rimp=p.S1)
        for x, z_ in ((1.20, 1.690), (1.20, 1.668), (.98, 1.655), (.74, 1.645), (.45, 1.632)): c, n = on(sd * x, z_, .0004); rivet(c, n, .0038)
        c = H(np.array(sd * 1.36), np.array(1.722), .0155); n = unit(c * [1, .6, 0]); lathe([(.0215, -.008), (.0220, -.001), (.0190, .0022), (.0150, .0016), (.0135, .0040), (.0070, .0068), (0, .0074)], p.S1, c, n, 22, "boss"); [tube(np.stack([c + n * .0025 + q_ * .0135, c + n * .0040 + q_ * .0185]), .0016, p.S2, "boss", 5, 9) for q_ in [np.cross(n, Z_) * math.cos(t) + Z_ * math.sin(t) for t in np.linspace(0, TAU, 9)[:-1]]]
    # the ember behind the eyes
    a = np.linspace(-.80, .80, 33); z = np.linspace(1.812, 1.742, 6)[:, None]; P2 = H(a[None], z, -.0075); face(P2, np.stack(put(p.S5, *np.broadcast_arrays(np.linspace(.03, .97, 33)[None], np.linspace(.95, .05, 6)[:, None])), -1), hn(P2), "fire")
    # the band over the crown and the low crest of flames
    t = np.linspace(.27, np.pi / 2 - .02, 20); f = H(0 * t, ZC + TOP * np.sin(t), .0095); t = np.linspace(np.pi / 2 - .02, -.40, 30); b = H(0 * t + np.pi, np.where(t > 0, ZC + TOP * np.sin(t), ZC + .20 * t), .0095); C = smoothline(np.concatenate([f, b]), 61, 14); T = unit(np.gradient(C, axis=0)); NN = np.cross(T, X_); NN = NN * np.sign((NN * (C - [0, 0, 1.75])).sum(-1, keepdims=True)); band(C, NN, .0150, p.S1, "band", .0025, .0045, 4)
    for sd in (1, -1):
        for i in range(4, 58, 6): rivet(C[i] + X_ * sd * .0095 + NN[i] * .0025, NN[i], .0040, p.S2)
    L_ = [.030, .044, .052, .066, .060, .078, .066, .080, .064, .072, .054, .056, .038, .034, .022]
    for i, L in enumerate(L_):
        j = 6 + i * 3.15; j0 = int(j); c, T_, N_ = C[j0], T[j0], NN[j0]; k = np.linspace(0, 1, 13)[:, None]; lean = .50 + .05 * i; D = c - N_ * .005 + N_ * L * (k - .12 * k ** 2) + T_ * L * (lean * k ** 1.6 + .16 * np.sin(k * 5.2) * k) + X_ * (.0075 * (-1) ** i * k ** 1.5); w = L * np.interp(k[:, 0], [0, .22, .55, .82, 1], [.40, .37, .22, .10, .004]); e1 = unit(np.gradient(D, axis=0)); blade_(D, unit(np.cross(X_, e1)), X_, w, .0105 * np.interp(k[:, 0], [0, .5, 1], [1, .72, .10]), p.S1, "flame", 11)
    # a flame on the brow
    for x0, x1, L, w, sw in ((0, .0, .066, .0125, .05), (.085, .185, .046, .0085, .07), (-.085, -.185, .046, .0085, -.07)):
        k = np.linspace(0, 1, 11); C = H(x0 + (x1 - x0) * k + sw * np.sin(k * 5.5) * (.4 + .6 * k), brow(0) + .018 + L * k, .0135 + .0020 * np.sin(k * 3.1)); n = hn(C); T_ = unit(np.gradient(C, axis=0)); s_ = unit(np.cross(T_, n)); leafy(C, s_ * (w * np.interp(k, [0, .3, .7, 1], [.75, 1, .5, .04]))[:, None], n, p.S1, "flame", .35, thick=.004, cols=9)
    # plates down the neck, each under the one above
    for i, (z1, z0, o0, o1) in enumerate(((1.694, 1.650, .0060, .0150), (1.660, 1.622, .0075, .0230), (1.632, 1.588, .0135, .0330))[::-1]):
        a = np.linspace(1.16 + .02 * i, TAU - 1.16 - .02 * i, 57); k = np.linspace(0, 1, 7)[:, None]; z = (z1 + (z0 - z1) * k) if i < 2 else (np.maximum(brow(a) + .004, z1)[None] * (1 - k) + z0 * k); P = H(a[None], z, o0 + (o1 - o0) * k ** 1.3); armour(P, p.M1, part="lame", thick=.004, rim=p.S1, r=.0032, sides="blr", uv=part_uv(7, 57, .30, .50))
        for x in np.linspace(1.42, TAU - 1.42, 9): q = H(np.array(x), np.array(z1 + (z0 - z1) * .55), o0 + (o1 - o0) * .45 + .0004); rivet(q, unit(q * [1, 1, 0]), .0036)
    # quilted cloth under the chin, bound in leather
    a, k = np.linspace(-np.pi, np.pi, 145), np.linspace(0, 1, 7)[:, None]; z = 1.668 + (1.585 - .019 * np.cos(a)[None] - 1.668) * k; R = np.interp(k, [0, .4, 1], [.095, .112, .136]) - (.004 + .020 * k) * sm(ab(a), 1.05, 1.50)[None]; P = np.stack(np.broadcast_arrays(R * np.sin(a)[None], .004 - R * 1.02 * np.cos(a)[None], z), -1); n = np.broadcast_to(unit(np.stack([np.sin(a), -np.cos(a), .25 + 0 * a], -1))[None], P.shape); Q = quilt(P, n, p.S4, 22, 1, .0085, (.04, .96, .04, .96), "rolls"); tube(Q[-1], .0042, p.S1 if 0 else p.S3, "hem", 7, 6)
    census(); end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .22)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, 0, 1.76), dist=1.75)
elif which == "chest":
    from mathutils.bvhtree import BVHTree
    F2 = flame
    # quilted sleeves and collar over the shirt
    T_ = BVHTree.FromPolygons([S.shirt.matrix_world @ v.co for v in S.shirt.data.vertices], [tuple(f.vertices) for f in S.shirt.data.polygons]); d1_, d2_ = (B.A1 - B.A0).normalized(), (B.A2 - B.A1).normalized()
    for sd in (1, -1):
        tt, q = np.linspace(.085, B.L1 + B.L2 - .010, 25), np.linspace(-np.pi, np.pi, 85); P, N_ = np.zeros((25, 85, 3)), np.zeros((25, 85, 3)); R = np.zeros((25, 85)); fr = []
        for i, t in enumerate(tt):
            c = B.A0 + d1_ * t if t < B.L1 else B.A1 + d2_ * (t - B.L1); kk = float(sm(t, B.L1 - .06, B.L1 + .06)); d = (d1_ * (1 - kk) + d2_ * kk).normalized(); e1 = d.cross(Vector((0, 1, 0))).normalized(); e2 = d.cross(e1); fr.append((c, e1, e2))
            for j, a in enumerate(q):
                o = e1 * math.cos(a) + e2 * math.sin(a); cc, oo = Vector((c.x * sd, c.y, c.z)), Vector((o.x * sd, o.y, o.z)); h = T_.ray_cast(cc + oo * .16, -oo, .16); R[i, j] = .16 - h[3] if h[0] else np.nan
        R = np.where(np.isnan(R), np.nanmedian(R, 1, keepdims=True), R); R = np.minimum(R, np.median(R, 1, keepdims=True) * 1.18)
        for _ in range(3): R[1:-1] = .5 * R[1:-1] + .25 * (R[2:] + R[:-2]); R = .5 * R + .25 * (np.roll(R[:, :], 1, 1) + np.roll(R[:, :], -1, 1)); R[:, -1] = R[:, 0]
        for i, (c, e1, e2) in enumerate(fr): o = np.array([np.array(e1) * math.cos(a) + np.array(e2) * math.sin(a) for a in q]); N_[i] = o * [sd, 1, 1]; P[i] = (np.array(c) + o * (R[i] + .0035)[:, None]) * [sd, 1, 1]
        thin = 1 - .75 * sm(tt, B.L1 + .10, B.L1 + .20); quilt(P, N_, p.S4, 14, 1, .0095 * thin[:, None], kind="rolls")
    z = np.linspace(1.612, 1.500, 7); th = np.linspace(-np.pi, np.pi, 145); TH = np.broadcast_to(th, (7, 145)); P = skin(TH, z, .012, False) + nr(TH) * (.006 * np.linspace(1, 0, 7) ** 2)[:, None, None]; Q = quilt(P, nr(TH), p.S4, 24, 1, .0080, (.04, .56, .04, .96), "rolls"); tube(Q[0], .0050, p.S3, "hem", 8, 6); Q2 = P - nr(TH) * .006; face(Q2, np.stack(put(p.S4, *np.broadcast_arrays(.05 + .5 * np.linspace(0, 1, 145)[None], np.linspace(.9, .1, 7)[:, None])), -1), -nr(TH), "quilt")
    # the breast: one plate, the sign of the altar beaten up from behind
    zs, s = np.linspace(F2.ZT, F2.ZB, 40), np.linspace(-1, 1, 49); k = np.linspace(0, 1, 40)[:, None]; TH = F2.HALF * (1 - .05 * np.sin(np.pi * k)) * s[None]; P = skin(TH, zs, 0, False); n = nr(TH); P = P + n * (.016 + .046 * np.sin(np.pi * np.clip(.13 + .80 * k, 0, 1)) ** 1.1 * (1 - .30 * np.abs(s[None]) ** 2.2) + .005 * np.exp(-np.abs(s[None]) / .07) * sm(k, .02, .2) - .010 * np.abs(s[None]) ** 8 + .008 * sm(k, .84, 1))[..., None]
    P[..., 2] += .030 * s[None] ** 2 * (1 - k) ** 1.5 - .030 * (1 - s[None] ** 2) * k ** 3; BR = P
    E_ = lambda G, m: np.pad(G, ((1, 1), (1, 1), (0, 0)), "edge") - (np.pad(np.zeros(G.shape[:2] + (1,)), ((1, 1), (1, 1), (0, 0)), constant_values=1.0) * np.pad(m, ((1, 1), (1, 1), (0, 0)), "edge") * .007 if m is not None else 0)
    face(E_(P, n), np.stack(put(p.M1, *np.broadcast_arrays(np.pad(.5 + .48 * s, 1, "edge")[None], np.pad(.98 - .96 * k[:, 0], 1, "edge")[:, None])), -1), E_(n, None), "breast"); tube(hoop(P), .0052, p.S1, "rim", 7, 8)
    for x in np.linspace(.10, .94, 6):
        for sd in (1, -1): j = int(round((sd * x + 1) * 24)); rivet(P[-3, j] + n[-4, j] * .0004, n[-4, j], .0056)
    for i_ in (6, 12, 19, 26, 32):
        for j in (2, -3): rivet(P[i_, j] + n[i_, j] * .0004, n[i_, j], .0050)
    def on(x, y, o=0.0):                                            # a place of the sign on the plate
        j = np.clip((x / (F2.HALF * F2.RX) + 1) * 24, 0, 47.99); i = np.clip((F2.ZT - (y + F2.Y0)) / (F2.ZT - F2.ZB) * 39, 0, 38.99); i0, j0 = i.astype(int), j.astype(int); f, g = (i - i0)[..., None], (j - j0)[..., None]; mix = lambda G: (G[i0, j0] * (1 - f) + G[i0 + 1, j0] * f) * (1 - g) + (G[i0, j0 + 1] * (1 - f) + G[i0 + 1, j0 + 1] * f) * g; m = unit(mix(n)); return mix(P) + m * np.asarray(o)[..., None], m
    TG = F2.tongues()                                               # the sign of the altar, beaten out of bronze, each tongue over the next
    for (C2, w2), lift in zip(TG, (.0062, .0040, .0040, .0018, .0018, .0085)):
        i_ = np.linspace(0, 39, 17 if lift != .0085 else 21).round().astype(int); C2, w2 = C2[i_], np.maximum(w2[i_], .0004); t2 = np.gradient(C2, axis=0); t2 /= np.linalg.norm(t2, axis=1, keepdims=True); s2 = np.stack([t2[:, 1], -t2[:, 0]], -1); q_ = np.linspace(-1, 1, 9); XY = C2[:, None] + s2[:, None] * (w2[:, None] * q_[None])[..., None]; H2 = np.minimum(1, w2 / .012)[:, None] * (.0015 + .0070 * (1 - np.abs(q_[None])) ** .75) * (1 if lift != .0085 else .9) + lift * np.minimum(1, w2 / .010)[:, None]; H2[:, [0, -1]] = -.002; Q_, m_ = on(XY[..., 0], XY[..., 1], H2); face(Q_, np.stack(put(p.S1, *np.broadcast_arrays(np.linspace(.1, .9, 9)[None], np.linspace(.05, .95, len(i_))[:, None])), -1), m_, "sign")
    for x_, y_ in ((-.062, .000), (.062, .000), (0, -.0265)): q, m_ = on(np.array(x_), np.array(y_), .0125 if x_ == 0 else .0085); rivet(q, m_, .0042, p.S2)
    # the waist: two bands under it, the back plate, side bands
    for i, (z1, z0, o) in enumerate(((1.158, 1.092, .012), (1.190, 1.126, .018))): kk = np.linspace(0, 1, 7); plate(np.full(7, 1.16), np.linspace(z1, z0, 7), o + .004 * kk, p.S2, mid=0, drop=.020, cols=33, narrow=True, rim=.0040)
    k = np.linspace(0, 1, 20); BK, bn_ = plate(1.20 - .10 * np.sin(np.pi * k), np.linspace(1.478, 1.150, 20), .015 + .026 * np.sin(np.pi * np.clip(.10 + .8 * k, 0, 1)), p.S2, mid=np.pi, keel=.006, drop=-.012, cols=37, rim=.0050); plate(np.full(7, 1.20), np.linspace(1.186, 1.095, 7), .022 + .006 * np.linspace(0, 1, 7), p.S2, mid=np.pi, cols=33, narrow=True, rim=.0040)
    for x in np.linspace(.12, .92, 5):
        for sd in (1, -1): j = int(round((sd * x + 1) * 18)); [rivet(BK[r_, j] + bn_[r_, j] * .0004, bn_[r_, j], .0054) for r_ in (1, -2)]
    for sd in (1, -1):                                              # leather under the arms with two buckled straps
        plate(np.full(10, .46), np.linspace(1.400, 1.105, 10), .008, p.S3, mid=sd * 1.57, cols=9, narrow=True, rim=0)
        for zz in (1.335, 1.215):
            a = sd * np.linspace(.92, 2.22, 17); C = np.array([on_body(x, zz + .010 * math.cos((abs(x) - 1.57) * 2), .018 + .012 * abs(abs(x) - 1.57)) for x in a]); band(C, nr(a), .0135, p.S3, thick=.0045, v=2); j = 5; buckle(C[j] + nr(a[j]) * .003, nr(a[j]), C[j + 1] - C[j - 1], .0175, .0125, .0030); [rivet(C[e] + nr(a[e]) * .0006, nr(a[e]), .0048) for e in (1, 15)]
        # straps over the shoulders, buckled on the breast
        C, N_ = brace(sd, .112, 1.445, 1.395, .0185, .0045, p.S3, .120, .095, over=(BR, BK)); j = 9; buckle(C[j] + N_[j] * .003, N_[j], C[j + 1] - C[j - 1], .0235, .0150, .0034); [rivet(C[e] + N_[e] * .001, N_[e], .0052) for e in (2, 61)]
    # the gorget: a collar plate, pointed before and behind
    th = np.linspace(-np.pi, np.pi, 73); k = np.linspace(0, 1, 11)[:, None]; pt = np.exp(-(th / .55) ** 2) + .8 * np.exp(-((np.abs(th) - np.pi) / .55) ** 2); z = 1.560 - .014 * np.exp(-(th / .9) ** 2)[None] - k * (.050 + .032 * np.cos(th[None]) ** 2 + .030 * pt[None]); P = np.zeros((11, 73, 3))
    for i in range(11): P[i] = np.concatenate([skin(np.array([[t_]]), np.array([z_]), 0, False)[0] for t_, z_ in zip(th, z[i])])
    P[:, [0, -1]] = P[:, [0, -1]].mean(1, keepdims=True); TH = np.broadcast_to(th, P.shape[:2])
    for _ in range(3): P[:, 1:-1] = .5 * P[:, 1:-1] + .25 * (P[:, 2:] + P[:, :-2]); P[1:-1] = .5 * P[1:-1] + .25 * (P[2:] + P[:-2])
    P = P + nr(TH) * (.026 + .010 * k + .010 * (1 - k) ** 3)[..., None] + Z_ * (.010 * k)[..., None]; slab(P, .005, p.S2, "gorget", None, nr(TH)); [tube(P[e], .0048, p.S1, "rim", 8, 9) for e in (0, -1)]; [rivet(P[8, j] + nr(th[j]) * .0004, unit(nr(th[j]) + Z_ * .5), .0050) for j in range(3, 72, 6)]
    # shoulders: three plates and leather between; the left one carries the coals, the right one a standing guard
    for sd in (1, -1):
        lames(sd, ((.165, .262, .097, .108, 1.50), (.092, .200, .104, .119, 1.68), (-.078, .135, .076, .136, 1.86)), p.S2, rim=.0050)
        for t, r_, e in ((.235, .1085, 1.28), (.175, .1190, 1.45)): [rivet(on_sh(sd, t, a_, r_), out_sh(sd, a_), .0050) for a_ in (-e, -e * .5, 0, e * .5, e)]
        for a_ in (-1.60, -1.05, 1.05, 1.60): rivet(on_sh(sd, .105, a_, .1370), out_sh(sd, a_), .0054)
        x = np.linspace(-1.9, 1.9, 29); C = np.array([on_sh(sd, .306, a_, .086) for a_ in x]); N_ = np.array([out_sh(sd, a_) for a_ in x]); band(C, N_, .0130, p.S3, thick=.0045, v=3); buckle(C[17] + N_[17] * .003, N_[17], C[18] - C[16], .0170, .0120, .0030)
    c, n = on_sh(1, .052, .05, .129), unit(out_sh(1, .05) + Z_ * .15 + np.array([0, -.34, 0])); e1 = unit(np.array(d1) - n * np.array(d1).dot(n)); e2 = np.cross(n, e1); q = np.linspace(0, TAU, 41); A_, B_ = .064, .054; oval = lambda f, h_: c + (e1 * np.cos(q)[:, None] * A_ + e2 * np.sin(q)[:, None] * B_) * f + n * h_
    G = np.stack([oval(f, h_) for f, h_ in ((1.36, -.062), (1.12, -.004), (1.02, .012), (1.00, .024))]); face(G, np.stack(put(p.S2, *np.broadcast_arrays(np.linspace(.02, .98, 41)[None], np.linspace(.1, .5, 4)[:, None])), -1), unit(G - c), "pan"); tube(oval(1.0, .025), .0062, p.S1, "rim", 9, 8); tube(oval(1.13, -.003), .0038, p.S1, "rim", 7, 8)
    G = np.stack([oval(f, h_) for f, h_ in ((.98, .012), (.80, .019), (.50, .024), (.02, .026))]); u_ = np.array([.98, .80, .50, .02])[:, None]; face(G, np.stack(put(p.S5, .5 + .47 * u_ * np.cos(q)[None], .5 + .47 * u_ * np.sin(q)[None]), -1), np.broadcast_to(n, G.shape), "coals")
    for i in range(23):                                             # the coals themselves
        r_, a_ = math.sqrt((i + .5) / 23) * .84, i * 2.4; o = c + (e1 * math.cos(a_) * A_ + e2 * math.sin(a_) * B_) * r_ + n * (.024 - .006 * r_); g = rnd.uniform(.0085, .0125); d = unit(n + e1 * rnd.normal() * .5 + e2 * rnd.normal() * .5); lathe([(g * .55, -g * .7), (g * 1.05, -g * .15), (g * .90, g * .42), (g * .42, g * .74), (0, g * .78)], p.S5 if i % 2 else p.S3, o, d, 6, "coal")
    for x in (-.60, -.20, .20, .60): y = np.linspace(-1, 1, 13) * math.sqrt(1 - x * x) * 1.0; tube(c + e1 * A_ * x + e2 * (B_ * y)[:, None] + n * (.027 + .019 * np.sqrt(np.clip(1 - y ** 2 - x * x * .5, 0, 1)))[:, None], .0040, p.S2, "bar", 7, 9)
    y = np.linspace(-1, 1, 15); tube(c + e1 * (A_ * y)[:, None] + n * (.030 + .019 * np.sqrt(np.clip(1 - y ** 2, 0, 1)))[:, None], .0044, p.S1, "bar", 7, 9); [rivet(c + (e1 * math.cos(a_) * A_ + e2 * math.sin(a_) * B_) * 1.10 + n * .003, unit(e1 * math.cos(a_) + e2 * math.sin(a_) + n * .7), .0052) for a_ in np.linspace(0, TAU, 9)[:-1]]
    t_, x = np.linspace(.105, .012, 9), np.linspace(-.62, .50, 13); G = np.array([[on_sh(-1, t + .006 * math.sin(a_ * 5), a_, .1385 - .10 * (t - .058) ** 2 * 10) for a_ in x] for t in t_]); armour(G, p.S1, out=on_sh(-1, .05, 0, .1) - on_sh(-1, .05, 0, 0), part="mend", thick=.0035, uv=part_uv(9, 13, .16, .2)); o = unit(on_sh(-1, .05, 0, .1) - on_sh(-1, .05, 0, 0))      # an old hole, mended
    for i_, j in ((1, 1), (1, 6), (1, 11), (4, 1), (4, 11), (7, 1), (7, 6), (7, 11)): rivet(G[i_, j] + out_sh(-1, x[j]) * .0006, out_sh(-1, x[j]), .0044, p.S2)
    # the belt
    P, n = belt(1.098, .034, .023, p.S3); c = P[40] + n[40] * .003; buckle(c, n[40], X_, .030, .036, .0052); lathe([(.0125, 0), (.0125, .003), (.009, .0055), (0, .0065)], p.S1, P[31] + n[31] * .001, n[31], 14, "boss"); lathe([(.0125, 0), (.0125, .003), (.009, .0055), (0, .0065)], p.S1, P[49] + n[49] * .001, n[49], 14, "boss")
    # the skirt: a dark lining that never opens, then cloth that hangs free, two plates a side on straps
    for m, hf in ((.80, .82), (-.80, .82), (2.40, .84), (-2.40, .84)): panel(m, hf, 1.090, .930, .005, p.S4, .006, .003, 9, cols=17, rows=9)
    for sd in (1, -1): soft_panel(sd * 1.10, .72, 1.090, .610, .016, p.S4, .044, .012, 5, point=.0, pin=5, grow=0, cols=13, turn=True); soft_panel(sd * 2.50, .68, 1.090, .570, .014, p.S4, .044, .012, 5, pin=5, grow=0, cols=13, free=.12, turn=True)
    soft_panel(0, .40, 1.090, .500, .030, p.M2, .040, .006, 3, point=.0, grow=0, cols=13, rows=17)
    for m, z0, hf in ((.76, .835, .255), (-.76, .835, .255), (1.42, .845, .270), (-1.42, .845, .270)):
        k = np.linspace(0, 1, 13); s = np.linspace(-1, 1, 17); w = np.interp(k, [0, .12, .5, .75, .9, 1], [.86, 1, 1.02, .86, .55, .10]); z = np.linspace(1.045, z0, 13); T = m + hf * w[:, None] * s[None]; P = skin(T, z, (.034 + .014 * k)[:, None], True); n = nr(T); P = P + n * (.010 * (1 - s[None] ** 2) + .006 * np.exp(-np.abs(s[None]) / .10))[..., None]; armour(P, p.S2, out=(0, .02, .95), part="tasset", thick=.005, rim=p.S1, r=.0042, uv=part_uv(13, 17, .16, .3))
        for x in (-.55, .55): j = 8 + int(round(x * 8)); q0 = on_body(m + hf * x * .8, 1.088, .030); q = P[1, j]; C = np.stack([q0, .5 * (q0 + q) + n[0, j] * .006, P[2, j] + n[2, j] * .002, P[3, j] + n[3, j] * .002]); band(C, np.broadcast_to(n[0, j], C.shape), .0125, p.S3, thick=.004, v=1); rivet(P[2, j] + n[2, j] * .0035, n[2, j], .0052)
    c = on_body(-1.98, 1.045, .060); n = nr(np.array(-1.98)); t = np.cross(Z_, n)                  # a pouch for flint and tinder
    q = np.linspace(-1, 1, 9); k = np.linspace(0, 1, 9)[:, None]; G = c + t * (.040 * np.sign(q) * np.abs(q) ** .7 * (1 - .10 * k))[..., None] + Z_ * (.034 - .090 * k)[..., None] + n * (.021 * (1 - np.abs(q[None]) ** 4) * np.sin(np.pi * np.clip(.18 + .72 * k, 0, 1)))[..., None]; slab(G, .030, p.S3, "pouch", None, np.broadcast_to(n, G.shape)); G = c + t * (.043 * q)[None, :, None] + Z_ * (.040 - (.046 + .012 * (1 - q[None] ** 2)) * k)[..., None] + n * (.012 + .016 * np.sin(np.pi * np.clip(k * .8 + .2, 0, 1)) * (1 - .5 * np.abs(q[None]) ** 4))[..., None]; slab(G, .003, p.S3, "flap", None, np.broadcast_to(n, G.shape)); rivet(c - Z_ * .008 + n * .025, n, .0070)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; census(); end()
elif which in ("hands", "legs", "feet"):
    def around(axis, d1_, d2_, mid, wide, off, rows, cols, soft=5):
        """the lie of something round a limb, like kit3.wrap, but only its points and the way out"""
        aa, kk = np.linspace(-wide, wide, cols), np.linspace(0, 1, rows); D = [d1_ * math.cos(mid + a) + d2_ * math.sin(mid + a) for a in aa]; R = np.array([[reach(axis(k), d) or np.nan for d in D] for k in kk]); m = np.nanmedian(R); R = np.where(np.isnan(R), m, np.clip(R, m * .75, m * 1.35)); full = wide > 3.1
        for _ in range(soft): R[1:-1] = .5 * R[1:-1] + .25 * (R[2:] + R[:-2]); R[:, 1:-1] = .5 * R[:, 1:-1] + .25 * (R[:, 2:] + R[:, :-2])
        if full: R[:, [0, -1]] = R[:, [0, -1]].mean(1, keepdims=True)
        N_ = np.array([list(d) for d in D]); return np.array([[np.array(axis(k) + d * (R[i, j] + off)) for j, d in enumerate(D)] for i, k in enumerate(kk)]), np.broadcast_to(N_[None], (rows, cols, 3))
    def girth(axis, k, d1_, d2_, hw, off, a0=-np.pi, a1=np.pi, at=None, bw=.0150, bh=.0110):
        """a strap round a limb, its buckle at the angle at"""
        P, d = coil(axis, d1_, d2_, a0, a1, k, k, hw, off, p.S3, 37, .0040, part="strap")
        if at is not None: j = int(np.argmin(np.abs(np.linspace(a0, a1, 37) - at))); buckle(P[j] + d[j] * .0025, d[j], P[j + 1] - P[j - 1], hw * 1.28, bh, .0026)
        return P, d
    def edge_rivets(G, n, rows, cols, r=.0040, o=.0004): [rivet(G[i, j] + n[i, j] * o, n[i, j], r) for i in rows for j in cols]
if which == "hands":
    G, n = around(arm_ax(.262, .222), S.OUT, S.SIDE, 0, np.pi, .010, 9, 65); quilt(G, n, p.S4, 14, 1, .0085, (.04, .96, .04, .96), "rolls", hem=p.S3)
    wrap(arm_ax(.236, .026), S.OUT, S.SIDE, 0, 3.05, .0095, p.M2, 12, 41, rimr=0, thick=.004, amount=.34)
    for i, m in enumerate((-1.36, -.68, 0, .68, 1.36)): t1 = (.206, .220, .230, .220, .206)[i]; G = wrap(arm_ax(t1, .040), S.OUT, S.SIDE, m, .255, .0155 + .002 * (m == 0), p.M1, 11, 9, belly=.004, keel=.0035, drop=.006, rimr=.0026, thick=.0045, amount=.16); c = G[:, 4]; d = np.array(S.OUT) * math.cos(m) + np.array(S.SIDE) * math.sin(m); rivet(c[1] + d * .0006, d, .0042); rivet(c[-2] + d * .0006, d, .0042)
    G = wrap(arm_ax(.052, .022), S.OUT, S.SIDE, 0, 2.0, .0190, p.S1, 5, 31, belly=.003, rimr=.0032, thick=.004)
    for t in (.082, .182):                                          # straps all the way round, over the splints and down on the leather
        P, n = around(arm_ax(t + .004, t - .004), S.OUT, S.SIDE, 0, np.pi, 0, 3, 61); a = np.abs(np.linspace(-np.pi, np.pi, 61)); C = P[1] + n[1] * (.0135 + (.0090 if t > .1 else .0140) * (1 - sm(a, 1.55, 2.0)))[:, None]; C[-1] = C[0]; band(C, n[1], .0095, p.S3, thick=.0040, v=5); buckle(C[40] + n[1, 40] * .0025, n[1, 40], C[41] - C[39], .0122, .0110, .0026)
    end()
elif which == "legs":
    ax = thigh_ax(.74, .19); G, n = around(ax, S.F, S.S, .30, 1.72, .0045, 19, 82); quilt(G, n, p.S4, 9, 1, .0090, kind="rolls"); [tube(q + n[0] * .003, .0036, p.S3, "hem", 6, 6) for q in (G[0], G[-1], )]; [tube(G[:, e] + n[:, e] * .002, .0036, p.S3, "hem", 6, 6) for e in (0, -1)]
    for k in (.56, .30): girth(thigh_ax(k, k - .01), 0, S.F, S.S, .0110, .0060, 1.6, 1.6 + 3.7, None)
    wrap(thigh_ax(.24, .07), S.F, S.S, .10, 1.32, .0125, p.M1, 8, 27, belly=.004, drop=.006, rimr=.0036); wrap(thigh_ax(-.04, -.165), S.F, S.S, .10, 1.18, .0090, p.M1, 7, 23, drop=.012, rimr=.0036)
    r0 = knee(p.M1, 1.12, .060, .0135, .020); c = np.array(S.KNEE + S.F * (r0 + .0225)); f, s_, d = (np.array(q) for q in (S.F, S.S, S.D))
    for sway, L, w, x0, x1 in ((.06, .052, .0095, 0, 0), (.10, .036, .0065, .0085, .021), (-.10, .036, .0065, -.0085, -.021)):      # the flame on the knee
        k = np.linspace(0, 1, 9); C = c + s_ * (x0 + (x1 - x0) * k + sway * L * np.sin(k * 5.4))[:, None] + d * (-.022 + L * k)[:, None] - f * (.55 * np.abs(x0 + (x1 - x0) * k) ** 1.2 + 5.2 * (L * k - .022) ** 2)[:, None]; T_ = unit(np.gradient(C, axis=0)); leafy(C, unit(np.cross(T_, f)) * (w * np.interp(k, [0, .3, .7, 1], [.75, 1, .5, .04]))[:, None], f, p.S1, "flame", .35, thick=.005)
    end()
elif which == "feet":
    sys.path[:0] = [os.path.join(ME, "..", "eclipse_t"), os.path.join(ME, "..", "harvest_b")]
    import toes, workboot as WB; toes.WB = WB; WB.last()
    F_ = toes.Foot([(-.222, -.221, .046, -.170, .034, .013), (-.212, -.205, .070, -.171, .056, .012), (-.176, -.164, .086, -.172, .068, .011), (-.132, -.118, .102, -.174, .075, .011), (-.086, -.076, .124, -.176, .081, .011), (-.040, -.044, .152, -.176, .080, .011), (.014, -.030, .184, -.172, .077, .011)], front=-.213, arch=.66, box=.72)
    toes.ground(F_, p.S3, p.L_SOLE, out=.0070, z0=-.0060, top=.0170, smooth=5); toes.quarter(p.M2); toes.counter(p.M1, .0125, z1=.120, rimr=.0032)
    toes.lame(F_, -.95, 1.55, .0030, p.M1, p.S1, .0036, rows=10, cols=27, thick=.0045, rim_at=0)
    for i, (a, b) in enumerate(((1.35, 2.75), (2.55, 3.95), (3.75, 5.45))): G, D = toes.lame(F_, a, b, .0050 + .0022 * i, p.M1, None, seed=i, rows=6, cols=25, thick=.0045); tube(G[-1] + D[-1] * .0004, .0026, p.S1, "rim", 5, 8); [rivet(G[2, j] + D[2, j] * .0004, D[2, j], .0040) for j in (3, 21)]
    wrap(shin_ax(.425, .120), S.Y, S.X, math.pi, 1.75, .0085, p.M2, 12, 27, rimr=0, thick=.004)          # a leather calf, laced in by straps
    G, n = around(shin_ax(.478, .428), S.Y, S.X, 0, np.pi, .0110, 7, 109); quilt(G, n, p.S4, 18, 1, .0085, (.04, .96, .04, .96), "rolls", hem=p.S3)
    G = wrap(shin_ax(.419, .125), S.Y, S.X, 0, 1.42, .0150, p.M1, 18, 31, belly=.010, drop=.016, keel=.0085, rimr=.0042); m = G[:, 15] + np.array(S.Y) * .0010; blade_(m[1:-1], X_, np.array(S.Y), np.full(16, .0065), np.full(16, .0042), p.S1, "ridge", 7)
    D = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); D = D * np.sign((D * (G - np.array([-.153, .062, 0])) * [1, 1, 0]).sum(-1, keepdims=True)); edge_rivets(G, D, (2, 6, 10, 14), (3, 27), .0046)
    for z in (.375, .275, .180): girth(shin_ax(z, z - .001), 0, S.Y, S.X, .0110, .0090, 1.10, TAU - 1.10, at=2.05)
    end(views=[("front", (0, -1, .15)), ("tq", (-.9, -1, .35)), ("side", (-1, -.02, .03)), ("back", (.5, 1, .35))])
