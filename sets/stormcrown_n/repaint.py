"""Paints the parts of round N on a finished piece of the Stormcrown, after fine/fine.sh: python stormcrown_n/repaint.py <helm|chest>   (PYTHONPATH=$GEAR_WORK/py)
Only what lies in the place S4 is drawn (the mask, the clouds): beaten copper gone green in its hollows with feathers cut into it; pewter scrolls with polished beads. Everything else of the finishing pass
stays, pixel by pixel. Works in stormcrown_n_f/tex_src/<piece>; can be run again."""
import os, sys, time
import numpy as np
from numba import njit
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]; import places; from places_n import SUB
piece = sys.argv[1]; HERE = ME + "_f"; T0 = time.time(); z = np.load(os.path.join(HERE, "work", piece + "_fine.npz")); S = int(z["size"]); P, N, old, new, isl = (z[k] for k in ("P", "N", "old", "new", "isl")); dens = float(z["density"]); scale = z["scale"][:isl.max() + 1]; B = np.load(os.path.join(HERE, "work", piece + "_bake.npz"))


@njit(cache=True)
def raster(uv, S):
    who = np.full((S, S), -1, np.int32); bc = np.zeros((S, S, 3), np.float32)
    for t in range(len(uv)):
        a, b, c = uv[t, 0] * S - .5, uv[t, 1] * S - .5, uv[t, 2] * S - .5; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0]))); y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
        for y in range(max(y0, 0), min(y1, S - 1) + 1):
            for x in range(max(x0, 0), min(x1, S - 1) + 1):
                if abs(d) < 1e-9: l0 = l1 = l2 = 1 / 3
                else: l0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d; l1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d; l2 = 1 - l0 - l1
                if l0 >= -1e-4 and l1 >= -1e-4 and l2 >= -1e-4: who[y, x] = t; bc[y, x, 0] = l0; bc[y, x, 1] = l1; bc[y, x, 2] = l2
                elif who[y, x] < 0 and abs(d) < 1e-9: who[y, x] = t; bc[y, x] = 1 / 3
    return who, bc


who, bc = raster(new.astype(np.float64), S); inside = who >= 0; near = nd.distance_transform_edt(~inside, return_distances=False, return_indices=True); W = who[near[0], near[1]]; bc = bc[near[0], near[1]]
mixv = lambda A: (A[W] * bc[..., None]).sum(2); pos, ouv = mixv(P), mixv(old); I = isl[W]; px = 1 / (dens * scale[I])
s4 = places.of(piece).S4 if hasattr(places.of(piece), "S4") else places.of(piece)["S4"]; NAMES = list(SUB); box = np.array([[s4[0] + (s4[2] - s4[0]) * r[0], s4[1] + (s4[3] - s4[1]) * r[1], s4[0] + (s4[2] - s4[0]) * r[2], s4[1] + (s4[3] - s4[1]) * r[3]] for r in SUB.values()])
tc = old.mean(1); mine_ = (tc[:, 0] > s4[0] - .001) & (tc[:, 0] < s4[2] + .001) & (tc[:, 1] > s4[1] - .001) & (tc[:, 1] < s4[3] + .001); far_ = np.stack([np.maximum(np.maximum(b[0] - tc[:, 0], tc[:, 0] - b[2]), 0) + np.maximum(np.maximum(b[1] - tc[:, 1], tc[:, 1] - b[3]), 0) for b in box], 1); K = np.where(mine_, far_.argmin(1), -1)[W]; M = K >= 0
of = lambda *a: np.isin(K, [NAMES.index(x) for x in a]).astype(np.float32); b_ = box[K]; u, v = (ouv[..., 0] - b_[..., 0]) / (b_[..., 2] - b_[..., 0]), (ouv[..., 1] - b_[..., 1]) / (b_[..., 3] - b_[..., 1])
occ, bn = B["occ"].astype(np.float32), B["nrm"].astype(np.float32) * 2 - 1; far, close, edge = nd.gaussian_filter(occ[..., 0], .8), nd.gaussian_filter(occ[..., 1], .8), nd.gaussian_filter(1 - occ[..., 2], .8)
rng = np.random.default_rng(1); G = [rng.random((64, 64, 64)).astype(np.float32) for _ in range(3)]
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lerp = lambda a, b, k: a + (b - a) * (k[..., None] if np.ndim(a) > np.ndim(k) or np.ndim(b) > np.ndim(k) or np.shape(b) == (3,) else k)


def noise(size, g=0, stretch=(1, 1, 1), p=None): q = (pos if p is None else p) / size * np.array(stretch, np.float32); return nd.map_coordinates(G[g % 3], [q[..., i] + 7.3 * i + 31 for i in range(3)], order=1, mode="grid-wrap", output=np.float32)
def fbm(size, g=0, n=4, **k): return sum(noise(size / 2 ** i, g + i, **k) / 2 ** i for i in range(n)) / sum(1 / 2 ** i for i in range(n))


def cells(size, seed, k=2, on=None):
    """distances (in cells) to the nearest seeds of a jittered lattice in space, and which seed is the nearest"""
    m = inside if on is None else inside & (on > 0); q = np.unique(np.floor(pos[m][::7] / size).astype(np.int32), axis=0); q = np.unique((q[:, None] + np.stack(np.meshgrid(*[[-1, 0, 1]] * 3, indexing="ij"), -1).reshape(-1, 3)[None]).reshape(-1, 3), axis=0)
    r = np.random.default_rng(seed); g = (q + .5 + (r.random(q.shape) - .5) * .84) * size; d = np.full((S, S, k), 9., np.float32); w = np.zeros((S, S), np.int32); a, b = cKDTree(g).query(pos[m], k=k, workers=3); d[m] = a / size; w[m] = b[:, 0]; return d, r.random(len(g) + 1).astype(np.float32)[w]


hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) ** 2.2
def ramp(t, cols): c = np.stack([hexa(x) for x in cols]); q = np.linspace(0, 1, len(c)); return np.stack([np.interp(t, q, c[:, i]) for i in range(3)], -1).astype(np.float32)
idx = np.arange(isl.max() + 1); lab = np.where(inside, I + 1, 0); flat_ = np.nan_to_num(nd.median(edge, lab, idx + 1)); e = np.clip((edge - flat_[I]) / np.maximum(1 - flat_[I], .15), 0, 1); q = st(edge, .04, .22)[..., None]; bn = bn * q + np.array([0, 0, 1], np.float32) * (1 - q); turn = nd.gaussian_filter(st(1 - bn[..., 2] / np.maximum(np.linalg.norm(bn, axis=-1), 1e-6), .010, .060), .7); e = turn * st(close, .50, .74) * st(e + .5 * turn, .08, .35)
def metres(q):                                                       # how long one step of a surface's own direction is, for each surface
    a, b = np.gradient(q); g = np.hypot(a, b); ok = (lab == nd.minimum_filter(lab, 3)) & (lab == nd.maximum_filter(lab, 3)) & inside & M; m = np.nan_to_num(nd.median(np.where(ok, g / px, 0), np.where(ok, lab, 0), idx + 1)); return 1 / np.maximum(m[I], 1e-3)
Lu, Lv = metres(u), metres(v); big, small, tiny = fbm(.09, 1), fbm(.016, 0), fbm(.004, 2, 3); hollow = np.clip((1 - close) * 1.5, 0, 1); line = lambda d, w: np.exp(-(d / w) ** 2)
h = np.zeros((S, S), np.float32); cut = np.zeros_like(h); lift = np.zeros_like(h); face, beak, brow, quill, scroll, band = (of(k) for k in NAMES)
# ---- what the hammer left: facets, each a shallow dish of its own
def beaten(m, size, seed, deep):
    global h
    d, who_ = cells(size, seed, 2, m); h -= m * deep * np.clip(1 - (d[..., 0] / .66) ** 2, 0, 1); return who_, st(d[..., 1] - d[..., 0], .10, .0)
if piece == "helm":
    cop = np.clip(face + beak + brow + quill, 0, 1); t1, r1 = beaten(cop, .0082, 5, .00034); t2, r2 = beaten(cop, .0036, 6, .00007)
    # feathers cut into the cheeks, rows that lie over each other, longer towards the back
    x, y = (np.abs(u - .5) * 2 * .150), (1 - v) * .180; w_, l_ = .0250, .0190; best = np.zeros_like(h); inn = np.zeros_like(h) > 1; sh_ = np.zeros_like(h); X = x + .35 * y; Y = y - .30 * x
    for o in (1, 0):                                                 # the lower row first covered by the upper
        r = np.floor(Y / l_) + o - 1; cx = (np.floor(X / w_ - .5 * np.mod(r, 2)) + .5 + .5 * np.mod(r, 2)) * w_; dy_ = (Y - r * l_) / (l_ * 1.55); wd = .54 * np.sqrt(np.clip(1 - np.clip(dy_, 0, 1) ** 2.4, 0, 1)); dx_ = np.abs(X - cx) / w_; in_ = (dy_ >= 0) & (dx_ < wd) if o == 1 else (dy_ >= 0)
        rim_ = line(np.clip(wd - dx_, 0, 1), .060); shaft = line(dx_, .040) * (dy_ < .82); barb = line(np.abs(np.modf(np.abs((dy_ * 1.0 + dx_ * .9) * 6))[0] - .5), .17) * .50 * (dx_ > .05); q = np.maximum(np.maximum(rim_, .8 * shaft), barb); best = np.where(in_ & ~inn, q, best); sh_ = np.where(in_ & ~inn, dy_, sh_); inn |= in_
    ed = np.minimum(np.minimum(u, 1 - u) * Lu, np.minimum(v, 1 - v) * Lv); zone = face * st(x, .034, .046) * st(v, .46, .38) * st(ed, .0130, .0150); cut = np.maximum(cut, face * np.maximum(line(ed - .0070, .0010), line(ed - .0125, .0009))); cut = np.maximum(cut, best * zone); h += face * zone * .00055 * np.clip(sh_, 0, 1)
    lines_ = face * st(v, .66, .74) * st(ed, .013, .015) * line(np.abs(np.modf((v * 9 + 1.3 * (x / .15) ** 1.4) % 1)[0] - .5), .10) * st(v, .985, .95); cut = np.maximum(cut, .8 * lines_)
    # the brows and quills: a shaft with barbs that lean back from it
    fe = np.clip(brow + quill, 0, 1); c0 = np.where(brow > 0, .20, .5); du = np.abs(u - c0) * Lu; al = v * Lv; bar = line(np.abs(np.modf(np.abs(al - 1.1 * du) / .0042)[0] - .5), .17); sw = st(du, .0014, .0022); lift += fe * line(du, .0011) * .00045; cut = np.maximum(cut, fe * np.maximum(bar * sw * .75, line(du - .0018, .0004) * .9))
    # the beak: a pebbled cere, growth lines that bow over its back, two grooves along the edge
    t = np.abs(u - .5) * 2; ce = beak * st(v, .390, .370); bk = beak * (1 - ce) * st(v, .39, .42); bow = v * Lv + .010 * t ** 2; grow = line(np.abs(np.modf(np.abs(bow) / .0052)[0] - .5), .10) * st(noise(.02, 2), .30, .55) * st(t, .10, .35); cut = np.maximum(cut, bk * np.maximum(.45 * grow, np.maximum(line(t - .80, .018), .7 * line(t - .72, .010)))); pe, _ = cells(.0030, 9, 2, beak); h += ce * .00030 * st(pe[..., 1] - pe[..., 0], .0, .35); cut = np.maximum(cut, ce * .6 * st(pe[..., 1] - pe[..., 0], .14, .0)); cut = np.maximum(cut, beak * line(v - .385, .006))
    cut = np.clip(cut, 0, 1); h += lift - .00060 * cut; tip = beak * st(v, .72, .98)
    c = ramp(np.clip(.52 + .55 * (small - .5) + .45 * (big - .5) + .09 * (t1 - .5) + .07 * r1 - .12 * tip, 0, 1), ["351a10", "74401f", "ad6b3c", "dba070"]); c = lerp(c, hexa("2a1a14"), np.clip(cut * .80, 0, 1)); rou = .34 + .22 * (small - .5) + .06 * t2 + .22 * cut; met = 1 - .45 * cut
    run = noise(.010, 1, (1, 1, .22)); wet = np.clip(1.05 * hollow + .75 * (1 - far) + .55 * cut + .30 * face * st(v, .30, .05) + .22 * ce, 0, 1.6); pat = st(wet * .62 + .60 * (small - .5) + .42 * (run - .5) + .50 * (big - .5) + .10 * face, .27, .60) * (1 - .75 * st(e, .1, .5)) * (1 - .6 * tip); g = ramp(np.clip(.45 + .9 * (tiny - .5) + .5 * (small - .5) + .2 * hollow, 0, 1), ["173c36", "3a7b6c", "74b39c", "b4d8c4"]); c = lerp(c, g, pat * .80); rou = lerp(rou, .78, pat * .85); met = met * (1 - .82 * pat); h += .00006 * pat * (tiny - .3)
    bare, wear = hexa("f6c49c"), .80
else:
    bos = beak; pew = np.clip(scroll + band + bos + face + brow + quill, 0, 1); t1, r1 = beaten(pew, .0050, 5, .00010); w = Lu; du = (u - .5); al = v * Lv; bead = scroll * st(np.abs(du), .30, .345) * st(np.abs(du), .455, .43); field = scroll * st(np.abs(du), .285, .262); wide_ = st(Lu, .010, .014)
    eng = np.maximum(line(np.abs(du) - .205, .016), wide_ * line(du - .085 * np.sin(al / .0058 * 3.1416), .020)); tick = (1 - wide_) * line(np.abs(np.modf(np.abs(al) / .0030)[0] - .5), .16) * st(np.abs(du), .19, .16); cut = np.maximum(cut, field * np.maximum(eng, .8 * tick)); cut = np.maximum(cut, scroll * line(np.abs(du) - .290, .014))
    s_ = (np.abs(v - .5) < .47) * band; wv = u * 48; ph = np.modf(wv)[0] - .5; yv = (v - .43) / .30; sp = np.hypot(ph * 1.15 + .10, yv); an = np.arctan2(yv, ph * 1.15 + .10) / 6.2832; spi = line(np.abs(np.modf(np.abs(sp * 4.0 - an + 2))[0] - .5), .15) * (sp < .62); cut = np.maximum(cut, s_ * np.maximum(spi, np.maximum(line(v - .14, .018), line(v - .75, .018)))); cut = np.clip(cut, 0, 1); h += .00016 * bead - .00034 * cut
    c = ramp(np.clip(.50 + .50 * (small - .5) + .40 * (big - .5) + .14 * (t1 - .5) + .28 * bead + .25 * bos - .10 * field - .06 * band, 0, 1), ["4a5c78", "8fa4c0", "c9d8e8", "f6fafd"]); c = lerp(c, hexa("1a2a48"), cut * .80); rou = .40 + .20 * (small - .5) + .20 * cut + .08 * field - .10 * bead; met = .72 - .30 * cut + .2 * bead; soot = np.clip(hollow * .9 + (1 - far) * .4, 0, 1) * st(big * .4 + small * .8, .34, .72); c = lerp(c, hexa("1d2b40"), soot * .38); rou += .25 * soot; met *= 1 - .4 * soot; bare, wear = hexa("f4f8fc"), .75
# ---- use, scratches, shade
k = np.clip(st(e, .10, .42) * st(small + .30 * e, .32, .52), 0, 1); c = lerp(c, bare * (.80 + .4 * tiny)[..., None], k * wear); rou = lerp(rou, .24, k * .7); met = lerp(met, 1., k); scr = np.zeros_like(h)
for a, g in ((.4, 0), (1.2, 1), (2.3, 2)): a1, a2 = np.cos(a) * pos[..., 0] + np.sin(a) * pos[..., 2], -np.sin(a) * pos[..., 0] + np.cos(a) * pos[..., 2] + pos[..., 1] * .6; q = nd.map_coordinates(G[g], [a1 / .05 + 3, a2 / .0011, np.full_like(a1, 5.5 + a)], order=1, mode="grid-wrap"); scr = np.maximum(scr, st(q, .90, .985) * st(noise(.05, g), .50, .66))
h -= scr * .00004; c = lerp(c, bare * .6, scr * .28 * met); c = c * ((.52 + .48 * np.clip(far * 1.12, 0, 1)) * (.55 + .45 * np.clip(close * 1.08, 0, 1)) * (.90 + .20 * big))[..., None]
dy, dx = np.gradient(nd.gaussian_filter(h, .6)); same = (lab == nd.minimum_filter(lab, 3)) & inside; dx, dy = (np.where(same, q, 0) / px for q in (dx, dy)); nm = np.stack([bn[..., 0] - dx, bn[..., 1] - dy, np.maximum(bn[..., 2], .25)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True); out = os.path.join(HERE, "tex_src", piece); em = np.load(os.path.join(out, "emissive_linear.npy")); em[M] = 0; np.save(os.path.join(out, "emissive_linear.npy"), em)
def put_(a, n):
    f = os.path.join(out, n + ".png"); im = Image.open(f); o = np.array(im)[::-1].copy(); assert o.ndim == 3; o[M, :3] = (np.clip(a if a.ndim == 3 else np.repeat(a[..., None], 3, -1), 0, 1) * 255 + .5).astype(np.uint8)[M]; Image.fromarray(o[::-1]).save(f, compress_level=3)
put_(np.clip(c, 0, 1) ** (1 / 2.2), "base_color"); put_(nm * .5 + .5, "normal"); put_(met, "metallic"); put_(np.clip(rou, .16, .95), "roughness"); put_(np.zeros_like(h), "emissive"); print("REPAINT %s %.0f s, %.1f%% of the picture, %.2f mm a pixel" % (piece, time.time() - T0, 100 * (M & inside).mean(), 1000 * np.median(px[M & inside])), {n: int((K[inside] == i).sum()) for i, n in enumerate(NAMES)})
