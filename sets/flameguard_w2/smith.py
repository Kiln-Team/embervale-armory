"""Paints a Flameguard weapon after the finishing pass has given every surface its own room (fine/mesh.py): python smith.py <name>   (PYTHONPATH=$GEAR_WORK/py)
Everything is drawn in space, so nothing breaks at a seam: hammer marks as real hollows, soot and scale on the iron, a ground bevel with its scratches, oak grain along the wood, creased leather, coals with
light in their cracks. Wear follows the baked edges, dirt the baked shade. -> tex_src/<name>/{base_color,normal,metallic,roughness,emissive}.png, emissive_linear.npy"""
import os, sys, time
import numpy as np
from numba import njit
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from kinds_w2 import KIND, NAMES
name = sys.argv[1]; T0 = time.time()
# per weapon: bevel = where the ground bevel ends across the blade; ember = the coal's middle and radius; soot = [z, metres]: black from there on upwards; heat: the line of heat along the edge
SET = dict(falchion=dict(bevel=.24), sickle=dict(bevel=.30), morning_star=dict(ember=(0, 0, .830, .0665), soot=(.73, .20)), scythe=dict(bevel=.30, heat=1, soot=(1.62, .22)), war_pick=dict(), shield=dict(), bow=dict(), flail=dict(ember=(0, 0, .985, .0525), soot=(.90, .12)))[name]
z = np.load(os.path.join(HERE, "work", name + "_fine.npz")); S = int(z["size"]); P, N, old, new, isl = (z[k] for k in ("P", "N", "old", "new", "isl")); dens = float(z["density"]); scale = z["scale"][:isl.max() + 1]; B = np.load(os.path.join(HERE, "work", name + "_bake.npz"))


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
mixv = lambda A: (A[W] * bc[..., None]).sum(2); pos, nor, ouv = mixv(P), mixv(N), mixv(old); nor /= np.linalg.norm(nor, axis=-1, keepdims=True) + 1e-9; I = isl[W]; px = 1 / (dens * scale[I])
tc = old.mean(1); box = np.array([KIND[k] for k in NAMES]); far_ = np.stack([np.maximum(np.maximum(b[0] - tc[:, 0], tc[:, 0] - b[2]), 0) + np.maximum(np.maximum(b[1] - tc[:, 1], tc[:, 1] - b[3]), 0) for b in box], 1); kt = far_.argmin(1); K = kt[W]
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


# ---- edges: a baked line, not a broad patch
idx = np.arange(isl.max() + 1); lab = np.where(inside, I + 1, 0); flat_ = np.nan_to_num(nd.median(edge, lab, idx + 1)); area = np.bincount(isl, np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1), len(idx)) / 2
e = np.clip((edge - flat_[I]) / np.maximum(1 - flat_[I], .15), 0, 1); q = st(edge, .04, .22)[..., None]; bn = bn * q + np.array([0, 0, 1], np.float32) * (1 - q); turn = nd.gaussian_filter(st(1 - bn[..., 2] / np.maximum(np.linalg.norm(bn, axis=-1), 1e-6), .010, .060), .7); e = np.clip(np.maximum(turn, .0), 0, 1) * st(close, .50, .74) * st(e + .5 * turn, .08, .35); big, small, tiny = fbm(.16, 1), fbm(.020, 0), fbm(.005, 2, 3)
iron, blade, bronze, oak, hide, cord, coal, steel, bar = of("IRON", "BAR"), of("BLADE", "HOTBLADE"), of("BRONZE"), of("OAK", "PLANK"), of("LEATHER", "HIDE"), of("CORD"), of("EMBER"), of("STEEL"), of("BAR"); metal = iron + blade + bronze + steel
h = np.zeros((S, S), np.float32); lin = np.full((S, S, 3), .02, np.float32); rou = np.full((S, S), .7, np.float32); met = metal.copy(); emi = np.zeros((S, S, 3), np.float32); print("SMITH read %.0f s" % (time.time() - T0))
def lay(c, k): global lin; lin = lin * (1 - k[..., None]) + c * k[..., None]
# ---- hammer marks: shallow round hollows, two hammers
d1, id1 = cells(.0125, 5, 2, metal); d2, id2 = cells(.0062, 6, 2, bronze + steel); f1 = np.clip(1 - (d1[..., 0] / .62) ** 2, 0, 1); f2 = np.clip(1 - (d2[..., 0] / .62) ** 2, 0, 1); rim1 = st(d1[..., 1] - d1[..., 0], .42, .0) ** 1.5
strong = .35 + .65 * st(noise(.06, 2), .30, .70); wide = st(np.sqrt(area)[I], .008, .030); h -= (iron * .00042 * f1 * (.5 + .7 * id1) * strong * (.35 + .65 * wide) + bronze * .00016 * f2 + steel * .00012 * f2); pit = st(noise(.0026, 1), .80, .95) * st(noise(.030, 0), .42, .62); h -= (iron + .5 * blade * (u > SET.get('bevel', .24))) * pit * .00022 + metal * (tiny - .5) * .00010
# ---- black iron: fire scale in patches, brown where the damp got in, planished places a little lighter
t = np.clip(.40 + .75 * (small - .5) + .55 * (big - .5) + .16 * (id1 - .5) + .05 * rim1 - .08 * f1, 0, 1); c = ramp(t, ["1b1b1c", "302f2f", "4b4947", "6d6a65"]); rust = st(fbm(.028, 2) * .6 + tiny * .4 + .35 * (1 - close), .60, .78); c = lerp(c, ramp(tiny, ["2c1a11", "57321f", "7a4a2c"]), rust * .55); lay(c, iron + steel); rou = np.where(iron > 0, .50 + .30 * (small - .5) + .22 * rust - .03 * rim1, rou)
# ---- bright steel: spikes and faces, ground, brown in the low places
sg = nd.map_coordinates(G[0], [v * 2.2, u * 210, 0 * u + 6.5], order=1, mode='grid-wrap', output=np.float32); sg2 = nd.map_coordinates(G[1], [v * 3.1, u * 70, 0 * u + 2.5], order=1, mode='grid-wrap', output=np.float32); c = ramp(np.clip(.56 + .34 * (small - .5) + .30 * (big - .5) + .16 * (sg - .5) + .16 * (sg2 - .5) - .30 * st(.62 * small + .38 * tiny, .56, .74), 0, 1), ["4a4743", "7d7872", "aaa49c", "d3cdc3"]); h -= steel * ((sg - .5) * .00003 + (sg2 - .5) * .00004); lay(c, steel * .92); rou = np.where(steel > 0, .44 + .30 * (small - .5) + .10 * (sg - .5), rou)
# ---- the blade: ground bevel, black body, the light line between them
if blade.any():
    ab = SET.get("bevel", .24); front = u < ab * .985; body = ramp(np.clip(.42 + .8 * (small - .5) + .5 * (big - .5) + .12 * (id1 - .5), 0, 1), ["1e1e20", "353436", "504f4e", "726f6b"]); body = lerp(body, ramp(tiny, ["2c1a11", "57321f", "7a4a2c"]), rust * .40); a_ = np.clip(u / ab, 0, 1)
    al = pos[..., 2] if name == "falchion" else v * 1.1; gr = nd.map_coordinates(G[0], [al / .00075, u * 9 + 3 * noise(.05, 1), 0 * u + 4.5], order=1, mode="grid-wrap", output=np.float32); gr2 = nd.map_coordinates(G[1], [al / .0023, u * 5 + 9, 0 * u + 8.5], order=1, mode="grid-wrap", output=np.float32); ground = ramp(np.clip(.60 + .07 * (gr - .5) + .07 * (gr2 - .5) + .45 * (small - .5) + .25 * (big - .5) + .26 * (1 - a_) ** 3 - .10 * a_, 0, 1), ["4b4844", "817c76", "b2ada5", "e2ddd4"])
    left = st(small * .7 + tiny * .3 + (a_ - 1) * 1.6, .44, .54) * st(a_, .60, .95); g_ = front * (1 - left * .60)                          # scale the stone did not reach, near the body
    hone = np.exp(-(u / .040) ** 2) * (.6 + .4 * small); burn = st(noise(.045, 1), .35, .7) * st(a_, .40, .75) * (1 - st(a_, .9, 1)) * front; ground = lerp(ground, ground * np.array([1.12, .86, .55]), burn * .55); ground = lerp(ground, hexa('efe9df'), hone * .8); body = lerp(body, hexa('8d8880'), np.exp(-((u - ab) / .012) ** 2) * st(small, .30, .60) * .75); body *= (1.08 - .45 * st(u, .45, .95))[..., None]; lay(lerp(body, ground, np.maximum(g_, hone * front)), blade); h -= blade * front * ((gr - .5) * .000022 + (gr2 - .5) * .000018); h -= blade * ~front * (.00060 * f1 * (.4 + .6 * id1) * strong); body *= (1 + .30 * rim1 * strong - .16 * f1)[..., None]
    if name == "falchion":
        zt = (pos[..., 2] - .150) / .040; j = np.floor(zt); y0 = (zt - j - .18) / .60; x0 = (u - .335) * 2.35 + .05 * np.sin(y0 * 5 + .6); half = .105 * np.clip(np.sin(np.pi * np.clip(y0, 0, 1) ** .62), 0, 1) ** .9; punch = st(half - np.abs(x0), -.012, .014) * (y0 > 0) * (y0 < 1) * (j >= 0) * (j < 12) * blade * ~front; gold = punch * ~np.isin(j, (4, 9)) * (.55 + .45 * st(small, .3, .5)); h -= punch * .00055 * (1 - .45 * gold); lay(ramp(small, ["6b4524", "9a6a38", "c49256"]), gold); lin *= (1 - .75 * (punch - gold).clip(0, 1))[..., None]
    rou = np.where(blade > 0, np.where(front, .34 + .18 * (gr - .5) + .25 * (small - .5) + .16 * left, .50 + .3 * (small - .5) + .16 * rust), rou)
    if SET.get("heat"):
        n_ = nd.map_coordinates(G[2], [v * 26, 0 * u + 3.5, 0 * u + 9.5], order=1, mode="grid-wrap", output=np.float32); fl = nd.map_coordinates(G[1], [v * 120, u * 6, 0 * u + 2.5], order=1, mode="grid-wrap", output=np.float32); wd = .030 + .030 * n_ + .018 * (fl - .5); hot = np.exp(-(u / wd) ** 2) * (.55 + .75 * n_) * st(v, .02, .10) * (1 - .4 * st(v, .90, 1)) * blade * front; HOT = hot
        for lo, hi, col in ((.19, .31, "5b6f96"), (.12, .22, "7a4a78"), (.07, .15, "b07a34")): k = np.exp(-((u - (lo + hi) / 2 * (.8 + .4 * n_)) / (.055)) ** 2) * blade * front * .55; lay(hexa(col) * 1.15, k)
        lay(np.stack([1.0 + 0 * hot, .30 * hot + .06, .05 * hot], -1).astype(np.float32), np.clip(hot * 1.2, 0, 1)); emi += np.stack([3.0 * hot ** 1.1, .78 * hot ** 1.8, .10 * hot ** 3], -1) * 1.0
# ---- bronze: brown in the hollows, a trace of green, bright where hands and cloth rub it
c = ramp(np.clip(.46 + .9 * (small - .5) + .35 * (tiny - .5) + .22 * (id2 - .5), 0, 1), ["3c2715", "6b4524", "9a6a38", "c49256"]); c = lerp(c, ramp(tiny, ["26342b", "4f6a56"]), st(small + .8 * (1 - close), .78, 1.05) * .35); lay(c, bronze); rou = np.where(bronze > 0, .40 + .3 * (small - .5) + .10 * (1 - close), rou)
# ---- oak: long fibres, open pores, dark late wood
if oak.any():
    plank = of('PLANK'); pid = np.floor((pos[..., 1] - .18 + .376) / .1073) * plank * (np.abs(nor[..., 0]) > .5)
    al, ac = (pos[..., 2], None); w_ = pos + np.stack([.0035 * (noise(.09, 0) - .5), .0035 * (noise(.09, 1) - .5), 0 * u], -1)
    if name == 'bow': q = np.abs(pos[..., 2]) / .74; w_[..., 1] += .30 * q ** 2 - .05 * np.clip(q - .8, 0, 1) / .2
    w_ = w_ + (pid * 1.37)[..., None] * np.array([.3, .2, .5], np.float32); f = fbm(.0030, 0, 3, stretch=(1, 1, .035), p=w_); r_ = np.hypot(w_[..., 0] - .021, w_[..., 1] - .013) if not of("PLANK").any() else None
    ring = .5 + .5 * np.sin((r_ if r_ is not None else (w_[..., 1] + .35 * w_[..., 0])) / (.0021 if r_ is not None else .0058) * 6.283 * .5 + (3 if r_ is not None else 11) * noise(.045, 1, (1, 1, .10), w_)); pore = st(noise(.0016, 1, (1, 1, .045), w_), .72, .90); board = noise(.2, 1)
    t = np.clip(.44 + .75 * (f - .5) + .24 * (ring - .5) + .5 * (big - .5) + .3 * (small - .5), 0, 1); c = ramp(t, ["2b1a10", "4f321d", "7a5230", "a3754a"]) * (1 - .50 * pore)[..., None]; crack = st(np.abs(noise(.012, 2, (1, 1, .055), w_) - .5), .020, .004) * st(noise(.05, 0), .50, .66); c *= (1 - .75 * crack)[..., None]; c *= (1 + plank * .34 * (np.modf(np.abs(np.sin(pid * 12.9898 + 1) * 43758.5))[0] - .5))[..., None].astype(np.float32); lay(c, oak); h += oak * (.00016 * (f - .5) - .00016 * pore - .00050 * crack + .00008 * ring); rou = np.where(oak > 0, .62 + .2 * (f - .5) + .12 * pore, rou)
    if name == "shield":
        for y0, z0, y1, z1, dp in ((.02, .10, .075, -.03, 1.), (.31, -.28, .40, -.20, .9), (.255, .07, .335, .115, .7), (.06, -.33, .115, -.36, .8), (.41, -.03, .455, -.12, .75), (-.10, -.16, -.055, -.13, .7)):
            d = np.array([y1 - y0, z1 - z0]); L = np.hypot(*d); d = d / L; a1 = (pos[..., 1] - y0) * d[0] + (pos[..., 2] - z0) * d[1]; a2 = -(pos[..., 1] - y0) * d[1] + (pos[..., 2] - z0) * d[0] + .0016 * (noise(.012, 1) - .5); wd = .0036 * dp * np.sin(np.pi * np.clip(a1 / L, 0, 1)) ** .5 * plank * (nor[..., 0] > .5); cut = st(wd - np.abs(a2), 0, .0016) * (wd > 1e-5); lay(ramp(np.clip(.35 + .7 * f + a2 / .008, 0, 1), ["4f321d", "a07848", "c79f68"]), cut * .85); h -= cut * np.clip(1 - np.abs(a2) / np.maximum(wd, 1e-5), 0, 1) * .0022 * dp
# ---- ember red leather: fine grain, creases, a paler worn edge at every turn
if hide.any():
    gx = np.abs(noise(.0034, 0) - noise(.0034, 1)); cr = st(np.abs(fbm(.026, 1, 3) - .5), .022, .003); gd, _ = cells(.0016, 9, 2, hide); peb = st(gd[..., 1] - gd[..., 0], .02, .30); c = ramp(np.clip(.44 + 1.0 * (small - .5) + .5 * (big - .5) + .15 * (peb - .6), 0, 1), ["34100b", "5f1c11", "87301c", "ad4f35"]); c *= (1 - .45 * cr)[..., None]; lay(c, hide); h += hide * (.00010 * peb - .00012 * st(.08 - gx, 0, .08) - .00030 * cr); rou = np.where(hide > 0, .56 + .3 * (small - .5) + .12 * cr - .08 * peb, rou)
if cord.any(): tw = np.sin(6.283 * (u * 3 + v * 140)); lay(ramp(np.clip(.5 + .28 * tw + .5 * (small - .5), 0, 1), ["4a3a26", "8b7552", "c3ad84"]), cord); h += cord * .0002 * tw; rou = np.where(cord > 0, .8, rou)
# ---- the ember: crusted lumps, fire in the cracks, the light it throws on the inside of its cage
if coal.any():
    ex, ey, ez, er = SET["ember"]; c0 = np.array([ex, ey, ez], np.float32); dd = np.linalg.norm(pos - c0, axis=-1); g1, gid = cells(er * .36, 21, 2, coal); g2, _ = cells(er * .13, 22, 2, coal); cv = 1 - st(dd / er, .84, 1.02)
    k1 = np.exp(-((g1[..., 1] - g1[..., 0]) / .13) ** 1.2); fl_ = st(fbm(er * .42, 1, 4), .30, .72); k2 = np.exp(-(g2[..., 1] - g2[..., 0]) / .12) * st(fbm(er * .5, 0, 2), .46, .62); heat = np.clip(.60 * cv + .60 * k1 * (.55 + .6 * fl_) + .55 * fl_ - .10 + .22 * k2 + .22 * (gid - .5) + .20 * (tiny - .5), 0, 1.2) * coal; ash = st(tiny * .5 + small * .5, .50, .66) * st(heat, .55, .25)
    lay(np.stack([np.interp(heat, [0, .25, .6, 1], [.018, .16, .85, 1]), np.interp(heat, [0, .25, .6, 1], [.012, .020, .20, .55]), np.interp(heat, [0, .25, .6, 1], [.010, .008, .02, .12])], -1).astype(np.float32), coal); lay(np.array([.20, .17, .15], np.float32), ash * coal * .5); h += coal * (-.0012 * k1 - .0005 * k2); rou = np.where(coal > 0, .85, rou)
    emi += np.stack([.10 + 2.5 * st(heat, .05, .95) ** 1.35, .012 + .66 * st(heat, .12, 1.10) ** 1.7, .11 * st(heat, .45, 1.25) ** 2.2], -1) * coal[..., None]
    lit = np.clip(((c0 - pos) / np.maximum(dd, 1e-4)[..., None] * nor).sum(-1), 0, 1) * np.exp(-np.clip(dd - er, 0, 1) / .020) * (1 - coal); lit = lit ** 1.5 * (.55 + .9 * small); emi += np.stack([.34 * lit, .075 * lit, .008 * lit], -1); GLOW = lit
# ---- use: bright edges on metal, pale edges on wood and leather, dirt and soot in the corners
w = np.clip(st(e, .10, .42) * st(small + .30 * e, .34, .54) + .25 * st(small, .66, .78) * st(e, .02, .2), 0, 1) * metal * (1 - np.clip((1 - close) * 1.4, 0, .9)); front_ = (blade > 0) & (u < SET.get("bevel", .24)); w = np.where(front_, 0, w)
bare = np.where(bronze[..., None] > 0, hexa("e0b06c"), hexa("b9b3aa")); lin = lerp(lin, bare * (.80 + .4 * tiny)[..., None], w * .88); rou = rou - .16 * w; f = np.clip(st(e, .10, .45) * st(small, .32, .60), 0, 1) * (hide + oak); lin = lerp(lin, np.clip(lin * 1.75 + .02, 0, 1), f * .55); h -= metal * w * st(noise(.007, 1), .5, .8) * .00016
scr = np.zeros_like(h)
for a, sz, g in ((.4, .0045, 0), (1.2, .0060, 1), (2.3, .0040, 2)): a1, a2 = np.cos(a) * pos[..., 1] + np.sin(a) * pos[..., 2], -np.sin(a) * pos[..., 1] + np.cos(a) * pos[..., 2] + pos[..., 0] * .6; q = nd.map_coordinates(G[g], [a1 / .05 + 3, a2 / .0011, np.full_like(a1, 5.5 + a)], order=1, mode="grid-wrap"); scr = np.maximum(scr, st(q, .90, .985) * st(noise(.05, g), .50, .66))
scr *= metal; h -= scr * .00008; lin = lerp(lin, bare * .8, scr * .32)
hollow = np.clip((1 - close) * 1.5, 0, 1); dirt = np.clip((hollow * .95 + (1 - far) * .45) * st(big * .4 + small * .8, .36, .74), 0, .85) * (1 - coal); lin = lerp(lin, lin * .22 + hexa("2a1f16") * .5, dirt); rou += .28 * dirt; met = met * np.where((blade > 0) & (u < SET.get('bevel', .24)), .72, np.where(steel > 0, .78, 1)); met = met * (1 - .7 * dirt) * (1 - .55 * rust * iron)
if SET.get("soot"): z0, L = SET["soot"]; k = st(pos[..., 2], z0 - L, z0) * (.55 + .45 * st(small, .35, .65)) * (1 - coal) * (1 - .75 * w) * .42; lin *= (1 - .62 * k)[..., None]; rou += .12 * k
if blade.any() and SET.get("heat"): lin = np.maximum(lin, np.stack([.9 * HOT, .22 * HOT, .03 * HOT], -1))
shade = (.46 + .54 * np.clip(far * 1.12, 0, 1)) * (.50 + .50 * np.clip(close * 1.08, 0, 1)); shade = np.where(coal > 0, .75 + .25 * shade, shade); lin *= (shade * (.86 + .28 * big))[..., None]
# ---- one normal map
dy, dx = np.gradient(nd.gaussian_filter(h, .6)); same = (lab == nd.minimum_filter(lab, 3)) & inside; dx, dy = (np.where(same, q, 0) / px for q in (dx, dy)); nm = np.stack([bn[..., 0] - dx, bn[..., 1] - dy, np.maximum(bn[..., 2], .25)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True); out = os.path.join(HERE, "tex_src", name); os.makedirs(out, exist_ok=True)
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(os.path.join(out, n + ".png"), compress_level=3)
save(np.clip(lin, 0, 1) ** (1 / 2.2), "base_color"); save(nm * .5 + .5, "normal"); save(np.repeat(np.clip(met, 0, 1)[..., None], 3, -1), "metallic"); save(np.repeat(np.clip(rou, .18, .96)[..., None], 3, -1), "roughness"); np.save(os.path.join(out, "emissive_linear.npy"), emi.astype(np.float32)); save(np.clip(emi, 0, 1) ** (1 / 2.2), "emissive")
print("SMITH %s %.0f s: made of" % (name, time.time() - T0), ", ".join("%s %d" % (NAMES[k], n) for k, n in zip(*np.unique(kt, return_counts=True))), "; %.0f%% of the picture used, wear %.3f, dirt %.3f, light %.4f" % (100 * inside.mean(), w[inside].mean(), dirt[inside].mean(), emi[inside].mean()))
