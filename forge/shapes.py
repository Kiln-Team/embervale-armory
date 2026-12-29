"""Shapes for the Armourer's forge: every part is made twice by the same function, once sparse (the game's mesh) and once
dense (baked down onto it). Pure NumPy, Blender axes: Z up, the front is -Y, metres."""
import math
import numpy as np
TAU = math.tau
_rng = np.random.default_rng(7)
_G = _rng.random((48, 48, 48, 3)).astype(np.float64)


def noise(p, size, ch=0):
    """Value noise, -1 to 1, smooth, wraps."""
    q = np.asarray(p, float) / size + 11.3; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                out = out + w * _G[(i[:, 0] + a) % 48, (i[:, 1] + b) % 48, (i[:, 2] + c) % 48, ch]
    return out * 2 - 1


def fbm(p, size, n=4, ch=0): return sum(noise(p, size / 2 ** k, (ch + k) % 3) / 2 ** k for k in range(n)) / sum(1 / 2 ** k for k in range(n))
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


class Mesh:
    """verts (world), faces, loc (the part's own coordinates: grain and patterns follow them, z = along)."""
    def __init__(s, V, F, L=None): s.V = np.asarray(V, float); s.F = [tuple(int(i) for i in f) for f in F]; s.L = s.V.copy() if L is None else np.asarray(L, float)

    def move(s, M=None, t=(0, 0, 0)):
        if M is not None: s.V = s.V @ np.asarray(M, float).T
        s.V = s.V + np.asarray(t, float); return s

    def add(s, o):
        n = len(s.V); s.V = np.vstack([s.V, o.V]); s.L = np.vstack([s.L, o.L]); s.F += [tuple(i + n for i in f) for f in o.F]; return s


def rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


def block(size, r, n, drop=(), taper=(1, 1), grain=2):
    """A box with rounded edges; n = steps per side (int or 3); drop: sides left out, as "-y"; taper: the top's x and y."""
    size = np.asarray(size, float); h = size / 2; r = min(r, h.min() * .98); n = (n, n, n) if isinstance(n, int) else n; V, F, at = [], [], {}
    def lines(k):                                              # a line at each end, one where the rounding stops, the rest even
        m = max(n[k], 1); inner = np.linspace(-(h[k] - r), h[k] - r, m + 1); e = [h[k] - r * (1 - math.sin(t)) for t in np.linspace(0, math.pi / 2, max(2, m // 5 + 2))[1:]]
        return np.concatenate([[-x for x in e[::-1]], inner, e])
    G = [lines(k) for k in range(3)]
    def vert(p):
        key = tuple(np.round(p, 7))
        if key not in at:
            c = np.clip(p, -(h - r), h - r); d = np.asarray(p) - c; m = np.abs(d).max(); L = np.linalg.norm(d); at[key] = len(V); V.append(c + (d * (r / L) if L > 1e-9 else d) if m > 1e-9 else c)
        return at[key]
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for sg in (-1, 1):
            if ("-" if sg < 0 else "+") + "xyz"[ax] in drop: continue
            for i in range(len(G[u]) - 1):
                for j in range(len(G[v]) - 1):
                    q = []
                    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): p = np.zeros(3); p[ax] = sg * h[ax]; p[u] = G[u][i + a]; p[v] = G[v][j + b]; q.append(vert(p))
                    q = q if sg > 0 else q[::-1]; q = [x for k, x in enumerate(q) if x != q[k - 1]]
                    if len(set(q)) >= 3: F.append(q)
    V = np.array(V); t = (V[:, 2:] / size[2] + .5); L = V.copy(); V[:, :2] *= 1 + t * (np.asarray(taper) - 1)
    if grain == 0: L = L[:, [1, 2, 0]]
    if grain == 1: L = L[:, [2, 0, 1]]
    return Mesh(V, F, L)


def hewn(m, amount, seed, size=.12, fine=0., fine_size=.02):
    """Moves the points along their direction from the middle: a stone or beam nobody planed. The same for sparse and dense."""
    c = m.L.mean(0) * 0; q = m.V + np.array([seed * 3.7, seed * 1.9, seed * 5.3]); d = unit(m.V - c); a = fbm(q, size, 2) * amount
    if fine: a = a + fbm(q, fine_size, 4, 1) * fine + np.minimum(0, noise(q, size * .45, 2) + .45) * amount * 1.6
    m.V = m.V + d * a[:, None]; return m


def sweep(P, w, h=None, sides=8, box=None, up=(0, 0, 1), caps=True, twist=0.):
    """A tube along the points P: half sizes w (across) and h (up); box: None round, else the corner's softness (0 sharp)."""
    P = np.asarray(P, float); n = len(P); w = np.broadcast_to(np.asarray(w, float), n); h = w if h is None else np.broadcast_to(np.asarray(h, float), n); T = unit(np.gradient(P, axis=0)); V, L, F = [], [], []; u = np.asarray(up, float); u = np.array((0., 1., 0.)) if abs(np.dot(u, T[0])) > .99 else u; a0 = np.linspace(0, TAU, sides, endpoint=False) + (math.pi / sides if box is not None else 0)
    if box is None: S = np.stack([np.cos(a0), np.sin(a0)], 1)
    else:
        k = 2 / max(box, .02) if box else 60; c, s = np.cos(a0), np.sin(a0)
        S = np.stack([np.sign(c) * np.abs(c) ** (2 / k), np.sign(s) * np.abs(s) ** (2 / k)], 1) if box else np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float)
        if box and sides == 8: b = 1 - box; S = np.array([(1, b), (b, 1), (-b, 1), (-1, b), (-1, -b), (-b, -1), (b, -1), (1, -b)])
        sides = len(S)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); X = None
    for i in range(n):
        X = unit(np.cross(u, T[i])) if X is None or abs(np.dot(u, T[i])) < .9 else unit(X - T[i] * np.dot(X, T[i])); Y = np.cross(T[i], X); t = twist * s[i]; c_, s_ = math.cos(t), math.sin(t)
        q = np.stack([S[:, 0] * w[i], S[:, 1] * h[i]], 1); q = q @ np.array([[c_, s_], [-s_, c_]]); V.append(P[i] + q[:, :1] * X + q[:, 1:] * Y); L.append(np.column_stack([S[:, 0] * w[i], S[:, 1] * h[i], np.full(sides, s[i])]))
    for i in range(n - 1):
        for k in range(sides): j = (k + 1) % sides; F.append((i * sides + k, i * sides + j, (i + 1) * sides + j, (i + 1) * sides + k))
    if caps: F += [tuple(range(sides))[::-1], tuple((n - 1) * sides + k for k in range(sides))]
    return Mesh(np.vstack(V), F, np.vstack(L))


def lathe(prof, sides, close=False):
    """(radius, height) points turned round Z; a radius of 0 closes it."""
    V, F = [], []; ring = []
    for r, z in prof:
        if r < 1e-6: ring.append([len(V)]); V.append((0, 0, z)); continue
        ring.append(list(range(len(V), len(V) + sides))); V += [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, sides, endpoint=False)]
    pairs = list(zip(ring, ring[1:])) + ([(ring[-1], ring[0])] if close else [])
    for A, B in pairs:
        for k in range(sides):
            j = (k + 1) % sides
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: F.append((A[0], B[j], B[k]))
            elif len(B) == 1: F.append((A[k], A[j], B[0]))
            else: F.append((A[k], A[j], B[j], B[k]))
    return Mesh(V, F)


def loft(sections, caps=True):
    """Closed rings of the same number of points, one after the other."""
    n = len(sections[0]); V = np.vstack(sections); F = []
    for i in range(len(sections) - 1):
        for k in range(n): j = (k + 1) % n; F.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    if caps: F += [tuple(range(n))[::-1], tuple((len(sections) - 1) * n + k for k in range(n))]
    return Mesh(V, F)


def arc(P, n):
    """A smooth line through the points (Catmull-Rom), n points."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, len(P) - 1 - 1e-9, n); i = t.astype(int); f = (t - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


# the Flameguard's mark, drawn after the one on the set's cloak: five tongues over a bowl; 1 = its height
_px = lambda L: [((x - 457) / 620, (712 - y) / 620) for x, y in L]
MARK = [_px(p) for p in (
    [(455, 90), (420, 150), (408, 215), (410, 290), (420, 360), (432, 430), (436, 500), (448, 560), (462, 595), (500, 590), (535, 565), (565, 520), (570, 460), (560, 400), (540, 350), (510, 305), (480, 245), (464, 180)],
    [(357, 258), (350, 310), (335, 370), (315, 430), (308, 480), (310, 530), (325, 575), (350, 600), (408, 605), (410, 550), (406, 490), (395, 430), (388, 370), (375, 310)],
    [(565, 318), (553, 352), (566, 400), (577, 460), (573, 522), (543, 568), (570, 570), (594, 548), (606, 510), (604, 460), (590, 410), (576, 360)],
    [(280, 435), (275, 490), (272, 540), (285, 580), (310, 597), (334, 599), (316, 572), (303, 530), (301, 485), (290, 455)],
    [(632, 445), (618, 472), (613, 510), (602, 548), (606, 562), (625, 555), (640, 520), (641, 480)],
    [(285, 628), (320, 675), (365, 708), (430, 714), (510, 692), (580, 642), (628, 590), (605, 576), (560, 618), (500, 650), (430, 665), (370, 650), (330, 612)])]


def pillow(poly, step, high, foot, delaunay, soft=.5):
    """A flat outline raised to a rounded cushion: high in its middle, on a wall `foot` deep. Lies in x-y, up = z."""
    P = np.asarray(poly, float); Q = np.vstack([P, P[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); n = max(8, int(s[-1] / step)); t = np.unique(np.concatenate([np.linspace(0, s[-1], n, endpoint=False), s[:1]])); E = np.stack([np.interp(t, s, Q[:, k]) for k in (0, 1)], 1); n = len(E)
    a, b = E, np.roll(E, -1, 0); area = (a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]).sum()
    if area < 0: E = E[::-1]; a, b = E, np.roll(E, -1, 0)
    lo, hi = E.min(0), E.max(0); gx, gy = np.meshgrid(np.arange(lo[0] + step * .37, hi[0], step), np.arange(lo[1] + step * .41, hi[1], step * .87)); g = np.stack([gx.ravel(), gy.ravel()], 1)
    def far(q): d = b - a; k = np.clip(((q[:, None] - a) * d).sum(-1) / (d * d).sum(-1), 0, 1); return np.linalg.norm(q[:, None] - (a + d * k[..., None]), axis=-1).min(1)
    def inside(q): x, y = q[:, :1], q[:, 1:]; c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0]); return c.sum(1) % 2 == 1
    g = g[inside(g)]; g = g[far(g) > step * .55]; A = np.vstack([E, g]); V2, _, F2, _, _, _ = delaunay([tuple(x) for x in A], [], [list(range(n))], 1, 1e-6); V2 = np.array([tuple(v) for v in V2]); d = far(V2); k = np.clip(d / soft, 0, 1); z = high * np.sqrt(1 - (1 - k) ** 2)
    m = Mesh(np.column_stack([V2, z + foot]), F2); f = m.F[0]; p, q, r = m.V[list(f[:3])]
    if np.cross(q - p, r - p)[2] < 0: m.F = [x[::-1] for x in m.F]
    k0 = len(m.V); W = np.vstack([np.column_stack([E, np.full(n, foot)]), np.column_stack([E, np.zeros(n)])]); m.add(Mesh(W, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])); return m
