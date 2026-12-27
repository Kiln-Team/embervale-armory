"""Round N, second lot: what viper_n, kintsugi_n, lapis_n and dunewalker_n share, on top of glacierheart_n/swap.py (numpy only).
A design is one small surface known as a formula: Design(points, normals, place in metres, triangles, parameters, surf, paint, how dense). It is painted once into the picture and laid down any number of times."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "glacierheart_n")); os.environ.setdefault("NUMBA_NUM_THREADS", "3"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "3")
from swap import *  # noqa
from scipy.spatial import cKDTree
TAU = 2 * np.pi; lin = lambda *c: np.array(c, float) ** 2.2; X_, Y_, Z_ = np.eye(3); mixc = lambda a, b, k: a * (1 - np.asarray(k)[..., None]) + b * np.asarray(k)[..., None]
bell = lambda x, w: np.exp(-(np.asarray(x) / w) ** 2)
DARKSKIN = lin(.06, .115, .065)


class Design:
    def __init__(s, P, uv, T, par, surf, paint, big=1.0, out=None, N=None):
        P, uv, par = (np.asarray(a, float).reshape(-1, k) for a, k in ((P, 3), (uv, 2), (par, 2))); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T[np.linalg.norm(f, axis=1) > 1e-13]; N = smooth_normals(P, T) if N is None else N
        if out is not None and (N * (out if np.ndim(out) == 1 else out.reshape(-1, 3))).sum() < 0: T = T[:, ::-1]; N = -N
        s.P, s.N, s.uv, s.T, s.par, s.surf, s.paint, s.big = P, N, uv, T, par, surf, paint, big


def grid_design(a, b, surf, paint, big=1.0, out=None, uv=None):
    """a, b: the parameters' steps (rows a, columns b)"""
    A, B = np.meshgrid(a, b, indexing="ij"); par = np.stack([A, B], -1); P = surf(par, False)
    if uv is None: x = np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(0); y = np.linalg.norm(np.diff(P, axis=0), axis=-1); y = y[:, y.sum(0).argmax()]; uv = np.stack(np.broadcast_arrays(np.r_[0, np.cumsum(x)][None], np.r_[0, np.cumsum(y)][:, None]), -1)
    return Design(P, uv, sheet(len(a), len(b)), par, surf, paint, big, out)


def flat_design(w, h, paint):
    surf = lambda q, fine=True: np.stack([q[..., 0], q[..., 1], 0 * q[..., 0]], -1); return grid_design(np.array([0, w]), np.array([0, h]), surf, paint, 1.0, Z_)


class Caster:
    """rays against a handful of triangles (Blender frame): the nearest or the farthest hit, its normal (towards the ray's start or away: always along + d)"""
    def __init__(s, V): s.a, s.e1, s.e2 = V[:, 0], V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]
    def __call__(s, o, d, last=True, lim=1e9):
        o, d = np.broadcast_arrays(np.asarray(o, float), np.asarray(d, float)); sh = o.shape[:-1]; o, d = o.reshape(-1, 3), d.reshape(-1, 3); P, N, K = np.full(o.shape, np.nan), np.zeros(o.shape), np.zeros(len(o), bool)
        for i in range(len(o)):
            h = np.cross(d[i], s.e2); q = (s.e1 * h).sum(1); q = np.where(np.abs(q) < 1e-12, 1e-12, q); r = o[i] - s.a; u = (r * h).sum(1) / q; k = np.cross(r, s.e1); v = (k * d[i]).sum(1) / q; t = (s.e2 * k).sum(1) / q; ok = (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0002) & (t > 0) & (t < lim)
            if ok.any(): j = np.where(ok, t, -1 if last else 1e9); j = j.argmax() if last else j.argmin(); n = unit(np.cross(s.e1[j], s.e2[j])); P[i] = o[i] + d[i] * t[j]; N[i] = n * np.sign(n @ d[i]); K[i] = True
        return P.reshape(sh + (3,)), N.reshape(sh + (3,)), K.reshape(sh)


def frame(n, tip):
    """a scale lies with z = away from the body, y = its root (tip = -y) -> rows x, y, z"""
    n = unit(n); y = -np.asarray(tip, float); y = unit(y - n * (y @ n)); return np.stack([np.cross(y, n), y, n])


class Piece:
    def __init__(s, folder, piece, src=None):
        s.dir, s.piece = folder, piece; s.src = src or os.path.join(folder, "src"); s.M, s.J, s.B = read(os.path.join(s.src, "glb", piece + "_rigged.glb")); s.C = back(s.M["P"][s.M["T"]]); s.n = len(s.C); s.part = parts(s.M["P"], s.M["T"]); s.z = np.load(os.path.join(s.src, "work", piece + "_fine.npz")); s.old = s.z["old"][:s.n].mean(1); s.mid = s.C.mean(1)
        s.im = load_tex(os.path.join(s.src, "tex_src", piece)); s.gone = np.zeros(s.n, bool); s.D = {}; s.lay = []; s.V = back(s.M["P"]); s.weights_of(np.ones(s.n, bool))
    def region(s, r): x0, y0, x1, y1 = r; o = s.old; return (o[:, 0] >= x0 - .005) & (o[:, 0] <= x1 + .005) & (o[:, 1] >= y0 - .005) & (o[:, 1] <= y1 + .005)
    def weights_of(s, tri):
        """from here on new parts move like the nearest point of these triangles"""
        s.wi = np.unique(s.M["T"][tri]); s.wt = cKDTree(s.V[s.wi])
    def w(s, p):
        _, i = s.wt.query(p); i = s.wi[i]; return {s.M["names"][j]: float(x) for j, x in zip(s.M["J"][i], s.M["W"][i]) if x > .003}
    def put(s, key, X, o, k=1.0, weight=None, scale=None):
        """design key laid down: rows X = its axes, o = its origin"""
        s.lay.append((key, X, np.asarray(o, float), k, weight if weight is not None else s.w(np.asarray(o, float)), scale))
    def raw(s, key, P, N, T, uv01, weight): s.lay.append((key, "raw", P, N, T, uv01, weight))
    def reskin(s, key, tri, vary=.5):
        """these triangles keep their shape and their weights, but take their colour from the small flat patch key"""
        T = s.M["T"][tri]; used, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 3); P = s.V[used]; N = back(s.M["N"][used]); W = [{s.M["names"][j]: float(x) for j, x in zip(s.M["J"][i], s.M["W"][i]) if x > 0} for i in used]; a = np.arctan2(P[:, 0], -P[:, 1]) / np.pi * .5 + .5; q = np.stack([a, (P[:, 2] - P[:, 2].min()) / max(np.ptp(P[:, 2]), 1e-6)], 1) * .92 + .04; s.gone |= tri; s.raw(key, P, N, T, q, W)
    def build(s, dens, big_tris=None, pre=None):
        """packs, paints, joins; pre(im, uv, tri) paints on what stays, after it was moved"""
        keep = np.ones(len(s.z["old"]), bool); keep[:s.n] = ~s.gone; D = s.D
        if getattr(s, 'still', False): s.busy_ = busy([s.z['new'][keep]])       # what stays lies where it lay
        while True:
            size = {k: np.maximum(np.ceil(np.ptp(d.uv, axis=0) * dens * d.big).astype(int), 6) for k, d in D.items()}; R = rearrange(s.z, keep, list(size.values())) if not getattr(s, 'still', False) else (lambda a: None if a is None else (np.zeros((keep.sum(), 2), int), a, None))(pack(s.busy_, list(size.values())))
            if R is not None: break
            dens *= .95
        step, at, moves = R; im = move(s.im, moves) if moves is not None else {k: v.copy() for k, v in s.im.items()}; print("N %s: %.0f pixels a metre for the new parts" % (s.piece, dens)); touched = np.zeros((SIZE, SIZE), bool); U = {}; solid = ~s.z["cloth"][keep]; assert not s.z["cloth"][:s.n].any(); s.M["U_raw"], _ = moved(s.M, s.gone, step[solid]); m = Mesh()
        s.uv_kept = np.stack([s.M["U_raw"][..., 0], 1 - s.M["U_raw"][..., 1]], -1)
        if pre: pre(im)
        for (k, d), (x, y, turn) in zip(D.items(), at):
            w, h = size[k]; q = (d.uv - d.uv.min(0)) / np.ptp(d.uv, axis=0); q = np.stack([1 - q[:, 1], q[:, 0]], -1) * [h, w] if turn else q * [w, h]; U[k] = (np.array([x, y]) + q) / SIZE; bake(im, touched, d.P, d.N, U[k], d.T, d.par, d.surf, d.paint); d.box = (np.array([x, y]), np.array([h, w] if turn else [w, h]), turn)
        for l in s.lay:
            d = D[l[0]]
            if isinstance(l[1], str): _, _, P, N, T, q, W = l; o, wh, turn = d.box; q = np.clip(q, 0, 1); q = np.stack([1 - q[:, 1], q[:, 0]], -1) if turn else q; m.add(P, N, (o + q * wh) / SIZE, T, W); continue
            _, X, o, k, W, sc = l; sc = np.ones(3) if sc is None else np.asarray(sc, float); P = d.P * sc * k; N = unit(d.N / sc); flip = np.linalg.det(X) < 0; T = d.T[:, ::-1] if flip else d.T; W = W if isinstance(W, list) else [W] * len(P); m.add(P @ X + o, N @ X, U[l[0]], T, W)
            if getattr(d, "double", 0): B = T if getattr(d, "backT", None) is None else d.backT[:, ::-1] if flip else d.backT; u, B = np.unique(B, return_inverse=True); m.add(((P - N * d.double) @ X + o)[u], (-N @ X)[u], U[l[0]][u], B.reshape(-1, 3)[:, ::-1], [W[i] for i in u])
        O = m.into(s.M, s.gone); [os.makedirs(os.path.join(s.dir, x), exist_ok=True) for x in ("glb", "tex_src")]; assert len(O["P"]) < 65000, len(O["P"]); write(os.path.join(s.dir, "glb", s.piece + "_rigged.glb"), O, s.J, s.B); save_tex(os.path.join(s.dir, "tex_src", s.piece), im); s.O = O; s.new = m
        print("N %s: points %d -> %d, triangles %d -> %d (%+.0f %%); new box %s %s" % (s.piece, len(s.M["P"]), len(O["P"]), s.n, len(O["T"]), 100 * len(O["T"]) / s.n - 100, np.concatenate(m.P).min(0).round(3), np.concatenate(m.P).max(0).round(3))); return im
    def repaint(s, im, tri, f, mask=None):
        """triangles that stay get a new picture: f(place in space (n, 3), normal, old linear colour) -> dict(col, rough, metal, emit, height in metres)"""
        T = s.M["T"][tri]; uv = s.uv_kept[T].astype(np.float64); who, bc = raster(uv, SIZE); on = who >= 0; near = nd.distance_transform_edt(~on, return_distances=False, return_indices=True); m = nd.binary_dilation(on, iterations=3); y, x = np.nonzero(m); y0, x0 = near[0][y, x], near[1][y, x]; w, b = who[y0, x0], bc[y0, x0][..., None]; p = (s.V[T[w]] * b).sum(1); n = unit((back(s.M["N"])[T[w]] * b).sum(1))
        if mask is not None: k = mask(p, n, im, y, x); y, x, p, n = y[k], x[k], p[k], n[k]
        c = f(p, n, im["base_color"][y, x, :3] ** 2.2)
        g = lambda a: (lambda A: (A.__setitem__((y, x), a), A)[1])(np.zeros((SIZE, SIZE) + np.shape(a)[1:], np.float32)); H, Pm = g(c["height"]), g(p); mm = [np.linalg.norm(np.gradient(Pm, axis=a), axis=-1) for a in (1, 0)]; sel = np.zeros((SIZE, SIZE), bool); sel[y, x] = True; inner = nd.binary_erosion(on & sel, iterations=1); med = max(np.median(mm[0][inner]) if inner.any() else 0, 1e-6); G = [np.where(inner, np.gradient(nd.gaussian_filter(H, .5), axis=a) / np.clip(k, med * .4, med * 3), 0) for a, k in zip((1, 0), mm)]
        N = unit(np.stack([-np.clip(G[0], -1.3, 1.3), -np.clip(G[1], -1.3, 1.3), np.ones_like(H)], -1))[y, x]; im["normal"][y, x, :3] = N * .5 + .5; im["base_color"][y, x, :3] = np.clip(c["col"], 0, 1) ** (1 / 2.2); im["roughness"][y, x] = c["rough"][:, None]; im["metallic"][y, x] = c["metal"][:, None]; im["emissive"][y, x] = c["emit"]


# ---------------------------------------------------------------- scales
def leaf(y, root=.62, full=.46, tip=.72):
    y = np.asarray(y, float); a = root + (1 - root) * sm(y, 0, full); b = np.maximum(1 - np.clip((y - full) / (1 - full), 0, 1) ** 1.9, 0) ** tip; return np.where(y < full, a, b)


class Scale:
    """one scale: x across (-1..1, beyond: its thickness), y from the root (0) to the tip (1). tone: (dark, mid, light) linear"""
    def __init__(s, L, W, tone, seed, dome=.16, keel=.05, lift=.10, thick=.0022, gloss=.32, metal=.12, edge=.0, hidden=.42, tip=.72, glow=None):
        s.L, s.W, s.tone, s.seed, s.dome, s.keel, s.lift, s.thick, s.gloss, s.metal, s.edge, s.hidden, s.tip, s.glow = L, W, tone, seed, dome, keel, lift, thick, gloss, metal, edge, hidden, tip, glow; q = np.random.default_rng(seed); s.off = q.uniform(0, 9, 3); s.nick = [(q.uniform(-.95, .95), q.uniform(.7, .98), q.uniform(.05, .11)) for _ in range(3)]
    def surf(s, q, fine=True):
        x, y = q[..., 0], np.clip(q[..., 1], 0, 1); ax = np.clip(np.abs(x), 0, 1); over = np.maximum(np.abs(x) - 1, 0) / .25; hw = leaf(y, tip=s.tip) * s.W; X = np.sign(x) * ax * hw * (1 - .05 * over); W = s.W
        z = s.lift * s.L * y ** 1.3 + s.dome * W * (1 - ax ** 2.4) * np.sqrt(np.maximum(leaf(y, tip=s.tip), 0)) + s.keel * W * np.maximum(1 - ax / (.30 if fine else .5), 0) ** 1.3 * sm(y, .05, .3) * sm(y, 1.02, .8) - over * s.thick
        if fine:
            p = np.stack([X, y * s.L, 0 * X], -1) + s.off; e = 1 - ax; r = np.maximum(ax, sm(y, .55, 1.0) * .0 + y ** 6); z = z + W * (.007 * np.sin((1 - r) * 19 + 1.2 * noise(p, .02, 1)) * sm(e, .08, .20) * sm(ax, .15, .40) + .022 * (fbm(p, .008, 0, 3) - .5) - .035 * sm(e, .10, .0) * (over == 0))
            for a, b, r_ in s.nick: z = z - .05 * W * bell(np.hypot(x - a, (y - b) * s.L / W), r_)
        return np.stack([X, -y * s.L, z], -1)
    def paint(s, q, p, n):
        x, y = q[..., 0], np.clip(q[..., 1], 0, 1); ax = np.clip(np.abs(x), 0, 1); e = np.minimum(1 - ax, (1 - y) * 2.2); g = p + s.off; big, fine = fbm(g, .016, 0, 3), fbm(g, .0035, 1, 3); D, M_, L_ = s.tone
        k = np.clip(.36 + .42 * sm(y, .30, .95) + .8 * (big - .5) + .35 * (fine - .5), 0, 1); c = mixc(D, M_, sm(k, .0, .60)); c = mixc(c, L_, sm(k, .55, 1.05) * .75); streak = noise(np.stack([x * 9, y * 1.4, 0 * x + s.seed], -1), .55, 2); c = c * (.82 + .36 * streak)[..., None]
        rim = bell(e - .035, .035); groove = bell(e - .15, .05); c = mixc(c, D * .8, .35 * groove); c = mixc(c, L_ * 1.12, .60 * rim * (.6 + .8 * (fine - .2))); keel = bell(x, .075) * sm(y, .15, .4) * sm(y, 1.0, .85); c = mixc(c, L_, .42 * keel); ao = .22 + .78 * sm(y, s.hidden - .28, s.hidden + .12); c = c * ao[..., None]; c = np.where((np.abs(x) > 1.001)[..., None], D * .8, c)
        r = np.clip(s.gloss + .30 * (fine - .5) + .22 * groove - .08 * keel + .15 * (1 - ao), .12, .9); em = np.zeros(p.shape)
        if s.glow is not None: em = (bell(y - s.glow[0], s.glow[1]) * sm(1 - ax, 0, .3))[..., None] * s.glow[2]
        return dict(col=c, rough=r, metal=s.metal * np.ones_like(x) * ao, emit=em)
    def design(s, cols, rows, big=1.0):
        A, B = np.meshgrid(rows, cols, indexing="ij"); par = np.stack([B, A], -1); P = s.surf(par, False); uv = np.stack([B * s.W, -A * s.L], -1); return Design(P, uv, sheet(len(rows), len(cols)), par, s.surf, s.paint, big, Z_)
FINE_ROWS = np.array([0, .30, .62, .86, 1.]); C3 = np.array([-1, 0, 1.]); C5 = np.array([-1.25, -1, 0, 1, 1.25]); C7 = np.array([-1.25, -1, -.5, 0, .5, 1, 1.25])


def lattice(q0, q1, size, seed=0):
    """scales as a picture only: q0 across, q1 down (metres), size = width -> dict(e = 0 middle .. 1 edge, h height 0..1, id noise 0..1, dx, dy) of the uppermost scale at every point"""
    X, Y = q0 / size, q1 / (size * .62); best = np.zeros(X.shape, bool); E, H, I, DX, DY = (np.zeros(X.shape) for _ in range(5)); tone = np.random.default_rng(seed).random(4096)
    for up in (0, -1, -2):                                           # q1 grows downwards: the row above lies over the one below
        row = np.floor(Y) + up + 1; ox = np.mod(row, 2) * .5; c = np.floor(X - ox) + .5 + ox; dx = (X - c) / .54; dy = (Y - (row - 1)) / 1.75; hw = leaf(dy, .7); e = np.abs(dx) / np.maximum(hw, 1e-3); hit = (dy >= 0) & (dy <= 1) & (e < 1) & ~best; best |= hit; ed = np.maximum(e, dy ** 5)
        E = np.where(hit, ed, E); H = np.where(hit, .30 + .70 * dy, H); I = np.where(hit, tone[(np.abs(row * 131 + np.floor(X - ox) * 17) % 4096).astype(int)], I); DX = np.where(hit, dx, DX); DY = np.where(hit, dy, DY)
    return dict(e=np.where(best, E, 1), h=np.where(best, H * (1 - .5 * E ** 4), 0), id=I, dx=DX, dy=DY)


def cloak_room(s):
    """-> f(points, Blender frame): metres to the resting cloak from inside (nan beside it, below 0 beyond it)"""
    import json
    from scipy.interpolate import LinearNDInterpolator
    R = np.array([[-q["x"], q["y"], q["z"]] for q in json.load(open(os.path.join(S, s, "cloak", "cloth.json")))["meshes"][0]["renderPositions"]]); f = LinearNDInterpolator(R[:, :2], R[:, 2]); sg = np.sign(R[:, 2].mean())
    def room(p): q = game(np.asarray(p, float)); return np.where(q[..., 2] * sg > 0, (f(q[..., :2]) - q[..., 2]) * sg, 9.)
    return room
