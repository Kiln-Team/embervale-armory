"""The painter of the "_g" gloves. The hand is painted in space: every pixel knows where on the glove it lies (finger, metres from the knuckle, angle, or x and t on the back of the hand), so seams, folds and embroidery follow the shape
and go over the cuts of the flat piece. Heights are metres. save(kinds) puts the source's own picture above ours and writes what each place is made of for fine/paint.py. PYTHONPATH=$GEAR_WORK/py"""
import json, os
import numpy as np
from numba import njit
from PIL import Image, ImageDraw  # noqa
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator
from types import SimpleNamespace as NS
from gloveplaces import BODY, A_, B  # noqa
S = 2048; st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1)); unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12); PATCH = .00022      # metres a pixel in the small places
HERE = os.path.dirname(os.path.abspath(__file__)); D = NS()


@njit(cache=True)
def _raster(uv, n):
    who = np.full((n, n), -1, np.int32); bc = np.zeros((n, n, 3), np.float32)
    for t in range(len(uv)):
        a, b, c = uv[t, 0] * n - .5, uv[t, 1] * n - .5, uv[t, 2] * n - .5; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        for y in range(max(int(np.floor(min(a[1], b[1], c[1]))), 0), min(int(np.ceil(max(a[1], b[1], c[1]))), n - 1) + 1):
            for x in range(max(int(np.floor(min(a[0], b[0], c[0]))), 0), min(int(np.ceil(max(a[0], b[0], c[0]))), n - 1) + 1):
                l0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d; l1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d; l2 = 1 - l0 - l1
                if l0 >= -1e-3 and l1 >= -1e-3 and l2 >= -1e-3: who[y, x] = t; bc[y, x, 0] = l0; bc[y, x, 1] = l1; bc[y, x, 2] = l2
    return who, bc


def start(folder, src, old):
    """folder: <set>_g; src: the folder the cuff comes from; old: its places' kinds file (<set>_f/work/hands_kinds.json)"""
    D.dir, D.src, D.old = os.path.abspath(folder), os.path.abspath(src), os.path.abspath(old); D.base = np.zeros((S, S, 3), np.float32); D.h = np.zeros((S, S), np.float32); D.mpp = np.full((S, S), PATCH, np.float32); D.rough = np.full((S, S), .8, np.float32); D.metal = np.zeros((S, S), np.float32); D.emi = np.zeros((S, S, 3), np.float32); r = np.random.default_rng(3); D.G = [r.random((64, 64, 64)).astype(np.float32) for _ in range(3)]
    z = np.load(os.path.join(D.dir, "work", "geo.npz")); D.z = z; n = int(round(S * (BODY[2] - BODY[0]))); who, bc = _raster(z["UV"].astype(np.float64), S); inside = who >= 0; far, (iy, ix) = nd.distance_transform_edt(~inside, return_indices=True); m = far < 10; m[:, n:] = False; w = who[iy, ix][m]; k = bc[iy, ix][m][..., None]; mix = lambda A: (A[w] * k).sum(1).astype(np.float32); D.m = m; D.mpp[m] = 1 / float(z["pxm"])
    c = NS(P=mix(z["P"]), n=unit(mix(z["SN"])), FW=mix(z["FW"])); c.x, c.t, c.o = c.P.T; c.f = np.where(c.FW.max(1) > .5, c.FW.argmax(1), -1); c.s, c.a = np.full(len(c.x), -1., np.float32), np.zeros(len(c.x), np.float32); D.F = []
    for i in range(5):
        F = NS(**{q: z["F%d_%s" % (i, q)] for q in ("s", "C", "T", "back", "L")}); D.F.append(F); q = c.f == i
        if not q.any(): continue
        j = cKDTree(F.C).query(c.P[q])[1]; T = F.T[j]; v = c.P[q] - F.C[j]; h = (v * T).sum(1); v = v - T * h[:, None]; b = unit(F.back - T * (T @ F.back)[:, None]); e = np.cross(b, T); e = e * np.where(e @ (np.array([1., 0, 0]) if i < 4 else np.array([.7, 0, -.7])) < 0, -1, 1)[:, None]; c.s[q] = F.s[j] + h; c.a[q] = np.arctan2((v * e).sum(1), (v * b).sum(1))
    c.back = np.where(c.f >= 0, np.cos(c.a), np.where(c.t > .02, unit(np.stack([c.x, c.o + .004], -1))[:, 1], c.n[:, 2])); D.c = D.hand = c; c.m = m; c.size = len(c.x); print("GPAINT body pixels", c.size, "%.2f mm each" % (1000 / float(z["pxm"]))); return c


def patch(name, place):
    """from now on the brushes work on a piece that make.py laid with sheet(record=name): its pixels in space; hand() goes back"""
    g = D.z["S_" + name]; y, x = _box(place); u, v = uv2(place); m = np.zeros((S, S), bool); m[y, x] = True; q = np.stack([1 - v, u], -1).reshape(-1, 2); f = RegularGridInterpolator((g[:, 0, 1], g[0, :, 0]), g[..., 2:], bounds_error=False, fill_value=None)(q).astype(np.float32); c = NS(P=f[:, :3], n=unit(f[:, 3:]), m=m, size=len(f)); c.x, c.t, c.o = c.P.T; c.u, c.v = q[:, 1], q[:, 0]; c.f = np.full(c.size, -1); c.s, c.a = np.full(c.size, -1., np.float32), np.zeros(c.size, np.float32); c.back = np.ones(c.size, np.float32)
    w, h = (np.linalg.norm(np.diff(a, axis=0), axis=1).sum() for a in (g[len(g) // 2, :, 2:5], g[:, g.shape[1] // 2, 2:5])); D.mpp[m] = np.sqrt(w * h / m.sum()); c.wide, c.tall = w, h; c.rim = np.minimum(np.minimum(c.u, 1 - c.u) * w, np.minimum(c.v, 1 - c.v) * h); D.c = c; print("GPAINT", name, "%.0f x %.0f mm, %.2f mm a pixel" % (w * 1000, h * 1000, 1000 * D.mpp[m][0])); return c


def hand(): D.c = D.hand; return D.c


# ---------------------------------------------------------------- noise
def noise(size, g=0, stretch=(1, 1, 1), P=None): q = (D.c.P if P is None else P) / size * np.array(stretch); return nd.map_coordinates(D.G[g % 3], [(q[:, i] + 7.3 * i + 11 * g) for i in range(3)], order=1, mode="grid-wrap", output=np.float32)
def fbm(size, g=0, n=4, stretch=(1, 1, 1)): return sum(noise(size / 2 ** i, g + i, stretch) / 2 ** i for i in range(n)) / sum(1 / 2 ** i for i in range(n))
def ramp(cols, k): c = (np.array(cols, np.float32) / 255); x = np.clip(k, 0, 1) * (len(c) - 1); return np.stack([np.interp(x, np.arange(len(c)), c[:, i]) for i in range(3)], -1).astype(np.float32)


# ---------------------------------------------------------------- on the hand: everything takes and gives arrays of the hand's pixels
def leather(cols, seed=0, grain=1.0, soft=.0, rough=.72):
    """lays a skin of leather: mottled, pored, darker in the hollows"""
    c = D.c; k = .5 + .9 * (fbm(.045, seed) - .5) + .5 * (fbm(.009, seed + 1, 3) - .5); cell = np.abs(noise(.0017, seed) - noise(.0017, seed + 1)); pore = st(.16 - cell, 0, .16); wr = np.abs(fbm(.026, seed + 2, 3) - .5); crease = st(.018 - wr, 0, .018); c.col = ramp(cols, k) * (1 - .11 * pore * grain - .03 * crease)[:, None]; c.h = -(pore * .00010 + crease * .00007) * grain + (q := fbm(.034, seed + 1, 2, (1, .55, 1)) - .5) * .0030 * (1 + soft); c.col *= np.clip(1 + 1.1 * q, .75, 1.25)[:, None]; c.r = np.clip(rough + .10 * (k - .5) + .08 * pore, .2, .95); c.met = np.zeros(c.size, np.float32); c.e = np.zeros((c.size, 3), np.float32); return k


def mix(mask, col, r=None, met=None):
    """a colour (0..255, or an array 0..1) over the pixels by mask"""
    c = D.c; col = np.asarray(col, np.float32); col = col / 255 if col.ndim == 1 else col; q = np.clip(mask, 0, 1)[:, None]; c.col = c.col * (1 - q) + col * q
    if r is not None: c.r = c.r * (1 - q[:, 0]) + r * q[:, 0]
    if met is not None: c.met = c.met * (1 - q[:, 0]) + met * q[:, 0]


def folds(power=1.0, back=True, palm=True):
    """creases where the fingers bend, on the back in arcs, in the palm straight; and the long lines of the palm"""
    c = D.c; w = np.zeros(c.size, np.float32); wob = (noise(.006, 1) - .5) * .0016
    for i, F in enumerate(D.F):
        m = c.f == i
        for j in F.L[(0 if i == 4 else 1):-1]:
            for k, (d, g) in enumerate(((-.0042, .55), (-.0014, 1), (.0014, 1), (.0042, .55))):
                y = c.s - j - d + wob - .0010 * np.sin(c.a) ** 2 * np.sign(d); w = np.maximum(w, m * g * np.exp(-(y / .00055) ** 2) * (st(c.back, .15, .6) * back + st(-c.back, .1, .5) * palm * (k in (1, 2))))
        if palm and i < 4: w = np.maximum(w, m * .8 * np.exp(-((c.s - .020 + wob) / .0006) ** 2) * st(-c.back, .1, .5))
    if palm:
        p = (c.f < 0) & (c.t < -.01)
        for a, b, d in ((-.096, .10, 6), (-.080, .22, 4), (-.052, .55, 9)): y = c.t - (a + b * (c.x + .02) + d * (c.x + .01) ** 2) + wob; w = np.maximum(w, p * .7 * np.exp(-(y / .0008) ** 2) * st(-c.back, .2, .6))
    c.h -= w * .00055 * power; c.col *= (1 - .34 * np.clip(w * power, 0, 1))[:, None]; return w


def near_line(P, N=None, reach=.012, face=.15):
    """how far each pixel is from a line on the glove: d, metres along it l, side (+ towards the back of the hand); far pixels: d = 9"""
    P = np.asarray(P, float); q = np.linalg.norm(np.diff(P, axis=0), axis=1); L = np.r_[0, np.cumsum(q)]; z = np.linspace(0, L[-1], max(int(L[-1] / .0002), 8)); Q = np.stack([np.interp(z, L, P[:, i]) for i in range(3)], -1); T = unit(np.gradient(Q, axis=0)); d, j = cKDTree(Q).query(D.c.P, distance_upper_bound=reach); ok = np.isfinite(d); j = np.where(ok, j, 0); sd = np.zeros(D.c.size)
    if N is not None: n = unit(np.stack([np.interp(z, L, np.asarray(N, float)[:, i]) for i in range(3)], -1)); ok &= (n[j] * D.c.n).sum(1) > face; s = np.cross(T, n); s *= np.where(s[:, 2:3] < 0, -1, 1); sd = ((D.c.P - Q[j]) * s[j]).sum(1)
    return np.where(ok, d, 9.), z[j], sd


def seam(P, N, thread, off=.0030, pitch=.0062, long=.62, wide=.00075, groove=.0006, both=False, shine=0.0):
    """a sewn seam: the leather pulled in along the line, a row of stitches beside it on the back's side"""
    c = D.c; d, l, sd = near_line(P, N); g = np.exp(-(d / .0011) ** 2); c.h -= g * groove; c.col *= (1 - .42 * g)[:, None]; puff = np.exp(-((d - .0045) / .0022) ** 2); c.h += puff * .00025; out = np.zeros(c.size)
    for s in ((1, -1) if both else (1,)):
        y = sd * s - off; u = (l / pitch) % 1 - .5; hole = (d < 1) * st(l, .001, .005) * np.exp(-(y / (wide * 1.6)) ** 2) * st(np.abs(u), long / 2 - .06, long / 2 + .05); sti = (d < 1) * st(l, .001, .005) * np.sqrt(np.clip(1 - (y / wide) ** 2, 0, 1)) * st(long / 2 - np.abs(u), -.02, .08); c.h += sti * .00055 - hole * .00035; c.col *= (1 - .30 * hole)[:, None]; mix(sti * .95, thread, .55, shine); out = np.maximum(out, sti)
    return out


def cord(P, N, col, w=.0009, high=.0005, met=0.0, twist=.0022, r=.5, face=.1):
    """a line of laid thread, twisted"""
    c = D.c; d, l, sd = near_line(P, N, .006, face); k = np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)); tw = .5 + .5 * np.sin((l + sd * .9) / twist * 6.283); c.h += k * high * (.75 + .25 * tw); c.col *= (1 - .3 * np.exp(-((d - w * 1.3) / (w * .5)) ** 2))[:, None]; mix(st(k, .05, .45), np.asarray(col, np.float32) / 255 * (.72 + .36 * tw)[:, None], r, met); return k


def picture(draw, x0, x1, t0, t1, mpp=.0001):
    """draw(ImageDraw, to pixels) on a sheet that lies over the back of the hand: a mask for the pixels"""
    w, h = int((x1 - x0) / mpp), int((t1 - t0) / mpp); im = Image.new("L", (w, h)); draw(ImageDraw.Draw(im), lambda x, t: ((x - x0) / mpp, (t1 - t) / mpp), 1 / mpp); a = np.asarray(im, np.float32) / 255; c = D.c; return nd.map_coordinates(a, [(t1 - c.t) / mpp - .5, (c.x - x0) / mpp - .5], order=1, mode="constant") * st(c.n[:, 2], .12, .35) * (c.back > 0)


def worn(cols, power=1.0, where=None):
    """the high places rubbed pale: knuckles, joints, finger ends, the outer edge"""
    c = D.c; w = np.zeros(c.size, np.float32)
    for i, F in enumerate(D.F):
        m = c.f == i
        for j in F.L[(0 if i == 4 else 1):-1]: w = np.maximum(w, m * np.exp(-((c.s - j) / .006) ** 2) * st(c.back, .2, .8) * .8)
        q = np.linalg.norm(c.P - F.C[np.searchsorted(F.s, 0)] - F.back * .008, axis=1); w = np.maximum(w, np.exp(-(q / .009) ** 2) * st(c.back, .2, .8))
    w = w * st(fbm(.012, 2, 3), .34, .62) * power if where is None else where * st(fbm(.012, 2, 3), .34, .62) * power; mix(w * .55, ramp(cols, .5 + .5 * fbm(.01, 1, 2)), None); c.r = np.clip(c.r - .10 * w, .2, 1); return w


def lay(blur=.6):
    """the painted hand into the picture"""
    c = D.c; m = c.m; D.base[m] = np.clip(c.col, 0, 1); D.h[m] = c.h; D.rough[m] = np.clip(c.r, .12, .98); D.metal[m] = np.clip(c.met, 0, 1); D.emi[m] = c.e


# ---------------------------------------------------------------- the small places
def _box(r): return slice(int(round(r[1] * S)), int(round(r[3] * S))), slice(int(round(r[0] * S)), int(round(r[2] * S)))
def grain2(r, sy, sx, seed): y, x = _box(r); q = nd.gaussian_filter(np.random.default_rng(seed).normal(size=(y.stop - y.start, x.stop - x.start)).astype(np.float32), (sy, sx), mode="wrap"); return q / (q.std() + 1e-9)
def uv2(r): y, x = _box(r); h, w = y.stop - y.start, x.stop - x.start; v, u = np.mgrid[0:h, 0:w]; return ((u + .5) / w).astype(np.float32), ((v + .5) / h).astype(np.float32)
def put(r, col, h=0.0, rough=.7, metal=0.0, emi=None):
    y, x = _box(r); D.base[y, x] = np.clip(col, 0, 1); D.h[y, x] = h; D.rough[y, x] = np.clip(rough, .1, .98); D.metal[y, x] = metal
    if emi is not None: D.emi[y, x] = emi


def p_metal(r, cols, seed=1, rough=.34, beaten=1.0, add=0.0, dark=0.0):
    """metal: beaten, a little patchy; add: a relief in metres (up), dark: where soot sits"""
    k = .5 + .17 * grain2(r, 16, 16, seed) + .07 * grain2(r, 3, 3, seed + 1); h = (grain2(r, 9, 9, seed + 2) * .00006 + grain2(r, 1.2, 14, seed + 3) * .000012) * beaten + add; q = np.clip(np.asarray(dark), 0, 1); put(r, ramp(cols, k) * (1 - .62 * q)[..., None] if np.ndim(q) else ramp(cols, k), h, rough + .04 * grain2(r, 5, 5, seed + 4) + .3 * q, 1.0)
def p_leather(r, cols, seed=1, rough=.70, grain=1.0, add=0.0):
    k = .5 + .16 * grain2(r, 22, 22, seed) + .09 * grain2(r, 4, 4, seed + 1); p = st(np.abs(grain2(r, 2.6, 2.6, seed + 2)) * -1 + .28, 0, .28); put(r, ramp(cols, k) * (1 - .18 * p)[..., None], -p * .00012 * grain + grain2(r, 10, 10, seed + 3) * .00008 + add, rough + .05 * p, 0.0)
def p_thread(r, cols, seed=1, turns=9, slant=1.5, rough=.55, metal=0.0): u, v = uv2(r); q = np.abs(np.sin(np.pi * (v * turns + u * slant))) ** .6; k = .30 + .45 * q + .08 * grain2(r, 8, 1.2, seed); put(r, ramp(cols, k), q * .0005, rough, metal)
def p_gem(r, cols, seed=1, light=0.0, rough=.16, veins=1.0, depth=1.0):
    """polished stone or crystal: cloudy, veined, lit from within by light"""
    k = .5 + .20 * depth * grain2(r, 26, 18, seed) + .07 * grain2(r, 6, 5, seed + 1); q = st(.12 - np.abs(grain2(r, 20, 26, seed + 2)), 0, .12) * veins; c = ramp(cols, k + .3 * q); put(r, c, 0.0, rough + .06 * q, 0.0, (c ** 2.2) * light)
def p_cloth(r, cols, seed=1, n=70, rough=.88, metal=0.0): u, v = uv2(r); a, b = np.sin(u * n * np.pi), np.sin(v * n * .74 * np.pi); q = np.where((np.floor(u * n) + np.floor(v * n * .74)) % 2 > 0, np.abs(a), np.abs(b)); k = .28 + .42 * q + .13 * grain2(r, 20, 20, seed); put(r, ramp(cols, k), q * .0003, rough, metal)


# ---------------------------------------------------------------- closing
def twins():
    """platekit's twin(): a quiet copy of the set's own metals in our small places: a little under half metal, so that no border is engraved on the small plates"""
    import sys; sys.path.insert(0, os.path.join(HERE, "..", "kit3")); import places
    f = os.path.join(D.dir, "work", "twin.json"); T = json.load(open(f)) if os.path.exists(f) else {}; old = json.load(open(D.old)); src = os.path.join(D.src, "tex_src", "hands")
    for b, k in T.items():
        r, q = B[int(b[1:])], places.LIMB[k]; y, x = _box(r); h, w = y.stop - y.start, x.stop - x.start
        def crop(*names): a = Image.open(next(p for p in (os.path.join(src, n) for n in names) if os.path.exists(p))).convert("RGB"); W, H = a.size; wide = (q[2] - q[0]) * W * .94; tall = min(wide * h / w, (q[3] - q[1]) * H * .94); cx, cy = (q[0] + q[2]) / 2 * W, H - (q[1] + q[3]) / 2 * H; return np.asarray(a.crop([int(v) for v in (cx - wide / 2, cy - tall / 2, cx + wide / 2, cy + tall / 2)]).resize((w, h), Image.LANCZOS), np.float32)[::-1] / 255
        D.base[y, x] = .84 * crop("base_painted.png", "base_color.png"); D.metal[y, x] = np.minimum(crop("metallic.png")[..., 0], .49); D.rough[y, x] = crop("roughness.png")[..., 0]; D.h[y, x] = grain2(r, 14, 14, 5) * .00008
    return {b: old.get(k, "set") for b, k in T.items()}


def save(kinds, body="set"):
    """kinds: {'A_': .., 'B0': ..} what our places are made of, in fine/paint.py's words"""
    kinds = {**kinds, **twins()}
    dy, dx = np.gradient(nd.gaussian_filter(D.h, .55)); edge = nd.maximum_filter(np.abs(D.mpp - nd.uniform_filter(D.mpp, 3)) > 1e-7, 3); g = lambda q: np.where(edge, 0, q / D.mpp); n = unit(np.stack([-g(dx), -g(dy), np.ones_like(dx)], -1)); out = os.path.join(D.dir, "tex_src", "hands"); src = os.path.join(D.src, "tex_src", "hands"); os.makedirs(out, exist_ok=True)

    def pic(ours, *names):
        f = next(q for q in (os.path.join(src, x) for x in names) if os.path.exists(q)); a = Image.open(f).convert("RGB"); a = a if a.size == (S, S) else a.resize((S, S), Image.LANCZOS); o = Image.fromarray((np.clip(ours, 0, 1) * 255 + .5).astype(np.uint8)[::-1]); s = Image.new("RGB", (S, S * 2)); s.paste(a, (0, 0)); s.paste(o, (0, S)); s.save(os.path.join(out, names[-1]), compress_level=3)
    three = lambda q: np.repeat(q[..., None], 3, -1); pic(D.base, "base_painted.png", "base_color.png"); pic(n * .5 + .5, "normal.png"); pic(three(D.metal), "metallic.png"); pic(three(D.rough), "roughness.png"); f = os.path.join(src, "emissive_linear.npy"); e = np.load(f).astype(np.float32) if os.path.exists(f) else np.zeros((S, S, 3), np.float32); k = S // e.shape[0]; e = e if k == 1 else np.repeat(np.repeat(e, k, 0), k, 1); np.save(os.path.join(out, "emissive_linear.npy"), np.concatenate([D.emi, e], 0))
    import sys; sys.path.insert(0, os.path.join(HERE, "..", "kit3")); import places
    old = json.load(open(D.old)); K = {q: old.get(q, "set") for q in places.LIMB}; PL = {q: [r[0], .5 + .5 * r[1], r[2], .5 + .5 * r[3]] for q, r in places.LIMB.items()}
    for q, r in [("G_BODY", BODY), ("A_", A_)] + [("B%d" % i, r) for i, r in enumerate(B)]: PL[q] = [r[0], .5 * r[1], r[2], .5 * r[3]]; K[q] = body if q == "G_BODY" else kinds.get(q, "set")
    done = D.dir + "_f"; assert os.path.isdir(os.path.join(done, "work")), "go.sh makes the finished folder first"; json.dump({**K, "_places": PL}, open(os.path.join(done, "work", "hands_kinds.json"), "w")); print("GPAINT saved", D.dir)


def opened(s, src=None):
    """start() for a set by its name"""
    a = os.path.join(HERE, ".."); return start(os.path.join(a, s + "_g"), os.path.join(a, src or s + "_fur"), os.path.join(a, (src or s) + "_f", "work", "hands_kinds.json"))


def two(back, palm, seed=0, lo=.22, hi=.36, grain=.9, rough=.72, suede=1.0):
    """back and palm of a glove: the sides of the fingers and the palm of the second, rougher leather"""
    c = D.c; k = leather(back, seed, grain, rough=rough); q = (1 - st(c.back, lo, hi)) * (c.f >= 0) + (c.f < 0) * (1 - st(c.back, -.12, .02)); mix(q, ramp(palm, k + .3 * (fbm(.004, 2, 2) - .5)), rough + .1); c.h += q * (fbm(.0025, 0, 2) - .5) * .00012 * suede; return q


def seams(thread, off=.0032, pitch=.0060, wide=.0007, shine=.3):
    for n in D.z.files:
        if n.startswith("L_side") or n == "L_outer": seam(*D.z[n], thread, off=off, pitch=pitch, wide=wide, shine=shine)


def gathered(t=.010, n=17, power=.38): c = D.c; a = np.arctan2(c.x, c.o + .004); d = np.abs(c.t - t); q = st(d, .006, .010) * (1 - st(d, .014, .030)) * (c.f < 0); c.col *= (1 - power * q * (.5 - .5 * np.cos(a * n + 1.5 * np.sin(a * 3))))[:, None]
def rimline(col, at=.0042, w=.0008, high=.0004, met=0.0, r=.5):
    """on a patch: a cord sewn along its edge"""
    c = D.c; m = np.sqrt(np.clip(1 - ((c.rim - at) / w) ** 2, 0, 1)) * (c.rim < at + w * 1.5); c.h += m * high; c.col *= (1 - .3 * np.exp(-((np.abs(c.rim - at) - w * 1.3) / (w * .6)) ** 2))[:, None]; mix(m, np.array(col, np.float32) / 255 * (.8 + .3 * np.sin((c.x + c.t) / .0011 * 6.28))[:, None], r, met); return m


def p_edge(r, col, at=.12, w=.022, high=.0004):
    """a line along the border of a small place"""
    u, v = uv2(r); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); s = np.exp(-((e - at) / w) ** 2); y, x = _box(r); D.base[y, x] = D.base[y, x] * (1 - s[..., None]) + np.array(col) / 255 * s[..., None]; D.h[y, x] += s * high


def p_flow(r, tip, root, seed=1, rib=9, rough=.5, light=0.0, metal=0.0, vein=.0005, dark=.35):
    """petal, leaf, scale or feather: v = 1 the root, 0 the tip; colour from root to tip, veins that run out from the middle line"""
    u, v = uv2(r); x = np.abs(u - .5) * 2; k = np.clip(v + .10 * grain2(r, 24, 8, seed), 0, 1); a = ramp(root, .5 + .15 * grain2(r, 20, 5, seed + 1)); b = ramp(tip, .5 + .15 * grain2(r, 20, 5, seed + 2)); q = np.abs(np.sin((v * 1.0 + x * .55) * rib * np.pi)) ** 8; m = np.exp(-(x / .05) ** 2); c = b * (1 - k[..., None]) + a * k[..., None]; c = c * (1 - dark * q * (1 - .4 * x) - dark * m + .10 * (1 - x))[..., None]; put(r, c, -(q + m) * vein, rough + .1 * q, metal, (np.clip(c, 0, 1) ** 2.2) * light if light else None)


def plated(s, hide, under, thread, pale, grain=1.1, more=None, kinds=None, src=None):
    """the whole of a plate gauntlet's painting: its leather hand; the plates keep the set's own materials. more(): paints our own places (B[1] ..)"""
    opened(s, src); two(hide, under, 0, grain=grain, rough=.62); folds(1.0); seams(thread); worn(pale, .7); lay(); p_leather(B[0], hide, 4, .55)
    if more: more()
    save({"B0": "hide", **(kinds or {})})
