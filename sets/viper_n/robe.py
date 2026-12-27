"""Round N, third lot: what the robes of sunlily_n, aurora_n, moonjelly_n (and eclipse_n's plates) share, on top of kit.py and Stargazer's robe (lapis_n/make.py)."""
import importlib.util, os, sys
ME_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(ME_, "..", x)) for x in ("kit3",)]; sys.path.insert(0, ME_)
from kit import *  # noqa
import places
_s = importlib.util.spec_from_file_location("stargazer", os.path.join(ME_, "..", "lapis_n", "make.py")); LAP = importlib.util.module_from_spec(_s); _s.loader.exec_module(LAP)
A3, soft, Body, Panel, Sash, cloth, stitch, swap_axes, ztop, BOT = LAP.A3, LAP.soft, LAP.Body, LAP.Panel, LAP.Sash, LAP.cloth, LAP.stitch, LAP.swap_axes, LAP.ztop, LAP.BOT
class Body(Body):
    """the same outside, without the small creases the old body leaves in it"""
    def __init__(s, p, tri): super().__init__(p, tri); TH, Z = np.meshgrid(s.th, s.z); R = s.r(TH, Z); Q = np.pad(R, ((8, 8), (24, 24)), "edge"); Q[:, :24] = Q[:, 120:144]; Q[:, -24:] = Q[:, 24:48]; R = nd.gaussian_filter(nd.median_filter(Q, (7, 5)), (3., 2.6))[8:-8, 24:-24]; s.R = nd.spline_filter(np.pad(R, ((0, 0), (12, 12)), "wrap"), order=3)
EYE, ZERO = np.eye(3), np.zeros(3)


def metal(g, tones, seed=0., rough=.26, wear=.5, fleck=.0022):
    """worked metal, calm: tones (dark, mid, light)"""
    b, f, s_ = fbm(g + seed, .030, 0, 3), fbm(g + seed, fleck, 1, 3), noise(g * [1, 9, 1] + seed, .006, 2); c = mixc(tones[1], tones[2], np.clip(.20 + 1.2 * (b - .45), 0, .8)) * (.88 + .20 * f)[..., None]; c = mixc(c, tones[0], wear * sm(b, .52, .28)); return c, np.clip(rough + .16 * (f - .5) + .10 * (s_ - .5) + .14 * sm(b, .5, .3), .10, .85)


def folds(seed, many=1.):
    """few, long, soft folds: gathered at the shoulder, some held by the sash, long ones under the arm and behind"""
    r = np.random.default_rng(seed); F = []
    for c in np.arange(.056, .27, .036 / many): F.append((c + r.uniform(-.006, .006), c * .8 + r.uniform(.03, .08), r.uniform(-.014, .004), r.uniform(.010, .016), r.uniform(.55, 1.), 0, r.uniform(.45, .95)))
    for c in np.arange(.070, .17, .050 / many): F.append((c * .8 + r.uniform(.03, .05), c + r.uniform(-.008, .008), r.uniform(-.02, 0), r.uniform(.010, .015), r.uniform(.5, .85), 1, r.uniform(.35, .7)))
    for c in np.arange(.33, .62, .044): F.append((c, c + r.uniform(-.01, .01), 0, r.uniform(.012, .018), r.uniform(.6, 1.), 2, 1))
    return LAP.Folds(F)


class Half(Panel):
    """one half of a robe: S = dict(col, band, lap = width of the lapel, bord(along, across, width) -> gold 0..1, thread, line, silk, edge = degrees from the sash up to the shoulder, top)"""
    def __init__(s, B, sd, off, seed, **S): s.B, s.sd, s.off, s.seed, s.S = B, sd, off, seed, S; s.F = folds(seed, S.get('many', 1.))
    def edge(s, t): e = np.radians(s.S.get("edge", [-34, -27, -20, -12.5, -4, 6, 17, 27, 35])); return np.interp(t, np.linspace(0, 1, len(e)), e)
    def surf(s, q, fine=True):
        l = s.S["lap"]; th, z, d = s.place(q); t = np.clip(q[..., 1], 0, 1); lip = np.clip(-q[..., 0] / .01, 0, 1); front = 1 - sm(np.abs(np.degrees(th)), 95, 150); f = s.fold(d - (l - .036), t, z) * (1 - .45 * bell(np.abs(np.degrees(th)) - 80, 24)); off = s.off + f * (s.S.get("deep", .0090) * sm(t, .03, .22) * front + .0035 * (1 - front)) + .0030 * sm(d, l + .004, l - .002) - .008 * lip + .004 * sm(t, .28, .03) * front - .024 * sm(t, .13, .0)
        k = .93 * front * sm(z, 1.418, 1.444) * sm(np.abs(np.degrees(th)), 95, 80) * s.S.get("flat", 1); off = off * (1 - k) + .0012 * k * (1 - lip); return s.B.at(th * s.sd, z, off)
    def paint(s, q, p, n):
        S_, l = s.S, s.S["lap"]; th, z, d = s.place(q); t = np.clip(q[..., 1], 0, 1); f = s.fold(d - (l - .036), t, z); g = A3(d, z - BOT); band = sm(d, l + .0005, l); c, r, h = cloth(g + s.seed, S_["col"], S_.get("silk", 0)); c = S_["tint"](c, d, z, th * s.sd) if "tint" in S_ else c; c2, r2, h2 = cloth(g + s.seed + 3, S_["band"], .7); sh = .30 * noise(np.stack([d * .15, z, 0 * d], -1), .004, 1); c2 = c2 * (.82 + sh)[..., None]; c = c * (.46 + .62 * np.clip(f, 0, 1.15) + .30 * sm(d, l + .04, l))[..., None]; c = mixc(c, c2, band); r = r * (1 - band) + r2 * band
        along = (z - BOT) * 1.22; e = S_["bord"](along, d - .001, l - .003) * band; c, r, h, m = stitch(c, r, h, e, along, d, col=S_["thread"]); cord = np.maximum(bell(d - .0015, .0016), bell(d - l, .0015)); tw = .5 + .5 * np.sin((along + d * 1.5) * TAU / .0034); k = sm(cord, .3, .6); c = mixc(c, S_["line"] * (.45 + .75 * tw)[..., None], k); m = np.maximum(m, S_.get("line_metal", .75) * k); h = h + .0011 * cord * (.7 + .3 * tw); r = np.where(cord > .4, .36, r); ao = 1 - .55 * sm(t, .07, 0); c = np.where((q[..., 0] < 0)[..., None], S_["band"] * .5, c) * ao[..., None]
        return dict(col=c, rough=r, metal=m, emit=np.zeros(p.shape), bump=h)
    def design(s):
        l = s.S["lap"]; d = np.r_[0, .004, l * .5, l - .004, l + .002, np.arange(l + .010, .30, .0098), np.arange(.312, .60, .024), .613]; u = np.r_[-.01, np.clip(d / .613, 0, 1)]; t = np.r_[0, .03, .08, np.linspace(.15, 1, 12)]; T_, U_ = np.meshgrid(t, u, indexing="ij"); par = np.stack([U_, T_], -1); P = s.surf(par, False); th, z, dd = s.place(par); dd = np.minimum(dd, .33) + .40 * np.maximum(dd - .33, 0); uv = np.stack([dd + np.minimum(U_, 0) * .5, T_ * .30], -1); return Design(P, uv, sheet(len(t), len(u)), par, s.surf, s.paint, s.S.get("big", 1.0), P * [1, 1, 0] - [0, .03, 0])


class Silk(Sash):
    def __init__(s, B, lo, hi, col, dark, gleam=.35): super().__init__(B, lo, hi); s.col, s.dark, s.gleam = col, dark, gleam
    def paint(s, q, p, n): f, i = s.f(q); a = q[..., 0] * .2; g = A3(a, q[..., 1] * .12); c, r, h = cloth(g, s.col, s.gleam); st = noise(np.stack([a * .25, q[..., 1] * .12, i], -1), .004, 1); c = c * (.84 + .28 * st)[..., None]; v = q[..., 1]; ao = sm(v, .0, .10) * sm(v, 1.0, .90) * .6 + .4; return dict(col=mixc(s.dark, c, sm(f, .02, .55)) * ao[..., None], rough=r, metal=0 * f, emit=np.zeros(p.shape), bump=h + .00015 * st)


def sash_radii(p, tri, lo, hi, less=.004):
    deg = np.arange(-180, 181, 3.); cs = Caster(p.C[tri]); rr = []
    for a in np.radians(deg): P_, _, k = cs(np.stack([0 * np.arange(5.), .03 + 0 * np.arange(5.), np.linspace(lo, hi, 5)], -1), np.array([np.sin(a), -np.cos(a), 0]), True, .3); rr.append(np.nanmax(np.r_[np.hypot(P_[:, 0], P_[:, 1] - .03), 0]))
    return deg, nd.gaussian_filter1d(np.array(rr), 1.5, mode="wrap") - less


def one(p, k): d = p.D[k]; p.put(k, EYE, ZERO, 1.0, [p.w(x) for x in d.P])
def lay_sash(p, s, B, key="sash"):
    d = swap_axes(s.design(B), s); p.D[key] = d; d.big = .6; out = d.P * [1, 1, 0] - [0, .03, 0]
    if (d.N * out).sum() < 0: d.T = d.T[:, ::-1]; d.N = -d.N
    one(p, key)


ARMS = tuple("j%03d" % i for i in range(40, 100))
def arms_free(p):
    """new cloth below the breast no longer hangs on the arms: p.w loses the arm joints from 1.36 down to 1.24"""
    w0 = p.w
    def w(x):
        d = w0(x); k = float(sm(x[2], 1.24, 1.38)); q = {j: v * (k if any(a in j for a in ARMS) else 1) for j, v in d.items()}; t = sum(q.values())
        return {j: v / t for j, v in q.items()} if t > .05 else d
    p.w = w


def hidden_torso(p, torso, B, z=(1.185, 1.42)):
    """the old body under the new robe: gone where nobody can see it"""
    m = p.mid; k = torso & (m[:, 2] > z[0]) & (m[:, 2] < z[1]) & (np.abs(m[:, 0]) < .165); th = np.arctan2(m[:, 0], .03 - m[:, 1]); k |= torso & (m[:, 2] > z[0]) & (m[:, 2] < 1.27) & (np.hypot(m[:, 0], m[:, 1] - .03) < B.r(th, m[:, 2]) + .004); p.gone |= k; print("N body under the robe", k.sum()); return k


def darken(im, p, occ, tri, lo=.35, power=.8):
    """the baked shadow of the old piece over what was repainted"""
    m = nd.binary_dilation(raster(p.uv_kept[p.M["T"][tri]].astype(np.float64), SIZE)[0] >= 0, iterations=3); a = np.clip(occ[..., :1] ** power * (1 - lo) + lo, 0, 1); im["base_color"][..., :3] = np.where(m[..., None], ((im["base_color"][..., :3] ** 2.2) * a) ** (1 / 2.2), im["base_color"][..., :3])


def panels(folder, f):
    """the hanging cloth's pictures: f(i, X across from the middle, Y down, hem, side: distances, size (w, h)) in millimetres -> col, rough, metal, height mm, emit; its grids, cut and places stay"""
    d = os.path.join(folder, "tex_src", "chest"); im = load_tex(d); z = np.load(os.path.join(folder, "src", "work", "chest_soft.npz")); S_ = SIZE
    for i in range(int(z["count"])):
        P, U = z["P%d" % i], z["U%d" % i].astype(float); R, C = P.shape[:2]; T = sheet(R, C); uv = U.reshape(-1, 2); who, bc = raster(uv[T], S_); on = who >= 0; near = nd.distance_transform_edt(~on, return_distances=False, return_indices=True); y, x = np.nonzero(nd.binary_dilation(on, iterations=4)); y0, x0 = near[0][y, x], near[1][y, x]; w, b = who[y0, x0], bc[y0, x0][..., None]; rc = np.stack(np.meshgrid(np.arange(R), np.arange(C), indexing="ij"), -1).reshape(-1, 2).astype(float); q = (rc[T[w]] * b).sum(1)
        wid = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1) * 1000; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, C // 2], axis=0), axis=1))] * 1000; r_, c_ = q[:, 0], q[:, 1]; half = np.interp(r_, np.arange(R), wid) / 2; X = (c_ / (C - 1) * 2 - 1) * half; Y = np.interp(r_, np.arange(R), L); du = np.ptp(uv, axis=0) * S_; along = 0 if abs(U[-1, C // 2, 0] - U[0, C // 2, 0]) > abs(U[-1, C // 2, 1] - U[0, C // 2, 1]) else 1; mm = [0, 0]; mm[along] = L[-1] / du[along]; mm[1 - along] = wid.mean() / du[1 - along]
        a = im["base_color"][y, x, 3] > .5; n_ = int(L[-1]) + 1; G = np.ones((n_, 240), bool); gx = np.clip(((X / half + 1) / 2 * 239).round().astype(int), 0, 239); gy = np.clip(Y.round().astype(int), 0, n_ - 1); G[gy[~a], gx[~a]] = False; G[:int(.7 * n_)] = True; D_ = nd.distance_transform_edt(np.concatenate([np.pad(G, ((0, 0), (60, 60)), mode="edge"), np.zeros((1, 360), bool)]), sampling=(1, wid[-1] / 240))[:-1, 60:-60]; hem = nd.map_coordinates(D_, [np.clip(Y, 0, n_ - 1), (X / half + 1) / 2 * 239], order=1, mode="nearest")
        c, r, m, h, e = f(i, X, Y, hem, half - np.abs(X), (wid.mean(), L[-1])); G_ = np.zeros((S_, S_)); G_[y, x] = h; G_ = nd.gaussian_filter(G_, .5); nx, ny = np.gradient(G_, axis=1)[y, x] / mm[0], np.gradient(G_, axis=0)[y, x] / mm[1]; im["normal"][y, x, :3] = unit(np.stack([-np.clip(nx, -.9, .9), -np.clip(ny, -.9, .9), np.ones(len(y))], -1)) * .5 + .5; im["base_color"][y, x, :3] = np.clip(c, 0, 1) ** (1 / 2.2); im["roughness"][y, x] = np.clip(r, .1, .95)[:, None]; im["metallic"][y, x] = np.clip(m, 0, 1)[:, None]; im["emissive"][y, x] = e
    save_tex(d, im); print("PANELS", int(z["count"]), "painted")


def weave(X, Y, col, seed, silk=0., mm=2.4):
    """cloth in millimetres -> colour, roughness, height, thread"""
    g = np.stack([X, Y, 0 * X + 37 * seed], -1); big, mid, fine = fbm(g, 240., 0, 3), fbm(g, 40., 1, 3), noise(g * [1, .25, 1], 2.0, 2); th = .5 + .5 * np.sin(X * TAU / mm) * np.sin(Y * TAU / mm); c = col * (.70 + .40 * big + .22 * mid + .10 * th * (1 - silk))[..., None]; return c, np.clip(.78 - .3 * silk + .12 * (fine - .5), .2, .95), .10 * th * (1 - .5 * silk) + .4 * (mid - .5), th


def finish(folder, piece, pre, dens): pass


# ---------------------------------------------------------------- petals, blades, fins: a thin lens along a middle line
def ribbon(p, key, M, N, half, W, cup=.15, thick=.0016, cols=(-1, -.66, -.3, 0, .3, .66, 1), wave=0., seed=0, back_cols=(-1, 0, 1)):
    """M (n, 3) the middle line from root to tip, N (n, 3) which way is up, half (n) half widths; closed at its edges; picture: (along, across)"""
    n = len(M); t = unit(np.gradient(M, axis=0)); a = unit(np.cross(N, t)); N = unit(np.cross(t, a)); u = np.linspace(0, 1, n); r = np.random.default_rng(seed).uniform(0, TAU, 2)
    def side(cs, sg):
        c = np.asarray(cs, float); h = np.broadcast_to(half, n)[:, None]; z = -cup * h * c ** 2 * 1.0 + wave * h * np.abs(c) ** 2 * np.sin(u[:, None] * 13 + r[0] + np.sign(c) * r[1]) + (0 if sg > 0 else -thick) * (1 - c ** 4); P = M[:, None] + a[:, None] * (h * c)[..., None] + N[:, None] * z[..., None]; T = sheet(n, len(c)); V = P.reshape(-1, 3); K = smooth_normals(V, T); K = K * np.sign((K.reshape(P.shape) * N[:, None]).sum() * sg); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-10; T = T if (f * K[T[:, 0]]).sum() > 0 else T[:, ::-1]; uv = np.stack(np.broadcast_arrays(u[:, None], (c[None] + 1) / 2), -1).reshape(-1, 2); return V, K, T[ok], uv
    for s_, cs in ((1, cols), (-1, back_cols)):
        V, K, T, uv = side(cs, s_); p.raw(key, V, K, T, uv, W if isinstance(W, list) and len(W) == len(V) else [W] * len(V) if isinstance(W, dict) else [W(x) for x in V])


def middle(P, root, n=8):
    """an old petal's points -> its middle line from the end nearest root, and its half widths"""
    c = P.mean(0); _, _, v = np.linalg.svd(P - c, full_matrices=False); a = v[0] * (-1 if (P[(P - c) @ v[0] < 0] - root).__abs__().sum(1).mean() > (P[(P - c) @ v[0] > 0] - root).__abs__().sum(1).mean() else 1); t = (P - c) @ a; e = np.linspace(t.min(), t.max(), n); w = np.ptp(t) / n; M = np.array([P[np.abs(t - x) < w * .8].mean(0) for x in e]); M += a * (e - (M - c) @ a)[:, None]; b = np.cross(a, v[2]); half = np.array([np.abs((P[np.abs(t - x) < w * .8] - c) @ b - (P[np.abs(t - x) < w * .8] - c).mean(0) @ b).max() for x in e]); return M, v[2], half


def petal_paint(w, h, tones, veins=9, glow=None, gleam=.26, root=None, met=.9, rib=.0009):
    """a petal of beaten metal: a middle rib, fine veins that run to the tip, dark at the root, a light thin rim"""
    def f(q, P_, n_):
        x, t = 2 * q[..., 0] / w - 1, q[..., 1] / h; g = A3(q[..., 0], q[..., 1]); ax = np.abs(x); c, r = metal(g, tones, 3., gleam, .3); s = x * (1 + .5 * (1 - t)) * veins / 2; v = np.abs(np.mod(s, 1) - .5) * 2; v = sm(v, .80, 1.) * sm(ax, .06, .2) * sm(t, .04, .2) * sm(t, 1., .75); mid = np.maximum(1 - ax / .07, 0) * sm(t, 1, .8); c = mixc(c, tones[0] * .8, .45 * v); k = sm(t, .55, .0); c = mixc(c, root if root is not None else tones[0], .75 * k); c = c * (.86 + .26 * sm(ax, .82, .97) + .18 * mid)[..., None]
        return dict(col=np.clip(c, 0, 1), rough=np.clip(r + .12 * v + .15 * k, .1, .9), metal=met * np.ones_like(x), emit=np.zeros(P_.shape) if glow is None else sm(t, *glow[0])[..., None] * glow[1], bump=-.0004 * v + rib * mid + .0010 * (fbm(g * [1, .3, 1], .012, 2, 2) - .5))
    return f


class Boss:
    """the flower's middle: a low dome of small seeds in spirals; par = (rho 0..1, angle)"""
    def __init__(s, R, tones, glow=None, dome=.34): s.R, s.tones, s.glow, s.dome = R, tones, glow, dome; k = np.arange(1, 170); s.S = np.stack([np.sqrt(k / 170) * np.cos(k * 2.39996), np.sqrt(k / 170) * np.sin(k * 2.39996)], 1); s.t = cKDTree(s.S)
    def seeds(s, q): x = np.stack([q[..., 0] * np.sin(q[..., 1]), q[..., 0] * np.cos(q[..., 1])], -1); d, i = s.t.query(x); return np.sqrt(np.maximum(1 - (d / .046) ** 2, 0)), i
    def surf(s, q, fine=True): r, a = np.minimum(q[..., 0], 1), q[..., 1]; z = s.dome * np.sqrt(np.maximum(1 - r ** 2, 0)) * 1.0 + (.055 * s.seeds(q)[0] if fine else .02) - .25 * np.maximum(q[..., 0] - 1, 0) / .1; return np.stack([r * np.sin(a), r * np.cos(a), z], -1) * s.R
    def paint(s, q, p, n): b, i = s.seeds(q); r = q[..., 0]; c = mixc(s.tones[0] * .5, s.tones[1], sm(b, .1, .7)); c = mixc(c, s.tones[2], sm(b, .75, 1) * .7); e = np.zeros(p.shape) if s.glow is None else (sm(b, .35, .9) * sm(r, s.glow[0], s.glow[0] - .25))[..., None] * s.glow[1]; return dict(col=c, rough=.32 + .3 * (1 - b), metal=.85 * np.ones_like(r), emit=e)
    def design(s, n=21): r, a = np.array([.02, .35, .65, .88, 1., 1.1]), np.linspace(0, TAU, n); return grid_design(r, a, s.surf, s.paint, 1.7, Z_, LAP.self_uv(r * s.R, a))


def flower(p, key, boss, C, X, rings, W, seed=1):
    """rings: (count, radius of the root, length, half width, rise at the root, rise at the tip, turn)"""
    r = np.random.default_rng(seed)
    for n, r0, L, hw, z0, z1, turn in rings:
        for i in range(n):
            a = (i + turn) * TAU / n + r.uniform(-.05, .05); u = np.linspace(0, 1, 8); l = L * r.uniform(.94, 1.05); rad = r0 + l * u; z = z0 + (z1 - z0) * u ** 1.4 + .10 * l * np.sin(np.pi * u) - .05 * l * u ** 6; d = np.array([np.sin(a), np.cos(a), 0]); M = (d * rad[:, None] + Z_ * z[:, None]) @ X + C; N = np.repeat((Z_ @ X)[None], 8, 0); half = hw * np.sin(np.pi * np.clip(u * .80 + .13, 0, 1)) ** .75 * (1 - u ** 7) + .0004; ribbon(p, key, M, N, half, W, cup=.30, wave=.05, seed=int(r.integers(1e6)))
    if boss: p.put(boss, X, C + Z_ @ X * (rings[-1][4] + .002), 1.0, W)


# ---------------------------------------------------------------- crystals
def crystal(p, key, base, d, L, r, W, turn=0., sides=6, waist=.72, flat=.62):
    """a six sided crystal, flat faces: thin foot, widest at the waist, a long point; picture: (along, round)"""
    d = unit(np.asarray(d, float)); a = unit(np.cross(d, Y_ if abs(d[1]) < .9 else X_)); b = np.cross(d, a); k = turn + np.arange(sides + 1) * TAU / sides; c = np.cos(k)[:, None] * a + np.sin(k)[:, None] * b * flat; rings = [(0, .55), (waist, 1.), (1., 0)]; P, N, T, U = [], [], [], []
    for (u0, r0), (u1, r1) in zip(rings[:-1], rings[1:]):
        for i in range(sides):
            q = np.array([base + d * L * u0 + c[i] * r * r0, base + d * L * u0 + c[i + 1] * r * r0, base + d * L * u1 + c[i + 1] * r * r1, base + d * L * u1 + c[i] * r * r1]); n = unit(np.cross(q[1] - q[0], q[3] - q[0])); m = c[i] + c[i + 1]; sg = np.sign(n @ m); f = [[0, 1, 2], [0, 2, 3]] if r1 > 0 else [[0, 1, 2]]; q = q if r1 > 0 else q[:3]; f = np.array(f); f = f if np.cross(q[1] - q[0], q[2] - q[0]) @ m > 0 else f[:, ::-1]; o = sum(len(x) for x in P); P.append(q); N.append(np.repeat((n * sg)[None], len(q), 0)); T.append(f + o); v = [i / sides, (i + 1) / sides]; U.append(np.array([[u0, v[0]], [u0, v[1]], [u1, v[1]], [u1, v[0]]][:len(q)]))
    P, N, T, U = (np.concatenate(x) for x in (P, N, T, U)); p.raw(key, P, N, T, U, [W] * len(P))


def crystal_paint(w, h, foot, mid, tip, glow, sides=6):
    """clear ice: cloudy at the foot, bright edges, a few inner veils; q = (round, along)"""
    def f(q, P_, n_):
        v, t = q[..., 0] / w * sides, q[..., 1] / h; g = A3(q[..., 0], q[..., 1]); e = np.abs(v - np.round(v)); veil = fbm(np.stack([q[..., 0], q[..., 1] * .35, 0 * t + np.floor(v) * .3], -1), .016, 0, 3); c = mixc(foot, mid, sm(t, 0, .55)); c = mixc(c, tip, sm(t, .5, 1.)); c = c * (.62 + .75 * veil)[..., None]; c = mixc(c, np.array([.86, .93, 1.]), .75 * sm(e, .07, .02)); cr = np.maximum(1 - np.abs(noise(g, .010, 4) - .5) / .02, 0); c = mixc(c, np.array([.9, .96, 1.]), .35 * cr); return dict(col=np.clip(c, 0, 1), rough=.07 + .12 * veil, metal=0 * t, emit=(sm(t, .02, .5) * sm(veil, .35, .75))[..., None] * glow, bump=.0002 * cr)
    return f


class Stone:
    """a smooth round stone; par = (0..1, angle)"""
    def __init__(s, R, a, b, glow, dome=.5): s.R, s.a, s.b, s.glow, s.dome = R, a, b, glow, dome
    def surf(s, q, fine=True): r, a = q[..., 0], q[..., 1]; return np.stack([r * np.sin(a), r * np.cos(a), s.dome * np.sqrt(np.maximum(1 - r ** 2, 0))], -1) * s.R
    def paint(s, q, p, n): f = fbm(p * [1, .4, 1], s.R * .7, 0, 3); k = sm(f, .35, .7); r = q[..., 0]; return dict(col=mixc(s.a, s.b, k), rough=.07 + 0 * r, metal=0 * r, emit=((.25 + .75 * k) * sm(r, 1, .5))[..., None] * s.glow)
    def design(s, n=21): r, a = np.array([.02, .4, .72, .92, 1.]), np.linspace(0, TAU, n); return grid_design(r, a, s.surf, s.paint, 1.6, Z_, LAP.self_uv(r * s.R, a))


def ringbar(p, key, R, half, C, X, W, z=0., thick=.003, n=33, wavy=0., k=12):
    """a flat worked ring; its picture is a strip (along, across)"""
    a = np.linspace(0, TAU, n); r = R * (1 + wavy * np.cos(a * k)); V, N, T, U = LAP.strip(np.stack([r * np.sin(a), r * np.cos(a)], 1), half, z, thick); p.raw(key, V @ X + C, N @ X, T, U[:, ::-1], [W] * len(V))


def bar_paint(tones, w=.012):
    def f(q, P_, n_): x = np.abs(2 * q[..., 0] / w - 1); g = A3(q[..., 0], q[..., 1]); c, r = metal(g, tones, 4.); k = soft(.05 - np.abs(x - .55), .05) * .8; return dict(col=np.clip(c * (1 - .6 * k + .25 * bell(x - .92, .1))[..., None], 0, 1), rough=r, metal=.95 + 0 * r, emit=np.zeros(P_.shape), bump=-.0002 * k)
    return f


def seat(p, tri, zc, off, tilt=1.):
    """where a breast piece sits: in the middle at height zc, off metres before the outermost of these triangles -> origin, axes (x to the wearer's left, y up, z out)"""
    c = Caster(p.C[tri]); H, _, k = c(np.stack([np.zeros(5), np.full(5, -.6), zc + np.linspace(-.05, .05, 5)], -1), Y_ * 1., False); z = zc + np.linspace(-.05, .05, 5)[k]; s_, y0 = np.polyfit(z - zc, H[k][:, 1], 1); n = unit(np.array([0, -1, s_ * tilt])); y = unit(Z_ - n * n[2]); return np.array([0, y0, zc]) + n * off, np.stack([np.cross(y, n), y, n])


def edge_points(p, tri, k=12): return (p.C[tri][:, None] * np.random.default_rng(1).dirichlet([1, 1, 1], (1, k))[..., None]).sum(2).reshape(-1, 3)
def body_cloth(col, rib=.019, deep=.0034, lo=.60, hi=.55, silk=0.):
    def f(q, n, old): x = np.abs(q[:, 0]); t = (np.stack([x, q[:, 1], q[:, 2]], 1) - LAP.A0) @ LAP.D1; sl = sm(x, .20, .26); rb = np.abs(np.mod(t + .010 * noise(q, .06, 0), rib) / rib - .5) * 2; vert = fbm(q * [1, 1, .25], .03, 1, 2); f = sl * (1 - rb ** 2) * (.6 + .8 * noise(q, .05, 2)) + (1 - sl) * vert; c, r, _ = cloth(np.stack([q[:, 0] + q[:, 1], q[:, 2], 0 * x], 1), col, silk); return dict(col=c * (lo + hi * f)[:, None], rough=r, metal=0 * r, emit=np.zeros(q.shape), height=deep * f)
    return f


def rigid(p, tri, by=None):
    """these triangles move as one piece: every point gets the mean weights of the triangles by"""
    v = np.unique(p.M["T"][tri]); b = np.unique(p.M["T"][by if by is not None else tri]); t = np.zeros(len(p.M["names"])); np.add.at(t, p.M["J"][b].ravel(), p.M["W"][b].ravel()); k = np.argsort(-t)[:p.M["J"].shape[1]]; w = np.where(t[k] > .04 * t.sum(), t[k], 0); w = w / w.sum(); p.M["J"][v] = np.where(w > 0, k, 0); p.M["W"][v] = w; print("N rigid", len(v), [(p.M["names"][i], round(float(x), 2)) for i, x in zip(k, w) if x > 0])
