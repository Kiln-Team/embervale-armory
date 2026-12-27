"""python cloaks_n2.py <set ...> [--out folder]: glacierheart (a snow crystal with a heart of ice over frost ferns, icicles at collar and hem), springjaw (hides sewn together, the trap itself on chains, a steel jaw along the hem),
flameguard2 (the Flameguard's burnt wool: the sign in bronze thread, holes and a hem that still glow). The cloth's points, weights and uv are only read. Needs cloaks_n.py (sew, leafp) beside it"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cloaks_n import *  # noqa
from cloaks_n import SETS, sew, leafp, lie, oval
from cloak_loom import F, PX, Loom, curve, mix, nd, ramp, rgb, st, cKDTree
sys.path.insert(0, SETS + "/flameguard2"); D = {}
def design(f): D[f.__name__] = f; return f
ICE = np.array([(.08, .22, .38), (.24, .50, .70), (.56, .80, .92), (.93, .98, 1.0)], F)


def shard(c, x, y, a, l, w, g, light=1.0, sk=None):
    """a crystal: its root at x, y, it points to a (0 = up), two faces and a bevel"""
    s, q = np.sin(a), np.cos(a); sk = g.uniform(-.22, .22) if sk is None else sk; T = lambda P: [(x + u * w * q + v * l * s, y + u * w * s - v * l * q) for u, v in P]; P = T([(-.34, 0), (-.5, .62), (sk, 1.0), (.5, .70), (.36, 0)]); M = T([(-.05, 0), (.06 + sk * .4, .60), (sk, 1.0)]); whole = c.shape(P); c.shadow(whole, .010, .65); along = ((c.X - x) * s - (c.Y - y) * q) / l
    c.metal(whole, ramp(ICE, (.16 + .16 * c.fbm(.05, 9) + .26 * along) * light), .0040, .2, 0, .20, .10); L_ = c.shape([P[0], P[1], P[2], M[1], M[0]]); c.metal(L_, ramp(ICE, (.66 + .16 * c.fbm(.04, 10) + .20 * along) * light), .0040, .2, 0, .18, .10); c.metal(c.stroke((np.array(P + [P[0]]), .0022), (np.array(M), .0018)), (.88, .96, 1.0), .0010, .1, 0, .2, .1); return whole


@design
def glacierheart(c):
    g = np.random.default_rng(8); X, Y, L = c.X, c.Y, c.L; c.ground((.030, .070, .130), (.080, .155, .245), (.120, .270, .380), (.290, .490, .610), folds=.8); f = st(c.orn("snow", .13), .32, .60); c.dye(f * st(Y, L * .85, L * .35), (.150, .270, .390), .55); SI = (.80, .90, .96)
    # frost grows up from the hem and in from the sides
    S = []
    def fern(x, y, a, l, w, depth):
        P = [np.array([x, y])]; n_ = 14; bend = g.uniform(-.05, .05)
        for _k in range(n_): a += bend + g.uniform(-.03, .03); P.append(P[-1] + np.array([np.sin(a), -np.cos(a)]) * l / n_)
        S.append((P, np.linspace(w, w * .35, n_ + 1)))
        if depth: [fern(*P[k], a + s * .95, l * (.36 if depth > 1 else .28) * (1.05 - k / n_), w * .62, depth - 1) for k in range(1, n_, 1 if depth > 1 else 3) for s in (1, -1)]
    for x in np.linspace(-.40, .40, 10): x += g.uniform(-.015, .015); fern(x, L - .16, -x * .4 + g.uniform(-.12, .12), g.uniform(.20, .28) * (.72 + 1.1 * abs(x)), .0044, 2)
    for s in (-1, 1):
        for y in (.30, .48, .64): fern(s * (float(c.w(y)) / 2 - .02), y, -s * 1.05, .125, .0034, 2)
    m = c.stroke(*S); y0 = .420; R = .225; free = st(np.hypot(X, Y - y0), R + .012, R + .045); m = m * free; c.dye(np.clip(nd.gaussian_filter(m, 13) * 1.7, 0, 1), (.42, .62, .76), .55); c.cord(m, (.72, .85, .93), .15, .0009, shade=.25)
    # the snow crystal, each arm of satin leaves on a silver cord, a heart of ice in the middle
    c.dye(np.exp(-(np.hypot(X, Y - y0) / .17) ** 2), (.22, .42, .58), .55); arms, leaves = [], []
    for i in range(6):
        a = i * np.pi / 3; d = np.array([np.sin(a), -np.cos(a)]); o = np.array([0, y0]); arms.append((np.array([o + d * .05, o + d * R * .93]), .0075))
        for r_, l in ((.085, .058), (.120, .074), (.156, .054), (.186, .032)):
            for s in (-1, 1): p = o + d * r_; b = a + s * np.pi / 3; leaves.append((leafp(p[0], p[1], b, l, .0165, .45), lie(b), (.60, .77, .88) if s < 0 else (.78, .90, .97), 1.0))
        p = o + d * R * .90; leaves.append((leafp(p[0], p[1], a, .040, .022, .4), lie(a), SI, 1.05)); b = a + np.pi / 6; q = np.array([np.sin(b), -np.cos(b)]); p = o + q * .060; leaves.append((leafp(p[0], p[1], b, .062, .024, .5), lie(b), (.38, .60, .76), 1.0)); c.cord(c.disc(*(o + q * .150), .0052), SI, .8, .0026)
    sew(c, leaves, .5, .0018, .0021, (.03, .08, .14), .7, .7); c.cord(c.stroke(*arms), SI, .85, .0030)
    for i in range(6): a = i * np.pi / 3 + np.pi / 6; shard(c, 0, y0, a, .062, .034, g, .85, 0)
    for i in range(6): a = i * np.pi / 3; shard(c, 0, y0, a, .088, .040, g, 1.0, 0)
    c.metal(c.shape([(.024 * np.sin(k * np.pi / 3 + .52), y0 - .024 * np.cos(k * np.pi / 3 + .52)) for k in range(6)]), ramp(ICE, .75 + .5 * (y0 - Y) / .05), .0065, .1, 0, .15, .1)
    for _ in range(46):
        x, y = g.uniform(-.38, .38), g.uniform(.13, L - .30); q = g.uniform(.0014, .0030)
        if np.hypot(x, y - y0) > R + .03: c.put(c.disc(x, y, q), (.85, .94, 1.0), 1.0, c.h + .0010, .1, .5)
    e = np.where(Y < L - .20, c.side, 9).astype(F); c.edge = e; c.border(.026, .45, ((0, .0046), (1, .0030)), (.74, .86, .94), gold=.5)
    # icicles hang from a silver yoke; at the hem two rows of crystals
    W = float(c.w(.06)) / 2; xs = np.linspace(-W, W, 60); arc = lambda x: .052 - .35 * x ** 2
    for i, x in enumerate(np.linspace(-W * .96, W * .96, 19)): shard(c, x, arc(x) - .006, np.pi + x * -.35, (.030 if i % 2 else .062) * g.uniform(.85, 1.2) + .030 * (i % 4 == 0), .021 + .004 * g.random(), g)
    yoke = (Y < arc(X) + .004) * c.body; c.patch(yoke.astype(F), (.52, .66, .76), .0024, 1, .0020, SI, .0065, .7, .2); c.cord(c.stroke((np.stack([xs, arc(xs) + .003], 1), .0072)), SI, .9, .0030)
    ok = np.zeros(X.shape, F)
    for row, (n, y, l, w, k) in enumerate(((11, L - .185, .135, .082, .80), (12, L - .205, .165, .070, 1.0))):
        for i in g.permutation(n): x = ((i + .5) / n - .5) * float(c.w(L - .06)) * 1.0; ln = l * g.uniform(.80, 1.08); ln = min(ln, L - .010 - y); ok = np.maximum(ok, shard(c, x + g.normal() * .006, y + g.uniform(-.02, .012), np.pi - x * .22 + g.normal() * .05, ln, w * g.uniform(.9, 1.15), g, k))
    zb = L - .196 + .004 * np.sin(X * 23); band = st(np.abs(Y - zb) * PX, .019 * PX + .7, .019 * PX - .7) * c.body; c.patch(band, (.50, .65, .76), .0024, 1, .0024, None, shade=.7, lumps=.25); q = np.abs(np.mod(X / .030, 1) - .5) * 2; k = np.abs(Y - zb) / .0125 + q; c.satin(st(k, .95, .85), (.12, .26, .42), .4 * np.sign(X), .0022, .0012, .15, .3); c.satin(st(k, .42, .32), SI, .8, .0022, .0014, .15, .3, gold=.5)
    for s in (-1, 1): c.cord(st(np.abs(Y - zb - s * .0185) * PX, 3.6, 2.2) * c.body, SI, .8, .0022)
    c.mask = c.body & ((Y < L - .172) | (ok > .5)) & (Y < L - .003); c.edge_(); c.wear(.08, .0, .1)


@design
def springjaw(c):
    g = np.random.default_rng(6); X, Y, L = c.X, c.Y, c.L; c.ground((.070, .050, .038), (.150, .110, .080), folds=.6); TH = (.70, .58, .40)
    # hides of five beasts, sewn edge to edge with a thong
    PX0 = [(-.5, -.05), (-.05, -.05), (-.02, .28), (-.5, .33)], [(-.07, -.05), (.5, -.05), (.5, .26), (-.04, .30)], [(-.5, .30), (-.16, .27), (-.12, .70), (-.5, .74)], [(.17, .27), (.5, .23), (.5, .64), (.13, .71)], [(-.18, .26), (.19, .25), (.15, .72), (-.14, .73)], [(-.5, .71), (.04, .69), (.02, 1.2), (-.5, 1.2)], [(.02, .69), (.5, .62), (.5, 1.2), (0, 1.2)]
    COL = [(.235, .130, .072), (.160, .105, .070), (.150, .088, .055), (.250, .150, .088), (.105, .074, .056), (.200, .112, .064), (.135, .090, .062)]
    for k, (P, col) in enumerate(zip(PX0, COL)):
        m = c.shape(P) * c.body; c.patch(m, col, .003, 0, .0022, None, shade=.75, lumps=.8, hide=True, seed=k); n = c.fbm(.004, 60 + k, 2); cr = st(np.abs(c.fbm(.05, 70 + k, 3)), .035, .0) * .5; c.sh *= 1 - m * (.10 * np.abs(n) + .28 * cr); c.h -= .0004 * cr * m; c.dye(m * st(c.fbm(.07, 80 + k), .25, .8), np.array(col) * 1.55, .55)
    done = []
    for P in PX0:
        for a, b in zip(P, P[1:] + P[:1]):
            a, b = np.array(a), np.array(b); mid = (a + b) / 2
            if abs(a[0]) == .5 and abs(b[0]) == .5 or max(a[1], b[1]) <= 0 or min(a[1], b[1]) > 1 or any(np.hypot(*(mid - q)) < .060 for q in done): continue
            done.append(mid); ln = np.hypot(*(b - a)); t = (b - a) / ln; n = np.array([-t[1], t[0]]); k = int(ln / .024); Q = []
            for i in range(k): p = a + t * (i + .5) * ln / k; Q += [(np.array([p - n * .0125 - t * .005, p + n * .0125 + t * .005]), .0036)]
            Q = [q for q in Q if abs(q[0][0][0]) < .46 and 0 < q[0][0][1] < L]; [c.put(c.disc(*e, .0032), (.03, .02, .015), .6, c.h - .0008) for q in Q for e in q[0]]
            if Q: c.cord(c.stroke(*Q), TH, 0, .0018, .007, .55)
    # iron, with rust in its hollows
    steel = ramp([(.09, .09, .10), (.24, .24, .255), (.46, .455, .45), (.74, .72, .68)], .48 + .42 * c.fbm(.030, 5) + .22 * c.noise(.09, 6, .004)); rust = st(c.fbm(.040, 7), .05, .50)[..., None]; steel = mix(steel, rgb((.43, .170, .062)) * (.8 + .3 * c.noise(.008, 8))[..., None], rust * .70)
    def iron(m, puff=.004, tone=1.0, dents=.5): c.metal(m, steel * tone, puff, dents, .75, .42, .72)
    def chain(P, step=.0225):
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for i, u in enumerate(np.arange(.010, d[-1], step)): p, q = (np.array([np.interp(v, d, P[:, k]) for k in (0, 1)]) for v in (u, u + .01)); a = np.arctan2(q[0] - p[0], q[1] - p[1]) ; a = -a; o, h_ = c.disc(*p, .0100, .0165, a), c.disc(*p, .0046, .0105, a); iron(np.clip(o - h_, 0, 1) if i % 2 == 0 else c.disc(*p, .0040, .0165, a), .0045, 1.1)
    y0, R = .475, .170
    for s in (-1, 1): chain(curve([(s * .165, .035), (s * .200, .16), (s * .150, .27), (s * .105, .335)], 90)); chain(curve([(s * .185, y0 + .06), (s * .275, .62), (s * .265, .74), (s * .225, .80)], 90))
    for s in (-1, 1):                                                 # the two leaf springs
        o = c.shape(curve([(s * (R - .01), y0 - .034), (s * (R + .070), y0 - .040), (s * (R + .112), y0), (s * (R + .070), y0 + .040), (s * (R - .01), y0 + .034)], 40)); h_ = c.shape(curve([(s * (R - .01), y0 - .016), (s * (R + .060), y0 - .019), (s * (R + .086), y0), (s * (R + .060), y0 + .019), (s * (R - .01), y0 + .016)], 40)); iron(np.clip(o - h_, 0, 1), .0050, .95); iron(c.disc(s * (R + .099), y0, .0135), .0060, 1.15)
    r = np.hypot(X, Y - y0); c.shadow(st(r, R + .02, R) , .02, .5); c.dye(st(r, R, R * .8), (.045, .034, .028), .65)
    bar = c.shape([(-R, y0 - .015), (R, y0 - .015), (R, y0 + .015), (-R, y0 + .015)]); iron(bar, .0050, .75); iron(c.shape([(-.013, y0 - R), (.013, y0 - R), (.013, y0 + R), (-.013, y0 + R)]), .0040, .62)
    for i in range(22):                                              # teeth look inwards
        a = (i + .5) * 2 * np.pi / 22
        if abs(np.cos(a)) < .17: continue
        d, t = np.array([np.sin(a), -np.cos(a)]), np.array([np.cos(a), np.sin(a)]); o = np.array([0, y0]); l = .056 if i % 2 else .046; A_, B_, T_ = o + d * (R - .004) - t * .0205, o + d * (R - .004) + t * .0205, o + d * (R - l); iron(c.shape([A_, B_, T_]), .0045, .82); iron(c.shape([A_, o + d * (R - .004), T_]), .0030, 1.30, .2)
    iron(c.ring(0, y0, R + .004, .026), .0060, 1.0); iron(c.ring(0, y0, R - .008, .0055), .0022, .55)
    for s in (-1, 1): iron(c.shape([(s * (R - .022), y0 - .030), (s * (R + .024), y0 - .030), (s * (R + .024), y0 + .030), (s * (R - .022), y0 + .030)]), .0060, .92); [c.metal(c.disc(s * (R + .001), y0 + k * .017, .0072), (.62, .58, .50), .0050, .2, .8, .36) for k in (-1, 1)]
    pan = c.disc(0, y0, .058); iron(pan, .0050, .95); cut_ = st(np.abs(np.abs(np.mod((X + Y) / .015, 1) - .5) - .5), .16, .04) + st(np.abs(np.abs(np.mod((X - Y) / .015, 1) - .5) - .5), .16, .04); q = st(np.hypot(X, Y - y0), .046, .043); c.sh *= 1 - .42 * np.clip(cut_, 0, 1) * q; c.h -= .0012 * np.clip(cut_, 0, 1) * q; c.metal(c.disc(0, y0, .0115), (.66, .60, .48), .0060, .2, .8, .36)
    for i in range(10): a = (i + .5) * 2 * np.pi / 10; c.metal(c.disc((R + .004) * np.sin(a), y0 - (R + .004) * np.cos(a), .0052), (.60, .55, .47), .0038, .2, .7, .38)
    # the steel jaw along the hem
    n = 9; w = float(c.w(L)); z = L - .135; x = X / w * n + (n % 2) * .5; q = np.abs(np.mod(x, 1) - .5) * 2; j = np.floor(x).astype(int) + 9; l = (.122 - .034 * g.random(24))[j]; tooth = Y < z + l * (1 - q ** 1.15) + .006; c.mask = c.body & (Y < L - .004) & tooth; c.edge_(); m = (c.mask & (Y > z - .010)).astype(F); c.metal(m, steel * (np.where(np.mod(x, 1) < .5, 1.25, .72))[..., None], .0050, .7, .7, .42, .70); c.dye(st(c.edge, .004, .001) * m, (.84, .82, .78), .65); bar = st(np.abs(Y - z + .034 - .003 * np.sin(X * 31)) * PX, .034 * PX + .7, .034 * PX - .7) * c.body; iron(bar, .0056)
    c.sh *= 1 - .40 * st(np.abs(np.abs(Y - z + .034) - .024), .0016, .0004) * bar
    for i in range(-6, 7): c.metal(c.disc((i + 0) * w / n * .96 / 1, z - .034, .0112), (.62, .58, .51), .0080, .3, .9, .38)
    e = np.where(Y < z - .070, c.side, 9).astype(F); c.patch(st(e, .0236, .0230) * c.body * (Y < z - .068), (.150, .080, .046), .0024, 1, .0024, (.74, .62, .44), .008, hide=True, shade=.75); c.edge_(); c.wear(.45, .05)


@design
def flameguard2(c):
    import flame
    g = np.random.default_rng(4); X, Y, L = c.X, c.Y, c.L; BR = [(.42, .22, .085), (.66, .37, .145), (.86, .55, .24), (.97, .74, .40)]
    c.ground((.215, .046, .028), (.500, .130, .066), (.165, .038, .026), (.400, .100, .054), p=.0032, lumps=1.35, folds=1.0); nap = c.fbm(.010, 8, 3, sy=.022); c.sh *= .92 + .18 * nap; c.h += .0006 * nap
    for s in (1, -1): x0 = .165 + .055 * Y / L; seam = np.abs(X - s * x0) * PX; c.sh *= 1 - .50 * st(seam, 5, .6); c.h -= .0012 * st(seam, 5, 0); [c.put(st(np.abs(X - s * (x0 + k * .0068)) * PX, 1.9, .7) * st(np.abs(np.mod(Y / .0115, 1) - .5), .34, .27), (.62, .42, .25), 1, c.h + .0009) for k in (-1, 1)]
    c.ragged(L - .075, .055, 3, .034); wob = .0060 * c.fbm(.016, 40, 3) + .0025 * c.noise(.006, 47); hd = np.full(X.shape, 9, F)
    for x, y, a, b, t in ((-.245, L - .270, .0230, .0330, .5), (-.180, L - .205, .0090, .0120, .2), (.130, L - .185, .0130, .0180, -.3), (.285, L - .330, .0170, .0230, -.5), (.262, L - .262, .0070, .0085, 0), (-.300, L - .190, .0080, .0100, 0), (.030, L - .235, .0065, .0085, .6)):
        ca, sa = np.cos(t), np.sin(t); u, v = (X - x) * ca + (Y - y) * sa, -(X - x) * sa + (Y - y) * ca; hd = np.minimum(hd, (np.hypot(u / a, v / b) - 1) * min(a, b) + wob)
    c.mask &= hd > 0; c.edge_(); solid = c.mask | ~c.body & (Y < L - .16); d = nd.distance_transform_edt(np.pad(solid, 2, mode="edge"))[2:-2, 2:-2].astype(F) / PX; n1, n2 = c.fbm(.022, 41, 3), c.fbm(.006, 42, 2); dn = d * (1 + .55 * n1) + .003 * n1; black = st(dn, .034, .016); brown = st(dn, .105, .020)
    # a plain woven braid down both sides, in bronze and dark thread
    e = np.minimum(c.side, 9); q = np.where(Y > .06, Y, X); k = np.abs(np.mod(q / .026, 1) - .5) * 2; z = np.abs((e - .020) / .0095); band = st(e, .0335, .0325) * st(e, .0060, .0070) * c.body; c.patch(band, (.105, .040, .028), .0026, 1, .0014, None, shade=.6, lumps=.3); c.satin(band * st(np.abs(z - k), .34, .24) * (z < 1), ramp(BR, .45 + .3 * c.fbm(.04, 48)), .6 * np.sign(np.mod(q / .026, 1) - .5), .0024, .0010, .15, .3, gold=.45, wear=.35)
    for i in (.0072, .0325): c.cord(st(np.abs(e - i) * PX, 2.6, 1.3) * c.body, BR[1], .4, .0011)
    # the sign, larger, each tongue in its own direction from ember to gold
    SC, y0 = 1.95, .560; T = flame.tongues(); shapes = []
    for C, w in T: t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); s = np.stack([t[:, 1], -t[:, 0]], 1); R = np.concatenate([C + s * w[:, None], (C - s * w[:, None])[::-1]]) * SC; shapes.append(np.stack([R[:, 0], y0 - R[:, 1]], 1))
    whole = c.shape(*shapes); far = (nd.distance_transform_edt(whole < .5) / PX).astype(F); c.dye(st(far, .030, .004), (.070, .022, .016), .75); c.cord(st(np.abs(far - .0056) * PX, 4.0, 2.4) * (far > 0), BR[1], .45, .0016)
    for i in (3, 4, 1, 2, 0, 5):
        C = T[i][0] * SC; tree = cKDTree(np.stack([C[:, 0], y0 - C[:, 1]], 1)); m = c.shape(shapes[i]); on = m > .01; dd, ix = tree.query(np.stack([X[on], Y[on]], 1)); tq = np.gradient(C, axis=0); ang = np.zeros(X.shape, F); ang[on] = np.arctan2(-tq[ix, 1], tq[ix, 0]) + np.pi / 2 + .55 * np.sign(X[on] - C[ix, 0]); k = np.zeros(X.shape, F); k[on] = ix / 39.; ins = c.inside(m); core = np.clip(ins / (float(T[i][1].max()) * SC * .85), 0, 1)
        col = ramp([(.52, .12, .035), (.82, .32, .075), (.94, .58, .19), (1.0, .82, .44)], np.clip(.10 + .85 * core + .10 * c.fbm(.03, 50) - .15 * k, 0, 1)) if i < 5 else ramp(BR, .45 + .4 * c.fbm(.05, 51)); c.satin(m, col, ang, .0027, .0030, gold=.42, wear=.20); c.dye(st(ins, .0032, .0015) * m, (.26, .085, .030), .6)
    S = [(leafp(x, y, a, l, l * .42, .35), lie(a), BR[2], 1) for x, y, a, l in ((-.052, .205, .1, .026), (.060, .190, -.15, .030), (.018, .140, .1, .022), (-.105, .285, -.3, .020), (.118, .300, .3, .022), (-.022, .108, 0, .014))]; sew(c, S, .4, .0012, .0022, (.10, .03, .02))
    # scorched, charred, still glowing at the very edge
    c.col = mix(c.col, c.col * .38 + rgb((.070, .036, .020)), (brown * (1 - black) * .88)[..., None]); c.col = mix(c.col, rgb((.030, .024, .022)) * (1 + .6 * n2)[..., None], (.96 * black)[..., None]); c.met *= 1 - black; c.rough = np.clip(c.rough + .1 * black, 0, 1); c.h -= .0008 * black * (n2 > 0); c.h += .0016 * st(d, .010, .001)
    hot = st(c.fbm(.055, 43), -.42, .12); rim = st(d * (1 + .5 * n2), .0085, .0015) * hot; vein = np.exp(-((d - .017) / .0060) ** 2) * st(c.fbm(.040, 53), .05, .45) * st(c.noise(.0045, 44), -.25, .55); heat = np.clip(rim + .8 * vein, 0, 1); c.dye(st(d, .034, .004) * hot, (.40, .070, .015), .50); c.put(np.clip(heat * 1.1, 0, 1), ramp([(.60, .09, .015), (.98, .30, .04), (1.0, .60, .16), (1.0, .88, .50)], heat * (.75 + .25 * n2)), 1.25, c.h, 0, .85)
    sp = c.shape(*[np.array([x, y]) + r * np.array([[0, -1], [.8, 0], [0, 1], [-.8, 0]]) for x, y, r in ((g.uniform(-.40, .40), L - .07 - .13 * g.random() ** 1.7, g.uniform(.0014, .0034)) for _ in range(110))]) * black * st(c.noise(.05, 45), -.2, .3); c.put(sp, (1.0, .50, .12), 1.2)
    c.patch(st(Y, .0440, .0430) * c.body, (.165, .092, .052), .0024, 1, .0024, (.66, .48, .30), .007, hide=True, shade=.75, lumps=.5); c.wear(.30, .08)


if __name__ == "__main__":
    A = sys.argv[1:]; out = (gear_paths.WORK + "/scratch/round_n/cloaks/out")
    if "--out" in A: i = A.index("--out"); out = A[i + 1]; A = A[:i] + A[i + 2:]
    for s in A: t = time.time(); c = Loom(s, seed=21); D[s](c); c.finish(out + "/%s/tex_src/cloak" % s, out + "/%s/work" % s, relief=.9); print("CLOAK %s %.0f s, cloth %.2f long" % (s, time.time() - t, c.L), flush=True)
