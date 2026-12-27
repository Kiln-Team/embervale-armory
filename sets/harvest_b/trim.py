"""Blender: sewn ornaments and trimmings for the farmer sets' boots and gloves: curls of cord, felt shapes, fringes, tassels, net, corks; laid on a sheet of points (what cuff() and cut() give back)
or on the skin itself."""
from workboot import *  # noqa


def sheet(G, D):
    """a sheet of points and its ways out -> f(x across 0..1, y down 0..1, lift) -> point, way out"""
    G, D = np.asarray(G, float), np.broadcast_to(np.asarray(D, float), np.shape(G)); a, b = G.shape[:2]
    def f(x, y, lift=0.0):
        i, j = np.clip(y, 0, 1) * (a - 1), np.clip(x, 0, 1) * (b - 1); i0, j0 = min(int(i), a - 2), min(int(j), b - 2); u, v = i - i0, j - j0; q = lambda A: A[i0, j0] * (1 - u) * (1 - v) + A[i0, j0 + 1] * (1 - u) * v + A[i0 + 1, j0] * u * (1 - v) + A[i0 + 1, j0 + 1] * u * v
        n = unit(q(D)); return q(G) + n * lift, n
    f.size = (float(np.linalg.norm(np.diff(G[a // 2], axis=0), axis=1).sum()), float(np.linalg.norm(np.diff(G[:, b // 2], axis=0), axis=1).sum())); return f


def horn(R=1.0, turns=1.25, stem=1.1, n=18):
    """one curl of the herders' ram's horn, unit size: up the stem from (0,0), out to +x and round inwards"""
    s = np.linspace(0, 1, 6)[:, None] * [0, stem]; q = np.linspace(0, turns * TAU, n); r = R * (1 - .80 * (q / q[-1]) ** .8); c = np.array([R, stem]); return np.concatenate([s[:-1], c + np.stack([-r * np.cos(q), r * np.sin(q)], -1)])


def lay(f, C, r, place, at_=(.5, .5), size=(.01, .01), lift=.0008, rot=0.0, taper=True, sides=4):
    """a cord along the flat curve C (metres = C * size), laid on the sheet f with its origin at at_; +y of the curve = up the sheet"""
    c, s = math.cos(rot), math.sin(rot); C = np.asarray(C) * size; C = np.stack([C[:, 0] * c - C[:, 1] * s, C[:, 0] * s + C[:, 1] * c], -1); P = np.array([f(at_[0] + x / f.size[0], at_[1] - y / f.size[1], lift)[0] for x, y in C]); k = np.linspace(0, 1, len(P)); tube(P, r * (np.clip((1.04 - k) * 9, .45, 1) if taper else 1), place, "orn", sides, 14); return P


def horns(f, at_, size, r, place, dot=None, both=False, rot=0.0, lift=.0008):
    """the ram's horn sign: two curls on one stem; both = the same again upside down"""
    for up_ in ((1, -1) if both else (1,)):
        for sd in (1, -1): lay(f, horn() * [sd, up_], r, place, at_, (size, size), lift, rot)
    if dot: p, n = f(at_[0], at_[1], lift); lathe([(r * 2.2, -r * .4), (r * 2.0, r * .8), (r * 1.0, r * 1.5), (0, r * 1.7)], dot, p, n, 9, "orn")


def fringe(P, D, down, ln, w, place, n=None, seed=0, thick=.0011, spread=.10, tip=.45):
    """soft strips cut side by side along the line P, hanging along down"""
    q = np.random.default_rng(seed); P = np.asarray(P, float); D = np.asarray(D, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = n or int(L[-1] / (w * 1.12)); down = np.asarray(down, float)
    for i in range(n):
        x = (i + .5) / n * L[-1]; p = np.array([np.interp(x, L, P[:, j]) for j in range(3)]); d = unit(np.array([np.interp(x, L, D[:, j]) for j in range(3)])); t = unit(np.array([np.interp(min(x + .002, L[-1]), L, P[:, j]) - np.interp(max(x - .002, 0), L, P[:, j]) for j in range(3)])); k = np.linspace(0, 1, 4)[:, None]; l_ = ln * q.uniform(.78, 1.12); sw = t * q.normal(0, spread) + d * q.uniform(-.02, .16)
        C = p + down * l_ * k + sw * l_ * k ** 1.7 + d * (.0014 * np.sin(k * 3 + q.uniform(0, 3)) * k); W_ = w * .5 * (1 - (1 - tip) * k ** 2); G = np.stack([C - t * W_, C + d * .0006, C + t * W_], 1); slab(G, thick, place, "fringe", None, np.broadcast_to(d, G.shape))


def tassel(p, down, ln, r, place, cap, seed=0, n=12):
    q = np.random.default_rng(seed); p, down = np.asarray(p, float), unit(np.asarray(down, float)); lathe([(0, .0), (r * .55, -.002), (r * .75, -.006), (r * .62, -.0095), (r * .8, -.012), (r * .7, -.013)], cap, p, -down, 9, "tassel"); a, b = unit(np.cross(down, [.3, .2, .9])), None; b = np.cross(down, a)
    for i in range(n): x = TAU * i / n + q.uniform(-.2, .2); o = a * math.cos(x) + b * math.sin(x); k = np.linspace(0, 1, 5)[:, None]; tube(p + down * (.010 + ln * q.uniform(.85, 1.1) * k) + o * r * (.45 + .55 * k ** .7), [.0011, .0013, .0013, .0012, .0007], place, "tassel", 4, 14)


def patchwork(f, shape, at_, size, place, thick=.0016, lift=.0016, rows=5, n=40, rot=0.0, thread=None):
    """a flat piece of felt with the outline shape (closed curve, unit size) sewn on the sheet; thread = stitches along its edge"""
    C = np.asarray(shape, float); C = np.concatenate([C, C[:1]]) if not np.allclose(C[0], C[-1]) else C; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; x = np.linspace(0, L[-1], n); C = np.stack([np.interp(x, L, C[:, i]) for i in (0, 1)], -1); c, s = math.cos(rot), math.sin(rot); C = C @ np.array([[c, s], [-s, c]]) * size
    ring_ = lambda k, l: [f(at_[0] + a * k / f.size[0], at_[1] - b * k / f.size[1], l) for a, b in C]; K_ = np.linspace(.02, 1, rows); R = [ring_(k, lift) for k in K_] + [ring_(1.015, lift - thick)]; P = np.array([[q[0] for q in r] for r in R]); N_ = np.array([[q[1] for q in r] for r in R]); m = np.abs(C).max(); uv = np.stack([np.stack(put(place, np.clip(.5 + .48 * C[:, 0] / m * min(k, 1), .01, .99), np.clip(.5 + .48 * C[:, 1] / m * min(k, 1), .01, .99)), -1) for k in list(K_) + [1.0]]); face(P, uv, N_, "felt")
    if thread: q = ring_(.86, lift + .0002); stitches(np.array([a for a, _ in q]), np.array([b for _, b in q]), thread, .0062, .0040, .00062)


def star(n=8, inner=.55): a = np.linspace(0, TAU, 2 * n + 1); r = np.where(np.arange(2 * n + 1) % 2 == 0, 1, inner); return np.stack([np.sin(a) * r, np.cos(a) * r], -1)


def corks(P, r, h, place, cord_=None, gap=.030, seed=0):
    """net floats of cork strung on a line"""
    q = np.random.default_rng(seed); P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = lambda x: np.array([np.interp(x, L, P[:, i]) for i in range(3)])
    if cord_: tube(P, .0013, cord_, "cord", 5, 10)
    for x in np.arange(gap * .5, L[-1], gap): t = unit(g(x + .003) - g(x - .003)); s = q.uniform(.9, 1.1); lathe([(.0012, -h / 2), (r * .82 * s, -h / 2), (r * s, -h * .36), (r * 1.03 * s, 0), (r * s, h * .36), (r * .82 * s, h / 2), (.0012, h / 2)], place, g(x), t, 11, "cork")


def net(f, x0, x1, y0, y1, nx, ny, r, place, lift=.0016, sag_=.0):
    """a knotted net over part of a sheet: slanting threads both ways, a knot where they cross"""
    for sd in (1, -1):
        for i in range(-ny, nx + ny + 1):
            C = []
            for k in np.linspace(0, ny, ny * 5 + 1):
                x = i + sd * k * .5
                if -.001 <= x <= nx + .001: C.append(f(x0 + (x1 - x0) * x / nx, y0 + (y1 - y0) * k / ny, lift + (.0005 if (k * 2 % 2 < 1) == (sd > 0) else 0))[0])
            if len(C) > 3: tube(np.array(C), r, place, "net", 4, 14)
    for k in range(0, 2 * ny + 1):
        for i in range(0, 2 * nx + 1):
            x, y = i / 2, k / 2
            if (i + k) % 2 == 0 and abs((x - y * .5) - round(x - y * .5)) < .01 and abs((x + y * .5) - round(x + y * .5)) < .01: p, n = f(x0 + (x1 - x0) * x / nx, y0 + (y1 - y0) * y / ny, lift + r * .4); lathe([(r * 1.9, -r), (r * 2.1, 0), (r * 1.3, r * 1.3), (0, r * 1.5)], place, p, n, 6, "knot")


def shaft_(ztop, zlow, place, off=.0075, thick=.0034, rows=22, cols=57, seam=math.pi, folds=.0032, at_=.62, wide=.30, flare=.004, edge=None, seed=0, top_wave=None, low_wave=None, uvk=1.0, part="shaft"):
    """a soft boot leg once round the shin, sewn at the angle seam; it slouches in folds at the share at_ of its height; top_wave, low_wave = functions of the angle, metres added"""
    q = np.random.default_rng(seed); ph = q.uniform(0, 6, 5); aa = np.linspace(seam, seam + TAU, cols); D = np.array(S.Y) * np.cos(aa)[:, None] + np.array(S.X) * np.sin(aa)[:, None]; k = np.linspace(0, 1, rows); tw, lw = top_wave or (lambda a: 0.0), low_wave or (lambda a: 0.0); Z = np.array([[ztop + tw(a) + (zlow + lw(a) - ztop - tw(a)) * x for a in aa] for x in k]); C = np.zeros((rows, cols, 3)); R = np.zeros((rows, cols))
    for i in range(rows):
        for j in range(cols): C[i, j] = heel_ax(Z[i, j])[0]; R[i, j] = max([reach(Vector(C[i, j] + Z_ * h), Vector(D[j]), .16) or .03 for h in (-.008, 0, .008)])
    for _ in range(6): R[:, 1:-1] = np.maximum(R[:, 1:-1], .5 * R[:, 1:-1] + .25 * (R[:, 2:] + R[:, :-2])); R[1:-1] = np.maximum(R[1:-1] * .96, .5 * R[1:-1] + .25 * (R[2:] + R[:-2])); R[:, 0] = R[:, -1] = .5 * (R[:, 0] + R[:, -1])
    k = k[:, None]; w = np.exp(-((k - at_) / wide) ** 2); f = folds * (np.sin(k * 27 + 1.6 * np.sin(aa * 1 + ph[0]) + 1.1 * np.sin(aa * 2 + ph[1])) + .5 * np.sin(k * 44 + 2 * np.sin(aa * 3 + ph[2]))) * w; P = C + D * (R + off + f + flare * (1 - k) ** 2 + .0012 * np.sin(aa * 5 + ph[3] + 4 * k))[..., None]
    slab(P, thick, place, part, np.stack(np.broadcast_arrays(.02 + .96 * np.linspace(0, 1, cols)[None], .5 + uvk * (.48 - .96 * k)), -1), np.broadcast_to(D, P.shape))
    if edge: [tube(P[i] - D * .0014, .0028, edge, "hem", 6, 9) for i in (0, -1)]
    return P, np.broadcast_to(D, P.shape), aa


def softsole(edge, bottom, thread, out=.0050, z0=-.002, lift=.012, turned_up=True):
    """a thin sole of thick leather, turned up a little at the toe, sewn all round"""
    P, N_ = outline(); up = lambda y: lift * np.clip((-.115 - y) / .07, 0, 1) ** 1.7; layer(P, N_, [(out - .0022, .0132), (out, .0120), (out + .0006, .0060), (out - .0006, .0012), (out - .0028, z0)], edge, bottom, up); Q = np.concatenate([P + N_ * (out - .0030), (P + N_ * (out - .0030))[:1]])
    if thread: stitches(np.c_[Q, .0133 + up(Q[:, 1])], Z_, thread, .0098, .0060, .0010)
    return P, N_, up


def edge_seam(G, D, piping, thread, r=.0014, ins=.0045, lines=("top", "low"), gap=.0092):
    """a cord on an edge of a sheet, stitches beside it"""
    for w in lines:
        P, Q = (G[0], G[1]) if w == "top" else (G[-1], G[-2]) if w == "low" else (G[:, 0], G[:, 1]) if w == "left" else (G[:, -1], G[:, -2]); d = D[0] if w == "top" else D[-1] if w == "low" else D[:, 0] if w == "left" else D[:, -1]; tube(P - d * .0006, r, piping, "seam", 5, 12)
        if thread: v = Q - P; v = v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9); stitches(P + v * ins + d * .0006, d, thread, gap, .0054, .00085)
