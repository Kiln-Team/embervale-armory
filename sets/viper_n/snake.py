"""The Sunscale's shoulder snake made anew on the old one's line (called by make.py chest): a round body with rows of pointed scales that overlap towards the tail, a chain of golden saddles counted out scale by scale and broad belly
shields; a viper's head: shields on the crown, scaled lips, a brow over a slit eye, an open mouth with flesh in it, folding fangs and a forked tongue."""
from kit import *  # noqa
import __main__ as MAKE
G1, G2, G3, OLIVE, SUN, IVORY, LIGHT = (getattr(MAKE, k) for k in ('G1', 'G2', 'G3', 'OLIVE', 'SUN', 'IVORY', 'LIGHT'))
NU, NV = 22, 12                                                      # scales round the body (the belly takes the place of six), rows in one stretch


def net(u, v, nu, nv):
    """pointed scales laid over each other towards +v, repeating in v -> e 0 middle .. 1 edge, h height, id, the place of its middle (cu, cv), dy from root to tip"""
    X, Y = u * nu, v * nv; best = np.zeros(X.shape, bool); E, H, I, CU, CV, DY, DX = (np.zeros(X.shape) for _ in range(7)); tone = np.random.default_rng(3).random(4096)
    for up in (0, -1, -2):
        row = np.floor(Y) + up + 1; ox = np.mod(row, 2) * .5; c = np.floor(X - ox) + .5 + ox; dx = (X - c) / .55; dy = (Y - (row - 1)) / 2.0; hw = np.sqrt(np.clip(1 - ((dy - .45) / .55) ** 2, 0, 1)) * np.where(dy > .45, 1 - .35 * (dy - .45) / .55, 1); hw = np.where(dy < .45, np.maximum(hw, .75), hw); e = np.abs(dx) / np.maximum(hw, 1e-3); hit = (dy >= 0) & (dy <= 1) & (e < 1) & ~best; best |= hit; ed = np.maximum(e, np.clip(dy, 0, 1) ** 6)
        r = np.mod(row, nv); E = np.where(hit, ed, E); H = np.where(hit, .25 + .75 * dy, H); I = np.where(hit, tone[(np.abs(r * 131 + np.floor(X - ox) * 17) % 4096).astype(int)], I); CU = np.where(hit, c / nu, CU); CV = np.where(hit, (row - .2) / nv, CV); DY = np.where(hit, dy, DY); DX = np.where(hit, dx, DX)
    return np.where(best, E, 1), np.where(best, H * (1 - .35 * E ** 3), 0), I, CU, CV, DY, DX


def skin(w, h):
    """one stretch of the body as a flat picture: x round it (0 and w: the middle of the belly), y along it towards the tail"""
    def paint(q, p, n):
        u, v = q[..., 0] / w, q[..., 1] / h; g = np.stack([np.cos(u * TAU) * .03, np.sin(u * TAU) * .03, .04 * np.cos(v * TAU)], -1) + [0, 0, 1] * (.04 * np.sin(v * TAU))[..., None]; big, fine = fbm(g, .03, 0, 3), noise(np.stack([q[..., 0], q[..., 1], 0 * u], -1), .0016, 1); e, hh, I, cu, cv, dy, dx = net(u, v, NU, NV); d = np.abs(np.mod(cv, 1) - .5) * 2; a = np.abs(cu - .5) * NU          # a: scales from the spine
        t = np.clip(.45 + .6 * (I - .5) + .8 * (big - .5), 0, 1); c = mixc(G2[1], G1[1], sm(t, .1, .6)); c = mixc(c, G1[2], .8 * sm(t, .6, 1.)); side = sm(a, 5.0, 8.5); c = mixc(c, OLIVE[1], .55 * side)
        sad = a / 4.6 + d * 1.0; gold = sad < .62; rim_ = (sad >= .62) & (sad < .95); low = (np.abs(a - 6.4) < .8) & (np.abs(np.mod(cv + .5, 1) - .5) < .13); c = np.where(gold[..., None], mixc(SUN[1], SUN[2], .6 * I) * .95, c); c = np.where((rim_ | low)[..., None], G3[0] * 1.2, c)
        c = c * (.40 + .60 * sm(dy, .25, .60))[..., None]; c = c * (1 + .45 * bell(dx, .12) * sm(dy, .35, .6) * (1 - gold) - .0)[..., None]; c = mixc(c, c * 1.8, (.35 * bell(e - .74, .08) * sm(dy, .5, .8))); c = mixc(c, DARKSKIN * .6, sm(e, .84, .97)); H = .0016 * hh * (e < .97) + .0005 * bell(dx, .14) * sm(dy, .3, .5); rough = .30 + .25 * (fine - .5) + .3 * sm(e, .8, 1)
        b = np.minimum(u, 1 - u) * NU; belly = sm(b, 3.05, 2.85); st = np.mod(v * NV / 1.0 + .10 * np.cos(b), 1); iv = mixc(IVORY[0], IVORY[1], np.clip(.55 + .8 * (big - .5) + .3 * (fine - .5) + .3 * st, 0, 1)); iv = mixc(iv, IVORY[2], .5 * sm(st, .7, .92)); iv = mixc(iv, OLIVE[1], .7 * sm(b, 1.9, 3.0)); iv = iv * (.25 + .75 * sm(st, 0, .2))[..., None] * (1 - .6 * sm(st, .94, 1.0))[..., None]
        c = c * (1 - belly)[..., None] + iv * belly[..., None]; H = H * (1 - belly) + belly * .0020 * st ** 1.2 * sm(st, 1., .95); return dict(col=np.clip(c, 0, 1), rough=np.clip(rough * (1 - belly) + .42 * belly, .15, .9), metal=.10 * (1 - belly), emit=np.zeros(p.shape), bump=H)
    return flat_design(w, h, paint)


def line(p, part):
    """the old tube's rings, tail to head: middles, radii, the way the belly faces, and its points with their weights"""
    T = p.M["T"][p.part == part]; use = np.unique(T); key = {}; ix = {v: key.setdefault(tuple(np.round(p.V[v] / 2e-5).astype(int)), len(key)) for v in use}; Q = np.zeros((len(key), 3)); U = np.zeros(len(key))
    for v, i in ix.items(): Q[i] = p.V[v]
    for t, o in zip(T, p.z["old"][:p.n][p.part == part]): U[[ix[a] for a in t]] = o[:, 0]
    nb = [set() for _ in Q]; E = {}
    for t in T:
        a, b, c = (ix[k] for k in t)
        for x, y in ((a, b), (b, c), (c, a)): nb[x].add(y); nb[y].add(x); k = (min(x, y), max(x, y)); E[k] = E.get(k, 0) + 1
    ring = {x for k, n in E.items() if n == 1 for x in k}; assert len(ring) == 28; s = min(ring, key=lambda i: Q[i][2]); ring = {i for i in ring if np.linalg.norm(Q[i] - Q[s]) < .05}; rings = [ring]; seen = set(ring)
    while True:
        n = {y for x in rings[-1] for y in nb[x]} - seen
        if not n: break
        rings.append(n); seen |= n
    C = np.array([Q[list(r)].mean(0) for r in rings]); R = np.array([np.linalg.norm(Q[list(r)] - c, axis=1).mean() for r, c in zip(rings, C)]); B = np.array([np.mean([unit(Q[i] - c) for i in r if .62 < U[i] < .72], 0) for r, c in zip(rings, C)]); return C, R, unit(B)


def body(p, part):
    C, R, B = line(p, part); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; at = lambda A, l: np.stack([np.interp(l, L, a) for a in np.atleast_2d(A.T)], -1)
    C = nd.gaussian_filter1d(C, 1.2, axis=0, mode="nearest"); B = nd.gaussian_filter1d(B, 2.5, axis=0, mode="nearest"); R = np.minimum(nd.gaussian_filter1d(R, 2.0, mode="nearest"), .0405); R[:12] = np.interp(L[:12], L[[0, 12]], [.004, R[12]]); W = .20; H_ = .105; p.D["snake"] = skin(W, H_); p.weights_of(p.part == part)
    cuts = [L[-1]]                                                    # stretches as long as the body is thick, from the head to the tail
    while cuts[-1] > 0: cuts.append(cuts[-1] - H_ / W * TAU * max(float(np.interp(cuts[-1], L, R)), .013))
    cuts[-1] = 0 if L[0] - cuts[-1] < .4 * (cuts[-2] - cuts[-1]) else cuts[-1]; n = 16; a = np.linspace(0, TAU, n + 1); print("N snake", len(cuts) - 1, "stretches")
    for l1, l0 in zip(cuts[:-1], cuts[1:]):
        k = 5 if l1 - l0 > .13 else 4; v = np.linspace(0, 1, k + 1); l = np.maximum(l1 + (l0 - l1) * v, 0); c = at(C, l); r = np.interp(l, L, R); r = r * np.sqrt(np.clip(l / .012, .02, 1)); t = unit(at(C, np.minimum(l + .008, L[-1])) - at(C, np.maximum(l - .008, 0))); b = at(B, l); b = unit(b - t * (b * t).sum(1)[:, None]); s = np.cross(t, b); q = np.cos(a)[None, :, None] * b[:, None] * .90 + np.sin(a)[None, :, None] * s[:, None]; X = c[:, None] + q * r[:, None, None]; N = unit(np.cos(a)[None, :, None] * b[:, None] / .90 + np.sin(a)[None, :, None] * s[:, None]); T = sheet(k + 1, n + 1); X, N = X.reshape(-1, 3), N.reshape(-1, 3); f = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); T = T[np.linalg.norm(f, axis=1) > 1e-13]; f = f[np.linalg.norm(f, axis=1) > 1e-13]
        if (f * N[T[:, 0]]).sum() < 0: T = T[:, ::-1]
        U, V_ = np.meshgrid(a / TAU, v); p.raw("snake", X, N, T, np.stack([V_.ravel(), U.ravel()], -1), [p.w(x) for x in X])
    e = L[-1]; return at(C, np.array([e]))[0], unit(at(C, np.array([e]))[0] - at(C, np.array([e - .01]))[0]), float(np.interp(e, L, R))


def head(p, base, rn, fwd, wt, G=1.0):
    """base: where the neck ends; fwd: the way it looks. Its own frame: x across, y back, z up, metres"""
    F = unit(np.asarray(fwd, float)); R_ = unit(np.cross(F, Z_)); X = np.stack([-R_, -F, np.cross(R_, F) * 1.0]); X[2] = np.cross(X[0], X[1]); LEN = .152; W8 = lambda D: [wt] * len(D.P); lay = lambda key: p.lay.append((key, X, base, G, W8(p.D[key]), None))
    nape = lambda k: np.sqrt(np.clip(1 - (np.maximum(-.05 - k, 0) / .20) ** 2, .0004, 1)); kk = np.array([-.10, .0, .12, .26, .42, .58, .72, .85, .95, 1.0]); wi = lambda k: np.interp(k, kk, [.029, .031, .040, .0465, .044, .0365, .0300, .0245, .0165, .004]) * nape(k); hi = lambda k: np.interp(k, kk, [.028, .029, .031, .036, .037, .0335, .0270, .0215, .0145, .004]) * nape(k); lip = lambda k: -.004 - .004 * np.sin(np.pi * np.clip(k, 0, 1)) + .010 * sm(k, .15, -.1) * 0 - .003 * sm(k, .80, 1.0); hinge = .20; op = np.radians(27)
    rng = np.random.default_rng(12); seeds = np.array([(0, .90), (0, .72), (0, .50), (.013, .97), (-.013, .97), (.017, .84), (-.017, .84), (.022, .66), (-.022, .66), (.021, .40), (-.021, .40), (.040, .74), (-.040, .74), (.043, .54), (-.043, .54), (0, .28), (.022, .22), (-.022, .22)]) * [1, LEN]
    def vor(a, y): d = np.hypot(a[..., None] - seeds[:, 0], y[..., None] - seeds[:, 1]); i = np.argsort(d, -1)[..., :2]; d1, d2 = (np.take_along_axis(d, i[..., j:j + 1], -1)[..., 0] for j in (0, 1)); return (d2 ** 2 - d1 ** 2) / (2 * np.maximum(np.linalg.norm(seeds[i[..., 0]] - seeds[i[..., 1]], axis=-1), 1e-6)), i[..., 0]
    def relief(k, g):                                                # g: 0 one lip, pi/2 the crown, pi the other lip
        a = (np.pi / 2 - g) * .5 * (wi(k) + hi(k)) * 1.15; y = k * LEN; e, i = vor(a, y); E, hh, I, cu, cv, dy, dx = net(np.mod(a / .20 + .5, 1), np.mod(1 - y / .105, 1), 24, 14); gm = np.pi / 2 - np.abs(g - np.pi / 2); lips = sm(gm, .30, .27) * sm(k, .02, .10); lx = np.mod(k * 11, 1); el = np.minimum(np.minimum(lx, 1 - lx) * LEN / 11, np.maximum(.285 - gm, 0) * .04 + .0); crown = sm(np.abs(a), .044, .042) * sm(k, .17, .20) * (1 - lips); gr = 1 - sm(e, .0002, .0011); grl = 1 - sm(el, .0002, .0011); h = crown * (.0015 * np.sqrt(sm(e, 0, .006)) - .0006 * gr) + (1 - crown) * (1 - lips) * .0014 * hh * (E < .97) + lips * (.0012 * np.sqrt(sm(el, 0, .004)) - .0006 * grl); return h, crown, lips, e, i, gr, grl, E, I, dy, gm, lx
    ey = (.60, .74)                                                  # the eye: how far along, how high round (from the lip)
    def up(q, fine=True):
        k, g = q[..., 0], q[..., 1]; s_ = np.sin(g); w, h = wi(k), hi(k); gm = np.pi / 2 - np.abs(g - np.pi / 2); X_l = w * np.sign(np.cos(g)) * np.abs(np.cos(g)) ** .72; Zl = lip(k) + h * np.clip(s_, 0, 1) ** .80; brow = bell(gm - 1.06, .16) * bell((k - .57) / .17, 1.0); sock = bell(np.hypot((k - ey[0]) * LEN, (gm - ey[1]) * .030), .0085); snout = bell((k - .86) / .10, 1) * bell(gm - np.pi / 2, .5) * .002; o = np.stack([np.cos(g), 0 * k, s_], -1); r = .0055 * brow - .0050 * sock + snout + (relief(k, g)[0] if fine else 0); y = -k * LEN * np.ones_like(g); return np.stack([X_l, y, Zl], -1) + o * r[..., None]
    def up_paint(q, p_, n):
        k, g = q[..., 0], q[..., 1]; h, crown, lips, e, i, gr, grl, E, I, dy, gm, lx = relief(k, g); big, fine = fbm(p_, .016, 0, 3), fbm(p_, .0022, 1, 3); tn = np.random.default_rng(2).random(len(seeds))[i]; t = np.clip(.45 + .5 * (tn - .5) + 1.0 * (big - .5), 0, 1); c = mixc(G2[1], G1[1] * 1.1, sm(t, .1, .6)); c = mixc(c, OLIVE[1], .7 * sm(t, .6, 1)); c = mixc(c, OLIVE[2], .45 * bell(e - .0019, .0008)); c = mixc(c, G3[0] * .5, .9 * gr); t = np.clip(.45 + .6 * (I - .5) + .8 * (big - .5), 0, 1); s_ = mixc(G2[1], G1[2], sm(t, .3, 1)) * (.4 + .6 * sm(dy, .2, .6))[..., None]; s_ = mixc(s_, DARKSKIN * .7, sm(E, .82, .97)); c = c * crown[..., None] + s_ * (1 - crown)[..., None]
        li = mixc(IVORY[1], OLIVE[2], np.clip(.2 + 1.2 * (big - .5) + .5 * sm(k, .5, .1), 0, 1)); li = mixc(li, G3[0] * .6, .9 * grl); c = c * (1 - lips)[..., None] + li * lips[..., None]; stripe = bell(gm - (.62 - .22 * sm(k, .55, .15)), .13) * sm(k, .60, .52) * (1 - lips); c = mixc(c, G3[0] * .7, .90 * stripe); gold = bell(gm - (.90 - .16 * sm(k, .55, .15)), .055) * sm(k, .56, .50) * sm(k, .05, .15); c = mixc(c, SUN[1], .85 * gold); sock = bell(np.hypot((k - ey[0]) * LEN, (gm - ey[1]) * .030), .0095); c = c * (1 - .75 * sock)[..., None]; pit = bell(np.hypot((k - .80) * LEN, (gm - .60) * .024), .0030) + bell(np.hypot((k - .95) * LEN, (gm - .80) * .016), .0018); c = c * (1 - .9 * np.clip(pit, 0, 1))[..., None]; return dict(col=np.clip(c, 0, 1), rough=np.clip(.26 + .4 * (fine - .5) + .3 * gr * crown, .12, .9), metal=.08 + 0 * k, emit=np.zeros(p_.shape))
    ks = np.r_[-.25, -.22, -.14, np.linspace(-.05, .92, 14), .97, 1.0]; p.D["sn_up"] = grid_design(ks, np.linspace(-.02, np.pi + .02, 19), up, up_paint, 2.2, Z_); lay("sn_up")
    flesh = (lin(.20, .06, .07), lin(.62, .30, .30), lin(.85, .58, .52))
    def flesh_paint(dark):
        def f(q, p_, n): big, fine = fbm(p_, .014, 0, 3), fbm(p_, .0025, 1, 2); k, x = q[..., 0], q[..., 1]; fold = np.sin(np.abs(x) * 9 + 2 * big); c = mixc(flesh[0], flesh[1], np.clip(.55 + .8 * (big - .5) + .25 * fold, 0, 1)); c = mixc(c, flesh[2], .5 * sm(np.abs(x), .72, .95)); return dict(col=c * (dark + (1 - dark) * sm(k, .12, .62))[..., None], rough=np.clip(.22 + .4 * (fine - .5), .1, .8), metal=0 * k, emit=np.zeros(p_.shape), bump=.0006 * fold)
        return f
    pal = lambda q, fine=True: np.stack([q[..., 1] * wi(q[..., 0]) * .97, -q[..., 0] * LEN, lip(q[..., 0]) + .0085 * (1 - q[..., 1] ** 2) * sm(q[..., 0], 1.0, .8)], -1); kp = np.r_[np.linspace(.10, .92, 8), 1.0]; p.D["sn_pal"] = grid_design(kp, np.linspace(-1, 1, 7), pal, flesh_paint(.10), 1.2, -Z_); lay("sn_pal")
    # ---- the lower jaw turns about the hinge
    jw = lambda k: wi(k) * np.interp(k, [0, .3, .8, 1], [.96, .95, .90, .85]); ca, sa = np.cos(op), np.sin(op)
    def turn(P): y, z = P[..., 1] + hinge * LEN, P[..., 2] + .006; k = sm(-P[..., 1] / LEN, hinge - .14, hinge + .10); a = op * k; return np.stack([P[..., 0], y * np.cos(a) - z * np.sin(a) - hinge * LEN, y * np.sin(a) + z * np.cos(a) - .006], -1)
    deep = lambda k: np.interp(k, [-.1, 0, .2, .5, .85, 1], [.030, .030, .025, .017, .010, .003]) * nape(k)
    def jaw(q, fine=True):
        k, g = q[..., 0], q[..., 1]; r = 0
        if fine: st = np.mod(k * 13, 1); r = .0010 * st * sm(st, 1, .9)
        o = np.stack([np.cos(g), 0 * g, -np.sin(g)], -1); return turn(np.stack([jw(k) * np.sign(np.cos(g)) * np.abs(np.cos(g)) ** .75, -k * LEN * .97, lip(k) - .0015 - deep(k) * np.clip(np.sin(g), 0, 1) ** .85], -1) + o * np.asarray(r)[..., None])
    def jaw_paint(q, p_, n):
        k, g = q[..., 0], q[..., 1]; gm = np.pi / 2 - np.abs(g - np.pi / 2); big, fine = fbm(p_, .016, 0, 3), fbm(p_, .0022, 1, 3); st = np.mod(k * 13, 1); c = mixc(IVORY[0], IVORY[1], np.clip(.6 + .9 * (big - .5) + .3 * (fine - .5), 0, 1)); c = c * (.5 + .5 * sm(st, 0, .25))[..., None]; lx = np.mod(k * 11, 1); el = np.minimum(lx, 1 - lx); li = mixc(OLIVE[2], G1[1], np.clip(.4 + 1.4 * (big - .5), 0, 1)); li = mixc(li, G3[0] * .6, .85 * (1 - sm(el, .02, .08))); s_ = sm(gm, .62, .50); c = mixc(c, li, s_); c = mixc(c, G2[1], .8 * sm(k, .16, .02) * sm(gm, 1.1, .7)); return dict(col=c, rough=np.clip(.36 + .4 * (fine - .5), .15, .9), metal=0 * k, emit=np.zeros(p_.shape))
    p.D["sn_jaw"] = grid_design(np.r_[-.25, -.22, -.14, np.linspace(-.05, .92, 11), 1.0], np.linspace(0, np.pi, 13), jaw, jaw_paint, 1.5, -Z_); lay("sn_jaw")
    floor = lambda q, fine=True: turn(np.stack([q[..., 1] * jw(q[..., 0]) * .97, -q[..., 0] * LEN * .97, lip(q[..., 0]) - .0015 - .008 * (1 - q[..., 1] ** 2) * sm(q[..., 0], 1.0, .8)], -1)); p.D["sn_floor"] = grid_design(kp, np.linspace(-1, 1, 7), floor, flesh_paint(.10), 1.2, Z_); lay("sn_floor")
    for i, sd in enumerate((1, -1)):                                 # the skin that stretches at the corner of the mouth
        def web(q, fine=True, sd=sd): k, t = .05 + .33 * q[..., 0], q[..., 1]; a, b = pal(np.stack([k, sd + 0 * k], -1)), floor(np.stack([k, sd + 0 * k], -1)); P = a * (1 - t)[..., None] + b * t[..., None]; P[..., 0] -= sd * .010 * np.sin(np.pi * t) * sm(q[..., 0], .2, 1); return P
        p.D["sn_web%d" % i] = grid_design(np.linspace(0, 1, 5), np.linspace(0, 1, 5), web, lambda q, p_, n: (lambda b: dict(col=mixc(flesh[0], flesh[1], np.clip(.3 + b + .3 * np.sin(q[..., 1] * 40), 0, 1)) * .6, rough=.35 + 0 * b, metal=0 * b, emit=np.zeros(p_.shape), bump=.0007 * np.sin(q[..., 1] * 40)))(fbm(p_, .01, 0, 3)), 1.0, X_ * sd); p.D["sn_web%d" % i].double = .0006; lay("sn_web%d" % i)
        gm = ey[1]; g = gm if sd > 0 else np.pi - gm; P = up(np.array([ey[0], g]), False); ax = unit(np.array([sd * .95, -.18, .34])); FR = frame(ax, -Y_)          # the eye: a ball with a slit
        if i == 0:
            def ball(q, fine=True): a, t = q[..., 1], q[..., 0]; r = .0094; return np.stack([np.sin(t) * np.sin(a) * r, -np.sin(t) * np.cos(a) * r, (np.cos(t) - .35) * r], -1)
            def iris(q, p_, n): x, y = p_[..., 1] / .0094, p_[..., 0] / .0094; r = np.hypot(x, y); sl = sm(np.abs(x) - .15 * np.sqrt(np.clip(1 - (y / .86) ** 2, 0, 1)), .03, -.03) * (np.abs(y) < .86); ray = noise(np.stack([np.arctan2(y, x) * 2, r * .6, 0 * r], -1), .22, 1); c = mixc(lin(.50, .62, .10), lin(.92, .85, .25), ray); c = c * (1 - .85 * sm(r, .72, .92))[..., None]; c = mixc(c, lin(.01, .02, .01), sl); return dict(col=c, rough=.06 + 0 * r, metal=0 * r, emit=(sm(r, .86, .55) * (1 - sl) * (.35 + .5 * ray))[..., None] * LIGHT * .9)
            p.D["sn_eye"] = grid_design(np.linspace(0, 1.45, 5), np.linspace(0, TAU, 13), ball, iris, 4.5, Z_); u = p.D["sn_eye"]; u.uv = u.P[:, :2].copy()
        p.lay.append(("sn_eye", FR @ X, base + G * (P @ X) - G * .0015 * (ax @ X), G, wt, None))
        for j, (k, x, ln, r, jaw_) in enumerate(((.80, .60, .037, .0032, 0), (.90, .55, .012, .0014, 0), (.86, .62, .013, .0015, 1), (.60, .86, .007, .0011, 0), (.46, .90, .006, .0010, 0), (.70, .84, .008, .0012, 1), (.54, .88, .006, .0010, 1))):
            if i == 0 and j in (0, 1):
                def fang(q, fine=True, ln=1.0): t, a = q[..., 0], q[..., 1]; r = .088 * (1 - t) ** .75 * (1 + .25 * bell(t, .12)); return np.stack([r * np.cos(a), r * np.sin(a) + .30 * t ** 2 - .03, -t], -1)
                if j == 0: p.D["sn_fang"] = grid_design(np.array([0, .18, .45, .75, 1.]), np.linspace(0, TAU, 7), fang, lambda q, p_, n: dict(col=mixc(IVORY[0], IVORY[2], sm(q[..., 0], .0, .35)) * (.85 + .3 * noise(p_, .1, 0))[..., None], rough=.22 + 0 * q[..., 0], metal=0 * q[..., 0], emit=np.zeros(p_.shape)), .05, None); d = p.D["sn_fang"]; f = np.cross(d.P[d.T[:, 1]] - d.P[d.T[:, 0]], d.P[d.T[:, 2]] - d.P[d.T[:, 0]]); m = (d.P[d.T].mean(1) - [0, 0, 0]) * [1, 1, 0]; flip = (f * (m - np.stack([0 * m[:, 0], .30 * d.P[d.T].mean(1)[:, 2] ** 2 - .03, 0 * m[:, 0]], -1))).sum() < 0; d.T = d.T[:, ::-1] if flip else d.T; d.N = -d.N if flip else d.N
            P = (floor if jaw_ else pal)(np.array([k, sd * x])); M_ = np.diag([1., 1, -1]) if jaw_ else np.eye(3); up_ = np.array([[1, 0, 0], [0, ca, sa], [0, -sa, ca]]) if jaw_ else np.eye(3); sc = r / .0032 * .037 / ln; p.lay.append(("sn_fang", M_ @ up_ @ X, base + G * (P @ X), G * ln, wt, (sc, sc, 1)))
    def tongue(q, fine=True):
        t, x = q[..., 0], q[..., 1]; w = .0034 * (1 - .55 * t) ; fork = sm(t, .62, 1.0) * .0085; c = np.sign(x) * fork; w_ = np.where(t > .62, w * .5, w); X_l = np.where(t > .62, c + (np.abs(x) - .5) * w * np.sign(x), x * w); return np.stack([X_l, -.075 - .125 * t, -.0135 - .020 * t + .012 * np.sin(t * 4.2) + .012 * t ** 3 - .0006 * x ** 2], -1)
    p.D["sn_tongue"] = grid_design(np.array([0, .15, .3, .45, .61, .625, .75, .88, 1.]), np.array([-1, -.02, .02, 1.]), tongue, lambda q, p_, n: dict(col=mixc(lin(.50, .10, .14), lin(.16, .03, .06), sm(q[..., 0], .3, .9)), rough=.2 + 0 * q[..., 0], metal=0 * q[..., 0], emit=np.zeros(p_.shape)), 1.0, Z_); d = p.D["sn_tongue"]; c = d.par[d.T]; d.T = d.T[~((c[:, :, 0].min(1) > .61) & (np.abs(c[:, :, 1]).max(1) < .1))]; d.double = .0008; lay("sn_tongue")


def snake(p):
    old = np.isin(p.part, range(116, 125)); p.gone |= old | (p.part == 92); e, t, r = body(p, 92); w = p.w(e); fwd = unit(np.array([.265, -.964, -.10])); head(p, e + fwd * .000 - Z_ * .003, r, fwd, w)
