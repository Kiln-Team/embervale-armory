"""Blender: a back of its own for the combat sets' boots (<set>_c/make.py). The boot is the one of <set>_t, built by that folder's make.py without its last line; a new plate closes the calf, and on it
and the heel lies what the set is about. Back answers like toes.Foot: k = the height in steps of 4.5 cm, u = round the calf, 0 straight behind, + towards the outer side."""
import os, re, sys
import toes
from toes import *  # noqa
import kit_mesh as KM
from mathutils.bvhtree import BVHTree
_shaft = toes.shaft
CALF = r"wrap\(shin_ax\(\.\d+, \.\d+\), S\.Y, S\.X, math\.pi, [\d.]+, \.\d+, p\.\w+, \d+, \d+(?:, belly=\.\d+)?\)"
BANDS = r"coil\(shin_ax\(\.4[46]0, \.1[13][05]\)[^)]*\)"
STEP, ARC = .045, 1.45


def boot(name, folder, calf=True, bands=False, drop=(), less=()):
    """the boot of <name>_t without its calf plate, the bands round the calf or lines that hold one of drop -> its names"""
    def change(t):
        if calf: t, n = re.subn(CALF, "0", t, count=1); assert n, "no calf plate"
        if bands: t, n = re.subn(BANDS, "0", t, count=1); assert n, "no bands"
        for a, b in less: assert a in t, a; t = t.replace(a, b)
        return t
    toes.shaft = lambda n, f, c=lambda t: t: _shaft(n, f, lambda t: change(c(t)))
    t = open(os.path.join(SETS, name + "_t", "make.py"), encoding="utf-8").read(); L = [l for l in t.split("\n") if l.strip() != "close()"]
    for d in drop: m = [l for l in L if d in l]; assert m, d; L = [l for l in L if d not in l]
    g = {"__file__": os.path.join(folder, "make.py"), "__name__": "boot"}; exec(compile("\n".join(L), name, "exec"), g); return g


def calf(r, z0=.405, z1=.128, wide=1.50, off=.012, rimr=.0034, rows=7, cols=13, belly=.004): return wrap(shin_ax(z0, z1), S.Y, S.X, math.pi, wide, off, r, rows, cols, belly=belly, rimr=rimr)


class Back(Foot):
    """the plates behind as one smooth surface"""
    def __init__(s, soft=3):
        V = np.concatenate(KM.V); F = [f for f, a in zip(KM.F, KM.PART) if a == "plate"]; T = BVHTree.FromPolygons([Vector(v) for v in V], F); s.Z, s.A = np.linspace(.012, .450, 64), np.linspace(-ARC, ARC, 41); R = np.full((64, 41), np.nan)
        for i, z in enumerate(s.Z):
            for j, a in enumerate(s.A): c, d = Vector((-.153, .062, z)), Vector(s.way(a)); h = T.ray_cast(c + d * .17, -d, .15); q = [(h[0] - c).dot(d)] if h[0] else []; b = reach(c, d); q += [b + .011] if b else []; R[i, j] = max(q) if q else np.nan
        m = np.nanmedian(R); R = np.where(np.isnan(R), m, np.clip(R, m * .7, m * 1.4)); R0 = R.copy()
        for _ in range(soft): R[1:-1] = .5 * R[1:-1] + .25 * (R[2:] + R[:-2]); R[:, 1:-1] = .5 * R[:, 1:-1] + .25 * (R[:, 2:] + R[:, :-2]); R = np.maximum(R, R0 - .0012)
        s.R, s.n = R, 10
    def way(s, a): return np.array(-S.Y * math.cos(a) + S.X * math.sin(a))
    def raw(s, k, u):
        z, a = np.clip(k * STEP, .014, .448), u * ARC; i, j = np.interp(z, s.Z, range(64)), np.interp(a, s.A, range(41)); i0, j0 = min(int(i), 62), min(int(j), 39); f, g = i - i0, j - j0; R = s.R
        r = (R[i0, j0] * (1 - f) + R[i0 + 1, j0] * f) * (1 - g) + (R[i0, j0 + 1] * (1 - f) + R[i0 + 1, j0 + 1] * f) * g; return np.array([-.153, .062, z]) + s.way(a) * r
    def at(s, k, u, off=0.0):
        e, h = .16, .05; a, b = s.raw(k + e, u) - s.raw(k - e, u), s.raw(k, min(u + h, 1)) - s.raw(k, max(u - h, -1)); n = unit(np.cross(a, b)); w = s.way(u * ARC); n = n if n @ w > 0 else -n; return s.raw(k, u) + n * off, n
    def path(s, Q, off, n=None):
        """a soft line through the points (k, u) -> points, the way out"""
        Q = np.array(Q, float); m = n or len(Q) * 4; q = np.linspace(0, len(Q) - 1, m); P = np.stack([np.interp(q, range(len(Q)), Q[:, i]) for i in (0, 1)], -1)
        for _ in range(3): P[1:-1] = .5 * P[1:-1] + .25 * (P[2:] + P[:-2])
        o = np.broadcast_to(off, m); return [np.array(x) for x in zip(*[s.at(k, u, f) for (k, u), f in zip(P, o)])]


def fan(B, roots, rims, rays, r, bone, off=.004, boner=.0030, rows=6, fine=4, scal=.10, ridge=.0015, lift=.004, over=1.03):
    """a fin or wing lying flat: rays from points on the line roots to points on the line rims, both (k, u); between them a skin whose edge swings in"""
    n = rays * fine + 1 - fine; v = np.linspace(0, 1, n); f = .5 + .5 * np.cos(v * (rays - 1) * TAU); I = lambda Q: np.stack([np.interp(v * (len(Q) - 1), range(len(Q)), np.array(Q, float)[:, i]) for i in (0, 1)], -1); A, E = I(roots), I(rims); G, D = np.zeros((rows, n, 3)), np.zeros((rows, n, 3))
    for i, x in enumerate(np.linspace(0, 1, rows)):
        for j in range(n): y = x * (1 - scal * (1 - f[j])); G[i, j], D[i, j] = B.at(*(A[j] * (1 - y) + E[j] * y), off + ridge * (2 * f[j] - 1) + lift * x ** 3)
    slab(G, .0022, r, "fin", np.stack(np.broadcast_arrays(.03 + .94 * v[None], .97 - .94 * np.linspace(0, 1, rows)[:, None]), -1), D)
    if bone:
        for j in range(0, n, fine): Q = G[:, j] + D[:, j] * .0010; Q = np.concatenate([Q, [Q[-1] + (Q[-1] - Q[-2]) * (over - 1) * rows]]); tube(Q, boner * np.linspace(1.15, .35, len(Q)), bone, "ray", 5, 8)
    return G, D


def leaf(B, ka, kb, ua, ub, w, off, r, rib=None, ribr=.0020, rim=None, rimr=.0018, lift=.003, cup=.0030, rows=8, cols=5, blunt=.55, start=.10, bend=0.0, thick=.0026, part="wing"):
    """a feather or wing lying flat from its root (ka, ua) to its tip (kb, ub), painted from end to end"""
    X, V = np.linspace(0, 1, rows), np.linspace(-1, 1, cols); G, D = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 3))
    for i, x in enumerate(X):
        W = w * (max(math.sin(math.pi * (start + (1 - start) * x)), 0) ** blunt * .97 + .03)
        for j, v in enumerate(V): G[i, j], D[i, j] = B.at(ka + (kb - ka) * x, np.clip(ua + (ub - ua) * x + bend * math.sin(math.pi * x) + W * v, -1, 1), off + cup * (1 - v * v) + lift * x ** 2.5)
    slab(G, thick, r, part, np.stack(np.broadcast_arrays(.5 + .47 * V[None], .97 - .94 * X[:, None]), -1), D)
    if rib: m = cols // 2; tube(G[:, m] + D[:, m] * ribr * .5, ribr * (1 - .6 * X), rib, "rib", 5, 9)
    if rim: tube(np.concatenate([G[:, 0], G[::-1, -1]]) , rimr, rim, "rim", 4, 8)
    return G, D


def fang(B, k, u0, u1, hw, off, r, ridge=.0050, droop=0.0, rows=4):
    """a flat tooth lying across the calf: its root at u0, its tip at u1, hw = half its width in k"""
    G, D = np.zeros((rows, 3, 3)), np.zeros((rows, 3, 3))
    for i, x in enumerate(np.linspace(0, 1, rows)):
        for j, v in enumerate((-1, 0, 1)): G[i, j], D[i, j] = B.at(k - droop * x * x + v * hw * (1 - x) ** .85 + v * .01, u0 + (u1 - u0) * x, off + (ridge * (1 - .6 * x) if j == 1 else 0))
    slab(G, .0025, r, "tooth", np.stack(np.broadcast_arrays(np.array([.1, .5, .9])[None], .97 - .94 * np.linspace(0, 1, rows)[:, None]), -1), D)


def done():
    P = np.concatenate(KM.V); print("PARTS behind", round(float(P[:, 1].max()), 3), "inner side", round(float(P[P[:, 2] < .40][:, 0].max()), 3)); toes.WB.tally(); end(views=[("front", (.35, 1, .30)), ("tq", (0, 1, .10)), ("side", (1, .55, .15)), ("back", (-1, .45, .12))])
