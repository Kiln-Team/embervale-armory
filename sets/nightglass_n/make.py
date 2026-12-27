"""python nightglass_n/make.py : the volcanic glass on the Nightglass chest anew (no Blender). Every old slab comes out of the finished chest (nightglass_f). In come a keel from the emblem down to the belt with long blades that
fan out of it like the folded wings of a crow, not the same left and right, a smaller fan on the back, and blades (three designs) where the shoulders, the neck and the hips had theirs, the left still like a broken wing. Plates and blades are struck like flint: scars run inwards from
the edge, big ones first, then a row of small ones; between two scars a sharp ridge, in them the ripples of the blow. The light stands in the seams between the plates only. -> glb/chest_rigged.glb, tex_src/chest"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "glacierheart_n")); os.environ.setdefault("NUMBA_NUM_THREADS", "4")
from swap import *  # noqa
from numba import prange
from scipy.spatial import cKDTree
SRC = os.path.join(ME, "src"); TAU = 2 * np.pi; lin = lambda *c: np.array(c, float) ** 2.2; LIGHT = np.array([.72, .14, 1.75]); VIOLET = lin(.50, .30, .82)
BLACK, GLASS, SMOKE, EDGE = lin(.115, .10, .15), lin(.24, .20, .33), lin(.42, .36, .54), lin(.66, .60, .78)


@njit(cache=True, parallel=True)
def _edge(p, C, cum, L):
    n = len(p); D, X = np.empty(n), np.empty(n)
    for k in prange(n):
        b, x = 9., 0.
        for i in range(len(C)):
            j = (i + 1) % len(C); ex, ey = C[j, 0] - C[i, 0], C[j, 1] - C[i, 1]; t = ((p[k, 0] - C[i, 0]) * ex + (p[k, 1] - C[i, 1]) * ey) / (ex * ex + ey * ey); t = min(max(t, 0.), 1.); q = np.hypot(p[k, 0] - C[i, 0] - t * ex, p[k, 1] - C[i, 1] - t * ey)
            if q < b: b = q; x = cum[i] + t * L[i]
        D[k], X[k] = b, x
    return D, X


@njit(cache=True, parallel=True)
def _scars(d, x, S_, per):
    n = len(d); A, B_, R_, I_ = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    for k in prange(n):
        a = b = rp = 0.; who = -1
        for j in range(len(S_)):
            x0, half, ln, dp, tilt = S_[j]; v = d[k] / ln
            if v >= 1: continue
            u0 = np.mod(x[k] - x0 + tilt * d[k] + per / 2, per) - per / 2; u = u0 / (half * (1 + .5 * v))
            if abs(u) >= 1: continue
            t = dp * (1 - u * u) * (1 - v ** 2.2) * (.55 + .45 * min(1., v * 5))
            if t > a: b = a; a = t; who = j; rp = np.sin(np.hypot(u * half, d[k]) / .0024 * (1 - .25 * v)) * np.exp(-1.2 * v) * (t > dp * .06)
            elif t > b: b = t
        A[k], B_[k], R_[k], I_[k] = a, b, rp, who
    return A, B_, R_, I_


class Knapped:
    """a flat piece in its own plane (metres): corners -> outline, height over the plane, scars"""
    def __init__(s, C, thick, bevel, seed, cols=30, big=.030, close=True, pw=2.0):
        s.C = np.array(C, float); s.T, s.B, s.seed, s.pw = thick, bevel, seed, pw; q = np.random.default_rng(seed); A, E = s.C, np.roll(s.C, -1, 0); L = np.linalg.norm(E - A, axis=1); s.L = L; s.cum = np.r_[0, np.cumsum(L)]; s.per = s.cum[-1]; s.mid = s.C.mean(0) if close is True else np.array(close)
        area = .5 * np.sum(A[:, 0] * E[:, 1] - A[:, 1] * E[:, 0]); s.sg = np.sign(area); s.scars = []
        for step, ln, dp, jl in ((big * 1.40, big * 2.0, .0046, .35), (big * .66, big * .80, .0021, .4), (big * .23, big * .24, .0008, .35)):
            n = max(3, int(round(s.per / step))); x = (np.arange(n) + q.uniform(-.28, .28, n)) * s.per / n; s.scars.append([(x[i], s.per / n * q.uniform(.55, .85), ln * q.uniform(1 - jl, 1 + jl), dp * min(1, thick / .010) * q.uniform(.7, 1.25), q.uniform(-.5, .5)) for i in range(n)])
        k = np.concatenate([s.cum[i] + L[i] * np.linspace(0, 1, max(2, int(round(cols * L[i] / s.per)) + 1))[:-1] for i in range(len(L))]); s.out = np.r_[k, s.per]
    def at(s, x): x = np.mod(x, s.per); i = np.clip(np.searchsorted(s.cum, x, side="right") - 1, 0, len(s.C) - 1); k = ((x - s.cum[i]) / s.L[i])[..., None]; return s.C[i] * (1 - k) + np.roll(s.C, -1, 0)[i] * k
    def edge(s, p):
        """metres to the outline, and where along it"""
        q = p.reshape(-1, 2).astype(np.float64); d, x = _edge(q, s.C, s.cum, s.L); return d.reshape(p.shape[:-1]), x.reshape(p.shape[:-1])
    def height(s, p, level=3):
        """-> height, ripples' depth 0..1, how near a ridge between two scars"""
        d, x = s.edge(p); w = p + .0035 * np.stack([noise(np.concatenate([p, 0 * p[..., :1]], -1), .02, g) - .5 for g in (0, 1)], -1); d_, x_ = s.edge(w) if level > 1 else (d, x); h = s.T * (1 - (1 - np.minimum(d / s.B, 1)) ** s.pw); rip = np.zeros_like(h); ridge = np.zeros_like(h); s.tone = np.zeros_like(h)
        for sc in s.scars[:level]:
            a, b, rp, who = (v.reshape(h.shape) for v in _scars(d_.ravel().astype(np.float64), x_.ravel().astype(np.float64), np.array(sc), s.per))
            s.tone = np.where(a > .12 * sc[0][3], np.modf(np.abs(np.sin(who * 12.9898 + sc[0][0] * 78.2)) * 437.5)[0] - .5, s.tone); h = h - a; rip = np.where(np.abs(rp) > np.abs(rip), rp, rip); ridge = np.maximum(ridge, np.exp(-((a - b) / (.045 * sc[0][3])) ** 2) * (a > .10 * sc[0][3]))
        return np.maximum(h, -.0012), rip, ridge, d
    def rings(s, back): return [1., .90, .60, 0.] if not back else [1., .82, .45, 0.]


def glass_paint(K, violet=0.):
    def f(q, p2, h, rip, ridge, d, n, flat):
        p = np.concatenate([p2, 0 * p2[..., :1] + K.seed * .37], -1); big, mid, fine = fbm(p, .075, 0, 3), fbm(p, .018, 1, 3), noise(p, .0016, 2); thin = np.exp(-d / .0034); sky = np.clip(n @ unit(np.array([.35, -.30, .88])), 0, 1) ** 2; k = np.clip(.10 + .7 * (big - .42) + .10 * rip + .55 * K.tone + .75 * sky, 0, 1)[..., None]; c = BLACK * (1 - k) + GLASS * k; fl = sm(np.abs(fbm(p, .05, 3, 3) - .5), .020, .0) * sm(noise(p, .07, 1), .5, .7); c = c * (1 - .25 * fl[..., None]) + SMOKE * .25 * fl[..., None]      # flow bands in the glass
        k = np.clip(.34 * ridge * sm(mid, .40, .62), 0, .6)[..., None]; c = c * (1 - k) + SMOKE * k; k = np.clip(thin * (.55 + .5 * mid), 0, .85)[..., None]; c = c * (1 - k) + SMOKE * k; k = np.clip(np.exp(-d / .0010) * .80 * sm(mid, .30, .5), 0, 1)[..., None]; c = c * (1 - k) + EDGE * k
        k = np.clip(violet * np.exp(-d / .0021) * (.45 + 1.1 * (mid - .2)), 0, .92)[..., None]; c = c * (1 - k) + VIOLET * k; return dict(col=c, rough=np.clip(.19 + .10 * (mid - .5) + .10 * ridge + .12 * thin + .05 * (fine - .5), .16, .6), metal=0 * d, emit=(violet * np.exp(-d / .0016) * .050 * sm(mid, .35, .6))[..., None] * LIGHT)
    return f


def piece_mesh(K, back):
    r = np.array(K.rings(back)); O_ = K.at(K.out); O_ = K.mid + (O_ - K.mid) * (1 - np.random.default_rng(K.seed).choice([0, .012, .035, .06], len(O_)))[:, None]; O_[-1] = O_[0]; p = K.mid + (O_[None] - K.mid) * r[:, None, None]; T = sheet(*p.shape[:2]); q_ = p.reshape(-1, 2)[T]; T = T[np.abs((q_[:, 1, 0] - q_[:, 0, 0]) * (q_[:, 2, 1] - q_[:, 0, 1]) - (q_[:, 1, 1] - q_[:, 0, 1]) * (q_[:, 2, 0] - q_[:, 0, 0])) > 1e-12]; return p.reshape(-1, 2), T, p.shape[:2]


# ---------------------------------------------------------------- the breast: blades laid over the body. +x = the edge that lies uppermost (the lower one), y from the root to the tip
WING = {"sickle": ([(-.022, 0), (-.034, .040), (-.036, .092), (-.029, .150), (-.010, .206), (.004, .226), (.011, .206), (.026, .168), (.024, .158), (.036, .108), (.035, .050), (.022, 0)], .0082, .028, 171, .030),
        "quill": ([(-.018, 0), (-.030, .030), (-.032, .080), (-.022, .128), (-.004, .170), (.010, .148), (.009, .139), (.026, .100), (.031, .052), (.020, 0)], .0074, .025, 182, .027), "keel": ([(-.016, 0), (-.027, .040), (-.029, .085), (-.019, .150), (-.003, .216), (.003, .216), (.021, .142), (.028, .076), (.024, .034), (.015, 0)], .0250, .029, 193, .028)}
# root across and up, tip across and up, design, width, layer (0 lies on the leather)
LEFT = [((.092, 1.372), (.212, 1.226), "quill", 1.25, 0), ((.074, 1.300), (.172, 1.142), "quill", 1.2, 0), ((.100, 1.440), (.216, 1.320), "quill", 1.2, 0),
        ((.036, 1.296), (.074, 1.132), "quill", 1.15, 1), ((.036, 1.350), (.140, 1.136), "sickle", 1.12, 1.35), ((.036, 1.392), (.196, 1.186), "sickle", 1.16, 1.7), ((.036, 1.432), (.216, 1.278), "sickle", 1.16, 2.05), ((.048, 1.466), (.208, 1.378), "quill", 1.15, 2.4)]
RIGHT_ = [((.084, 1.358), (.200, 1.206), "quill", 1.25, 0), ((.100, 1.432), (.214, 1.336), "quill", 1.2, 0), ((.064, 1.272), (.120, 1.136), "quill", 1.15, 0),
          ((.036, 1.318), (.100, 1.150), "quill", 1.2, 1), ((.036, 1.372), (.160, 1.166), "sickle", 1.2, 1.5), ((.036, 1.422), (.212, 1.250), "sickle", 1.24, 1.95), ((.046, 1.464), (.194, 1.360), "quill", 1.25, 2.4)]
LEAF = lambda L, w, q=0: [(-.30 * w, 0), (-.40 * w, .13 * L), (-.50 * w, .30 * L), (-.44 * w, .50 * L), (-.27 * w, .74 * L), (-.02 * w + q, L), (.02 * w + q, L), (.31 * w, .70 * L), (.47 * w, .46 * L), (.49 * w, .27 * L), (.38 * w, .11 * L), (.30 * w, 0)]
BLADES = {"long": (LEAF(.50, .150, .010), .0290, .072, 21, .036), "broad": (LEAF(.30, .128, -.008), .0240, .062, 32, .032), "short": (LEAF(.19, .084, .005), .0160, .041, 43, .024)}


def envelope(C, keep):
    """how far the leather and its straps reach from the body's middle line, by direction and height, smoothed -> r(angle, z)"""
    P = C[keep]; w = np.random.default_rng(1).dirichlet((1, 1, 1), (len(P), 24)); p = np.concatenate([(P[:, None] * w[..., None]).sum(2).reshape(-1, 3), P.reshape(-1, 3)]); p = p[np.abs(p[:, 0]) < .215]; th = np.arctan2(p[:, 0], -(p[:, 1] - .024)); r = np.hypot(p[:, 0], p[:, 1] - .024); G = np.zeros((144, 50)); i, j = ((th + np.pi) / TAU * 144).astype(int) % 144, np.round((p[:, 2] - 1.05) / .01).astype(int); m = (j >= 0) & (j < 50); np.maximum.at(G, (i[m], j[m]), r[m])
    near = nd.distance_transform_edt(np.tile(G, (3, 1)) == 0, return_distances=False, return_indices=True)[:, 144:288]; G = np.tile(G, (3, 1))[near[0], near[1]]; G = nd.maximum_filter(G, (11, 5), mode=("wrap", "nearest")); G = nd.gaussian_filter(G, (3.0, 2.2), mode=("wrap", "nearest"))
    def r(a, zz): a, zz = np.broadcast_arrays(np.asarray(a, float), np.asarray(zz, float)); return nd.map_coordinates(G, [((a.ravel() + np.pi) / TAU * 144 - .5) % 144, (zz.ravel() - 1.05) / .01], order=1, mode="grid-wrap").reshape(a.shape)
    return r


if __name__ == "__main__":
    M, J, B = read(os.path.join(SRC, "glb", "chest_rigged.glb")); z = np.load(os.path.join(SRC, "work", "chest_fine.npz")); p = parts(M["P"], M["T"]); C = back(M["P"][M["T"]]); o = z["old"].mean(1)[:len(p)]; kind = lambda x0, y0, x1, y1: (o[:, 0] > x0 - .01) & (o[:, 0] < x1 + .01) & (o[:, 1] > y0 - .01) & (o[:, 1] < y1 + .01)
    gone = kind(0, .02, .44, .60); print("N out", gone.sum(), "triangles"); body = np.zeros(len(p), bool)
    for i in np.unique(p[kind(.76, .82, 1, 1)]):                     # the straps' studs that would come through the plates
        w = p == i; q = C[w].reshape(-1, 3)
        if w.sum() <= 24 and q[:, 2].min() > 1.14 and np.abs(q[:, 0]).max() < .21: gone |= w
    for i in np.unique(p[kind(.76, .24, 1, .42) | kind(.76, .44, 1, .62)]):
        w = p == i; q = C[w].reshape(-1, 3)
        if np.abs(q[:, 0]).max() < .27 and q[:, 2].min() > 1.08 and q[:, 2].max() < 1.50: body |= w
    env = envelope(C, body); used = np.unique(M["T"][~gone]); Pk = back(M["P"][used]); tree = cKDTree(Pk); R0 = .165; stay = np.ones(len(z["old"]), bool); stay[:len(gone)] = ~gone
    def skin_w(x, k=6):                                              # the shares of what lies nearest
        _, i = tree.query(x, k=k); r = []
        for row in np.atleast_2d(i):
            a = {}
            for v in used[row]:
                for j, w_ in zip(M["J"][v], M["W"][v]):
                    if w_ > 0: a[M["names"][j]] = a.get(M["names"][j], 0) + float(w_)
            r.append(a)
        return r
    def on_front(p2, h, side, off=.009):                             # side 1 front, -1 back; p2 across and up
        a = p2[..., 0] / R0; a = a if side > 0 else np.pi - a; r = env(a, p2[..., 1]) + off + h; return np.stack([np.sin(a) * r, .024 - np.cos(a) * r, p2[..., 1]], -1)
    KB = {k: Knapped(*v[:4], cols=13, big=v[4], close=(0, sum(c[1] for c in v[0]) / 12)) for k, v in BLADES.items()}; KB |= {k: Knapped(*v[:4], cols=22 if k == "sickle" else 18, big=v[4], close=(0, sum(c[1] for c in v[0]) / len(v[0])), pw=1.1 if k == "keel" else 1.3) for k, v in WING.items()}
    def on_body(q, spec, tall=1.0):
        """a design's points -> across and up; how much it grew; the shingle's tilt"""
        (x0, y0), (x1, y1), k, wd, _ = spec; a, b = np.array([x0, y0]), np.array([x1, y1]); LL = KB[k].C[:, 1].max(); d = b - a; g = np.linalg.norm(d) / LL; d = unit(d); n = np.array([d[1], -d[0]]); n = n * (-1 if n[1] > 0 else 1); return a + d * (q[..., 1:] * g) + n * (q[..., :1] * wd), g
    KEEL = ((0, 1.388), (.002, 1.172), "keel", 1.22, 0)
    jobs = []                                                        # name, 2D points, triangles, shape, surf, paint, density
    for k, K in KB.items(): q, T, shp = piece_mesh(K, True); jobs.append((k, q, T, shp, K, 1.0))
    ux, uz = np.meshgrid(np.linspace(0, .009, 4), np.linspace(0, .150, 16), indexing='ij'); under = np.stack([ux, uz], -1)      # a strip of light that leaks out from under a blade's edge
    d = 1700.; old = load_tex(os.path.join(SRC, "tex_src", "chest"))
    while True:
        size = [np.ceil(np.ptp(j[1], axis=0) * d * j[5]).astype(int) + 1 for j in jobs] + [np.ceil(np.array([.009, .150]) * d * .9).astype(int)]; Q = rearrange(z, stay, size)
        if Q is not None: break
        d *= .94; print("N tries %.0f" % d, flush=True)
    step, at, moves = Q; im = move(old, moves); m = Mesh(); touched = np.zeros((SIZE, SIZE), bool); print("N %.2f mm a pixel" % (1000 / d)); place = {}
    def uv_of(q, lo, span, k): (x, y, turn), (w, h) = at[k], size[k]; q = (q - lo) / span; q = np.stack([1 - q[..., 1], q[..., 0]], -1) * [h, w] if turn else q * [w, h]; return (np.array([x, y]) + q) / SIZE
    flip = np.array([-1, 1, 1])
    def lay(P, U, T, W=None):                                        # looks away from its own middle
        N = smooth_normals(P, T); return N
    for k, (name, q, T, shp, K, _) in enumerate(jobs):
        lo, span = q.min(0), np.ptp(q, axis=0); U = uv_of(q, lo, span, k); front = False; h = K.height(q, 2)[0]; h = np.maximum(h, 0); P3 = on_front(q, h, 1) if front else np.stack([q[:, 0], -h, q[:, 1]], -1); N = smooth_normals(P3, T); want = np.stack([np.sin(q[:, 0] / R0), -np.cos(q[:, 0] / R0), 0 * h], -1) if front else np.array([[0, -1., 0]])
        if (N * want).sum() < 0: T = T[:, ::-1]; N = -N
        cache = {}
        def surf(p2, K=K, front=front): h = K.height(p2)[0]; return on_front(p2, h, 1) if front else np.stack([p2[..., 0], -h, p2[..., 1]], -1)
        def paint(p2, p3, n, K=K, front=front, name=name):
            h, rip, ridge, d_ = K.height(p2); fl = np.clip(d_ / K.B, 0, 1); c = glass_paint(K, 1. if name in WING else .30)(p2, p2, h, rip, ridge, d_, n, fl); c["bump"] = .00016 * rip; return c
        bake(im, touched, P3, N, U, T, q, surf, paint); place[name] = (q, h, U, T, shp, K)
    lo, span = np.zeros(2), np.array([.009, .150]); q = under.reshape(-1, 2); U = uv_of(q, lo, span, len(jobs)); T = sheet(4, 16); f = lambda p2: np.stack([p2[..., 0], 0 * p2[..., 0], p2[..., 1]], -1); P3 = f(q); N = smooth_normals(P3, T)
    def under_paint(p2, p3, n): g, big = fbm(p3, .005, 1, 2), fbm(p3, .040, 0, 3); e = np.exp(-(np.maximum(p2[..., 0] - .0022, 0) / .0022) ** 2) * np.sin(np.pi * np.clip(p2[..., 1] / .150, 0, 1)) ** .7 * (.15 + sm(big, .36, .58)) * (.55 + .8 * g); return dict(col=BLACK * (.6 + .8 * g)[..., None], rough=.6 + .2 * (g - .5), metal=0 * e, emit=(e * 1.15)[..., None] * LIGHT)
    bake(im, touched, P3, N, U, T, q, f, under_paint); STRIP = (q, U, T)
    gx, gz = np.meshgrid(np.arange(-.24, .24, .002), np.arange(1.10, 1.50, .002), indexing="ij"); pile = {}
    def feather(spec, right, side, light=()):
        """one stiff blade on the breast (side 1) or the back (-1): it rests on the ones below it like a slate, flat, so that none comes through another"""
        q, h, U, T, shp, K = place[spec[2]]; keel = spec[2] == "keel"; p2, g = on_body(q, spec); L = q[:, 1].max(); fl = np.array([-1, 1.]) if right else np.array([1, 1.]); p2 = p2 * fl; nn = shp[1]; H = pile.setdefault(side, np.full(gx.shape, .0045)); look = lambda p_, G: nd.map_coordinates(G, [(p_[..., 0] + .24) / .002, (p_[..., 1] - 1.10) / .002], order=1, mode="nearest")
        a, b = np.array(spec[0]), np.array(spec[1]); d = unit(b - a); n = np.array([d[1], -d[0]]); n = n * (-1 if n[1] > 0 else 1); gp = np.stack([gx * fl[0], gz], -1) - a; Q2 = np.stack([gp @ n / spec[3], gp @ d / g], -1); C2 = K.C; ins = np.zeros(gx.shape, bool)
        for (x0, y0), (x1, y1) in zip(C2, np.roll(C2, -1, 0)): ins ^= ((y0 > Q2[..., 1]) != (y1 > Q2[..., 1])) & (Q2[..., 0] < (x1 - x0) * (Q2[..., 1] - y0) / (y1 - y0 + 1e-12) + x0)
        far = ins & (Q2[..., 1] > (.30 if not keel else .12) * L); X = np.stack([np.ones(far.sum()), Q2[far][:, 0] / .03, Q2[far][:, 1] / L], 1); y = H[far]; c = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(60): e = y - X @ c; w = np.where(e > 0, 1., .02); c = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]      # the plane that lies on the highest places
        c[0] += (y - X @ c).max() - .0005; base = lambda q_: np.maximum(c[0] + c[1] * q_[..., 0] / .03 + c[2] * q_[..., 1] / L, .0040) + (0 if keel else .0032) * np.clip(q_[..., 0] / .034 * .5 + .5, 0, 1); lift = base(q); H0 = H.copy(); H[ins] = np.maximum(H, base(Q2) + K.height(Q2, 1)[0])[ins]; low = np.maximum(np.minimum(lift[:nn] - .002, look(p2[:nn], nd.minimum_filter(H, 5)) - .003), lift[:nn] - .016)
        P = on_front(p2, h + lift, side, .0); rim = on_front(p2[:nn], low, side, .0); e = np.arange(nn); a_, b_ = e[:-1], e[1:]; Ps = np.concatenate([P[:nn], rim]); Ts = np.concatenate([np.stack([a_, b_, b_ + nn], 1), np.stack([a_, b_ + nn, a_ + nn], 1)]); axis = np.array([0, .024, 0]); out = P - axis; out[:, 2] = 0; W = skin_w(P); N = smooth_normals(P, T); F = T
        if (N * out).sum() < 0: F = T[:, ::-1]; N = -N
        m.add(P, N, U, F, W); N = smooth_normals(Ps, Ts); c = P.mean(0)
        if (N * (Ps - c)).sum() < 0: Ts = Ts[:, ::-1]; N = -N
        m.add(Ps, N, np.concatenate([U[:nn], U[:nn] * .92 + U[nn:2 * nn] * .08]), Ts, W[:nn] * 2)
        for sg in light:                                             # along one edge, on whatever lies under the blade
            qs, Us, Ts = STRIP; v = .24 + .52 * qs[:, 1] / .150; C2 = K.C[K.C[:, 0] * sg > .004]; C2 = C2[np.argsort(C2[:, 1])]; e0 = np.interp(v * L, C2[:, 1], C2[:, 0] * sg) * sg; ps = on_body(np.stack([e0 + sg * ((qs[:, 0] - .0035) * (.12 + .88 * np.sin(np.pi * qs[:, 1] / .150) ** .6) - .0012) / spec[3], v * L], -1), spec)[0] * fl; low = look(ps, nd.gaussian_filter(nd.maximum_filter(H0, 3), 1.2)) + .0011; Pt = on_front(ps, low, side, .0); Ns = smooth_normals(Pt, Ts); o_ = Pt - axis; o_[:, 2] = 0
            if (Ns * o_).sum() < 0: Ts = Ts[:, ::-1]; Ns = -Ns
            m.add(Pt, Ns, Us, Ts, skin_w(Pt))
    for i, sp in enumerate(LEFT): feather(sp, False, 1, (1,) if i == 6 else ())
    for i, sp in enumerate(RIGHT_): feather(sp, True, 1, (1,) if i == 4 else ())
    for sp in LEFT[4:]: feather(sp, True, -1)
    for sp in RIGHT_[3:]: feather(sp, False, -1)
    feather(KEEL, False, 1, (1, -1)); feather(KEEL, False, -1); print('N highest on the breast %.3f, on the back %.3f' % (pile[1].max(), pile[-1].max()))


    def blade(name, b, d_, n, L=None, wide=1.0, curl=0.0, mir=False, w=None):
        """b root, d_ where it points, n where its face looks; both faces are the same picture"""
        q, h, U, T, shp, K = place[name]; d_ = unit(np.array(d_, float)); n = np.array(n, float); n = unit(n - d_ * (n @ d_)); x = np.cross(d_, n) * (-1 if mir else 1); LL = q[:, 1].max(); g = (L or LL) / LL; v = q[:, 1] / LL; e = g * (.55 + .45 * wide)
        w = w or skin_w((np.array(b) + d_ * .02)[None], 12)[0]
        for s_ in (1, -1):
            P = np.array(b) + d_ * (q[:, 1:] * g) + x * (q[:, :1] * g * wide) + n * ((s_ * h * e + curl * v ** 2 * g * LL)[:, None]); F = T; f_ = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
            if (f_ @ n).sum() * s_ < 0: F = F[:, ::-1]
            m.add(P, smooth_normals(P, F), U, F, w)
    sh = lambda sd, v: np.array(v) * [sd, 1, 1]
    for sd in (1, -1):                                               # the shoulders: the left one like a broken wing, the right one short
        if sd > 0: W_ = ((.030, -.10, .555, .62, "long", 1.0, .06), (.062, -.60, .420, .50, "long", 1.0, .05), (.080, .42, .355, .34, "broad", .95, .04), (.120, -.20, .320, .10, "broad", .9, .03), (.020, -1.12, .280, .55, "broad", .9, .03))
        else: W_ = ((.060, 0, .230, .14, "broad", 1.0, .02), (.075, -.72, .190, .10, "short", 1.15, .02), (.075, .72, .185, .10, "short", 1.15, .02))
        for i, (t, a, L, u, k, wd, cu) in enumerate(W_): b = on_sh(np.array(t), np.array(a), .124); d_ = unit(out_sh(a, .30) + np.array([0, 0, 1.]) * u); n = unit(np.array([0, -1., 0]) * (1 if a > -.9 else -1) + out_sh(a) * .35 + D1 * (.35 if i % 2 else -.15)); blade(k, sh(sd, b), sh(sd, d_), sh(sd, n), L, wd, cu, mir=sd < 0)
        for i in range(3): a = -.80 + .80 * i; blade("short", sh(sd, on_sh(np.array(.112), np.array(a), .134)), sh(sd, unit(D1 + out_sh(a) * .30)), sh(sd, out_sh(a)), .200, 1.25, .03, mir=sd < 0)
    for i in range(7): a = np.pi + (i - 3) * .52; u_ = abs(i - 3) / 3; nn = np.array([np.sin(a), -np.cos(a), 0]); b = np.array([0, .024, 1.486]) + nn * (env(a, 1.468) - .018); blade("short", b - [0, 0, .012], np.array([0, 0, 1.]) + nn * .66, nn, .225 - .090 * u_, .95, .05, mir=i > 3)      # the collar
    ang, hz = np.arctan2(Pk[:, 0], -(Pk[:, 1] - .024)), np.hypot(Pk[:, 0], Pk[:, 1] - .024)
    def hip(a, zz): w = (np.abs(ang - a) < .16) & (np.abs(Pk[:, 2] - zz) < .035) & (np.abs(Pk[:, 0]) < .30); return np.percentile(hz[w], 88)
    for sd in (1, -1):
        for a, zz, L, k, wd in ((1.18, 1.035, .285, "broad", .80), (1.95, 1.040, .285, "broad", .80), (1.56, 1.062, .235, "short", 1.2)): nn = np.array([np.sin(sd * a), -np.cos(sd * a), 0]); r = max(hip(sd * a, zz), hip(-sd * a, zz)) + .008; r2 = max(hip(sd * a, zz - .13), hip(-sd * a, zz - .13)) + .012 + .02 * (a == 1.56); b = np.array([0, .024, zz]) + nn * r; blade(k, b, np.array([0, 0, -.13]) + nn * (r2 - r), nn, L, wd, .0, mir=sd < 0)
    # the emblem's own star: three pairs of small blades and the ridge below it
    c = np.array([0, -.166, 1.405]); fr = -env(0., 1.405) + .024
    for g, L in ((90, .085), (38, .085), (142, .085), (212, .078), (328, .078)): r_ = np.radians(g); q = np.array([np.cos(r_), 0, np.sin(r_)]); blade("short", np.array([0, fr - .012, 1.405]) + q * .020, q + [0, -.16, 0], [0, -1., 0], L, .62, .0, mir=np.cos(r_) < -.01)
    blade("short", np.array([0, fr - .012, 1.390]), [0, -.05, -1.], [0, -1., 0], .110, .60, .02); solid = ~z["cloth"][stay]
    M["U_raw"], M["T"] = moved(M, gone, step[solid]); O_ = m.into(M, gone); os.makedirs(os.path.join(ME, "glb"), exist_ok=True); write(os.path.join(ME, "glb", "chest_rigged.glb"), O_, J, B); save_tex(os.path.join(ME, "tex_src", "chest"), im); q = np.concatenate(m.P)
    print("N points %d -> %d, triangles %d -> %d; box of the new parts %s %s; front of the leather %.3f" % (len(M["P"]), len(O_["P"]), len(M["T"]), len(O_["T"]), q.min(0).round(3), q.max(0).round(3), fr))
