"""python kintsugi_n/make.py chest|helm : the Kintsugi Saint as porcelain that was really broken (no Blender). Chest: every plate is laid out anew out of its own shards: each a piece with a bevelled broken edge, set a little higher,
lower or askew, thin gold run unevenly into the cracks between them, here and there a lost piece poured in gold; white glaze with one painted flowering branch and quiet borders in place of the all-over scrolls; roses with thin petals.
Helm: the same glaze, cracks and roses. -> glb/<piece>_rigged.glb, tex_src/<piece>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "viper_n"))
from kit import *  # noqa
from PIL import ImageDraw
from scipy.spatial import Voronoi, Delaunay
class Path:
    def __init__(s, P): s.P = np.asarray(P, float)
    def contains_points(s, q):
        q = np.asarray(q, float).reshape(-1, 2); a, b = s.P, np.roll(s.P, -1, 0); x, y = q[:, :1], q[:, 1:]; c = (a[:, 1] > y) != (b[:, 1] > y); d = np.where(b[:, 1] == a[:, 1], 1e-12, b[:, 1] - a[:, 1]); return ((c & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / d + a[:, 0])).sum(1) % 2) == 1
which = sys.argv[1] if len(sys.argv) > 1 else ""
WHITE_, COOL, CREAM = lin(.905, .915, .90), lin(.76, .82, .875), lin(.80, .765, .69); INK = [lin(.80, .86, .92), lin(.42, .55, .80), lin(.13, .24, .60), lin(.055, .10, .36)]; GOLD = lin(.90, .67, .28); GOLD_D = lin(.50, .32, .10)


# ---------------------------------------------------------------- the cobalt painting: a canvas in millimetres, 0 = bare glaze .. 1 = the thickest ink
class Canvas:
    K = 5                                                            # pixels a millimetre, halved afterwards
    def __init__(s, w, h, seed=0): s.w, s.h = w * 1000, h * 1000; s.im = np.zeros((int(s.h * s.K), int(s.w * s.K)), np.float32); s.r = np.random.default_rng(seed)
    def layer(s, draw, val, blur=.12, wash=None):
        m = Image.new("L", (s.im.shape[1], s.im.shape[0]), 0); draw(ImageDraw.Draw(m)); a = nd.gaussian_filter(np.asarray(m, np.float32) / 255, blur * s.K); s.im = np.where(wash is None, np.maximum(s.im, a * val), np.maximum(s.im * (1 - a * .0), a * val)).astype(np.float32)
    def stroke(s, P, w, val=.85, dry=.0):
        """a brush stroke: points in mm, w widths"""
        P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(L[-1] * 2.2), 4); q = np.linspace(0, L[-1], n); X = np.stack([np.interp(q, L, P[:, i]) for i in (0, 1)], 1); w = np.interp(q, L, np.broadcast_to(w, len(P))) * (1 + .10 * np.interp(q, np.linspace(0, L[-1], 24), s.r.normal(size=24)))
        def d(D):
            for (x, y), r in zip(X * s.K, w * s.K / 2): D.ellipse((x - r, y - r, x + r, y + r), fill=255)
        s.layer(d, val)
    def poly(s, P, val, blur=.15): s.layer(lambda D: D.polygon([tuple(p) for p in np.asarray(P) * s.K], fill=255), val, blur)
    def curve(s, P, n=40): P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; from scipy.interpolate import PchipInterpolator; q = np.linspace(0, L[-1], n); return np.stack([PchipInterpolator(L, P[:, i])(q) for i in (0, 1)], 1)
    def blossom(s, c, r, turn=0., open_=1.):
        c = np.asarray(c, float); n = 5
        for i in range(n):
            a = turn + TAU * i / n + s.r.normal() * .06; d = np.array([np.cos(a), np.sin(a)]); t = np.array([-d[1], d[0]]); q = np.linspace(0, TAU, 40); rx, ry = r * .56, r * .50 * s.r.uniform(.9, 1.08); cc = c + d * r * .56 * [1, open_]; notch = 1 - .16 * bell(q, .28) - .16 * bell(q - TAU, .28); E = cc + (np.cos(q) * rx * notch)[:, None] * d * [1, open_] + (np.sin(q) * ry)[:, None] * t * [1, open_]
            s.poly(E, .34, .5); s.stroke(np.concatenate([E, E[:2]]), .42 + .30 * np.abs(np.sin(np.linspace(0, TAU, 42) * 1.5 + i)), .80)
            for k in (-.35, 0, .35): e = c + (d * np.cos(k) + t * np.sin(k)) * [1, open_] * r * .52; s.stroke([c + (e - c) * .30, e], [.45, .15], .62)
        for i in range(9): a = TAU * i / 9 + .2; e = c + np.array([np.cos(a), np.sin(a) * open_]) * r * s.r.uniform(.30, .42); s.stroke([c, e], [.25, .25], .85); s.stroke([e, e + .01], [.95, .95], .95)
    def bud(s, c, r, a): c = np.asarray(c, float); d = np.array([np.cos(a), np.sin(a)]); t = np.array([-d[1], d[0]]); q = np.linspace(0, TAU, 24); E = c + (np.cos(q) * r)[:, None] * d + (np.sin(q) * r * .62)[:, None] * t; s.poly(E, .38, .3); s.stroke(E, .45, .80); s.stroke([c - d * r * 1.3, c + d * r * .1 + t * r * .4], [.9, .3], .9); s.stroke([c - d * r * 1.3, c + d * r * .1 - t * r * .4], [.9, .3], .9)
    def leaf(s, c, a, L, w=.36):
        c = np.asarray(c, float); q = np.linspace(0, 1, 18); bend = s.r.uniform(-.35, .35); A = a + bend * q; m = c + np.cumsum(np.stack([np.cos(A), np.sin(A)], 1), 0) * L / 18; t = np.stack([-np.sin(A), np.cos(A)], 1); h = (L * w / 2 * np.sin(np.pi * q ** .8) ** .85)[:, None]; s.poly(np.concatenate([m + t * h * .97, (m - t * h * .1)[::-1]]), .60, .25); s.poly(np.concatenate([m - t * h, (m + t * h * .1)[::-1]]), .40, .25); s.stroke(m + t * h, .40, .82); s.stroke(m - t * h, .40, .82); s.stroke(m, np.linspace(.6, .2, 18), .92); [s.stroke([m[i], m[min(i + 3, 17)] + g * t[i] * h[i] * .8], [.32, .1], .75) for i in range(3, 14, 3) for g in (1, -1)]
    def branch(s, P, w0, w1, twigs=(), flowers=(), buds=(), leaves=()):
        C = s.curve(P, 60); w = np.linspace(w0, w1, 60) * (1 + .22 * np.sin(np.arange(60) * .9)); s.stroke(C, w, .86); s.stroke(C + [0, .22 * w0], w * .45, .97); f = lambda t: np.array([np.interp(t, np.linspace(0, 1, 60), C[:, i]) for i in (0, 1)])
        for t, a, L in twigs: b = f(t); e = b + L * np.array([np.cos(a), np.sin(a)]); s.stroke(s.curve([b, (b + e) / 2 + [0, -L * .08], e], 12), np.linspace(w1 * 1.2, .5, 12), .88)
        [s.leaf(f(t) + o, a, L) for t, o, a, L in leaves]; [s.blossom(f(t) + o, r, tt, op) for t, o, r, tt, op in flowers]; [s.bud(f(t) + o, r, a) for t, o, r, a in buds]
    def border(s, inset=5.0, sides="bt", both=True, dots=11.0):
        W, H = s.w, s.h; L = {"b": ([0, H - inset], [W, H - inset], [0, -1]), "t": ([0, inset], [W, inset], [0, 1]), "l": ([inset, 0], [inset, H], [1, 0]), "r": ([W - inset, 0], [W - inset, H], [-1, 0])}
        for k in sides:
            a, b, n = (np.array(x, float) for x in L[k]); s.stroke([a, b], 1.7, .84); s.stroke([a + n * 9.0, b + n * 9.0], .8, .74); m = int(np.linalg.norm(b - a) / dots); d = (b - a) / max(m, 1)
            for i in range(m): c = a + d * (i + .5) + n * 4.9; u = unit(b - a); s.stroke(s.curve([c - u * dots * .42 + n * 1.8, c - u * 1.6 - n * 1.3, c + u * 1.6 + n * 1.3, c + u * dots * .42 - n * 1.8], 14), np.r_[np.linspace(.35, 1.15, 7), np.linspace(1.15, .35, 7)], .74)
    def roundel(s, c, r): q = np.linspace(0, TAU, 90); c = np.asarray(c, float); O = np.stack([np.cos(q), np.sin(q)], 1); s.stroke(c + O * r, 1.5, .84); s.stroke(c + O * (r - 3.2), .6, .72)
    def done(s): return nd.gaussian_filter(s.im, .7)


# ---------------------------------------------------------------- one plate's layout: shards, the gold between them, the picture on them
def poly_area(P): x, y = P.T; return .5 * (x * np.roll(y, -1) - np.roll(x, -1) * y).sum()


class Layout:
    def __init__(s, w, h, seeds, seed, art, gold=(), lift=.0020, jag=.13, seg=.020):
        s.w, s.h, s.art, s.rng = w, h, art, np.random.default_rng(seed); s.off = s.rng.uniform(0, 9, 3); S0 = np.array(seeds, float) * [w, h]; M = np.concatenate([S0] + [S0 * m + a for m, a in (([-1, 1], [0, 0]), ([-1, 1], [2 * w, 0]), ([1, -1], [0, 0]), ([1, -1], [0, 2 * h]))]); V = Voronoi(M); s.cells, s.lines = [], []; done = {}
        def edge(a, b):
            ka, kb = tuple(np.round(a, 6)), tuple(np.round(b, 6)); rev = ka > kb; k = (kb, ka) if rev else (ka, kb)
            if k not in done:
                a_, b_ = (b, a) if rev else (a, b); L = np.linalg.norm(b_ - a_); rim = any(abs(a_[i] - b_[i]) < 1e-7 and (abs(a_[i]) < 1e-6 or abs(a_[i] - (w, h)[i]) < 1e-6) for i in (0, 1)); n = max(int(np.ceil(L / seg)), 1); t = np.linspace(0, 1, n + 1); X = a_ + (b_ - a_) * t[:, None]
                if not rim and n > 1: q = np.random.default_rng(int(abs(hash(k)) % 2 ** 31)); d = unit(b_ - a_); nrm = np.array([-d[1], d[0]]); o = np.interp(t, np.linspace(0, 1, 5), np.r_[0, q.normal(size=3) * jag * min(L, .09), 0]) + q.normal(size=n + 1) * .0011; o[[0, -1]] = 0; X = X + nrm * o[:, None]
                done[k] = X
                if not rim: s.lines.append(X)
            X = done[k]; return X[::-1] if rev else X
        for i in range(len(S0)):
            r = V.vertices[V.regions[V.point_region[i]]]; r = r[np.argsort(np.arctan2(*(r - r.mean(0)).T[::-1]))]; r = np.clip(r, 0, [w, h]); s.cells.append(np.concatenate([edge(r[j], r[(j + 1) % len(r)])[:-1] for j in range(len(r)) if np.linalg.norm(r[j] - r[(j + 1) % len(r)]) > 1e-6]))
        s.hs = lift * (.75 + s.rng.uniform(-1, 1, len(S0)) * .70); s.tilt = s.rng.normal(size=(len(S0), 2)) * .014; s.mid = np.array([c.mean(0) for c in s.cells]); s.gold = [int(np.linalg.norm(s.mid - np.array(g) * [w, h], axis=1).argmin()) for g in gold]
        P = np.concatenate([np.concatenate([a + (b - a) * np.linspace(0, 1, 14)[:, None] for a, b in zip(l, l[1:])]) for l in s.lines]); s.net = cKDTree(P)
    def gap(s, p): n = noise(np.concatenate([p, 0 * p[..., :1]], -1) + s.off, .021, 1); m = noise(np.concatenate([p, 0 * p[..., :1]], -1) + s.off, .006, 2); return .00035 + .0017 * sm(n, .40, .88) + .0006 * m
    def rim(s, p): return np.minimum(np.minimum(p[..., 0], s.w - p[..., 0]), np.minimum(p[..., 1], s.h - p[..., 1]))
    def pieces(s):
        """-> [(points u v h, normals' slope, triangles, picture: 'art' | 'gold', uv)]"""
        out = []
        for i, C in enumerate(s.cells):
            if poly_area(C) < 0: C = C[::-1]
            f = lambda q: s.hs[i] + (q - s.mid[i]) @ s.tilt[i]; e = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0)); inn = np.stack([-e[:, 1], e[:, 0]], 1); brd = s.rim(C) < 1e-6; g = np.where(brd, 0, s.gap(C)); A = np.clip(C + inn * g[:, None], 0, [s.w, s.h]); b_ = np.where(brd, .0006, .0017); B_ = np.clip(A + inn * b_[:, None], .0004, [s.w - .0004, s.h - .0004]); area = poly_area(B_)
            q = np.stack(np.meshgrid(np.arange(.012, s.w, .027), np.arange(.012, s.h, .024)), -1).reshape(-1, 2) + .003; q = q + (np.floor(q[:, 1:] / .024) % 2) * [.0135, 0]; pa = Path(B_); q = q[pa.contains_points(q)]; q = q[cKDTree(B_).query(q)[0] > .0085] if len(q) else q; D = np.concatenate([B_, q]); T = Delaunay(D).simplices; m = D[T].mean(1); x = np.cross(np.c_[D[T[:, 1]] - D[T[:, 0]], 0 * m[:, :1]], np.c_[D[T[:, 2]] - D[T[:, 0]], 0 * m[:, :1]])[:, 2]; T = np.where((x > 0)[:, None], T, T[:, ::-1]); T = T[pa.contains_points(m) & (np.abs(x) > 1e-9)]; ar = np.abs(np.cross(np.c_[D[T[:, 1]] - D[T[:, 0]], 0 * T[:, :1]], np.c_[D[T[:, 2]] - D[T[:, 0]], 0 * T[:, :1]])[:, 2]).sum() / 2
            if abs(ar / area - 1) > .02: s.bad = getattr(s, "bad", 0) + 1
            n = len(B_); j = np.arange(n); k = (j + 1) % n; hi, lo = f(D), f(A) - np.where(brd, .0050, .0021); P = np.concatenate([np.c_[D, hi], np.c_[B_, hi[:n]], np.c_[A, lo]]); o = len(D); R = np.concatenate([np.stack([o + n + j, o + n + k, o + k], 1), np.stack([o + n + j, o + k, o + j], 1)]); T = np.concatenate([T, R]); uv = P[:, :2] / [s.w, s.h]; g_ = i in s.gold
            sl = np.concatenate([np.tile(-s.tilt[i], (o, 1)), -inn * .55, -inn * 1.6]); out.append((P, sl, T, "poured" if g_ else "art", np.clip(P[:, :2] / .10 % 1.0, 0, 1) if False else uv if not g_ else (P[:, :2] - P[:, :2].min(0)) / max(np.ptp(P[:, 0]), np.ptp(P[:, 1]))))
        for l in s.lines:                                            # gold run into the crack: its edges under the shards, its back uneven
            n = len(l); q = np.linspace(0, n - 1, max(2 * n - 1, 3)); X = np.stack([np.interp(q, np.arange(n), l[:, i]) for i in (0, 1)], 1); d = unit(np.gradient(X, axis=0)); nr = np.stack([-d[:, 1], d[:, 0]], 1); g = s.gap(X) + .0013; m = noise(np.c_[X, 0 * X[:, :1]] + s.off, .013, 3); own = cKDTree(s.mid).query(X, k=2)[1]; h = s.hs[own].mean(1); top = h - .0009 + .0017 * sm(m, .35, .85); P = np.concatenate([np.c_[X + nr * g[:, None], h - .0021], np.c_[X, top], np.c_[X - nr * g[:, None], h - .0021]]); N = len(X); i = np.arange(N - 1); T = np.concatenate([np.stack([a + i, a + i + 1, b + i + 1], 1) for a, b in ((0, N), (N, 2 * N))] + [np.stack([a + i, b + i + 1, b + i], 1) for a, b in ((0, N), (N, 2 * N))])
            x = np.cross(np.c_[P[T[:, 1], :2] - P[T[:, 0], :2], 0 * T[:, :1]], np.c_[P[T[:, 2], :2] - P[T[:, 0], :2], 0 * T[:, :1]])[:, 2]; T = np.where((x > 0)[:, None], T, T[:, ::-1]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; u0 = s.rng.uniform(0, .04); uv = np.stack([np.tile((u0 + np.minimum(L, .11)) / .15, 3), np.repeat([.02, .5, .98], N)], 1); sl = np.concatenate([nr * .8, 0 * nr, -nr * .8]); out.append((P, sl, T, "seam", uv))
        return out
    def paint(s, q, p, n):
        u, v = q[..., 0], q[..., 1]; g = np.stack([u, v, 0 * u], -1) + s.off; k = Canvas.K * 1000; ink = nd.map_coordinates(s.art, [v * k, u * k], order=1, mode="nearest"); big, fine = fbm(g, .06, 0, 3), fbm(g, .004, 1, 3); pool = fbm(g, .012, 2, 3); d = s.net.query(q.reshape(-1, 2))[0].reshape(u.shape); r = s.rim(np.stack([u, v], -1))
        c = mixc(WHITE_, COOL, np.clip(.10 + .9 * (big - .45), 0, .55)); t = np.clip(ink * (.80 + .75 * (pool - .5)) * (.94 + .3 * (fine - .5)), 0, 1); I = mixc(INK[0], INK[1], sm(t, .05, .40)); I = mixc(I, INK[2], sm(t, .35, .72)); I = mixc(I, INK[3], sm(t, .72, 1.0)); c = mixc(c, I, sm(t, .02, .12))
        craze = np.abs(fbm(g + [0, 0, 3], .030, 3, 2) - .5); craze = sm(craze, .010, .003) * sm(fbm(g, .05, 1, 2), .50, .62); c = mixc(c, CREAM * .75, .34 * craze); spot = sm(noise(g, .0028, 2), .90, .95); c = mixc(c, lin(.45, .36, .25), .45 * spot * (fine > .52)); rust = bell(d, .0042) * sm(fbm(g, .035, 0, 2), .42, .62); c = mixc(c, CREAM * .9, .55 * rust); edge = .50 + .50 * sm(d, .0010, .0045); edge = edge * (.62 + .38 * sm(r, .0, .012)); c = c * edge[..., None]
        flake = sm(fbm(g + [5, 0, 0], .008, 1, 3) - 14 * np.maximum(d - .0035, 0) * 1.0 - 20 * np.maximum(.0012 - d, 0), .60, .635) * (d < .012); c = mixc(c, GOLD, .92 * flake)
        return dict(col=c, rough=np.clip(.115 + .10 * (fine - .5) + .10 * t + .25 * craze + .25 * flake + .30 * sm(d, .0022, .0), .07, .9), metal=.95 * flake, emit=np.zeros(p.shape), bump=.00055 * pool + .00012 * t + .00010 * flake)


def gold_paint(scale):
    def f(q, p, n):
        g = np.stack([q[..., 0], q[..., 1], 0 * q[..., 0]], -1) + 3; big, fine = fbm(g, .016 * scale, 0, 3), fbm(g, .003 * scale, 1, 3); c = mixc(GOLD_D, GOLD, np.clip(.62 + 1.1 * (big - .5) + .5 * (fine - .5), 0, 1)); return dict(col=c, rough=np.clip(.22 + .35 * (fine - .5) + .25 * (big - .5), .10, .7), metal=.96 + 0 * big, emit=np.zeros(p.shape), bump=.0011 * scale * big + .00025 * scale * fine)
    return f


class Plate:
    """an old plate's own layout: (across, down) in metres -> a place on it, its normal"""
    def __init__(s, p, part, center=None):
        w = p.part == part; uv = p.z["old"][:p.n][w]; C = p.C[w]; m = C.mean(1); n = unit(np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0])); mm = m.mean(0)
        if abs(mm[0]) > .15 and mm[2] > 1.2: sd = np.array([np.sign(mm[0]), 1, 1]); r = m * sd - A0; o = (r - (r @ D1)[:, None] * D1) * sd
        else: o = (m - (center if center is not None else [0, .03, 0])) * [1, 1, 0]
        d = (n * unit(o)).sum(1); g = d > .35; s.part, s.outer, s.inner = part, w.copy(), w.copy(); s.outer[w] = g; s.inner[w] = d < -.35; q = uv[g].reshape(-1, 2).round(3); V = C[g].reshape(-1, 3); us, vs = np.unique(q[:, 0]), np.unique(q[:, 1]); us, vs = (x[np.r_[True, np.diff(x) > .0021]] for x in (us, vs)); i, j = np.abs(q[:, :1] - us).argmin(1), np.abs(q[:, 1:] - vs).argmin(1); G = np.zeros((len(vs), len(us), 3)); K = np.zeros((len(vs), len(us))); np.add.at(G, (j, i), V); np.add.at(K, (j, i), 1); G = G / np.maximum(K, 1)[..., None]; Q_, V_, O_ = uv.reshape(-1, 2), C.reshape(-1, 3), np.repeat(unit(o), 3, 0)
        for y_, x_ in np.argwhere(K == 0):                           # a corner that looks upwards more than outwards
            e = np.abs(Q_ - [us[x_], vs[y_]]).max(1); c_ = e < .002; G[y_, x_] = V_[c_][(V_[c_] * O_[c_]).sum(1).argmax()] if c_.any() else V_[e.argmin()]
        G = G[::-1]; s.G = G; s.w = np.linalg.norm(np.diff(G, axis=1), axis=-1).sum(1).mean(); s.h = np.linalg.norm(np.diff(G, axis=0), axis=-1).sum(0).mean(); s.fx, s.fy = np.r_[0, np.cumsum(np.diff(us))] / np.ptp(us), 1 - (vs[::-1] - vs[0]) / np.ptp(vs)
        f = lambda k: nd.gaussian_filter(k, 0); a, b = np.gradient(G, axis=1), np.gradient(G, axis=0); N = unit(np.cross(a, b)); s.sg = np.sign((N * (G - (mm - unit(o.mean(0)) * .1))).sum()); s.N = N * s.sg
    def at(s, q, wh):
        x, y = np.interp(np.clip(q[:, 0] / wh[0], 0, 1), s.fx, np.arange(len(s.fx))), np.interp(np.clip(q[:, 1] / wh[1], 0, 1), s.fy, np.arange(len(s.fy))); f = lambda A: np.stack([nd.map_coordinates(A[..., i], [y, x], order=1, mode="nearest") for i in range(3)], -1); e = .3; return f(s.G), unit(f(s.N)), unit(nd_diff(s.G, y, x, e, 1)), unit(nd_diff(s.G, y, x, e, 0))
def nd_diff(A, y, x, e, ax): f = lambda y_, x_: np.stack([nd.map_coordinates(A[..., i], [y_, x_], order=1, mode="nearest") for i in range(3)], -1); return f(y, x + e) - f(y, x - e) if ax else f(y + e, x) - f(y - e, x)


def lay(p, pl, name, L, weight_tri):
    p.weights_of(weight_tri); n = 0
    for P, sl, T, key, uv in L.parts_:
        X, N, a, b = pl.at(P[:, :2], (L.w, L.h)); Q = X + N * P[:, 2:]; NN = unit(N + a * sl[:, :1] + b * sl[:, 1:]); f = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); T_ = T if (f * NN[T[:, 0]]).sum() > 0 else T[:, ::-1]; u = uv.copy(); u[:, 1] = 1 - u[:, 1]; p.raw(name if key == "art" else key, Q, NN, T_, u, [p.w(x) for x in Q]); n += len(T)
    return n


# ---------------------------------------------------------------- the rose
class Petal:
    """q = (up the petal 0..1, across -1..1); open: how far it leans out at the rim, curl: how the lip rolls back"""
    def __init__(s, h, w, open_, curl, cup, seed): s.h, s.wd, s.o, s.c, s.cup, s.seed = h, w, open_, curl, cup, seed; s.f = np.random.default_rng(seed).uniform(0, 9, 3)
    def surf(s, q, fine=True):
        t, x = q[..., 0], q[..., 1]; wid = s.wd * np.interp(t, [0, .25, .55, .8, .93, 1], [.30, .70, 1, .98, .78, .50]); lean = s.o * (t ** 1.5) + s.c * np.maximum(t - .72, 0) ** 1.5 * 5; r = np.zeros_like(t); z = np.zeros_like(t); K = 14
        for i in range(K): a = s.o * ((i + .5) / K * t) ** 1.2 + s.c * np.maximum((i + .5) / K * t - .70, 0) * 4.2; r = r + np.sin(a) * t / K; z = z + np.cos(a) * t / K
        y = x * wid; ang = y / s.cup; R = r * s.h; ruf = .035 * s.h * np.sin(x * 5 + s.seed) * sm(t, .6, 1) + .03 * s.h * bell(x, .25) * sm(t, .85, 1)
        o = R + s.cup * (np.cos(ang) - 1) + .10 * s.h * np.abs(x) ** 3 * sm(t, .5, 1) * (s.c > .2); P = np.stack([s.cup * np.sin(ang), o + ruf * .5, z * s.h + ruf], -1)
        if fine: P = P + np.stack([0 * t, .012 * s.h * (np.sin(x * 26 + 4 * x * t) * .25 + (noise(np.stack([x, t * .3, 0 * x], -1) + s.f, .10, 1) - .5)), 0 * t], -1)
        return P
    def paint(s, q, p, n):
        t, x = q[..., 0], q[..., 1]; g = np.stack([x * .5, t * .5, 0 * t], -1) + s.f; vein = noise(np.stack([x * 1.5 / (.5 + t), t * .15, 0 * t], -1) + s.f, .07, 2); big, fine = fbm(g, .22, 0, 3), fbm(g, .03, 1, 2); k = np.clip(.20 + .62 * t + .5 * (big - .5) + .25 * (vein - .5), 0, 1); c = mixc(lin(.16, .015, .03), lin(.60, .045, .075), sm(k, .1, .75)); c = mixc(c, lin(.86, .22, .20), .75 * sm(k + .12 * np.abs(x) ** 4, .80, 1.05)); c = c * (.30 + .70 * sm(t, .05, .75))[..., None] * (1 - .25 * sm(vein, .66, .80) * sm(t, .2, .6))[..., None]; lip = sm(t + .05 * (fine - .5), .965, .995); c = mixc(c, GOLD * .9, .0 * lip); return dict(col=c, rough=.52 + .3 * (fine - .5), metal=0 * t, emit=np.zeros(p.shape))
    def design(s, nt=6, nx=6): return grid_design(np.r_[np.linspace(0, .9, nt), 1.0], np.linspace(-1, 1, nx), s.surf, s.paint, 2.6, Y_)
PET = dict(p0=Petal(.0185, .0110, .10, .10, .0062, 1), p1=Petal(.0215, .0135, .42, .55, .0105, 2), p2=Petal(.0240, .0165, .85, .75, .0160, 3), p3=Petal(.0255, .0185, 1.28, .60, .0230, 4))


class RoseLeaf:
    def surf(s, q, fine=True): t, x = q[..., 0], q[..., 1]; w = .0105 * np.sin(np.pi * np.clip(t, 0, 1) ** .75) ** .85 * (1 + (.10 * np.abs(np.sin(t * 24)) if fine else 0)) + .0002; z = .006 * np.abs(x) * np.sin(np.pi * t) + .010 * np.sin(t * 2.2) - .013 * t ** 2 + (.0009 * np.sin((t * 8 - np.abs(x) * 1.4) * TAU) * (1 - np.abs(x)) if fine else 0); return np.stack([x * w, t * .036, z], -1)
    def paint(s, q, p, n): t, x = q[..., 0], q[..., 1]; g = np.stack([x * .02, t * .04, 0 * t], -1); f = fbm(g, .006, 1, 3); v = bell(x, .06) + .6 * bell(np.mod(t * 8 - np.abs(x) * 1.4 + .5, 1) - .5, .09) * (np.abs(x) < .85); c = mixc(lin(.06, .17, .07), lin(.20, .36, .13), np.clip(f + .25 * t, 0, 1)); c = mixc(c, lin(.45, .55, .28), .55 * np.clip(v, 0, 1)) * (.45 + .55 * sm(t, 0, .4))[..., None]; return dict(col=c, rough=.42 + .3 * (f - .5), metal=0 * t, emit=np.zeros(p.shape))


def add_rose_designs(p):
    for k, x in PET.items(): p.D[k] = x.design(5, 6 if k in ("p2", "p3") else 5); p.D[k].double = 0 if k == 'p0' else .00035
    l = RoseLeaf(); p.D["leaf"] = grid_design(np.linspace(0, 1, 7), np.array([-1, -.5, 0, .5, 1]), l.surf, l.paint, 2.0, Z_); p.D["leaf"].double = .0003


def rose(p, c, n, size, seed=0, leaves=(0., 2.3), full=True):
    """a bloom looking along n: petals in a spiral, the inner ones wound tight"""
    r = np.random.default_rng(seed); n = unit(np.asarray(n, float)); a = unit(np.cross(n, Z_ if abs(n[2]) < .9 else X_)); b = np.cross(n, a); W = p.w(np.asarray(c, float)); k = size / .030; plan = [("p0", 3, .0002, .15, .95), ("p0", 3, .0022, .0, 1.02), ("p1", 4, .0036, -.0016, .98), ("p2", 5, .0050, -.0050, 1.0)] + ([("p3", 5, .0060, -.0090, 1.06)] if full else []); turn = r.uniform(0, 6)
    for key, m, out, down, s_ in plan:
        turn += .55
        for i in range(m): t = turn + TAU * i / m + r.normal() * .07; d = a * np.cos(t) + b * np.sin(t); X = np.stack([np.cross(d, n), d, unit(n + d * r.normal() * .05)]); p.put(key, X, np.asarray(c) + d * out * k + n * (.004 + down * (key != "p0")) * k, k * s_ * r.uniform(.93, 1.05), W)
    for t in leaves: d = a * np.cos(t) + b * np.sin(t); y = unit(d + n * .10); X = np.stack([np.cross(y, n), y, np.cross(np.cross(y, n), y)]); p.put("leaf", X, np.asarray(c) - n * .004 * k + d * .012 * k, k * r.uniform(.95, 1.15), W)


def chest():
    p = Piece(ME, "chest"); at = lambda *k: np.isin(p.part, k); PL = {k: Plate(p, k) for k in (30, 15, 6, 118, 2, 4, 140, 145, 12, 19, 25, 99, 110, 126, 29)}; s5 = p.region((.76, .02, 1, .22)); m = p.mid
    for k in (30, 6, 4, 12): print("N plate", k, "%.3f x %.3f" % (PL[k].w, PL[k].h), PL[k].G.shape)
    # the painting on each kind of plate
    w, h = PL[30].w, PL[30].h; W, H = w * 1000, h * 1000; c = Canvas(w, h, 1); c.border(9, "t"); c.branch([(.02 * W, .84 * H), (.16 * W, .72 * H), (.30 * W, .67 * H), (.42 * W, .53 * H), (.53 * W, .45 * H)], 9.0, 3.2, [(.25, -1.2, 40), (.55, -1.75, 55), (.42, .5, 45), (.80, .75, 38), (.70, -2.4, 40)], [(.27, (12, -46), 25, .3, 1), (.55, (-10, -66), 20, .9, .85), (.12, (-4, -30), 17, 1.2, .8), (.46, (46, 28), 21, .1, .9), (.83, (34, 36), 15, .6, .8)], [(.70, (-32, -34), 5, -2.4), (.55, (12, -44), 4.6, -1.0), (.42, (18, -30), 4.4, -.8), (.3, (30, 28), 4.6, .9)], [(.2, (0, 6), .9, 30), (.36, (0, 4), 1.4, 26), (.5, (6, 5), .4, 28), (.62, (-4, -4), -2.6, 27), (.35, (-6, -6), -2.2, 24), (.9, (4, 6), 1.1, 24)])
    c.branch([(.98 * W, .22 * H), (.90 * W, .30 * H), (.78 * W, .30 * H)], 6, 2.2, [(.5, 2.4, 32)], [(1., (-8, 4), 20, .4, .9), (.45, (-8, 34), 14, 1.1, .85)], [(.6, (-16, 22), 4.4, 2.2)], [(.3, (0, 3), 1.9, 24), (.6, (0, -4), -2.3, 22)])
    S30 = [(.16, .13), (.45, .09), (.78, .14), (.96, .30), (.05, .42), (.30, .37), (.66, .36), (.545, .455), (.50, .555), (.82, .58), (.20, .66), (.045, .80), (.44, .78), (.66, .80), (.90, .86), (.24, .94), (.115, .885)]
    LAY = {"breast": Layout(w, h, S30, 5, c.done(), [(.545, .455), (.115, .885)], seg=.0145)}
    w, h = PL[15].w, PL[15].h; W, H = w * 1000, h * 1000; c = Canvas(w, h, 2); c.border(6, "b"); c.branch([(.98 * W, .75 * H), (.8 * W, .62 * H), (.62 * W, .60 * H), (.45 * W, .42 * H), (.30 * W, .36 * H)], 6, 2, [(.3, -1.9, 45), (.6, -1.4, 50)], [(.3, (-14, -44), 17, .3, 1), (.62, (10, -50), 15, .9, .9), (1., (-6, 0), 14, .2, .9)], [(.8, (-10, -20), 5, -2)], [(.2, (0, 6), 1.9, 30), (.5, (0, 6), 1.2, 30), (.75, (0, 5), 1.7, 26)])
    r = np.random.default_rng(3); grid = lambda nx, ny, j, r: [((i + .5 + (k % 2 - .5) * .4 + r.uniform(-j, j)) / nx, (k + .5 + r.uniform(-j, j)) / ny) for k in range(ny) for i in range(nx)]; LAY["back"] = Layout(w, h, grid(4, 4, .28, r), 6, c.done(), [(.3, .6)], seg=.030)
    w, h = PL[118].w, PL[118].h; W, H = w * 1000, h * 1000; c = Canvas(w, h, 3); c.border(5, "b"); c.roundel((.66 * W, .50 * H), 40); c.branch([(.66 * W - 30, .5 * H + 22), (.66 * W - 12, .5 * H + 6), (.66 * W + 8, .5 * H + 4), (.66 * W + 22, .5 * H - 14)], 3.0, 1.1, [(.4, -1.9, 22)], [(.45, (0, -14), 13, .3, 1), (1., (0, 0), 9, .9, .9)], [(.5, (-16, -22), 3.6, -2.2)], [(.2, (0, 2), 1.0, 20), (.6, (2, 3), .9, 19), (.25, (-3, -3), -2.5, 16)])
    LAY["shoulder"] = Layout(w, h, [(.08, .3), (.20, .75), (.30, .28), (.43, .70), (.50, .22), (.60, .60), (.80, .30), (.78, .82), (.95, .55), (.56, .92), (.33, .93)], 7, c.done(), [(.33, .93)])
    for nm, k in (("lame_a", 4), ("lame_b", 2)): w, h = PL[k].w, PL[k].h; c = Canvas(w, h, 4 + k); c.border(5, "b"); LAY[nm] = Layout(w, h, [(.09, .4), (.27, .6), (.44, .3), (.62, .7), (.72, .30), (.91, .45)], 8 + k, c.done(), [(.72, .30)] if k == 2 else [])
    for nm, k in (("tass_a", 25), ("tass_b", 12)): w, h = PL[k].w, PL[k].h; W, H = w * 1000, h * 1000; c = Canvas(w, h, 6 + k); c.border(6, "b"); c.branch([(.30 * W, .80 * H), (.42 * W, .62 * H), (.50 * W, .45 * H), (.62 * W, .28 * H)], 3.4, 1.2, [(.35, -2.2, 34), (.6, -.4, 30)], [(.36, (-24, -30), 13, .3, .9), (1., (2, -8), 15, .7, 1), (.62, (30, -10), 10, .2, .85)], [(.8, (-16, -20), 4.2, -2.2)], [(.2, (0, 0), .4, 28), (.3, (0, 0), 2.6, 24), (.7, (0, 0), .7, 24), (.75, (-2, 0), -2.8, 22)]); LAY[nm] = Layout(w, h, [(.25, .12), (.78, .16), (.40, .42), (.90, .50), (.08, .62), (.60, .72), (.28, .90)], 12 + k, c.done(), [(.90, .50)] if k == 25 else [(.08, .62)])
    USE = {30: "breast", 15: "back", 118: "shoulder", 6: "shoulder", 4: "lame_a", 140: "lame_a", 2: "lame_b", 145: "lame_b", 25: "tass_a", 99: "tass_a", 19: "tass_a", 110: "tass_a", 12: "tass_b", 126: "tass_b"}
    for k, L in LAY.items():
        L.parts_ = L.pieces(); print("N layout", k, len(L.cells), "shards", sum(len(x[2]) for x in L.parts_), "triangles, badly filled", getattr(L, "bad", 0)); srf = lambda q, fine=True: np.stack([q[..., 0], -q[..., 1], 0 * q[..., 0]], -1); a, b = np.array([0, L.h]), np.array([0, L.w]); A, B = np.meshgrid(a, b, indexing="ij"); par = np.stack([B, A], -1); p.D[k] = Design(srf(par), np.stack([B, -A], -1), sheet(2, 2), par, srf, L.paint, 1.0 if k in ("breast", "shoulder") else .62 if k == "back" else .9, Z_)
    p.D["seam"] = flat_design(.15, .0052, gold_paint(.5)); p.D["seam"].big = 2.0; p.D["poured"] = flat_design(.09, .09, gold_paint(1.5)); p.D["poured"].big = .9; p.D["biscuit"] = flat_design(.05, .05, lambda q, P, n: dict(col=CREAM * (.22 + .4 * fbm(np.stack([q[..., 0], q[..., 1], 0 * q[..., 0]], -1), .008, 0, 3))[..., None], rough=.8 + 0 * q[..., 0], metal=0 * q[..., 0], emit=np.zeros(P.shape)))
    tot = 0
    for k, nm in USE.items(): tot += lay(p, PL[k], nm, LAY[nm], at(k))
    print("N shards and gold", tot, "triangles")
    inner = np.zeros(p.n, bool)
    for k in USE: inner |= PL[k].inner if k not in (30, 15) else False
    # the old roses, seams and plates go
    roses = (at(*[i for i in range(66, 116)]) & (p.region((.76, .64, 1, .80)) | p.region((.76, .24, 1, .42)))) | (at(*range(146, 205)) & (p.region((.76, .64, 1, .80)) | p.region((.76, .24, 1, .42)))) | (at(58, 61, 116) & p.region((.76, .24, 1, .42))); tubes = s5 & ~at(134, 48, 52); print("N out: roses", roses.sum(), "seams", tubes.sum()); p.gone |= at(*USE) | roses | tubes; p.reskin("biscuit", inner)
    add_rose_designs(p); p.weights_of(at(30)); b_ = p.C[at(30)]; cast = Caster(b_)
    for (x, z, sz, sd, full, lv) in ((.030, 1.335, .049, 1, True, (.3, 3.6, 5.0)), (.094, 1.292, .035, 2, True, (5.6, 4.2)), (-.020, 1.383, .028, 3, False, (1.9, 3.2))): P, N, ok = cast(np.array([x, 0, z]), -Y_); rose(p, P + N * .002, unit(N + [x * 1.5, -.1, .10]), sz, sd, lv, full)
    p.weights_of(at(118))
    for c, sz, sd, full, lv in (((.334, .052, 1.480), .049, 4, True, (.4, 2.2, 3.4, 4.9)), ((.352, .112, 1.470), .036, 5, True, (1.6, 3.0, 5.2)), ((.338, -.004, 1.462), .034, 6, True, (.2, 5.6, 2.4)), ((.362, .048, 1.432), .029, 7, False, (1.2, 4.4))): c = np.array(c); k = c - A0; o = unit(k - D1 * (k @ D1)); rose(p, c - o * .004, unit(o + D1 * .35), sz, sd, lv, full)
    neck = at(29)
    def pre(im):
        occ = im.pop("occ"); L = Layout(.62, .20, grid(9, 3, .25, np.random.default_rng(9)), 77, np.zeros((1000, 3100), np.float32)); G = PL[29]
        def f(q, n, old):                                            # the high neck: white glaze, one blue line, a few mended cracks
            th = np.arctan2(q[:, 0], -(q[:, 1] - .05)); u = (th / TAU + .5) * .62; v = (1.592 - q[:, 2]) * 1.5; Q = np.stack([u, np.clip(v, 0, .2)], -1); c = L.paint(Q, q, n); d = L.net.query(Q)[0]; on = bell(d, .0011 + .0010 * noise(np.c_[Q, 0 * u], .02, 1)); on = np.clip(on * 1.4, 0, 1) * (noise(np.c_[Q, 0 * u], .05, 2) > .25); line = np.maximum(bell(v - .020, .0016), .8 * bell(v - .028, .0008)); col = mixc(c["col"], INK[2], .85 * line * (1 - on)); col = mixc(col, GOLD, on); return dict(col=col, rough=c["rough"] * (1 - on) + .25 * on, metal=np.maximum(c["metal"], .95 * on), emit=np.zeros(q.shape), height=.0010 * on - .0012 * bell(d, .003) * (1 - on) + .0004 * fbm(q, .012, 2, 3))
        p.repaint(im, neck & ~p.gone, f); uv = p.uv_kept[p.M["T"][neck]].astype(np.float64); m = nd.binary_dilation(raster(uv, SIZE)[0] >= 0, iterations=3); a = np.clip(occ[..., 0] ** .7 * .7 + .3, 0, 1); im["base_color"] = np.where(m[..., None], ((im["base_color"] ** 2.2) * a[..., None]) ** (1 / 2.2), im["base_color"]).astype(np.float32)
    p.im["occ"] = np.load(os.path.join(ME, "..", "kintsugi_f", "work", "chest_bake.npz"))["occ"].astype(np.float32); p.pre = pre; return p


class Glaze:
    """the same broken and mended porcelain as a rule in space, for parts that keep their shape: f(places, normals) -> colour, relief ..."""
    def __init__(s, lo, hi, size, seed, thin=1.0): r = np.random.default_rng(seed); n = int(np.prod(np.ptp(np.array([lo, hi]), axis=0) / size)) + 8; s.S = r.uniform(lo, hi, (n, 3)); s.t = cKDTree(s.S); s.size, s.thin = size, thin
    def __call__(s, q, n, old=None):
        w = q + .0110 * np.stack([noise(q, .022, i) - .5 for i in range(3)], -1) + .0045 * np.stack([noise(q, .0065, i) - .5 for i in range(3)], -1); d, i = s.t.query(w, k=2); a, b = s.S[i[:, 0]], s.S[i[:, 1]]; e = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.maximum(np.linalg.norm(a - b, axis=1), 1e-6)); g = (.0005 + .0013 * sm(noise(q, .024, 1), .35, .85)) * s.thin; on = sm(e, g * 1.25, g * .75)
        big, fine, pool = fbm(q, .06, 0, 3), fbm(q, .004, 1, 3), fbm(q, .012, 2, 3); c = mixc(WHITE_, COOL, np.clip(.10 + .9 * (big - .45), 0, .55)); rust = bell(e, .0045) * sm(fbm(q, .035, 0, 2), .42, .62); c = mixc(c, CREAM * .9, .5 * rust); c = c * (.55 + .45 * sm(e, g, g + .0035))[:, None]; flake = sm(fbm(q + 5, .008, 1, 3) - 14 * np.maximum(e - .0035, 0), .61, .64) * (e < .012); gold = np.maximum(on, .9 * flake); c = mixc(c, GOLD * (.75 + .5 * pool)[:, None], gold); lift = (np.modf(np.sin(i[:, 0] * 12.9898) * 43758.5453)[0] % 1)
        return dict(col=c, rough=np.clip(.12 + .10 * (fine - .5) + .14 * gold, .07, .9), metal=.95 * gold, emit=np.zeros(q.shape), height=.0011 * lift * (1 - on) + .0009 * on - .0010 * bell(e - g * 1.5, .0012) + .00045 * pool, d=e)

def helm():
    src = os.path.join(ME, "src"); M = read(os.path.join(src, "glb", "helm_rigged.glb"))[0]; T = M["T"]; k = len(M["P"]); lab = connected_components(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (k, k)), False)[1][T[:, 0]]; uv = np.stack([M["U_raw"][..., 0], 1 - M["U_raw"][..., 1]], -1)[T]
    np.savez(os.path.join(src, "work", "helm_fine.npz"), P=back(M["P"][T]), old=0 * uv, new=uv, isl=lab, cloth=np.zeros(len(T), bool)); p = Piece(ME, "helm"); p.still = True; c = uv.mean(1); px = lambda k: p.im[k][(c[:, 1] * 2047).astype(int), (c[:, 0] * 2047).astype(int)]; col = px("base_color")[:, :3]; red = (col[:, 0] > .40) & (col[:, 1] < .25) & (col[:, 2] < .30) & (p.mid[:, 2] > 1.75) & (p.mid[:, 0] > .08)
    q = p.mid[red]; ctr = q[np.random.default_rng(0).permutation(len(q))[:4]]
    best = None
    for t in range(30):
        ctr = q[np.random.default_rng(t).permutation(len(q))[:4]]
        for _ in range(30): i = np.linalg.norm(q[:, None] - ctr, axis=2).argmin(1); ctr = np.stack([q[i == j].mean(0) if (i == j).any() else ctr[j] for j in range(4)])
        e = np.linalg.norm(q[:, None] - ctr, axis=2).min(1).sum(); best = (e, ctr) if best is None or e < best[0] else best
    ctr = best[1]; print("N red buttons", ctr.round(3).tolist()); add_rose_designs(p); p.D["p2i"] = PET["p2"].design(5, 6); d = p.D["p2i"]; d.P = d.P - d.N * .00035; d.N = -d.N; d.T = d.T[:, ::-1]; [setattr(p.D[k], "big", 1.7) for k in p.D]; p.D["leaf"].double = 0; p.weights_of(np.ones(p.n, bool)); order = np.argsort(-ctr[:, 2]); big = order[1]
    for n_, j in enumerate(order):
        o = unit(ctr[j] - np.array([.02, .02, 1.78])); full = j == big; rose(p, ctr[j] + o * .004, o, .050 if full else .040, 20 + n_, ((2.6, 5.2) if full else (1.2 + 1.7 * n_,)), full)
        if not full: p.lay = [(("p2i",) + l[1:]) if l[0] == "p2" and i_ >= len(p.lay) - 16 else l for i_, l in enumerate(p.lay)]
        p.gone |= red & (np.linalg.norm(p.mid - ctr[j], axis=1) < .014)
    G = Glaze((-.24, -.24, 1.46), (.24, .24, 2.0), .085, 21, 1.0); cv = Canvas(.22, .22, 9); cv.branch([(18, 190), (60, 150), (105, 125), (150, 80), (178, 40)], 6.5, 2.0, [(.35, -2.0, 45), (.6, -.3, 42)], [(.36, (-20, -42), 21, .3, 1), (.62, (40, -14), 18, .9, .9), (1., (0, 0), 17, .1, .95)], [(.8, (-22, -18), 5, -2.3), (.5, (6, 30), 5, 1.2)], [(.15, (0, 0), .5, 30), (.3, (0, 0), 2.5, 26), (.72, (0, 0), .9, 28), (.8, (0, 0), -2.7, 24)]); A = cv.done(); K = Canvas.K * 1000
    def art(u, v): return nd.map_coordinates(A, [np.clip(v, 0, .2199) * K, np.clip(u, 0, .2199) * K], order=1) * (u > 0) * (u < .22) * (v > 0) * (v < .22)
    def f(q, n, old):
        c = G(q, n); c.pop("d"); v = 1.985 - q[:, 2]; ink = np.maximum(art(q[:, 1] + .10, v + .012) * sm(np.abs(n[:, 0]), .35, .5), art(np.where(q[:, 0] > 0, .20 - q[:, 0], .20 + q[:, 0]) - .0, v - .03) * sm(n[:, 1], .55, .7)) * (1 - c["metal"]); pool = fbm(q, .012, 2, 3); t = np.clip(ink * (.85 + .7 * (pool - .5)), 0, 1); I = mixc(INK[0], INK[1], sm(t, .05, .4)); I = mixc(I, INK[2], sm(t, .35, .72)); I = mixc(I, INK[3], sm(t, .72, 1)); c["col"] = mixc(c["col"], I, sm(t, .02, .12)); return c
    def porcelain(q, n, im, y, x):
        b = im["base_color"][y, x, :3]; metal = im["metallic"][y, x, 0]; rd = (b[:, 0] - b[:, 1] > .22) & (b[:, 2] < .45); face = (q[:, 1] < -.02) & (q[:, 2] < 1.862) & (q[:, 2] > 1.585) & (np.abs(q[:, 0]) < .135); return (metal < .5) & ~rd & ~face & (b.max(1) > .30)
    def pale(im):                                                    # the face: the same cool white as the plates, not yellowish
        w = raster(p.uv_kept[p.M["T"]].astype(np.float64), SIZE); on = w[0] >= 0; P = np.zeros((SIZE, SIZE, 3), np.float32); P[on] = (p.V[p.M["T"][w[0][on]]] * w[1][on][..., None]).sum(1); m = on & (P[..., 1] < -.02) & (P[..., 2] < 1.862) & (P[..., 2] > 1.585) & (np.abs(P[..., 0]) < .135) & (im["metallic"][..., 0] < .5); m = nd.gaussian_filter(m.astype(np.float32), .8)[..., None]; c = im["base_color"][..., :3]; im["base_color"][..., :3] = np.clip(c * (1 - m) + c * np.array([1.0, .985, 1.075], np.float32) * m, 0, 1); im["roughness"][..., :1] = im["roughness"][..., :1]
    def leafy(q, n, old): g = fbm(q, .008, 0, 3); return dict(col=lin(.10, .20, .09) * (.4 + .8 * g)[:, None], rough=.6 + 0 * g, metal=0 * g, emit=np.zeros(q.shape), height=.0006 * g)
    p.pre = lambda im: (pale(im), p.repaint(im, ~p.gone & ~red, f, porcelain), p.repaint(im, ~p.gone & red, leafy, lambda q, n, im, y, x: im["base_color"][y, x, 0] - im["base_color"][y, x, 1] > .15)); return p


def limb(piece):
    """hands, feet, legs: the shape stays; the all-over scrolls give way to the same white glaze with mended cracks"""
    p = Piece(ME, piece); FROM = dict(hands="kintsugi_g_f", feet="kintsugi_t_f", legs="kintsugi_f")[piece]; uv = p.z["new"][:p.n]; isl = p.z["isl"][:p.n]; who = raster(uv.astype(np.float64), SIZE)[0]; on = who >= 0; b = p.im["base_color"][on][:, :3]; me = p.im["metallic"][on][:, 0]; good = (me < .5) & (b.min(1) > .55); blue = (me < .5) & (b[:, 2] > .45) & (b[:, 2] > b[:, 0] * 1.25); i_ = isl[who[on]]; n_ = np.bincount(i_, minlength=isl.max() + 1); share = np.bincount(i_, good, isl.max() + 1) / np.maximum(n_, 1); both = np.bincount(i_, good | blue, isl.max() + 1) / np.maximum(n_, 1); ok = (share > .28) & (both > .45); tri = ok[isl]; print("N", piece, "islands of porcelain", ok.sum(), "of", (n_ > 0).sum(), "triangles", tri.sum()); G = Glaze(p.V.min(0) - .02, p.V.max(0) + .02, .058, 31, .85); occ = np.load(os.path.join(ME, "..", FROM, "work", piece + "_bake.npz"))["occ"].astype(np.float32)[..., 0]
    im = {k: v.copy() for k, v in p.im.items()}; p.uv_kept = np.stack([p.M["U_raw"][..., 0], 1 - p.M["U_raw"][..., 1]], -1)
    def f(q, n, old): c = G(q, n); c.pop("d"); return c
    low = np.zeros(p.n, bool)
    if piece == "hands":                                             # the hand plates have gold seams as real parts already: no painted ones across them
        zc = np.bincount(isl, p.mid[:, 2], isl.max() + 1) / np.maximum(np.bincount(isl, minlength=isl.max() + 1), 1); low = zc[isl] < 1.11
        H = Glaze(p.V.min(0) - 50, p.V.max(0) + 50, 60, 5, .85); p.repaint(im, tri & low, lambda q, n, old: (lambda c: (c.pop("d"), c)[1])(H(q, n)))
    p.repaint(im, tri & ~low, f); m = nd.binary_dilation(raster(p.uv_kept[p.M["T"][tri]].astype(np.float64), SIZE)[0] >= 0, iterations=3); a = np.clip(occ ** .7 * .7 + .3, 0, 1); im["base_color"][..., :3] = np.where(m[..., None], ((im["base_color"][..., :3] ** 2.2) * a[..., None]) ** (1 / 2.2), im["base_color"][..., :3]); O = dict(p.M); [os.makedirs(os.path.join(ME, x), exist_ok=True) for x in ("glb", "tex_src")]; write(os.path.join(ME, "glb", piece + "_rigged.glb"), O, p.J, p.B); save_tex(os.path.join(ME, "tex_src", piece), im)


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(ME, "..", "kit3"))
    if which in ("hands", "feet", "legs"): limb(which)
    else: p = globals()[which](); im = p.build(1500., pre=getattr(p, "pre", None))
