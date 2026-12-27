"""Blender: shapes for sculpted heads (the <set>_h folders): plates with a true chamfer and hard edges, surfaces laid through profiles."""
from kit3 import *  # noqa
import kit3 as k3
_q = np.random.default_rng(3)


def apart(P): return P + _q.normal(0, 5e-6, 3)                       # not joined with its neighbour: the edge between them stays hard


def normals(P, out):
    """the normals of a grid, on the side of out (a point the surface looks away from)"""
    n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n = unit(n); return -n if (n * unit(P - np.asarray(out, float))).sum() < 0 else n


def armour(P, place, out=(0, 0, 1.76), thick=.005, bevel=.0014, part="plate", uv=None, rim=None, r=.0030, sides="tblr", back=None, two=True):
    """a plate with a chamfer all round; rim: a rolled edge in that place along the sides named (t = first row, b = last, l, r)"""
    P = np.asarray(P, float); n = normals(P, out); a, b = P.shape[:2]
    if uv is None: uv = np.stack(np.meshgrid(np.linspace(.03, .97, b), np.linspace(.97, .03, a)), -1)
    U_ = np.stack(put(place, uv[..., 0], uv[..., 1]), -1); Q = P - n * thick; face(apart(P), U_, n, part)
    if two: face(apart(Q), U_ if back is None else np.stack(put(back, uv[..., 0], uv[..., 1]), -1), -n, part)
    for L, I, M, W in ((P[0], P[1], n[0], U_[0]), (P[-1], P[-2], n[-1], U_[-1]), (P[:, 0], P[:, 1], n[:, 0], U_[:, 0]), (P[:, -1], P[:, -2], n[:, -1], U_[:, -1])):
        if np.linalg.norm(np.diff(L, axis=0), axis=1).sum() < 1e-3: continue
        o = unit(L - I); C = L + o * bevel - M * bevel; D = L + o * bevel - M * thick
        face(apart(np.stack([L, C])), np.stack([W, W]), np.stack([unit(o + M)] * 2), part); face(apart(np.stack([C, D])), np.stack([W, W]), np.stack([o] * 2), part)
    if rim:
        for s, L, e0, e1 in (("t", P[0], "l", "r"), ("b", P[-1], "l", "r"), ("l", P[:, 0], "t", "b"), ("r", P[:, -1], "t", "b")):
            if s in sides:                                           # closed at an end where no other rolled edge meets it
                rr = np.full(len(L), r); rr[0] *= 1 if e0 in sides else .04; rr[-1] *= 1 if e1 in sides else .04; tube(L, rr, rim, "rim", 5, 9)
    return P, n


def through(sections, ks, n=24):
    """smooth between sections (each a line of the same number of points) given at ks -> n rows"""
    S_ = np.asarray(sections, float); ks = np.asarray(ks, float); k = np.linspace(ks[0], ks[-1], n); m = np.gradient(S_, ks, axis=0); out = []
    for x in k:
        i = min(int(np.searchsorted(ks, x, "right")) - 1, len(ks) - 2); h = ks[i + 1] - ks[i]; t = (x - ks[i]) / h
        out.append((2 * t ** 3 - 3 * t ** 2 + 1) * S_[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (3 * t ** 2 - 2 * t ** 3) * S_[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1])
    return np.stack(out)


def smoothline(C, n=30, turns=10):
    C = np.asarray(C, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; H = np.stack([np.interp(np.linspace(0, L[-1], n), L, C[:, i]) for i in range(3)], -1)
    for _ in range(turns): H[1:-1] = .5 * H[1:-1] + .25 * (H[:-2] + H[2:])
    return H


def mirror(P, sd): return np.asarray(P, float) * [sd, 1, 1]


def blade_(C, e1, e2, a, b, place, part="horn", n=11, vs=5):
    """a bar with a sharp ridge along both sides of e1 (a diamond with soft faces), a, b = half sizes"""
    C = np.asarray(C, float); e1, e2 = np.broadcast_to(e1, C.shape), np.broadcast_to(e2, C.shape); a, b = np.broadcast_to(a, len(C)), np.broadcast_to(b, len(C)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; v = L / max(L[-1], 1e-6)
    x = np.linspace(-1, 1, n); h = (1 - np.abs(x) ** 1.6)
    for s in (1, -1): G = np.stack([C[i] + e1[i] * (a[i] * x)[:, None] + e2[i] * (s * b[i] * h)[:, None] for i in range(len(C))]); face(apart(G), np.stack(put(place, *np.broadcast_arrays(.5 + .46 * x[None], .97 - .94 * v[:, None])), -1), np.broadcast_to((e2 * s)[:, None], G.shape), part)


def liner(place, rx=.098, ry=.122, rz=.136, c=(0, -.002, 1.752), low=1.600):
    """a dark inside round the wearer's head, so that no gap shows a face"""
    a, z = np.linspace(-np.pi, np.pi, 33), np.linspace(low, c[2] + rz * .999, 17)[:, None]; s = np.sqrt(np.clip(1 - (np.clip(z - c[2], 0, None) / rz) ** 2, 0, 1)) * (1 - .30 * np.clip((1.72 - z) / .08, 0, 1)); P = np.stack(np.broadcast_arrays(rx * s * np.sin(a[None]), c[1] - ry * s * np.cos(a[None]), z), -1)
    grid(P, np.stack(put(place, *np.broadcast_arrays(.3 + .4 * (a[None] / TAU + .5), .3 + .4 * np.linspace(0, 1, 17)[:, None])), -1), "dark")


def folds(x): return np.sqrt(.5 - .5 * np.cos(TAU * np.asarray(x)) + .035) - .19      # cloth: broad backs, narrow valleys, no crack in the bottom (the finishing pass would sew a hem round it)


def coat(P, n, d, ln, wd, r, seed=0, lift=.35, bend=.10, strands=5, two=False, at=(0, 1 / 3, 2 / 3, 1), wild=1.0):
    """fur in tufts of fine tapering hairs: one root, tips that lean together; 12 triangles a hair (24 with a back)"""
    q = np.random.default_rng(seed); n, d = np.broadcast_to(n, P.shape), np.broadcast_to(d, P.shape); k = np.array(at, float)[:, None]; x3 = np.array([-1, 0, 1.]); wk = np.interp(at, [0, 1 / 3, 2 / 3, 1], [.85, 1, .62, .02]); vk = .97 - .94 * k
    for i in range(len(P)):
        e0 = unit(d[i] + n[i] * lift * q.uniform(.6, 1.4) + np.cross(d[i], n[i]) * q.normal() * .22 * wild); L0 = ln * (1 + (q.uniform(.75, 1.25) - 1) * wild); way = q.normal() * .30 * wild
        for j in range(strands):
            x = (j - (strands - 1) / 2) / max((strands - 1) / 2, 1) + q.normal() * .20; m = unit(n[i] - e0 * n[i].dot(e0)); s = np.cross(e0, m); L = L0 * (1.10 - .38 * abs(x)) * q.uniform(.75, 1.18); C = P[i] + s * wd * x * (1.2 - .85 * k ** 1.4) + m * wd * (.45 * (1 - abs(x)) + .35 * q.random()) + e0 * L * k + m * L * bend * (k * 1.8 - 2.7 * k ** 2) + s * L * way * k ** 2
            w = wd * (1.5 / strands) * q.uniform(.8, 1.25) * wk; N_ = unit(m + s * x * .6); S_ = unit(np.cross(e0, N_)); G = C[:, None] + S_ * (w[:, None] * x3)[..., None] - N_ * (w[:, None] * .7 * np.abs(x3))[..., None]; u0 = q.uniform(0, .72); U_ = np.stack(put(r, *np.broadcast_arrays(u0 + .13 * (x3[None] + 1), vk)), -1); nn = np.broadcast_to(N_, G.shape); face(G, U_, nn, "fur")
            if two: face(G - N_ * .0004, U_, -nn, "fur")


def cowl1(r, fold, rows=22, cols=73, drop=.0, hem=None, wide=1.0):
    """cloth from the jaw over the shoulders' root, one skin; fold(th, q) = how far it stands out"""
    th, q = np.linspace(-np.pi, np.pi, cols), np.linspace(0, 1, rows)[:, None]; R = np.interp(q, [0, .22, .5, .8, 1], [.104, .124, .134, .168, .206]) * wide; z = np.interp(q, [0, .22, .5, .8, 1], [1.668, 1.640, 1.585, 1.525, 1.492]) - drop * q - .014 * np.cos(th[None]) * q - .016 * np.exp(-(th[None] / .5) ** 2) * q; f = fold(th[None], q); P = np.stack(np.broadcast_arrays((R + f) * np.sin(th[None]) * (1 + .16 * q), .030 - (R + f) * np.cos(th[None]) * (.98 - .12 * q), z + .3 * f), -1); P = iron(P, wrap=True)
    face(P, np.stack(put(r, *np.broadcast_arrays(.5 + .47 * th[None] / np.pi, .97 - .94 * q)), -1), np.broadcast_to(unit(np.stack([np.sin(th), -np.cos(th), .4 + 0 * th], -1))[None], P.shape), "cowl")
    if hem: tube(P[-1] + [0, 0, .003], .0040, hem, "hem", 6, 5)
    return P


def iron(P, limit=.74, turns=80, wrap=False, fixed=()):
    """takes the cracks out of folded cloth: wherever two faces meet more sharply than limit (cosine) the points round them are smoothed, the rest stays as it is"""
    P = np.array(P, float)
    for t in range(turns):
        Q = np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1) if wrap else P; c = unit(np.cross(Q[1:, 1:] - Q[:-1, :-1], Q[:-1, 1:] - Q[1:, :-1])); h = (c[:, 1:] * c[:, :-1]).sum(-1) < limit; v = (c[1:] * c[:-1]).sum(-1) < limit
        w = np.zeros(Q.shape[:2]); w[:-1, 1:-1] += h; w[1:, 1:-1] += h; w[1:-1, :-1] += v; w[1:-1, 1:] += v
        if not w.any(): break
        w = np.clip(w, 0, 1); w = np.maximum(w, .6 * np.max([np.roll(w, s, a) for s in (-1, 1) for a in (0, 1)], 0)); w[[0, -1]] = 0
        if not wrap: w[:, [0, -1]] = 0
        for r in fixed: w[r] = 0
        M = Q.copy(); M[1:-1, 1:-1] = (Q[2:, 1:-1] + Q[:-2, 1:-1] + Q[1:-1, 2:] + Q[1:-1, :-2]) / 4; Q = Q + (M - Q) * (.6 * w)[..., None]
        if wrap: P = Q[:, 1:-1]; P[:, -1] = P[:, 0]
        else: P = Q
    print("KIT ironed", t, "turns, still sharp:", int(h.sum() + v.sum())); return P


def census():
    from collections import Counter
    print("KIT triangles by part", ", ".join("%s %d" % (k, 2 * n) for k, n in Counter(k3.K.PART).most_common(14)))
