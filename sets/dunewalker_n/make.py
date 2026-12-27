"""python dunewalker_n/make.py chest|hood: the Dunewalker's falcon feathers one by one: each a shaft with two vanes of barbs, barred, a little curled, split here and there (the splits and the tip are cut in the shape: the game
ignores a see-through picture), laid as a wing is: long primaries, over them greater, median and lesser coverts, on both faces; the shoulder in close rows; the turban's plume. Wing and joints where they were."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "viper_n")); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit import *  # noqa
import places
CREAM, BUFF, RUST, BROWN, DARK = lin(.88, .77, .58), lin(.76, .56, .34), lin(.62, .36, .18), lin(.36, .22, .13), lin(.175, .110, .072); SHAFT = lin(.86, .78, .62)


class Feather:
    """par = (x -1..1 across: below 0 the narrow outer vane, y 0 root .. 1 tip). kind: 'primary', 'covert', 'small'. L, W metres (W = full width)"""
    def __init__(s, L, W, kind, seed, outer=.38, bow=.05, curl=.05, camber=.16, point=.5, nicks=3, quill=.10, bars=7, tone=0.):
        r = np.random.default_rng(seed); s.L, s.W, s.kind, s.seed, s.outer, s.bow, s.curl, s.camber, s.point, s.quill, s.bars, s.tone = L, W, kind, seed, outer, bow, curl, camber, point, quill, bars, tone; s.off = r.uniform(0, 9, 3); y = np.linspace(.36, .90, nicks + 1)[:-1] + r.uniform(0, .5 / max(nicks, 1), nicks) if nicks else []; s.nick = [(float(b), 1 if i % 3 else -1, r.uniform(.30, .52)) for i, b in enumerate(y)]
        s.cuts = [(r.uniform(.25, .95), r.choice([-1, 1]), r.uniform(.35, .9)) for _ in range(9)]                     # shorter partings, only painted
    def half(s, y, side):
        """how wide the vane is there, 0..1"""
        g = sm(y, s.quill * .75, s.quill + .20) ** .8; a = .60 if side < 0 else .52; e = np.clip((y - a) / (1 - a), 0, 1); tip = np.maximum(1 - e ** (2.1 if side > 0 else 1.7), 0) ** (.62 if s.point < .5 else .85); n = 1 - .18 * sm(y, .50, .66) * (s.kind == "primary") * (side < 0); return g * tip * n
    def surf(s, q, fine=True):
        x, y = q[..., 0], np.clip(q[..., 1], 0, 1); ax, sd = np.abs(x), np.where(x < 0, -1., 1.); wv = s.W * np.where(x < 0, s.outer, 1 - s.outer); hw = np.where(x < 0, s.half(y, -1), s.half(y, 1)); pull, slip = np.zeros(x.shape), np.zeros(x.shape)
        for b, side, deep in s.nick: k = np.maximum(1 - np.abs(y - b) / .016, 0) * (sd == side); pull = np.maximum(pull, k * deep * ax); slip = slip + k * .030 * ax
        X = x * (1 - pull) * hw * wv; sweep = .55 * np.abs(X) * (1 - sm(y, .80, 1.0) * .8); Y = (y - slip) * s.L + sweep * sm(y, .04, .2) * (1 - y) ** .3; bow = s.bow * s.L * y ** 2; z = s.curl * s.L * (y ** 2.4 - .35 * np.sin(np.pi * y)) - s.camber * (X * X / s.W * 2.2) + .0
        shaft = .0016 * (s.L / .4) ** .5 * (1 - .75 * y); z = z + (shaft * np.maximum(1 - (np.abs(X) / (shaft * 1.6)) ** 2, 0) if fine else shaft * .5 * (ax < .05))
        if fine: b = Y - 1.05 * np.abs(X); z = z + .00022 * np.sin(b * TAU / .0021) * sm(np.abs(X), shaft, shaft * 3) + .0011 * (fbm(np.stack([X * .3 + sd, b, 0 * x], -1) + s.off, .012, 0, 2) - .5)
        return np.stack([X + bow, -Y, z], -1)
    def paint(s, q, p, n):
        x, y = q[..., 0], np.clip(q[..., 1], 0, 1); ax, sd = np.abs(x), np.where(x < 0, -1., 1.); X = np.abs(p[..., 0] - s.bow * s.L * y ** 2); b = -p[..., 1] - 1.05 * X; g = np.stack([sd * 3 + X * .25, b, 0 * x], -1) + s.off; barb = fbm(g, .0042, 1, 2); fine = .5 + .5 * np.sin(b * TAU / .0021 + 2 * barb); big = fbm(g, .05, 0, 3); jag = .28 * (noise(g, .0035, 2) - .5) + .25 * (big - .5)
        if s.kind == "small":                                            # dark drop along the shaft, light hem
            drop = sm(np.abs(x) - .42 * sm(y, .25, .62) * sm(y, 1.02, .80) + jag * .5, .10, -.06); hem = sm(np.maximum(ax, sm(y, .72, 1.0)) + jag * .35, .66, .90); c = mixc(mixc(RUST, BUFF, .45 + 1.0 * (big - .5) + s.tone), DARK * 1.3, drop * .92); c = mixc(c, CREAM * .95, .80 * hem * (1 - .6 * drop)); bar = bell(np.mod(y * s.bars + .5 + jag, 1) - .5, .13) * (1 - drop) * (1 - hem); c = mixc(c, BROWN, .75 * bar)
        else:
            k = np.mod(y * s.bars + .22 * ax * sd * 0 - .30 * ax + jag, 1); bar = sm(np.abs(k - .5), .27, .21); light = mixc(BUFF, CREAM, np.clip(.45 + s.tone + .9 * (big - .5) + .35 * (sd > 0) * ax, 0, 1)); light = mixc(light, RUST, np.where(sd < 0, .55, .18)[..., None][..., 0]); dark = mixc(DARK, BROWN, np.clip(.35 + 1.2 * (big - .5), 0, 1)); c = mixc(light, dark, bar); spread = sm(ax, .30, .05) * .55; c = mixc(c, dark, spread * (1 - bar))
            tipd = sm(y + jag * .10, .80, .88) if s.kind == "primary" else sm(y + jag * .10, .84, .90); c = mixc(c, DARK * 1.1, .92 * tipd); c = mixc(c, CREAM, .85 * sm(np.maximum(y, .0) + .05 * jag, .965, .985)); c = mixc(c, dark, .75 * sm(ax * (sd < 0), .86, 1.0) * (s.kind == "primary"))
        c = c * (.72 + .30 * fine + .34 * (barb - .5))[..., None]; part = np.zeros(x.shape)
        for a, side, deep in s.cuts: part = np.maximum(part, (sd == side) * sm(np.abs(b - a * s.L * .97) + .0005, .0016, .0004) * sm(ax, 1 - deep, 1 - deep + .15))
        c = c * (1 - .75 * part)[..., None]; w = .0011 * (s.L / .4) ** .5 * (1.25 - y); sh = sm(X, w * 1.35, w * .7); c = mixc(c * (1 - .45 * bell(X - w * 2.0, w * 1.1))[..., None], SHAFT * (1.02 - .55 * y)[..., None], sh); down = sm(y, s.quill + .16, s.quill + .02) * (1 - sh); c = mixc(c, lin(.70, .64, .56), .7 * down); hid = .50 + .50 * sm(y, .05, .42)
        return dict(col=np.clip(c, 0, 1) * hid[..., None], rough=np.clip(.52 + .12 * (barb - .5) - .20 * sh + .1 * down, .2, .9), metal=0 * x, emit=np.zeros(p.shape), bump=-.0003 * part)
    def design(s, cols, n, big, double=.0007):
        rows = np.r_[0, np.linspace(s.quill * .8, .86, n), .93, .975, 1.0]
        for b, _, _ in s.nick: rows = np.r_[rows[np.abs(rows - b) > .024], b - .016, b, b + .016]
        rows = np.sort(rows); A, B = np.meshgrid(rows, cols, indexing="ij"); par = np.stack([B, A], -1); P = s.surf(par, False); wv = np.where(B < 0, s.outer, 1 - s.outer); hw = np.maximum(np.where(B < 0, s.half(A, -1), s.half(A, 1)), .02); uv = np.stack([B * wv * s.W * (hw * .9 + .1), -A * s.L], -1); d = Design(P, uv, sheet(len(rows), len(cols)), par, s.surf, s.paint, big, Z_); d.double = double; i = np.unique(np.r_[0:len(rows) - 1:2, len(rows) - 2, len(rows) - 1]) if len(rows) > 5 else np.arange(len(rows)); j = np.r_[0:len(cols):2]; I = i[:, None] * len(cols) + j; a, b, c, e = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel(); B = np.r_[np.stack([a, b, c], 1), np.stack([a, c, e], 1)]; f = np.cross(d.P[B[:, 1]] - d.P[B[:, 0]], d.P[B[:, 2]] - d.P[B[:, 0]]); d.backT = np.where((f[:, 2] < 0)[:, None], B[:, ::-1], B)[np.linalg.norm(f, axis=1) > 6e-7]; return d          # the under side: the same feather with half the lines


C5F, C3F = np.array([-1, -.45, 0, .45, 1.]), np.array([-1, 0, 1.])
SETS = dict(a1=(Feather(.47, .052, "primary", 1, .30, .06, -.05, bars=9, nicks=3, point=.6, quill=.13), C5F, 9, 1.30), a2=(Feather(.43, .056, "primary", 2, .34, .08, -.06, bars=8, nicks=3, point=.6, quill=.13), C5F, 9, 1.30), a3=(Feather(.33, .058, "secondary", 3, .42, .10, -.06, bars=6, nicks=2, point=.3, quill=.13), C5F, 8, 1.30),
            b1=(Feather(.26, .050, "secondary", 4, .42, .08, -.06, bars=6, nicks=2, point=.4, tone=.05), C5F, 6, 1.30), b2=(Feather(.23, .050, "secondary", 5, .45, .06, -.08, bars=5, nicks=1, point=.3, tone=.10), C5F, 6, 1.30),
            c1=(Feather(.155, .044, "small", 6, .46, .05, -.10, bars=4, nicks=1, point=.4), C5F, 4, 1.25), c2=(Feather(.105, .038, "small", 7, .48, .04, -.12, bars=3, nicks=0, point=.3, tone=.15), C3F, 4, 1.25))
SHOULDER = dict(s1=(Feather(.195, .068, "secondary", 11, .46, .04, .035, bars=5, nicks=2, point=.4, tone=.05), C5F, 4, 1.25), s2=(Feather(.182, .066, "small", 12, .47, -.04, .035, bars=4, nicks=1, point=.4), C5F, 3, 1.25), s3=(Feather(.172, .064, "small", 13, .45, .05, .035, bars=5, nicks=1, point=.4, tone=.18), C5F, 3, 1.25))
PLUME = dict(p1=(Feather(.36, .040, "primary", 21, .36, .10, .10, bars=8, nicks=3, point=.6, quill=.10), C5F, 10, 1.0), p2=(Feather(.30, .042, "secondary", 22, .42, .12, .10, bars=6, nicks=2, point=.5, quill=.10), C5F, 9, 1.0), p3=(Feather(.12, .034, "small", 23, .48, .06, .14, bars=3, nicks=1, point=.4), C5F, 5, 1.0))
def add(p, S, one=()): [p.D.__setitem__(k, f.design(c, n, b, 0 if k in one else .0012)) for k, (f, c, n, b) in S.items()]


def feather(p, key, root, d, n, k=1.0, mirror=False, twist=0., wide=1.0, bend=None):
    X = frame(n, d); c, s = np.cos(twist), np.sin(twist); X = np.stack([X[0] * c + X[2] * s, X[1], X[2] * c - X[0] * s]); X[0] = -X[0] if mirror else X[0]; L = p.D[key].uv[:, 1]; mid = root + unit(np.asarray(d, float)) * abs(L.min()) * k * .5; p.put(key, X, root, k, p.w(mid) if bend is None else [bend(v) for v in (p.D[key].P * [wide, 1, 1] * k) @ X + root], (wide, 1, 1))


UPPER, ELBOW, WRIST = np.array([.183, .074, 1.437]), np.array([.351, .116, 1.235]), np.array([.521, .077, 1.044])
def armline(p):
    """the shoulder's feathers bend with the arm under them: weights by the place along the upper arm, the same all round, so that no feather stands off like a board when the elbow bends"""
    a, b = UPPER, ELBOW; L = np.linalg.norm(b - a); t = ((p.V - a) @ (b - a)) / L ** 2; near = np.linalg.norm(p.V - (a + np.clip(t, 0, 1.4)[:, None] * (b - a)), axis=1); q = (near < .13) & (p.V[:, 0] > .15); use = np.zeros(len(p.V), bool); use[p.M["T"][~p.gone]] = True; q &= use; g = np.linspace(-.2, 1.35, 32); nm = p.M["names"]; F = np.zeros((len(p.V), len(nm))); [np.add.at(F, (np.arange(len(p.V)), p.M["J"][:, i]), p.M["W"][:, i]) for i in range(4)]; out = np.array([(F[q] * (k := np.exp(-((t[q] - x) / .09) ** 2))[:, None]).sum(0) / max(k.sum(), 1e-9) for x in g]); print("N arm line", {round(float(x), 2): {nm[i]: round(float(r[i]), 2) for i in np.argsort(-r)[:3] if r[i] > .03} for x, r in zip(g[::5], out[::5])})
    def f(v):
        x = float((v - a) @ (b - a) / L ** 2); r = np.array([np.interp(x, g, out[:, i]) for i in range(len(nm))]); o = np.argsort(-r)[:4]; r_ = r[o] / r[o].sum(); return {nm[i]: float(w) for i, w in zip(o, r_) if w > .004}
    return f


HANDF = dict(e1=(Feather(.165, .050, "secondary", 31, .44, .05, .05, bars=5, nicks=2, point=.4, tone=.04), C5F, 4, 1.25), e2=(Feather(.110, .044, "small", 32, .47, .04, .05, bars=3, nicks=1, point=.4, tone=.1), C5F, 3, 1.25), h1=(Feather(.100, .0215, "secondary", 33, .42, .05, -.03, camber=.10, bars=6, nicks=2, point=.5, quill=.06), C5F, 5, 2.2), h2=(Feather(.062, .0200, "small", 34, .46, .04, -.03, camber=.10, bars=3, nicks=1, point=.4, quill=.06), C3F, 5, 2.2))
def hands():
    """the feathers of the gauntlets: the fan on the back of the hand and the tufts at the elbow, each where an old one lay; the tufts shorter, in two rows, and their ends follow the upper arm a little"""
    p = Piece(ME, "hands"); q = p.region((.403, .523, .597, .737)); n = np.bincount(p.part); fe = []; add(p, HANDF); r = np.random.default_rng(4)
    for i in np.unique(p.part[q]):
        m = p.part == i
        if n[i] not in (48, 64) or not q[m].all(): continue
        v = p.C[m]; c = v.reshape(-1, 3); mid = c.mean(0); sd = np.sign(mid[0]); f = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); V = np.linalg.svd(c - mid, full_matrices=False)[2]; ax = V[0]; el = n[i] == 48; ax = ax * np.sign(ax[2]) * (1 if el else -1); L = np.ptp((c - mid) @ ax); A = (ELBOW + (WRIST - ELBOW) * .2) * [sd, 1, 1]; B = WRIST * [sd, 1, 1]; k = np.clip(((mid - A) @ (B - A)) / ((B - A) @ (B - A)), -.6, 1.3); out = mid - (A + k * (B - A)); nn = unit(f.sum(0)); p.gone |= m
        if (nn @ out if el else sd * nn[0]) > 0: fe.append((el, sd, mid - ax * L / 2, ax, nn, L, p.w(mid)))
    print("N old feathers", len(fe), "elbow", sum(f[0] for f in fe)); lay = lambda key, o, d, nn, k, mi, tw, W, wide=1.: p.put(key, (lambda X: np.stack([-X[0] if mi else X[0], X[1], X[2]]))(frame(nn, d)), o, k, W, (wide, 1, 1))
    for i, (el, sd, o, d, nn, L, W) in enumerate(sorted(fe, key=lambda f: (f[1], f[0], f[5]))):
        J41, J42 = ("j041", "j042") if sd > 0 else ("j071", "j072")
        if el:
            for key, k, off, back_ in (("e1", .84 * L / .165, .0, 0), ("e2", .80 * L / .165, .0035, .004)):
                de = HANDF[key]; dd = unit(d - nn * .10); X = frame(nn, dd); X[0] *= sd * (1 if i % 2 else -1); P = p.D[key].P * k @ X + o + nn * (off + .0016 * (i % 2) - .005 * (sd > 0)); E = ELBOW * [sd, 1, 1]; u = unit((ELBOW - WRIST) * [sd, 1, 1]); W_ = [(lambda b: {J42: 1 - b, J41: b} if b > .004 else {J42: 1.})(.45 * float(sm(np.array((v - E) @ u), -.02, .10))) for v in P]; p.put(key, X, o + nn * (off + .0016 * (i % 2) - .005 * (sd > 0)), k, W_)
        else: key = "h1" if L > .068 else "h2"; lay(key, o + nn * .0004, d, nn, L / p.D[key].uv[:, 1].__abs__().max(), i % 2, 0, W, 1.05)
    print("N hands", {k: 2 * len(d.T) for k, d in p.D.items()}, len(p.lay)); return p


def chest():
    p = Piece(ME, "chest"); old = p.region(places.CHEST["S2"]); p.weights_of(old); p.gone |= old; add(p, SETS); add(p, SHOULDER); tw = armline(p); r = np.random.default_rng(8)
    # the shoulder: the lowest row first, every row over the roots of the one below
    rows = np.linspace(.215, -.054, 8)
    for i, t in enumerate(rows):
        m = 10
        for j, a in enumerate(np.linspace(-1.80, 1.72, m) + (.19 if i % 2 else 0)):
            if a > 1.84: continue
            a = a + r.uniform(-.05, .05); a_ = np.array(a); rad = .101 + .018 * np.exp(-((t - .02) / .07) ** 2) + .024 * sm(t, -.03, .09); o = on_sh(np.array(t), a_, np.array(rad + .0012 * (j % 2))); key = ("s1", "s1", "s1", "s2", "s3", "s2", "s3", "s3")[i]; d = D1 + out_sh(a_) * (.215 + .02 * (j % 2)) - Z_ * .2 + np.cross(D1, out_sh(a_)) * r.uniform(-.09, .09); feather(p, key, o, d, out_sh(a_, np.array(.1)), (1.0 - .035 * i) * r.uniform(.94, 1.06), a < 0, .10 * (1 if j % 2 else -1) + r.uniform(-.05, .05), bend=tw)
    sh = len(p.lay)
    # the wing: old root, old plane, old reach
    o = on_sh(np.array(.015), np.array(.10), np.array(.118)); F = unit(np.array([.18, -1.0, .12])); E = np.array([0, 1., 0])
    def row(keys, cnt, g0, g1, L, y0, dy, face, tw, spread=(.030, .060), lean=.30, wob=1.):
        for i in range(cnt):
            x = i / (cnt - 1); g = np.radians(g0 + (g1 - g0) * x + wob * r.uniform(-1.2, 1.2)); d = np.array([np.cos(g), lean, np.sin(g)]); key = keys[min(int(x * len(keys)), len(keys) - 1)]; want = np.interp(x, np.linspace(0, 1, len(L)), L); k = want / SETS[key][0].L; root = o + np.array([spread[0] * x, 0, .5 * spread[1] - spread[1] * x]) + E * (y0 + dy * i); feather(p, key, root, d, F * face, k, face < 0, tw + r.uniform(-.03, .03), min(max(1 / k, .85), 1.25) ** .6)
    row(("a1", "a1", "a2", "a2", "a3"), 13, 84, -12, (.455, .485, .470, .430, .380, .325, .285), .036, .0012, 1, .12)
    for face, f0 in ((1, .0), (-1, .0)):                                 # coverts in front and behind
        y = lambda a: a if face > 0 else .036 + .016 + (.036 - a) * .55; row(("b1", "b1", "b2"), 11, 83, -11, (.285, .290, .270, .235, .200), y(.022), .0010, face, .13 * face, lean=.30 if face > 0 else .33); row(("c1",), 10, 80, -8, (.175, .175, .160, .140), y(.010), .0008, face, .14 * face, lean=.30 if face > 0 else .36); row(("c2",), 9, 76, -4, (.115, .112, .100), y(.000), .0006, face, .14 * face, lean=.30 if face > 0 else .40)
    prof = np.array([[.050, -.014], [.048, .000], [.034, .009], [.016, .013], [.0004, .014]]); a = np.linspace(0, TAU, 25)          # a bronze cap over the quills at the back
    cap = lambda q, fine=True: np.stack([np.interp(q[..., 0], range(5), prof[:, 0]) * np.sin(q[..., 1]), np.interp(q[..., 0], range(5), prof[:, 0]) * np.cos(q[..., 1]), np.interp(q[..., 0], range(5), prof[:, 1])], -1)
    def bronze(q, P_, n_): f, rad = fbm(P_, .012, 0, 4), np.hypot(P_[..., 0], P_[..., 1]); ring = sum(bell(rad - x, .0008) for x in (.020, .031, .044)); c = mixc(lin(.72, .50, .22), lin(.36, .23, .11), sm(f, .45, .7)); c = mixc(c, lin(.20, .42, .38), .35 * ring); return dict(col=c * (1 - .5 * ring)[..., None], rough=.30 + .25 * f, metal=.95 - .4 * ring, emit=np.zeros(P_.shape), bump=-.0006 * ring)
    R_, A_ = np.meshgrid(np.arange(5.), a, indexing="ij"); p.D["cap"] = grid_design(np.arange(5.), a, cap, bronze, 1.2, Z_, np.stack([(5 - R_) * np.sin(A_), (5 - R_) * np.cos(A_)], -1) * .012); q = o + E * .050 + np.array([.004, 0, .004]); p.put("cap", frame(-F, X_), q, 1.0, p.w(o))
    print("N feathers: shoulder", sh, "wing", len(p.lay) - sh, {k: 2 * len(d.T) for k, d in p.D.items()}); return p


def hood():
    p = Piece(ME, "hood"); old = p.region(places.HEAD["S4"]); p.weights_of(old); p.gone |= old; add(p, PLUME); r = np.random.default_rng(4); c = np.array([-.130, -.034, 1.880]); n = np.array([-1, -.3, .2])
    for i, (key, L) in enumerate((("p2", .285), ("p1", .345), ("p1", .375), ("p1", .335), ("p2", .285))): feather(p, key, c + np.array([-.0012 * i, .0035 * i, .002]), np.array([-.44 + .055 * i, .95 - .17 * i, .34 + .30 * i]), n, L / PLUME[key][0].L, i % 2 == 0, .16 * (i - 2) * .5)
    for i in range(5): feather(p, "p3", c + np.array([-.006 - .0012 * (i % 2), .0030 * i, .001]), np.array([-.50 + .05 * i, .90 - .16 * i, .35 + .27 * i]), n, (.9, 1.05, 1.1, 1.0, .85)[i], i % 2 == 1, .10 * (i - 2))
    return p


if __name__ == "__main__":
    p = globals()[sys.argv[1]](); p.build(1500.)
