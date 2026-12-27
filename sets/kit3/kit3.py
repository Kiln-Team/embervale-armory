"""Blender: what the zone 3 sets share. begin(folder, piece) opens a piece and returns its atlas places and joints; the shapes are laid down; end()
joins, weighs, bakes the shade, exports glb/ and renders work/. Metres, the wearer looks along -y, + x is the wearer's left."""
import os, sys
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [KIT, os.path.join(KIT, "..", "harvest")]
import kit_mesh as K, body_kit as B
from kit_mesh import *  # noqa
from body_kit import *  # noqa
from types import SimpleNamespace as NS
import places
BEFORE_SHOTS = None                                                 # called with the material before the pictures (soft.py)
S = NS()                                                            # the open piece
X_, Y_, Z_ = np.eye(3); TAU = 2 * np.pi
nr = lambda th: np.stack([np.sin(th), -np.cos(th), 0 * np.asarray(th)], -1)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
line = lambda a, b: (lambda k: a + (b - a) * k)
right = lambda c: Vector((-abs(c.x), c.y, c.z))


# ---------------------------------------------------------------- shapes
def hoop(G): return np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]])


def at(c, d=(0, 0, 1)): return Matrix.Translation(Vector(c)) @ Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4()


def stud(p, d, r, place, seg=10): turned([(r, 0), (r * .85, r * .5), (0, r * .75)], "stud", place, at(p, d), seg)


def ring(c, d, a, r, place, b=None, up=(0, 0, 1), n=29, sides=7):
    d = unit(d); e1 = np.cross(up, d); e1 = unit(e1 if np.linalg.norm(e1) > 1e-3 else np.cross((1, 0, 0), d)); e2 = np.cross(d, e1); q = np.linspace(0, TAU, n)
    tube(np.array(c) + e1 * (a * np.cos(q))[:, None] + e2 * ((b or a) * np.sin(q))[:, None], r, place, "rim", sides, 8)


def tusk(H, r0, r, rim=None, n=14, flat=.80, power=.60, ribs=0.0, side=None):
    """a horn, rib or tusk along the points H, r0 thick at the root, flat across the plane it bends in; rim: a collar at the root"""
    H = np.asarray(H, float); k = np.linspace(0, 1, len(H)); T = unit(np.gradient(H, axis=0)); Bn = np.cross(T[0], T[-1]) if side is None else np.asarray(side, float); Bn = unit(Bn if np.linalg.norm(Bn) > 1e-3 else np.array([1.0, 0, 0]))
    e2 = unit(np.cross(T, Bn)); q = np.linspace(0, TAU, n + 1); R = r0 * np.clip(1 - k, 0, 1) ** power * (1 + (.025 + ribs) * np.sin(k * (40 + 60 * (ribs > 0))) * (1 - k)) + .0006
    grid(np.stack([H[i] + (e2[i] * np.cos(q)[:, None] + flat * Bn * np.sin(q)[:, None]) * R[i] for i in range(len(H))]), np.stack([np.stack([np.array(put(r, .03 + .94 * j / n, .98 - .96 * x)) for j in range(n + 1)]) for x in k]), "horn")
    if rim:
        for x, f in ((.02, 1.10), (.075, 1.08)):
            i = x * (len(H) - 1); c = np.array([np.interp(i, range(len(H)), H[:, a]) for a in range(3)]); tube(c + (e2[0] * np.cos(q)[:, None] + flat * Bn * np.sin(q)[:, None]) * r0 * f * (1 - x) ** power, r0 * .13 + .0012, rim, "rim", 6, 9)


def leafy(C, SD, N_, r, part="feather", cup=.10, wave=0.0, thick=.003, notch=0.0, cols=9, rib=None, ribr=.002, two=True):
    """a leaf, feather or petal: C = its middle line from the root, SD = the way across with half the width as its length, N_ = outwards"""
    C, SD, N_ = (np.asarray(x, float) for x in (C, SD, N_)); N_ = np.broadcast_to(N_, C.shape); n = len(C); s = np.linspace(-1, 1, cols); k = np.linspace(0, 1, n); W = np.linalg.norm(SD, axis=1)
    G = C[:, None] + SD[:, None] * s[None, :, None] - N_[:, None] * (cup * W[:, None] * np.abs(s) ** 1.7)[..., None] + N_[:, None] * (wave * k[:, None] ** 2 * np.sin(s * 8 + 1.3))[..., None]
    uv = np.stack(np.broadcast_arrays(.5 + .485 * s[None], .985 - .97 * k[:, None]), -1); nn = np.broadcast_to(N_[:, None], G.shape)
    if two and thick < .0015: U_ = np.stack(put(r, uv[..., 0], uv[..., 1]), -1); face(G, U_, nn, part); face(G - nn * .0005, U_, -nn, part)
    else: slab(G, thick, r, part, uv, nn)
    if rib: tube(C + N_ * ribr * .5, ribr * (1 - .7 * k), rib, "rib", 5, 9)
    return G


def feather(p, d, n, ln, wd, r, seed=0, bend=.12, sweep=0.0, lift=0.0, rows=7, tip=.86):
    """one feather at p along d on a surface with the normal n; ln, wd = its length and half width"""
    d, n = unit(d), np.asarray(n, float); n = unit(n - d * n.dot(d)); s = np.cross(d, n); k = np.linspace(0, 1, rows); q = np.random.default_rng(seed)
    C = np.array(p) + d * (ln * k)[:, None] + n * (ln * (lift * k + bend * k * (1.2 - 1.7 * k)))[:, None] + s * (ln * (sweep + .05 * q.normal()) * k ** 2)[:, None]
    w = wd * np.clip(np.sin(np.pi * np.clip(.13 + .80 * k ** 1.15, 0, 1)), 0, 1) ** .55 * np.where(k > tip, 1 - .75 * (k - tip) / (1 - tip), 1); T = unit(np.gradient(C, axis=0)); N_ = unit(np.cross(s, T)) * 1.0; N_ = np.where((N_ * n).sum(-1, keepdims=True) < 0, -N_, N_); leafy(C, unit(np.cross(T, N_)) * w[:, None], N_, r, cup=.30, thick=.001, cols=5)


def ammonite(c, nrm, up, R, r, turns=3.1, W=2.15, deep=.62, ribs=17, hand=1, rim=None, glow=None, bulge=.0, sides=14, open_=True):
    """a coiled shell: c its middle, nrm the axis it is coiled round, up the way its mouth points; R = how far the outer whorl reaches; glow: a cord
    of light in the seam between the whorls"""
    nrm = unit(nrm); up = np.asarray(up, float); up = unit(up - nrm * up.dot(nrm)); sd = np.cross(nrm, up) * hand; a = (W - 1) / (W + 1); n = int(40 * turns); t = np.linspace(0, turns, n); rc = R / (1 + a) * W ** -t; h = rc * a * 1.05
    q = np.linspace(0, TAU, sides + 1); O = lambda t_: up * np.cos(t_ * TAU)[:, None] + sd * np.sin(t_ * TAU)[:, None]; o = O(t); C = np.array(c) + o * rc[:, None] + nrm * (bulge * R * (1 - rc / rc[0]))[:, None]
    rb = 1 + .085 * np.abs(np.sin(np.pi * t * ribs)) ** 1.5 - .05; ph = np.cos(q); G = np.stack([C[i] + o[i] * (h[i] * np.cos(q) * (1 + (rb[i] - 1) * 1.0))[:, None] + nrm * (h[i] / a * deep * .5 * np.sin(q) * rb[i])[:, None] for i in range(n)])
    s_ = t / turns; grid(G, np.stack([np.stack([np.array(put(r, .03 + .94 * j / sides, .98 - .96 * x)) for j in range(sides + 1)]) for x in s_]), "shell", None)
    if open_:                                                       # the mouth: a flared lip and a lid behind it
        tube(np.concatenate([G[0]]), h[0] * .13, rim or r, "rim", 7, 6); m = G[0].mean(0); grid(np.stack([G[0], np.broadcast_to(m, G[0].shape) + np.cross(o[0], nrm) * h[0] * .12 * hand]), np.stack([np.stack([np.array(put(r, .03 + .94 * j / sides, .97)) for j in range(sides + 1)]), np.stack([np.array(put(r, .5, .90))] * (sides + 1))]), "lid")
    if glow:
        t = np.linspace(.02, turns - 1.05, int(24 * turns)); rr = R / (1 + a) * W ** -t * (1 - a) * 1.0; C = np.array(c) + O(t) * rr[:, None]
        for s in ((1, -1) if deep > .5 else (1,)): tube(C + nrm * (s * rr * deep * .22 + bulge * R * (1 - W ** -(t + .5)))[:, None], R * .020 * W ** (-t * .45), glow, "glow", 5, 6)


def band(P, n, hw, r, part="strap", off=0.0, thick=.005, v=3):
    P, n = np.asarray(P, float), np.asarray(n, float); n = np.broadcast_to(n, P.shape); b = unit(np.cross(n, unit(np.gradient(P, axis=0)))); cs = np.linspace(-1, 1, 5); m = np.linspace(0, v, len(P)) % 2; m = np.where(m < 1, m, 2 - m)
    slab(np.stack([P + b * hw * x + n * off for x in cs]), thick, r, part, np.stack(np.broadcast_arrays(cs[:, None] * .47 + .5, .02 + .96 * m[None]), -1), np.broadcast_to(n, (5,) + n.shape))


def loft(C, e1, e2, a, b, r, part, vs=1.0, n=16, pw=.8):
    """a rounded bar along the points C; a, b = its half sizes along e1, e2"""
    C = np.asarray(C, float); e1, e2 = np.broadcast_to(e1, C.shape), np.broadcast_to(e2, C.shape); a, b = np.broadcast_to(a, len(C)), np.broadcast_to(b, len(C)); q = np.linspace(0, TAU, n + 1)
    c, s = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** pw, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** pw; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] * vs; v = L % 2; v = np.where(v < 1, v, 2 - v)
    grid(np.stack([C[i] + e1[i] * (a[i] * c)[:, None] + e2[i] * (b[i] * s)[:, None] for i in range(len(C))]), np.stack([np.stack([np.array(put(r, .03 + .94 * j / n, .01 + .98 * x)) for j in range(n + 1)]) for x in v]), part)


def part_uv(n, m, wide, amount=.40):
    """a narrow piece takes a narrow part of the paint, so that its dents stay round"""
    s = min(wide / amount, .96); u = rng.uniform(.02, .98 - s); return np.stack(np.meshgrid(np.linspace(u, u + s, m), np.linspace(.98, .02, n)), -1)


def crystal(c, d, ln, r, place, seed=0, sides=6, shoulder=.68, lean=.10, flat=1.0, root=.72, part="crystal", up=None, u0=None):
    """a faceted crystal: c = its root, d = where it points; each side its own flat facet. v = 1 at the root, 0 at the tip"""
    q = np.random.default_rng(abs(seed)); d = unit(d); e1 = np.cross(d, (0, 0, 1) if up is None else up); e1 = unit(e1 if np.linalg.norm(e1) > 1e-3 else np.cross(d, (1, 0, 0))); e2 = np.cross(d, e1); a = np.sort(np.linspace(0, TAU, sides, False) + q.uniform(-.22, .22, sides)); w = q.uniform(.86, 1.14, sides); O = e1 * np.cos(a)[:, None] + e2 * (flat * np.sin(a))[:, None]
    A0 = np.array(c) + O * (r * root * w)[:, None]; A1 = np.array(c) + d * (ln * (shoulder + q.uniform(-.09, .09, sides)))[:, None] + O * (r * w)[:, None]; tip = np.array(c) + d * ln + e1 * r * lean * q.normal() + e2 * r * lean * q.normal(); u0 = q.uniform(0, .6) if u0 is None else u0; W_ = .38 / sides * 1.6
    apart = lambda G: G + q.normal(0, 4e-6, 3)                      # so that the facets are not joined and stay flat
    for i in range(sides):
        j = (i + 1) % sides; u = np.array([u0 + W_ * (i % 3), u0 + W_ * (i % 3 + 1)]) % 1.0; u = np.sort(np.clip(u, .02, .98)); n = np.cross(A0[j] - A0[i], A1[i] - A0[i]); m = (A0[i] + A0[j] + A1[i]) / 3 - np.array(c); m = m - d * m.dot(d); n = unit(n if n.dot(m) > 0 else -n); G = np.stack([np.stack([A0[i], A0[j]]), np.stack([A1[i], A1[j]])]); V = np.array([[.97, .97], [1 - shoulder * .95, 1 - shoulder * .95]]); U_ = np.broadcast_to(u, (2, 2)); face(apart(G), np.stack(put(place, U_, V), -1), np.broadcast_to(n, G.shape), part)
        n = np.cross(A1[j] - A1[i], tip - A1[i]); n = unit(n if n.dot(m) > 0 else -n); G = np.stack([np.stack([A1[i], A1[j]]), np.stack([tip, tip])]); V = np.array([[1 - shoulder * .95] * 2, [.03] * 2]); face(apart(G), np.stack(put(place, U_, V), -1), np.broadcast_to(n, G.shape), part)


def facets(P, UV, n, place, jit=.0, seed=0, part="facet"):
    """a grid of points as flat facets, two to a cell; jit = how much the inner points are knocked about along n"""
    q = np.random.default_rng(seed); P = np.array(P, float); n = np.broadcast_to(n, P.shape); P[1:-1, 1:-1] += (n[1:-1, 1:-1] * q.normal(0, 1, P[1:-1, 1:-1].shape[:2])[..., None]) * jit
    for i in range(P.shape[0] - 1):
        for j in range(P.shape[1] - 1):
            a, b, c, d = (i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)
            for t in (((a, b), (c, c)), ((b, d), (c, c))) if (i + j) % 2 else (((a, b), (d, d)), ((a, d), (c, c))):
                G = np.array([[P[x] for x in r] for r in t]); m = n[i, j]; face(G + q.normal(0, 4e-6, 3), np.array([[np.array(put(place, *UV[x])) for x in r] for r in t]), np.broadcast_to(m, G.shape), part)


def knapped(edge, back, place, thick=.012, across=5, jit=.0016, seed=0, axis=(1, 0, 0), wave=.0):
    """a blade of knapped glass between two lines of points: thin at the edge, thickest behind its middle"""
    e, b = np.asarray(edge, float), np.asarray(back, float); q = np.random.default_rng(seed + 9); X = np.asarray(axis, float); w = np.linspace(0, 1, across) ** .9; t = thick * np.interp(w, [0, .3, .7, 1], [.03, .62, 1, .85]); e = e + unit(e - b) * (wave * (q.uniform(-1, 0, len(e)) + .5 * (np.arange(len(e)) % 2)))[:, None]; k = np.linspace(0, 1, len(e)); end_ = np.minimum(1, np.minimum(k, 1 - k) * 8 + .15)
    for s in (1, -1): P = np.stack([e + (b - e) * a + X * s * (x * end_)[:, None] for a, x in zip(w, t)]); UV = np.stack(np.broadcast_arrays(.02 + .96 * k[None], (.03 + .94 * w)[:, None]), -1); facets(P, UV, X * s, place, jit, seed + (s > 0))


def cluster(c, n, d, L, r, place, count=6, spread=.55, seed=0, sides=6, side=None, sit=.3, flat=1.0):
    """crystals out of one root: the longest along d, the rest shorter and leaning out; n = away from what they sit on; side = a way they lean together"""
    q = np.random.default_rng(seed + 100); d, n = unit(d), unit(n); s = unit(np.cross(d, n)) if np.linalg.norm(np.cross(d, n)) > 1e-3 else unit(np.cross(d, (0, 1, .1))); t = np.cross(s, d)
    for i in range(count):
        f = 1.0 if i == 0 else q.uniform(.38, .80) * (1 - .25 * i / count); a = 0 if i == 0 else i * 2.4 + q.uniform(-.4, .4); o = (s * math.cos(a) + t * math.sin(a)) * (0 if i == 0 else 1); e = unit(d + o * spread * q.uniform(.6, 1.2) + (0 if side is None else np.asarray(side, float) * .25)); crystal(np.array(c) + o * r * q.uniform(.8, 1.5) - e * r * sit, e, L * f, r * (1.0 if i == 0 else q.uniform(.50, .85)), place, seed * 31 + i, sides, flat=flat)


def fur(P, n, d, ln, wd, r, seed=0, lift=.35, bend=.10, rows=5):
    """tufts of fur at the points P, away along n, combed along d"""
    q = np.random.default_rng(seed); n, d = np.broadcast_to(n, P.shape), np.broadcast_to(d, P.shape); k = np.linspace(0, 1, rows)[:, None]
    if os.environ.get("FUR"):                                        # every tuft as slim strands that leave one root, wave, and end at different lengths; tips of a tuft lean together
        FN = max(int(os.environ["FUR"]), 2) if os.environ["FUR"] != "1" else 5; k = np.linspace(0, 1, 6 if FN > 3 else 5)[:, None]; h = k[:, 0]
        for i in range(len(P)):
            e0 = unit(d[i] + n[i] * lift * q.uniform(.6, 1.4) + np.cross(d[i], n[i]) * q.normal() * .22); L0 = ln * q.uniform(.80, 1.20); way = q.normal() * .30; ph = q.uniform(0, 6.3)
            for j in range(FN):
                x = (j - (FN - 1) / 2) / ((FN - 1) / 2) + q.normal() * .15; m = unit(n[i] - e0 * n[i].dot(e0)); s = np.cross(e0, m); L = L0 * (1.08 - .30 * abs(x)) * q.uniform(.80, 1.15); C = P[i] + s * wd * x * (1.15 - .75 * k ** 1.5) + m * wd * (.30 * (1 - abs(x)) + .25 * q.random()) + e0 * L * k + m * L * bend * (k * 1.8 - 2.7 * k ** 2) + s * L * (way * k ** 2 + .035 * np.sin(k * 5 + ph + j))
                w = wd * (.46 if FN == 5 else 2.05 / FN) * q.uniform(.8, 1.2) * np.interp(h, [0, .2, .55, .85, 1], [.75, 1, .80, .38, .03]); leafy(C, s * w[:, None], unit(m + s * x * .5), r, "fur", cup=.9, thick=.0008, cols=3)
        return
    for i in range(len(P)):
        e = unit(d[i] + n[i] * lift * q.uniform(.5, 1.6) + np.cross(d[i], n[i]) * q.normal() * .30); m = unit(n[i] - e * n[i].dot(e)); s = np.cross(e, m); L = ln * q.uniform(.70, 1.30); C = P[i] + e * L * k + m * L * bend * (k * 1.6 - 2.4 * k ** 2) + s * L * .22 * q.normal() * k ** 2; w = wd * q.uniform(.75, 1.25) * np.interp(k[:, 0], [0, .25, .6, 1], [.7, 1, .72, .05])
        leafy(C, s * w[:, None], m, r, "fur", cup=.55, thick=.001, cols=3)


# ---------------------------------------------------------------- over the body
def plate(half, zs, off, r, mid=0.0, keel=0.0, thick=.006, cols=21, hang=False, drop=0.0, rim=.0042, sweep=0.0, narrow=False, rimof=None):
    """a plate over the clothed body: half = its half angle per row, off = metres outside the cloth per row, keel = how far the middle stands out,
    drop = how much lower the middle of the lower edge hangs, sweep = how much the upper corners rise"""
    s = np.linspace(-1, 1, cols); zs = np.asarray(zs, float); TH = mid + np.broadcast_to(half, len(zs))[:, None] * s; P = skin(TH, zs, 0, hang); n = nr(TH); k = np.linspace(0, 1, len(zs))[:, None]
    P = P + n * (np.broadcast_to(off, len(zs))[:, None] + keel * (1 - np.abs(s)) ** 1.6 * np.sin(np.pi * np.clip(k * .9 + .1, 0, 1)) - .006 * np.abs(s) ** 6)[..., None]; P[..., 2] += sweep * s ** 2 * (1 - k) - drop * (1 - s ** 2) * k ** 3
    slab(P, thick, r, "plate", part_uv(len(zs), cols, np.linalg.norm(np.diff(P[len(P) // 2], axis=0), axis=1).sum()) if narrow else None, nrm=n)
    if rim: tube(hoop(P), rim, rimof or S.p.S1, "rim", 5, 8)
    return P, n


def belt(z, off, hw, r, wave=0.0, v=5): th = np.linspace(-np.pi, np.pi, 81); P = skin(th[None], np.array([z]), off, False)[0]; P[:, 2] += wave * np.sin(th * 2 + z * 60); band(P, nr(th), hw, r, v=v); return P, nr(th)


def brace(sd, xf, zf, zb, hw, off, r, xs=.118, xb=.070, over=(), n=64):
    """a strap from the breast (xf, zf) over the shoulder at xs and down the back to (xb, zb), lying on the shirt and on the grids named in over"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    mw = S.shirt.matrix_world; T = [BVHTree.FromPolygons([mw @ v.co for v in S.shirt.data.vertices], [tuple(f.vertices) for f in S.shirt.data.polygons])]
    for G in over: a, b = G.shape[:2]; T.append(BVHTree.FromPolygons([Vector(q) for q in G.reshape(-1, 3)], [(i * b + j, i * b + j + 1, i * b + b + j + 1, i * b + b + j) for i in range(a - 1) for j in range(b - 1)]))
    zc, yc = 1.36, .035; ways = [(z, 0.) for z in np.linspace(zf, zc, max(int((zc - zf) / .012), 2))] if zf < zc else []; f0 = 0. if zf < zc else math.asin(min((zf - zc) / .16, .9)); ways += [(zc, x) for x in np.linspace(f0, np.pi, 90)] + [(z, np.pi) for z in np.linspace(zc, zb, 26)[1:]]
    k = np.linspace(0, 1, len(ways)); xx = np.interp(k, [0, .32, .55, 1], [xf, xs, xs, xb]); xx = np.convolve(np.pad(xx, 9, "edge"), np.ones(19) / 19, "valid"); R, D = [], []
    for (z, f), x in zip(ways, xx):
        d = Vector((0, -math.cos(f), math.sin(f))); c = Vector((sd * x, yc, z)); hit = [.45 - h[3] for h in (t.ray_cast(c + d * .45, -d, .45) for t in T) if h[0]]; R.append(max(hit) if hit else (R[-1] if R else .12)); D.append((c, d))
    R = np.array(R); R = np.max([np.roll(np.pad(R, 3, "edge"), s)[3:-3] for s in (-2, 0, 2)], 0); R = np.convolve(np.pad(R, 4, "edge"), np.ones(9) / 9, "valid"); C = np.array([np.array(c) + np.array(d) * a for (c, d), a in zip(D, R)])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; C = np.stack([np.interp(np.linspace(0, L[-1], n), L, C[:, i]) for i in range(3)], -1); N_ = []
    for q in C: h = min((t.find_nearest(Vector(q)) for t in T), key=lambda h: h[3]); m = np.array(h[1]); N_.append(m if m @ (q - np.array([sd * .10, yc, min(q[2], zc)])) > 0 else -m)
    N_ = np.array(N_); N_ = unit(np.stack([np.convolve(np.pad(N_[:, i], 5, "edge"), np.ones(11) / 11, "valid") for i in range(3)], -1)); band(C + N_ * off, N_, hw, r, v=5); return C, N_


def on_body(a, z, off): return skin(np.array([[a]]), np.array([z]), off, False)[0, 0]


def panel(mid, half, z0, z1, off, r, flare=.030, ruffle=.012, waves=9, grow=.10, rows=24, cols=23, hem=None, thick=.004, point=0.0, edge=None, notch=0.0):
    """a hanging piece of cloth over the hips: half = its half angle, point = how much lower its middle ends; hem: a cord along the lower edge, edge: along both sides"""
    zs, s, k = np.linspace(z0, z1, rows), np.linspace(-1, 1, cols), np.linspace(0, 1, rows)[:, None]; T = np.broadcast_to(mid + half * s[None] * (1 + grow * k), (rows, cols)); P = skin(T, zs, off); n = nr(T); P = P + n * (k ** 1.15 * (flare + ruffle * np.sin(T * waves + mid)))[..., None]; P[..., 2] -= k ** 2 * point * (1 - np.abs(s) ** 1.5) - k * notch * np.sin(s * 11 + mid)
    slab(P, thick, r, "panel", None, n)
    if hem: tube(P[-1] + n[-1] * .001, .0034, hem, "hem", 5, 6)
    if edge: [tube(P[:, e] + n[:, e] * .001, .0030, edge, "hem", 5, 6) for e in (0, -1)]
    return P, n


def lapel(sd, a0, a1, z0, z1, hw, off, r, rim=None, v=1):
    """a band from the neck slantwise over the breast to the belt"""
    k = np.linspace(0, 1, 28); a, z = sd * (a0 + (a1 - a0) * k), z0 + (z1 - z0) * k; C = np.concatenate([skin(np.array([[x]]), np.array([y]), off, False)[0] for x, y in zip(a, z)]); n = nr(a); band(C, n, hw, r, "sash", thick=.004, v=v)
    if rim: b = unit(np.cross(n, unit(np.gradient(C, axis=0)))); [tube(C + b * (hw * e) + n * .001, .0028, rim, "rim", 5, 9) for e in (-1, 1)]


def collar(z0, z1, off, r, rim=None, flare=0.0):
    th = np.linspace(-np.pi, np.pi, 61); z = np.linspace(z1, z0, 7); P = skin(np.broadcast_to(th, (7, 61)), z, off, False) + nr(np.broadcast_to(th, (7, 61))) * (flare * np.linspace(1, 0, 7) ** 2)[:, None, None]; slab(P, .005, r, "collar", None, np.broadcast_to(nr(th), P.shape))
    if rim: tube(P[0], .0050, rim, "rim", 7, 9)
    return P


d1 = (B.A1 - B.A0).normalized(); up0 = Vector((.42, -.05, 1)); up0 = (up0 - d1 * up0.dot(d1)).normalized(); fw = d1.cross(up0)
def on_sh(sd, t, a, r): return np.array(B.A0 + d1 * t + (up0 * math.cos(a) + fw * math.sin(a)) * r) * [sd, 1, 1]       # a point round the shoulder: t metres down the arm, a = 0 on top, + to the front
def out_sh(sd, a, k=0.0): return np.array(up0 * math.cos(a) + fw * math.sin(a) + d1 * k) * [sd, 1, 1]


def lames(sd, rows, r, r_top=None, rim=.0046, mid=0.0):
    """shoulder plates, the lowest first: (t0, t1, r0, r1, half width) each"""
    for i, (t0, t1, r0, r1, wd) in enumerate(rows):
        x = np.linspace(0, 1, 9); ph = np.linspace(-wd, wd, 25) + mid; G = np.array([[on_sh(sd, t0 + (t1 - t0) * q + .020 * math.cos(p) * q, p, (r0 + (r1 - r0) * math.sin(q * math.pi / 2) ** .8) * (1 + .05 * math.exp(-(p / .25) ** 2) * q)) for p in ph] for q in x]); nn = np.array([[out_sh(sd, p) for p in ph]] * 9)
        top = i == len(rows) - 1; slab(G, .006, r_top if top and r_top else r, "plate", None if top else part_uv(9, 25, wd * 2 * r1), nn); tube(hoop(G), rim, S.p.S1, "rim", 5, 8)


# ---------------------------------------------------------------- the head
ZC, TOP = 1.762, .142


def head(a, z, off=0.0, keel=0.0):
    """a point of the helm: a = 0 in front, + to the wearer's left; keel = how far the middle of the face stands out"""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.clip((z - ZC) / TOP, 0, 1); s = np.sqrt(np.clip(1 - q ** 2.3, 0, 1)); d = np.clip((ZC - z) / .19, 0, 1.3); front = np.cos(a) > 0
    rx = (.121 - .012 * d) * s; ry = np.where(front, .150 - .028 * d, .152 - .022 * d) * s; m = keel * np.exp(-(a / .42) ** 2) * (1 - .5 * d)
    return np.stack([(rx + off) * np.sin(a), -(ry + off + m) * np.cos(a) - .002, z + off * np.sqrt(1 - s ** 2 + 1e-9)], -1)


def hn(P): return unit(P - np.array([0, 0, ZC - .02]))


def skull(low, off, r, rows=20, cols=61, span=np.pi, mid=0.0, thick=.006, rim=.0044, keel=0.0, fold=0.0, uvs=None):
    """a cap from the crown down to low(a), over the angles mid - span .. mid + span"""
    a = mid + np.linspace(-span, span, cols); k = np.linspace(0, 1, rows)[:, None]; top = ZC + TOP * .9995; z = top - (top - np.broadcast_to(low(a), a.shape)[None]) * k ** 1.35; P = head(a[None], z, off, keel * k); n = hn(P)
    P = P + n * (fold * (np.sin(a * 6 + 5 * k) + .5 * np.sin(a * 11 - 7 * k)) * k)[..., None]; P[0] = P[0].mean(0); slab(P, thick, r, "skull", np.stack(np.broadcast_arrays(.5 + .47 * np.linspace(-1, 1, cols)[None], .985 - .97 * k), -1), n)
    if rim: tube(P[-1], rim, S.p.S1, "rim", 7, 8)
    return P, n


def dark_inside(r, off=-.010, low=1.600):
    a, z = np.linspace(-np.pi, np.pi, 41), np.concatenate([np.linspace(low, ZC, 9), ZC + TOP * np.sin(np.linspace(0, 1.5, 9))[1:]]); P = head(a[None], z[:, None], off); grid(P, np.stack([np.stack([np.array(put(r, .3 + .4 * j / 40, .3 + .4 * i / 16)) for j in range(41)]) for i in range(17)]), "dark")


def cowl(r, drop=.0, wide=1.0, off=0.0, hem=None):
    """folds of cloth from the jaw over the shoulders' root"""
    th, q = np.linspace(-np.pi, np.pi, 73), np.linspace(0, 1, 22)[:, None]; R = np.interp(q, [0, .22, .5, .8, 1], [.104, .124, .134, .168, .206]) * wide + off; z = np.interp(q, [0, .22, .5, .8, 1], [1.668, 1.640, 1.585, 1.525, 1.492]) - drop * q - .014 * np.cos(th[None]) * q - .016 * np.exp(-(th[None] / .5) ** 2) * q
    f = .010 * np.sin(q * 17 + .9 * np.cos(th[None]) + .5 * np.sin(2 * th[None])) + .004 * np.sin(7 * th[None] + 6 * q) * q; P = np.stack(np.broadcast_arrays((R + f) * np.sin(th[None]) * (1 + .16 * q), .030 - (R + f) * np.cos(th[None]) * (.98 - .12 * q), z), -1); slab(P, .005, r, "cowl", None, np.broadcast_to(unit(np.stack([np.sin(th), -np.cos(th), .4 + 0 * th], -1))[None], P.shape))
    if hem: tube(P[-1] + [0, 0, .004], .0030, hem, "hem", 5, 3)
    return P


def petal(p, d, n, ln, wd, r, curl=.25, cup=.25, lift=0.0, thick=.003, rib=None, ribr=.0024, rows=14, cols=9, sharp=.55, wave=0.0, edge=None):
    """a flower's petal from p along d; n = its inner side, towards which it is cupped; curl: its tip bends away from n"""
    d, n = unit(d), np.asarray(n, float); n = unit(n - d * n.dot(d)); k = np.linspace(0, 1, rows); C = np.array(p) + d * (ln * k)[:, None] + n * (ln * (lift * np.sin(k * 2.2) - curl * k ** 2.4))[:, None]; T = unit(np.gradient(C, axis=0)); N_ = unit(np.cross(np.cross(T, n), T)); w = wd * (np.sin(np.pi * np.clip(.14 + .86 * k ** .9, 0, 1)) ** sharp * (1 - .02) + .02)
    G = leafy(C, unit(np.cross(T, N_)) * w[:, None], N_, r, "petal", -cup, wave, thick, cols=cols, rib=rib, ribr=ribr)
    if edge: tube(np.concatenate([G[:, 0], G[::-1, -1]]), ribr * .9, edge, "rim", 5, 8)
    return C


def head_and_neck_weight(c): u = float(sm(c.z, 1.56, 1.665)); return {"j017": max(u, .001), "j016": 1 - u}


# ---------------------------------------------------------------- the limbs
def reach(c, d, far=.17): h = S.half.ray_cast(c + d * far, -d, far); return (h[0] - c).dot(d) if h[0] else None


def wrap(axis, d1_, d2_, mid, wide, off, r, rows=8, cols=21, belly=0.0, drop=0.0, keel=0.0, rimr=.0036, thick=.005, amount=.24):
    """a plate round a limb: axis(k) = its middle line from the upper edge (k 0) to the lower (k 1); mid, wide = the angle it faces, its half width"""
    aa, kk = np.linspace(-wide, wide, cols), np.linspace(0, 1, rows); D = [d1_ * math.cos(mid + a) + d2_ * math.sin(mid + a) for a in aa]; R = np.array([[reach(axis(k), d) or np.nan for d in D] for k in kk]); m = np.nanmedian(R); R = np.where(np.isnan(R), m, np.clip(R, m * .75, m * 1.35))
    for _ in range(5): R[:, 1:-1] = np.maximum(R[:, 1:-1], 0) * .4 + .3 * (R[:, :-2] + R[:, 2:]); R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    down = unit(np.array(axis(1.0) - axis(0.0))); G = np.array([[np.array(axis(k) + d * (R[i, j] + off + belly * math.sin(math.pi * min(k * .8 + .15, 1)) + keel * math.exp(-(a / (.35 * wide)) ** 2))) + down * (drop * (1 - (a / wide) ** 2) * k ** 2) for j, (a, d) in enumerate(zip(aa, D))] for i, k in enumerate(kk)])
    nn = np.broadcast_to(np.array([list(d) for d in D])[None], G.shape); s = min(np.linalg.norm(np.diff(G[rows // 2], axis=0), axis=1).sum() / amount, .96); u0 = .5 - s / 2; slab(G, thick, r, "plate", np.stack(np.meshgrid(np.linspace(u0, u0 + s, cols), np.linspace(.98, .02, rows)), -1), nn)
    if rimr: tube(hoop(G), rimr, S.p.S1, "rim", 5, 8)
    return G


def coil(axis, d1_, d2_, a0, a1, k0, k1, hw, off, r, n=60, thick=.0035, wave=0.0, part="wrap"):
    """a band laid round a limb from the angle a0 to a1 while it goes from k0 to k1 along axis; hw = half its width"""
    ln = unit(np.array(axis(1.0) - axis(0.0))); A_, KK = np.linspace(a0, a1, n), np.linspace(k0, k1, n); D = [d1_ * math.cos(a) + d2_ * math.sin(a) for a in A_]; R = np.array([[reach(axis(k) + Vector(ln * hw * x), d) or np.nan for x in (-1, 0, 1)] for k, d in zip(KK, D)]); m = np.nanmedian(R); R = np.nanmax(np.where(np.isnan(R), m, np.clip(R, m * .7, m * 1.4)), axis=1)
    for _ in range(4): R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    P = np.array([np.array(axis(k) + d * (R[i] + off)) for i, (k, d) in enumerate(zip(KK, D))]); cs = np.linspace(-1, 1, 5); dd = np.array([list(d) for d in D]); v = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1)]) / .24 % 2; v = np.where(v < 1, v, 2 - v)
    G = np.stack([P + ln * (hw * x + wave * np.sin(A_ * 3.1 + x)[:, None]) + dd * (.0016 * (1 - x * x)) for x in cs]); slab(G, thick, r, part, np.stack(np.broadcast_arrays(cs[:, None] * .47 + .5, .02 + .96 * v[None]), -1), np.broadcast_to(dd, G.shape)); return P, dd


def hand_lames(n, r, spread=.027, rim=.0026):
    """plates over the back of the hand, from the wrist to the knuckles"""
    DOWN = -S.UP
    for i in range(n):
        t0, wd = -.012 + spread * i, (.036, .041, .043, .043)[i]; ss, kk = np.linspace(-1, 1, 13), np.linspace(0, 1, 5); H = np.full((5, 13), np.nan)
        for a, k in enumerate(kk):
            for b, s in enumerate(ss):
                h = S.half.ray_cast(S.W + DOWN * (t0 + .038 * k) + S.SIDE * (wd * s) + S.OUT * .15, -S.OUT, .20)
                if h[0]: H[a, b] = (h[0] - S.W).dot(S.OUT)
        md = np.nanmedian(H); H = np.where(np.isnan(H), md - .012, np.clip(H, md - .014, md + .012))
        for _ in range(4): H[:, 1:-1] = .5 * H[:, 1:-1] + .25 * (H[:, :-2] + H[:, 2:])
        G = np.array([[np.array(S.W + DOWN * (t0 + .038 * k + .006 * (1 - s * s) * k) + S.SIDE * (wd * s) + S.OUT * (H[a, b] + .0055 + .0022 * (n - 1 - i) + .003 * k)) for b, s in enumerate(ss)] for a, k in enumerate(kk)]); slab(G, .004, r, "plate", np.stack(np.meshgrid(np.linspace(.3, .66, 13), np.linspace(.98, .02, 5)), -1), np.broadcast_to(np.array(S.OUT), G.shape))
        if rim: tube(hoop(G), rim, S.p.S1, "rim", 5, 9)


def on_hand(t, s, lift=.002):
    """a point on the back of the hand, t metres past the wrist, s across -> point, normal"""
    h = S.half.ray_cast(S.W - S.UP * t + S.SIDE * s + S.OUT * .15, -S.OUT, .20)
    if not h[0]: return None
    n = h[1] if h[1].dot(S.OUT) > 0 else -h[1]; return np.array(h[0] + n * lift), np.array((n + S.OUT * .3).normalized())


def knee(r, wide=1.35, tall=.062, off=.012, keel=.016):
    K_, f, s, d = S.KNEE, S.F, S.S, S.D; aa, bb = np.linspace(-wide, wide, 21), np.linspace(-1, 1, 13); r0 = (reach(K_, f) or .06) + off
    G = np.array([[np.array(K_ + f * (r0 * math.cos(a) * (1 - .10 * b * b) + keel * math.exp(-(a * a + b * b * 1.5) * 2.2)) + s * ((r0 + .008) * math.sin(a) * (1 - .16 * b * b)) - d * (b * tall * (1 - .22 * (a / wide) ** 2))) for a in aa] for b in bb])
    for i, b in enumerate(bb[bb < .1]):                              # its upper edge stands clear of the thigh's leather
        for j, a in enumerate(aa): o = f * math.cos(a) + s * math.sin(a); c = K_ + d * (Vector(G[i, j]) - K_).dot(d); lack = (reach(c, o) or 0) + .019 + .009 * float(sm(-b, .2, 1)) - (Vector(G[i, j]) - c).dot(o); G[i, j] += np.array(o) * max(lack, 0) * float(sm(-b, -.1, .45))
    slab(G, .006, r, "plate", None, unit(G - np.array(K_))); tube(hoop(G), .0042, S.p.S1, "rim", 6, 8); return r0


# ---------------------------------------------------------------- opening and closing a piece
def begin(folder, piece):
    S.dir, S.piece, S.p = folder, piece, NS(**places.of(piece)); S.out = os.path.join(folder, "tex_src", piece); [os.makedirs(os.path.join(folder, d), exist_ok=True) for d in ("glb", "work")]
    K.use(ROPE=S.p.S3, IRON=S.p.S1, STRAND=S.p.S3, WHEAT=S.p.S1); bpy.ops.wm.read_factory_settings(use_empty=True); kind = places.of(piece)
    S.kind = "chest" if kind is places.CHEST else "head" if kind is places.HEAD else "limb" if kind is places.LIMB else "weapon"
    if S.kind == "weapon": bpy.context.scene.world = bpy.data.worlds.new("w"); return S.p
    A_ = os.path.join(GEAR, "flameguard", "armour"); game = new(os.path.join(A_, "game_%s.glb" % ({"head": "head", "chest": "chest"}.get(S.kind) or piece))); S.arm = next(o for o in game if o.type == "ARMATURE"); S.arm.data.pose_position = "REST"
    keep = next((o for o in game if o.type == "MESH" and o.name.startswith("armor")), None) if S.kind == "limb" else None
    for o in game:
        if o.type == "MESH" and o is not keep: bpy.data.objects.remove(o, do_unlink=True)
    if S.kind == "chest": _chest(A_)
    if S.kind == "limb": S.body = keep; _limb(piece)
    return S.p


def _chest(A_):
    p = S.p; S.shirt = suit(p.TORSO, p.SLEEVE_L, p.SLEEVE_R); S.legs = next(o for o in new(os.path.join(A_, "game_legs.glb")) if o.type == "MESH" and "legs" in o.name)
    W = Vector((.521, .077, 1.044)); UP = (Vector((.351, .116, 1.235)) - W).normalized(); inv = S.shirt.matrix_world.inverted()          # the sleeve lies close under the bracers
    for v in S.shirt.data.vertices:
        q = S.shirt.matrix_world @ v.co; s = 1 if q.x > 0 else -1; q.x *= s; k = (q - W).dot(UP)
        if q.x > .30 and k < .235:
            ax = W + UP * k; d = q - ax; lim = .034 + .012 * float(sm(k, .02, .16)) + .030 * float(sm(k, .17, .235))
            if d.length > lim: q = ax + d * ((lim + .06 * (d.length - lim)) / d.length); q.x *= s; v.co = inv @ q
    S.shirt.data.update(); legs_of(S.legs)


def _limb(which):
    body, p = S.body, S.p; J = {b.name.split("_")[0]: S.arm.matrix_world @ b.head_local for b in S.arm.data.bones}; bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); bpy.context.view_layer.objects.active = body
    b = bmesh.new(); b.from_mesh(body.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(body.data); b.free(); m = body.modifiers.new("fine", "SUBSURF"); m.levels = 1; body.modifiers.move(len(body.modifiers) - 1, 0); bpy.ops.object.modifier_apply(modifier="fine")
    me = body.data; mw = body.matrix_world.copy(); S.E, S.W = Vector((-.351, .116, 1.235)), Vector((-.521, .077, 1.044)); S.UP = (S.E - S.W).normalized(); o = Vector((-1, .15, .10)); S.OUT = (o - S.UP * o.dot(S.UP)).normalized(); S.SIDE = S.UP.cross(S.OUT)
    S.X, S.Y, S.Z = Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)); S.HIP, S.KNEE, S.FOOT = (right(J[k]) for k in ("j006", "j007", "j008")); S.D = (S.HIP - S.KNEE).normalized(); S.F = (S.Y - S.D * S.Y.dot(S.D)).normalized(); s = S.D.cross(S.F); S.S = s if s.x < 0 else -s
    if which == "hands":                                              # the glove's cuff: wide enough for the sleeve
        nn = [(mw.to_3x3() @ v.normal) for v in me.vertices]; inv = mw.inverted()
        for v in me.vertices:
            c = mw @ v.co; q = right(c); t = (q - S.W).dot(S.UP); vn = nn[v.index]; vn = Vector((vn.x if c.x < 0 else -vn.x, vn.y, vn.z))
            if t > .01:
                ax = S.W + S.UP * t; d = q - ax; r = d.length; k = float(sm(t, .01, .06)); want = .046 + .024 * float(sm(t, .04, .22)) - (.005 if vn.dot(d) < -.3 * r else 0); q = ax + d * ((r * (1 - k) + want * k) / r); v.co = inv @ Vector((q.x if c.x < 0 else -q.x, q.y, q.z))
        me.update()
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    uvl = me.uv_layers.new(name="UVMap"); P0 = [mw @ v.co for v in me.vertices]; Z0, Z1 = min(q.z for q in P0), max(q.z for q in P0)
    legx = lambda z: (S.KNEE + (S.HIP - S.KNEE) * ((z - S.KNEE.z) / (S.HIP.z - S.KNEE.z))) if z > S.KNEE.z else (S.FOOT + (S.KNEE - S.FOOT) * ((z - S.FOOT.z) / (S.KNEE.z - S.FOOT.z)))
    for f_ in me.polygons:
        f_.use_smooth = True; Q = [right(P0[me.loops[li].vertex_index]) for li in f_.loop_indices]; c = sum(Q, Vector()) / len(Q); n = (Q[1] - Q[0]).cross(Q[2] - Q[0]); n = n if P0[f_.vertices[0]].x < 0 else -n; n = n.normalized() if n.length else n
        if which == "hands":
            t = (c - S.W).dot(S.UP); rad = c - S.W - S.UP * t; back = (rad if t > .02 else n).dot(S.OUT) > 0
            for li, q in zip(f_.loop_indices, Q): uvl.data[li].uv = put(p.L_A if back else p.L_B, min(max(.5 + (q - S.W).dot(S.SIDE) / .20, .01), .99), min(max(((q - S.W).dot(S.UP) + .235) / .47, .005), .995))
        elif which == "feet" and n.z < -.8 and c.z < .02:
            for li, q in zip(f_.loop_indices, Q): uvl.data[li].uv = put(p.L_SOLE, min(max((q.x + .265) / .18, .02), .98), min(max((q.y + .195) / .37, .02), .98))
        else:
            shaft = which == "legs" or c.z > .125; f = (lambda q: math.atan2(q.x - legx(q.z).x, -(q.y - legx(q.z).y))) if shaft else (lambda q: math.atan2(q.z - .030, q.x + .172)); a0 = f(c)
            for li, q in zip(f_.loop_indices, Q):
                a = f(q); a += TAU * round((a0 - a) / TAU); x = min(max(.04 + .92 * (a / TAU + .5), 0), 1); uvl.data[li].uv = put(p.L_A, x, min(max((q.z - Z0) / (Z1 - Z0) if which == "legs" else (q.z - .10) / .37, .005), .995)) if shaft else put(p.L_B, x, min(max((q.y + .195) / .37, .01), .99))
    S.half = BVHTree.FromPolygons(P0, [tuple(q.vertices) for q in me.polygons if P0[q.vertices[0]].x < .002])


arm_ax = lambda t0, t1: line(S.W + S.UP * t0, S.W + S.UP * t1)       # along the forearm, metres above the wrist
shin_ax = lambda z0, z1: (lambda k: Vector((-.153, .062, z0 + (z1 - z0) * k)))
foot_ax = lambda y0, y1: (lambda k: Vector((-.172 + .008 * k, y0 + (y1 - y0) * k, .022)))
thigh_ax = lambda k0, k1: (lambda k: S.KNEE + (S.HIP - S.KNEE) * (k0 + (k1 - k0) * k))


def _join(objs, name, mat):
    for o in objs: o.data.materials.clear(); o.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    objs[0].name = name; return objs[0]


def _light_up(mat):
    """the glow in the previews"""
    e = np.load(os.path.join(S.out, "emissive_linear.npy")); n1 = e.shape[0]; im = bpy.data.images.new("glow", n1, n1, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.concatenate([e, np.ones((n1, n1, 1), np.float32)], -1).ravel().astype(np.float32))
    t = mat.node_tree; n = t.nodes.new("ShaderNodeTexImage"); n.image = im; q = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); t.links.new(n.outputs[0], q.inputs["Emission Color"]); q.inputs["Emission Strength"].default_value = 1.0


def _tuck(extra):
    """the glove or boot under the plates drawn in wherever it would come through them (both sides alike)"""
    if S.piece not in ("hands", "feet"): return
    tree = BVHTree.FromPolygons([extra.matrix_world @ v.co for v in extra.data.vertices], [tuple(f.vertices) for f in extra.data.polygons]); mw = S.body.matrix_world; inv = mw.inverted(); n = 0
    for v in S.body.data.vertices:
        c = mw @ v.co; q = right(c)
        if S.piece == "hands":
            t = (q - S.W).dot(S.UP); a = S.W + S.UP * t
            if t < .02: continue
        else:
            if q.z < .135: continue
            a, b = (S.KNEE, S.HIP) if q.z > S.KNEE.z else (S.FOOT, S.KNEE); a = a + (b - a) * ((q.z - a.z) / (b.z - a.z))
        d = q - a; r = d.length
        if r < .01: continue
        d /= r; h = tree.ray_cast(a + d * (r * .45), d, r * .55 + .004)
        if h[0]: q = a + d * (r * .45 + h[3] - .004); v.co = inv @ Vector((q.x if c.x < 0 else -q.x, q.y, q.z)); n += 1
    S.body.data.update(); print("KIT tucked", n)


def end(strength=.58, views=None, target=None, dist=None, size=900, weight=None):
    k, piece = S.kind, S.piece; extra = build("extra"); mat = bpy.data.materials.new("game_material_0"); own = np.zeros((N, N), bool); mine = ()
    if k == "chest": weigh_parts(extra, S.arm); weigh(S.shirt, S.arm, lambda c: w_of(c, True)); o = _join([extra, S.shirt], "chest", mat); mine = (S.p.TORSO, S.p.SLEEVE_L, S.p.SLEEVE_R)
    elif k == "limb":
        _tuck(extra); L = extra.copy(); L.data = extra.data.copy(); bpy.context.collection.objects.link(L); L.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); L.data.flip_normals()
        def w(s):
            def hands(c): u = float(sm((right(c) - S.W).dot(S.UP), .005, .05)); return {("j072" if s else "j042"): u, ("j073" if s else "j043"): 1 - u}
            def feet(c): u = float(sm(c.z, .09, .16)); return {("j007" if s else "j003"): u, ("j008" if s else "j004"): 1 - u}
            def legs(c): u = float(sm(c.z, S.KNEE.z - .05, S.KNEE.z + .07)); return {("j006" if s else "j002"): u, ("j007" if s else "j003"): 1 - u}
            return {"hands": hands, "feet": feet, "legs": legs}[piece]
        weigh(extra, S.arm, w(True)); weigh(L, S.arm, w(False)); o = _join([S.body, extra, L], piece, mat); mine = (S.p.L_A, S.p.L_B)
    else:
        o = _join([extra], piece, mat)
        if k == "head":
            def w(c): u = float(sm(c.z, 1.56, 1.665)); low = float(sm(c.z, 1.55, 1.48)); return {j: v for j, v in {"j017": u, "j016": (1 - u) * (1 - low), "j015": (1 - u) * low}.items() if v > 0}
            weigh(o, S.arm, weight or w)
    for r in mine: own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True
    tb, _ = textured(mat, S.out, 2); _light_up(mat); shade(o, mat, S.out, own, tb=tb, strength=strength, dist=.10 if k == "chest" else .05)
    if k == "weapon": bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(S.dir, "glb", piece + ".glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True)
    else: export(os.path.join(S.dir, "glb", piece + "_rigged.glb"), [o], S.arm)
    print("KIT", piece, len(o.data.vertices), "points", sum(len(q.vertices) - 2 for q in o.data.polygons), "triangles"); light(); X = os.path.join(S.dir, "work", piece + "_%s.png")
    if BEFORE_SHOTS: BEFORE_SHOTS(mat)
    if k == "chest": plain(S.legs, (.055, .048, .042))
    if k == "head":
        me = bpy.data.meshes.new("h"); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=16, radius=1); b.to_mesh(me); h = bpy.data.objects.new("h", me); bpy.context.collection.objects.link(h); h.scale = (.078, .100, .118); h.location = (0, 0, 1.745); plain(h, (.42, .26, .18))
    V_ = [("front", (0, -1, .08)), ("tq", (.85, -1, .20)), ("side", (-1, -.1, .10)), ("back", (.25, 1, .20))]
    if k == "limb": V_ = [("front", (0, -1, .15)), ("tq", (-.9, -1, .35)), ("side", (-1, .1, .05)), ("back", (.7, .5, -.5) if piece == "hands" else (.4, 1, .4))]
    tg, ds = {"chest": ((0, .02, 1.12), 3.2), "head": ((0, 0, 1.76), 1.9), "hands": ((-.50, .08, 1.0), 1.15), "feet": ((0, 0, .23), 2.0), "legs": ((0, .03, .62), 2.9), "weapon": ((0, 0, .3), 2.5)}[k if k != "limb" else piece]
    shoot([(X % n, d) for n, d in views or V_], target or tg, dist or ds, size); print("KIT done")


# ---------------------------------------------------------------- weapons (grip at the origin, z up, the striking side towards -y)
def shaft(z0, z1, r, place, sway=0.0, swell=.0016, vs=1.4, flat=1.0):
    """a bar of wood or metal along z"""
    z = np.linspace(z0, z1, max(int((z1 - z0) / .025), 6)); loft(np.stack([0 * z, sway * np.sin(z * 3.1), z], -1), X_, Y_, r + swell * np.sin(z * 17), (r + swell * np.sin(z * 17)) * flat, place, "shaft", vs)


def grip(z0, z1, r, place, rimplace=None, flat=1.15, turns=9, sway=0.0):
    z = np.linspace(z0, z1, 40); b = 1 + .05 * np.abs(np.sin(np.linspace(0, turns * np.pi, 40))); loft(np.stack([0 * z, sway * np.sin(z * 3.1), z], -1), X_, Y_, r * b, r * flat * b, place, "grip", 5)
    for e in (z0, z1): ring((0, sway * math.sin(e * 3.1), e), Z_, r * 1.03, r * .19, rimplace or S.p.S1, r * flat * 1.03, up=(0, -1, 0))


def lathe(prof, place, c=(0, 0, 0), d=(0, 0, 1), seg=18, part="turned"): turned(prof, part, place, at(c, d), seg)


def blade(edge, back, z, place, thick=.0055, bevel=.30, both=False, x=0.0, tip=.90):
    """a flat blade: edge(k), back(k) = y of its two lines at the heights z; sharp at the edge, or at both; v runs along it"""
    n = len(z); k = np.linspace(0, 1, n); q = np.array([0, bevel * .5, bevel, .5, 1 - bevel, 1 - bevel * .5, 1.0]) if both else np.array([0, bevel * .4, bevel, .7, 1.0]); t = thick * (np.array([.05, .55, 1, 1, 1, .55, .05]) if both else np.array([.05, .5, 1, 1, .9])); ed, bk = np.asarray(edge, float), np.asarray(back, float); zz = np.asarray(z, float); taper = np.interp(k, [0, tip, 1], [1, .9, .10])
    ez = zz[:, 1] if zz.ndim == 2 else zz; z0 = zz[:, 0] if zz.ndim == 2 else zz
    for s in (1, -1): grid(np.stack([np.stack([x + s * w * taper, ed + (bk - ed) * a, z0 + (ez - z0) * a], -1) for a, w in zip(q, t)]), np.stack([np.stack([np.array(put(place, .01 + .98 * a, .02 + .96 * y)) for y in k]) for a in q]), "blade", s > 0)
    if not both: grid(np.stack([np.stack([x + s * t[-1] * taper, bk, ez], -1) for s in (1, -1)]), np.stack([np.stack([np.array(put(place, .97, .02 + .96 * y)) for y in k])] * 2), "blade", True)
    G = np.stack([np.stack([np.array([x + s * w, ed[0] + (bk[0] - ed[0]) * a, z0[0] + (ez[0] - z0[0]) * a]) for a, w in zip(q, t)]) for s in (1, -1)]); face(G, np.stack([np.stack([np.array(put(place, .3 + .4 * a, .03)) for a in q])] * 2), np.broadcast_to(-Z_, G.shape), "blade")


def shield_back(cy, cz, x=.118):
    """the hand's bar on two feet, no straps"""
    lathe([(.0115, -.062), (.0140, -.050), (.0128, 0), (.0140, .050), (.0115, .062)], S.p.S3, seg=14)
    for sd in (1, -1): g = np.linspace(0, 1, 9); tube(np.stack([x * g ** 1.3, 0 * g, sd * (.058 + .030 * np.sin(g * 1.5))], -1), .0105, S.p.S1, "grip", 9, 8); lathe([(.030, -.012), (.030, .006), (.022, .012), (0, .014)], S.p.S1, (x - .012, 0, sd * .088), (-1, 0, 0), 16)


SHIELD_V = [("front", (1, 0, .04)), ("tq", (1, -.75, .18)), ("side", (.05, -1, .02)), ("back", (-1, .3, .10))]; EDGE_V = [("front", (1, 0, .02)), ("tq", (.8, -.8, .15)), ("side", (.12, -1, .02)), ("back", (.7, .9, .3))]; FACE_V = [("front", (0, -1, .02)), ("tq", (.8, -.8, .15)), ("side", (1, .02, .02)), ("back", (.5, 1, .3))]


# ---------------------------------------------------------------- the sea (zone 6)
def pearl(c, r, place, seg=14, d=(0, 0, 1)): lathe([(max(r * math.cos(x), 0), r * math.sin(x)) for x in np.linspace(-np.pi / 2, np.pi / 2, max(seg // 2 + 2, 6) if seg > 6 else 4)], place, c, d, seg, "pearl")


def beads(P, r, place, gap=2.25, cord=None, seg=6):
    """a string of pearls along the points P"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(int(L[-1] / (r * gap)), 1)
    for x in (np.arange(m) + .5) / m * L[-1]: pearl([np.interp(x, L, P[:, i]) for i in range(3)], r, place, seg)
    if cord: tube(P[::2] if len(P) > 12 else P, r * .30, cord, "cord", 4, 6)


def coral(c, d, L, r, place, seed=0, depth=3, spread=.62, n=None, rows=7, sides=7, knob=1.25):
    """a branch of coral from c along d that forks depth times; n = a way it keeps leaning to"""
    q = np.random.default_rng(abs(seed) + 7)

    def grow(c, d, L, r, k):
        d = unit(d); s = unit(np.cross(d, (0, .3, 1)) if abs(d[2]) < .95 else np.cross(d, (1, 0, 0))); t = np.cross(s, d); x = np.linspace(0, 1, rows)[:, None]; w = q.uniform(-.16, .16, 2); P = c + d * L * x + (s * w[0] + t * w[1]) * L * np.sin(x * np.pi * .8); last = k == 0
        R = r * np.interp(x[:, 0], [0, .5, 1], [1.12, .88, .80]); R = np.r_[R, r * .62 * knob, r * .08] if last else R; P = np.concatenate([P, P[-1:] + d * r * .75, P[-1:] + d * r * 1.15]) if last else P
        if last: R[-3] = r * knob * .92
        G = np.stack([P[i] + (s * np.cos(np.linspace(0, TAU, sides + 1))[:, None] + t * np.sin(np.linspace(0, TAU, sides + 1))[:, None]) * R[i] for i in range(len(P))]); v0, v1 = .97 - .94 * (depth - k) / (depth + 1), .97 - .94 * (depth - k + 1) / (depth + 1); grid(G, np.stack([np.stack([np.array(put(place, .03 + .94 * j / sides, v0 + (v1 - v0) * i / (len(P) - 1))) for j in range(sides + 1)]) for i in range(len(P))]), "coral")
        if last: return
        m = 2 if q.random() < .62 else 3; a0 = q.uniform(0, TAU)
        for i in range(m): a = a0 + TAU * i / m + q.uniform(-.5, .5); e = d + (s * math.cos(a) + t * math.sin(a)) * spread * q.uniform(.7, 1.3) + (0 if n is None else np.asarray(n, float) * .30); grow(P[-1], e, L * q.uniform(.55, .92), r * .78, k - 1)
    grow(np.asarray(c, float), np.asarray(d, float), L, r, depth)


def scallop(c, up, n, R, place, wide=1.12, ribs=9, dome=.30, curl=0.0, thick=.005, rows=15, rim=None, rimr=.0032, wave=.030, ears=None, rib=.030, flute=0.0, fine=4, sx=1.0, rs=6):
    """a fan shell: c = its hinge, up = the way it opens, n = the outer side; dome = how high it arches, flute: its edge waves like a giant clam's,
    fine = points to a rib, sx squeezes it sideways"""
    up, n = unit(up), np.asarray(n, float); n = unit(n - up * n.dot(up)); s = np.cross(up, n); cols = ribs * fine + 1; a = np.linspace(-wide, wide, cols); f = np.cos(np.linspace(-ribs * np.pi, ribs * np.pi, cols)) * (1 if ribs % 2 == 0 else -1); k = np.linspace(.04, 1, rows)[:, None]; g = (np.abs(a) / wide)[None]
    rad = R * k * (1 + wave * f[None] * k ** 2) * (1 - .10 * g ** 3); h = R * (dome * np.sin(np.pi * np.clip(.10 + .74 * k, 0, 1)) * (1 - .75 * g ** 2) + rib * f[None] * k ** .8 + flute * f[None] * k ** 4 - curl * k ** 3); P = np.array(c) + (up * np.cos(a)[None, :, None] + s * sx * np.sin(a)[None, :, None]) * rad[..., None] + n * h[..., None]
    slab(P, thick, place, "shell", np.stack(np.broadcast_arrays(.5 + .48 * a[None] / wide, .98 - .96 * k), -1), np.broadcast_to(n, P.shape))
    if rim: tube(P[-1], rimr, rim, "rim", rs, 9)
    if ears: [leafy(np.array(c) + s * sd * R * np.linspace(0, .22, 5)[:, None] + up * R * .05, np.broadcast_to(up, (5, 3)) * (R * .065 * np.linspace(1, .7, 5))[:, None], n, ears, "ear", cup=.05, thick=thick) for sd in (1, -1)]
    return P


def barnacles(c, n, r, place, count=5, spread=2.2, seed=0):
    q = np.random.default_rng(seed); n = unit(n); s = unit(np.cross(n, (0, .2, 1)) if abs(n[2]) < .9 else np.cross(n, (1, 0, 0))); t = np.cross(s, n)
    for i in range(count): x, a = r * spread * math.sqrt(q.random()), q.uniform(0, TAU); g = r * q.uniform(.55, 1.1); lathe([(g, -.2 * g), (g * .82, g * .35), (g * .52, g * .85), (g * .40, g * .80), (0, g * .35)], place, np.array(c) + (s * math.cos(a) + t * math.sin(a)) * x, n + (s * q.normal() + t * q.normal()) * .12, 8, "barnacle")


def strand(C, w, n, place, wave=.25, thick=.0012, rows=None, seed=0, part="strand", two=True):
    """a soft hanging ribbon along C (a tentacle, a frond of kelp), its edges frilled; w = half its width along it"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); n = np.broadcast_to(np.asarray(n, float), C.shape); s = unit(np.cross(T, n)); k = np.linspace(0, 1, len(C)); w = np.broadcast_to(w, len(C)); x = np.linspace(-1, 1, 5); ph = k * len(C) * .9 + seed
    G = C[:, None] + s[:, None] * (x[None] * w[:, None])[..., None] + n[:, None] * (w[:, None] * wave * np.abs(x[None]) ** 1.5 * np.sin(ph[:, None] + (x[None] > 0) * 2.1))[..., None]; uv = np.stack(np.broadcast_arrays(.5 + .47 * x[None], .98 - .96 * k[:, None]), -1); U_ = np.stack(put(place, uv[..., 0], uv[..., 1]), -1); nn = np.broadcast_to(n[:, None], G.shape); face(G, U_, nn, part)
    if two: face(G - nn * .0006, U_, -nn, part)


def sag(a, b, drop, n=17): k = np.linspace(0, 1, n)[:, None]; return np.array(a) * (1 - k) + np.array(b) * k - Z_ * drop * 4 * k * (1 - k)


def pipe(C, r, place, part="pipe", vs=5, n=9):
    """a tube whose frame turns along with it: no pinch where it runs straight up"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T[0], X_ if abs(T[0][0]) < .8 else Y_)); E1 = [e]
    for t in T[1:]: e = unit(e - t * e.dot(t)); E1.append(e)
    E1 = np.array(E1); r = np.broadcast_to(np.asarray(r, float), len(C)); loft(C, E1, np.cross(T, E1), r, r, place, part, vs, n, 1.0)
