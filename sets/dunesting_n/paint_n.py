"""Paints a round N weapon after the finishing pass has given every surface its own room (fine/mesh.py): python dunesting_n/paint_n.py <folder> <piece>   (PYTHONPATH=$GEAR_WORK/py)
Made as flameguard_w2/smith.py: everything is drawn in space or along the shape's own directions. Materials (kinds_n.py): a ground edge of pale chitin, polished shell with keels and grains, soft joint skin,
amber light, brass, horn, leather, cloth, ice with cracks inside it, northern light, silver, birch. -> tex_src/<piece>/{base_color,normal,metallic,roughness,emissive}.png, emissive_linear.npy"""
import os, sys, time
import numpy as np
from numba import njit
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME); from kinds_n import KIND, NAMES
folder, name = sys.argv[1:3]; HERE = os.path.join(ME, "..", folder); T0 = time.time()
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
h = np.zeros((S, S), np.float32); lin = np.full((S, S, 3), .02, np.float32); rou = np.full((S, S), .7, np.float32); met = np.zeros((S, S), np.float32); emi = np.zeros((S, S, 3), np.float32); print("PAINT read %.0f s" % (time.time() - T0))
def lay(c, k): global lin; lin = lin * (1 - k[..., None]) + c * k[..., None]
def tone(m, r): global rou; rou = np.where(m > 0, r, rou)
G2 = [rng.random((512, 512)).astype(np.float32) for _ in range(3)]
def n2(x, y, g=0, o=1): return nd.map_coordinates(G2[g % 3], [x + 37.7 * g, y + 11.3 * g], order=o, mode="grid-wrap", output=np.float32)      # noise over a surface's own directions
idh = lambda x: np.modf(np.abs(np.sin(x * 12.9898 + 1.3) * 43758.5453))[0].astype(np.float32); own_ = idh(I.astype(np.float64))      # a number of its own for every surface
edge_, shell, joint, glow, brass, horn, hide, sash, sash2, cord, ice, ribbon, silver, birch, gem, lame = (of(k) for k in NAMES); hollow = np.clip((1 - close) * 1.5, 0, 1); WEAR = np.zeros_like(h)
# ---- shell: polished chitin, near black, amber where it is thin; grains along the keels, pits, growth lines before the lip
sh = shell + lame
if sh.any():
    lip = st(v, .80, .99); t = np.clip(.30 + .55 * (small - .5) + .35 * (big - .5) + .24 * (own_ - .5) + .10 * (tiny - .5) + .20 * lip, 0, 1); c = ramp(np.clip(t + .30 * shell, 0, 1), ["100705", "2a1009", "5a240e", "94481a"])
    thin = np.clip(st(v, .90, 1.0) * (.55 + .6 * small) + .55 * e, 0, 1); c = lerp(c, ramp(np.clip(.35 + .7 * small, 0, 1), ["7a3a10", "b8671c", "e0a040"]), thin * .72)
    band = st(np.sin(v * 95 + 5 * noise(.02, 1) + 2 * small), .2, 1) * st(v, .45, .9); c *= (1 - .30 * band)[..., None]; mott = st(.6 * n2(u * 26, v * 3.2 + 9 * own_, 1) + .4 * fbm(.006, 1, 3), .54, .74); c = lerp(c, ramp(tiny, ["5a2810", "8a4517"]), mott * .55 * (1 - lip))
    lay(c, sh); k8 = np.where(shell > 0, np.clip(np.cos(u * 6.283 * 8), 0, 1) ** 4, st(np.abs(np.modf(u * 3.0 + .5)[0] - .5), .10, .02)); gr, gid = cells(.0034, 31, 2, sh); on = st(gid, .45, .60); bump = np.clip(1 - (gr[..., 0] / .34) ** 2, 0, 1) * on; field = np.clip(.95 * k8 * (.25 + .75 * st(v, .05, .6)) + .85 * st(noise(.030, 2), .60, .74), 0, 1)
    h += sh * (.00065 * bump * field - .00007 * band * st(v, .45, .9) + .00004 * (small - .5)); fine_, _ = cells(.0011, 32, 2, sh); h -= sh * .000035 * st(fine_[..., 1] - fine_[..., 0], .16, .0); lin = lerp(lin, lin * 2.1 + np.array([.03, .012, .003], np.float32), sh * bump * field * .8)
    tone(sh, .235 + .16 * (small - .5) + .10 * mott + .10 * band + .05 * (tiny - .5) + .20 * hollow); WEAR += sh * .5
# ---- soft skin of the joints: pale brown, folded
if joint.any(): f = np.sin(v * 60 + 4 * noise(.01, 1)); lay(ramp(np.clip(.4 + .25 * f + .5 * (small - .5), 0, 1), ["1c0a05", "4a1f0c", "87451a"]), joint); h += joint * .00022 * f; tone(joint, .55 + .1 * f)
# ---- the ground edge: chitin's own pale core, ground across; a band where light goes through; then the dark back with long growth lines
if edge_.any():
    a_ = np.clip((u - .01) / .98, 0, 1); ab = .215; q = np.clip(a_ / ab, 0, 1); al = v * 1.27; rag = .030 * (n2(al / .012, 0 * u, 0) - .5) + .020 * (n2(al / .0035, 0 * u, 1) - .5); gl = n2(al / .00085 + 1.6 * q, a_ * 14, 0); gl2 = n2(al / .0034 + .5 * q, a_ * 7, 1); long_ = n2(a_ * 85, al / .11, 2); long2 = n2(a_ * 26, al / .23, 1)
    pale = ramp(np.clip(.88 - .46 * q ** 1.6 + .16 * (gl - .5) + .20 * (gl2 - .5) + .40 * (small - .5) + .22 * (big - .5), 0, 1), ["7a4a20", "b58448", "dfc18a", "f6e8c8"]); amber = ramp(np.clip(.5 + .9 * (small - .5) + .3 * (long_ - .5), 0, 1), ["5a240a", "a4541a", "d8923a"]); dark = ramp(np.clip(.34 + .40 * (long_ - .5) + .45 * (long2 - .5) + .30 * (big - .5) - .15 * a_, 0, 1), ["0d0705", "28110a", "4f230f", "87461c"])
    x = a_ + rag; c = lerp(pale, amber, st(x, ab - .030, ab + .010)); c = lerp(c, dark, st(x, ab + .015, ab + .085)); hone = np.exp(-(a_ / .022) ** 2); c = lerp(c, hexa("fffaf0"), hone * .85); stain = st(fbm(.022, 2, 3), .60, .76) * (1 - hone) * (a_ < ab); c = lerp(c, c * np.array([.72, .52, .32], np.float32), stain * .55); nick = st(n2(al / .0021, a_ * 30, 2), .90, .97) * np.exp(-(a_ / .05) ** 2); c = lerp(c, hexa("7d5226"), nick * .6)
    lay(c, edge_); fr = edge_ * (a_ < ab); h -= fr * ((gl - .5) * .000035 + (gl2 - .5) * .00004 + nick * .00012); h -= edge_ * (1 - fr) * ((long_ - .5) * .00009 + (long2 - .5) * .00008); tone(edge_, np.where(a_ < ab, .33 + .16 * (gl - .5) + .20 * (small - .5) + .12 * stain, .27 + .16 * (long_ - .5) + .12 * (small - .5)))
# ---- horn: spines and the sting, black at the point, fibres along it; v = 1 at the root
if horn.any(): fb = n2(u * 60, v * 6, 0); c = ramp(np.clip(.10 + .62 * v ** 1.5 + .28 * (fb - .5) + .3 * (small - .5), 0, 1), ["080605", "1c100b", "4a2412", "95561f"]); lay(c, horn); h -= horn * .00007 * (fb - .5); tone(horn, .24 + .14 * (fb - .5) + .16 * v); WEAR += horn * .4
# ---- amber light: brightest in the middle, clouded
if glow.any(): f = np.clip(.45 + 1.3 * (fbm(.009, 1, 3) - .5) + .5 * (big - .5), 0, 1); lay(ramp(f, ["8a3a05", "d8800c", "ffc23c"]), glow); GLOW = np.stack([1.75 * f + .55, .80 * f + .16, .055 * f + .01], -1); emi += GLOW * glow[..., None] * .85; tone(glow, .3)
# ---- brass, leather, cord, cloth
if brass.any(): d2, id2 = cells(.0055, 6, 2, brass); f2 = np.clip(1 - (d2[..., 0] / .62) ** 2, 0, 1); c = ramp(np.clip(.44 + .8 * (small - .5) + .3 * (tiny - .5) + .2 * (id2 - .5), 0, 1), ["3a2510", "6e4a1c", "a9782f", "d8ac58"]); lay(c, brass); h -= brass * .00013 * f2; tone(brass, .36 + .3 * (small - .5) + .2 * hollow); met = np.where(brass > 0, 1 - .5 * hollow, met); WEAR += brass
def leather(m, cols):
    global h
    gx = np.abs(noise(.0034, 0) - noise(.0034, 1)); cr = st(np.abs(fbm(.026, 1, 3) - .5), .022, .003); gd, _ = cells(.0016, 9, 2, m); peb = st(gd[..., 1] - gd[..., 0], .02, .30); c = ramp(np.clip(.44 + 1.0 * (small - .5) + .5 * (big - .5) + .15 * (peb - .6), 0, 1), cols); c *= (1 - .45 * cr)[..., None]; lay(c, m); h += m * (.00010 * peb - .00012 * st(.08 - gx, 0, .08) - .00030 * cr); tone(m, .56 + .3 * (small - .5) + .12 * cr - .08 * peb)
if hide.any(): leather(hide, ["150b07", "33190f", "5a3019", "8f5a34"] if name == "stinger" else ["141a24", "26303f", "3f4e62", "71839a"])
if cord.any(): tw = np.sin(6.283 * (u * 3 + v * 40)); lay(ramp(np.clip(.5 + .28 * tw + .5 * (small - .5), 0, 1), ["2c1a0e", "5c3c22", "95683c"]), cord); h += cord * .0002 * tw; tone(cord, .8)
for m, cols in ((sash, ["7a3a06", "b8660f", "e09a2c", "f4c870"]), (sash2, ["3a1408", "6b2a12", "9a4a22", "c07a48"])):
    if m.any(): wa, wf = np.sin(6.283 * u * 34), np.sin(6.283 * v * 190); tl = np.where(np.sin(6.283 * (u * 17 + v * 95)) > 0, wa, wf); hem = st(np.abs(u - .5), .38, .42) * st(np.abs(u - .5), .47, .43); lay(ramp(np.clip(.46 + .16 * tl + .8 * (small - .5) + .4 * (big - .5) - .18 * hem, 0, 1), cols), m); h += m * .00007 * tl; tone(m, .82)
# ---- ice: deep and blue inside, pale at every cut edge, frost at the points; fractures inside it: thin planes, each a fan of light on one side of its line
icy = ice + gem
if icy.any():
    bev = (np.floor(np.clip((u - .03) / .94, 0, .999) * 12) % 2 == 0) * icy; rim_ = np.clip(st(edge, .06, .55) + .6 * e, 0, 1); cloud = fbm(.020, 1, 4, stretch=(1, 1, .45)); t = np.clip(.52 - .30 * v + .75 * (cloud - .5) + .30 * (own_ - .5) + .30 * rim_ + .24 * bev, 0, 1); c = ramp(t, ["062c52", "1a6596", "55a6cb", "a8d8ea", "e8f6fb"])
    q = np.random.default_rng(17); on_ = inside & (icy > 0); PI = pos[on_]; ck, fn = np.zeros(len(PI), np.float32), np.zeros(len(PI), np.float32); vein = (noise(.006, 0) - .5)[on_]; bend = [(noise(.018, i) - .5)[on_] for i in range(3)]; crack = np.zeros_like(h); fan = np.zeros_like(h)
    for i in range(110):
        c0 = PI[q.integers(len(PI))]; n0 = q.normal(size=3); n0[2] *= .8; n0 = (n0 / np.linalg.norm(n0)).astype(np.float32); R = q.uniform(.006, .020); d_ = PI - c0; r_ = np.linalg.norm(d_, axis=-1) / R; w_ = np.flatnonzero(r_ < 1); d_, rr = d_[w_], r_[w_]; s_ = d_ @ n0 + .0016 * vein[w_] + .25 * R * bend[i % 3][w_]; m_ = st(rr, 1.0, .55)
        ck[w_] = np.maximum(ck[w_], np.exp(-(s_ / .00035) ** 2) * m_ * q.uniform(.5, 1)); fn[w_] = np.maximum(fn[w_], np.exp(-np.abs(s_) / (.22 * R)) * (s_ > 0) * m_ * q.uniform(.25, .75) * (.45 + 1.1 * n2(np.arctan2(d_[..., 0], d_[..., 2]) * 9 + i, rr * .7, i)))
    crack[on_] = ck; fan[on_] = fn
    bub = st(noise(.0022, 2), .90, .97) * st(noise(.02, 1), .55, .7); frost = np.clip(st(v + .5 * (small - .5), .20, .02) * .7 + st(small * .6 + tiny * .4, .60, .74) * .30, 0, 1)
    c = lerp(c, hexa("bfe6f2"), np.clip(fan, 0, 1) * .62); c = lerp(c, hexa("f4fcff"), np.clip(crack + .5 * bub, 0, 1) * .85); c = lerp(c, hexa("dceef5"), frost * .65); c = lerp(c, hexa("f2fbff"), np.clip(rim_ ** 1.5 * .70 + .22 * bev, 0, 1)); lay(c, icy)
    h -= icy * (.00012 * crack - .00004 * frost * tiny); tone(icy, .13 + .42 * frost + .18 * rim_ + .10 * crack + .10 * (small - .5)); deep = icy * st(v, .25, 1.0) * (1 - rim_) * (1 - frost); emi += deep[..., None] * np.array([.008, .085, .17], np.float32) * (.5 + cloud)[..., None] + (icy * (fan * .6 + crack) * st(v, 0, .8))[..., None] * np.array([.02, .10, .14], np.float32)
# ---- northern light: rays along the curtain, green at its foot, then blue and violet, thin and dark where it ends
if ribbon.any():
    s_ = (np.clip(u, .02, .98) - .5) * 2; k_ = np.clip((v - .02) / .96, 0, 1); wav = s_ + .10 * np.sin(k_ * 5 + s_ * 3); ray = .55 * n2(wav * 11, k_ * .9, 0) + .30 * n2(wav * 27, k_ * 1.5, 1) + .15 * n2(wav * 64, k_ * 2.4, 2); ray = st(ray, .26, .74); hue = np.clip(k_ * 1.02 + .16 * (n2(wav * 5, k_ * 1.2, 2) - .5) + .03, 0, 1)
    stops = [0, .16, .36, .56, .76, 1]; col = np.stack([np.interp(hue, stops, x) for x in ([.05, .03, .02, .09, .34, .22], [1.0, .95, .62, .24, .10, .05], [.34, .62, .95, 1.0, .88, .50])], -1).astype(np.float32); fold = np.clip(1.25 * close - .1, .15, 1); pw = (.22 + 1.05 * ray) * (.45 + .55 * fold) * st(k_, -.05, .10) * (1 - .90 * st(k_ + .16 * (1 - ray), .52, 1.0))
    lay(np.clip(col * (.16 + .55 * ray * (1 - .55 * k_))[..., None] + .02, 0, 1), ribbon); emi += col * (1.15 * pw * ribbon)[..., None]; h += ribbon * .00010 * ray; tone(ribbon, .5)
# ---- silver: drawn and polished, dark in the hollows; birch: pale bark with its dashes
if silver.any(): dr = n2(v * 160, u * 5, 0); d2, id2 = cells(.0050, 6, 2, silver); f2 = np.clip(1 - (d2[..., 0] / .62) ** 2, 0, 1); lay(ramp(np.clip(.66 + .16 * (dr - .5) + .7 * (small - .5) + .10 * (id2 - .5) - .75 * hollow, 0, 1), ["333b46", "8b949f", "ccd3da", "f7f9fb"]), silver); h -= silver * (.00010 * f2 + .00002 * (dr - .5)); tone(silver, .27 + .12 * (dr - .5) + .26 * (small - .5) + .22 * hollow); met = np.where(silver > 0, 1 - .4 * hollow, met); WEAR += silver
if birch.any(): da = st(n2(u * 9, v * 26, 1), .74, .84); lay(lerp(ramp(np.clip(.6 + .6 * (small - .5) + .2 * (n2(u * 30, v * 60, 0) - .5), 0, 1), ["8d887e", "c6c1b6", "efebe2"]), hexa("3a342e"), da * .8), birch); h -= birch * .00012 * da; tone(birch, .7)
# ---- use: bright edges on metal, amber ones on shell, dust in the corners
w = np.clip(st(e, .10, .42) * st(small + .30 * e, .34, .54), 0, 1) * WEAR * (1 - np.clip((1 - close) * 1.4, 0, .9)); bare = np.where(brass[..., None] > 0, hexa("f0c878"), np.where(silver[..., None] > 0, hexa("eef2f6"), hexa("c98a3e"))); lin = lerp(lin, bare * (.80 + .4 * tiny)[..., None], np.clip(w, 0, 1) * .75); f = np.clip(st(e, .10, .45) * st(small, .32, .60), 0, 1) * (hide + birch); lin = lerp(lin, np.clip(lin * 1.75 + .02, 0, 1), f * .55)
light_ = glow + ribbon; scr = np.zeros_like(h)
for a, sz, g in ((.4, .0045, 0), (1.2, .0060, 1), (2.3, .0040, 2)): a1, a2 = np.cos(a) * pos[..., 1] + np.sin(a) * pos[..., 2], -np.sin(a) * pos[..., 1] + np.cos(a) * pos[..., 2] + pos[..., 0] * .6; q = nd.map_coordinates(G[g], [a1 / .05 + 3, a2 / .0011, np.full_like(a1, 5.5 + a)], order=1, mode="grid-wrap"); scr = np.maximum(scr, st(q, .90, .985) * st(noise(.05, g), .50, .66))
scr *= brass + silver + .6 * sh; h -= scr * .00004; rou += .12 * scr * sh; lin = lerp(lin, bare * .6, scr * (.30 * (brass + silver) + .10 * sh))
DUST = hexa("6e5434") if name == "stinger" else hexa("5a6a78"); dirt = np.clip((hollow * .95 + (1 - far) * .35) * st(big * .4 + small * .8, .36, .74), 0, .8) * (1 - light_) * (1 - .9 * ice); lin = lerp(lin, lin * .30 + DUST * .16, dirt); rou += .26 * dirt * (1 - ice); met *= 1 - .6 * dirt
shade = (.50 + .50 * np.clip(far * 1.12, 0, 1)) * (.52 + .48 * np.clip(close * 1.08, 0, 1)); shade = np.where(light_ > 0, .8 + .2 * shade, shade); lin *= (shade * (.88 + .24 * big))[..., None]
# the light the seams throw on what lies beside them
gm = inside & (glow > 0) & (rng.random((S, S)) < .06)
if gm.any(): dg = cKDTree(pos[gm]).query(pos.reshape(-1, 3), distance_upper_bound=.03, workers=3)[0].reshape(S, S); dg = np.where(np.isfinite(dg), dg, 1); near_ = np.exp(-dg / .0042) * (1 - glow) * (1 - ribbon); emi += near_[..., None] * np.array([.30, .105, .008], np.float32) * (.5 + small)[..., None]
# ---- one normal map
dy, dx = np.gradient(nd.gaussian_filter(h, .6)); same = (lab == nd.minimum_filter(lab, 3)) & inside; dx, dy = (np.where(same, q, 0) / px for q in (dx, dy)); nm = np.stack([bn[..., 0] - dx, bn[..., 1] - dy, np.maximum(bn[..., 2], .25)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True); out = os.path.join(HERE, "tex_src", name); os.makedirs(out, exist_ok=True)
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(os.path.join(out, n + ".png"), compress_level=3)
save(np.clip(lin, 0, 1) ** (1 / 2.2), "base_color"); save(nm * .5 + .5, "normal"); save(np.repeat(np.clip(met, 0, 1)[..., None], 3, -1), "metallic"); save(np.repeat(np.clip(rou, .14, .96)[..., None], 3, -1), "roughness"); np.save(os.path.join(out, "emissive_linear.npy"), emi.astype(np.float32)); save(np.clip(emi, 0, 1) ** (1 / 2.2), "emissive")
print("PAINT %s %.0f s: made of" % (name, time.time() - T0), ", ".join("%s %d" % (NAMES[k], n) for k, n in zip(*np.unique(kt, return_counts=True))), "; %.0f%% of the picture used, wear %.3f, dirt %.3f, light %.4f" % (100 * inside.mean(), w[inside].mean(), dirt[inside].mean(), emi[inside].mean()))
