"""Paints a round N shield, glass weapon or the anchor after fine/mesh.py has given every surface its own room: python arms_n/paint_a.py <folder> <piece>   (PYTHONPATH=$GEAR_WORK/py)
As dunesting_n/paint_n.py: drawn in space or along the shape's own directions; the shapes' own numbers come from ice_n.py, coil.py and flakes.py.
-> tex_src/<piece>/{base_color,normal,metallic,roughness,emissive}.png, emissive_linear.npy"""
import os, sys, time
import numpy as np
from numba import njit
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME); from kinds_a import KIND, NAMES
folder, name = sys.argv[1:3]; WHAT = {"icewall_n": "ice", "coilshield_n": "coil", "glass_n": "glass", "anchor_n": "sea", "wingcase_n": "wing", "mendshield_n": "mend", "furnacedoor_n": "furnace", "lilywand_n": "lily", "amberhammer_n": "amber", "coilmace_n": "shell", "mendmace_n": "bell", "tuskaxe_n": "tusk", "cleaver_n": "forged", "sawfish_n": "saw", "dunebow_n": "dune", "fenbow_n": "fen", "chime_n": "chime", "lilystaff_n": "lily", "orrery_n": "star", "moth_n": "moth", "glaive_n": "carrion", "khopesh_n": "rites", "clamshield_n": "clam", "clamshield2_n": "clam2", "fang_n": "fang", "claw_n": "claw", "coralwand_n": "coralwand", "gaff_n": "gaff", "storm_n": "storm", "fenfang_n": "fenfang", "kukri_n": "kukri", "eclipse_n": "eclipse", "jelly_n": "jelly", "viperbow_n": "viperbow", "snap_n": "snap", "icemace_n": "icemace", "starwand_n": "star", "wingbow_n": "wingbow", "sundial_n": "eclipse", "anvil_n": "snap", "antlerbow_n": "antler", "darner_n": "wingbow", "stagknife_n": "antler", "springtrap_n": "snap", "starwand2_n": "star", "anvil2_n": "snap", "veil_n": "veil", "vial_n": "vial", "gillhook_n": "gillhook", "fangback_n": "fangback", "heartwood_n": "heart", "thornclaw_n": "thorn"}[folder]; HERE = os.path.join(ME, "..", folder); folder = {"starwand2_n": "starwand_n", "anvil2_n": "anvil_n"}.get(folder, folder); T0 = time.time()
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
K_ = {k: of(k) for k in NAMES}; hollow = np.clip((1 - close) * 1.5, 0, 1); WEAR = np.zeros_like(h)
line = lambda d, w: np.exp(-(d / w) ** 2); saw = lambda x: np.abs(np.modf(np.abs(x))[0] - .5) * 2; bare_ = np.zeros((S, S, 3), np.float32)      # saw: 1 at whole numbers, 0 between
def used(m, c, k=1.0):
    """how a kind looks where hands and blows have been"""
    global WEAR, bare_
    WEAR = WEAR + m * k; bare_ = np.where(m[..., None] > 0, hexa(c), bare_)
def metal(m, cols, worn, size=.0055, dent=.00016, r0=.34, soot="10141a", green=None):
    """beaten metal: shallow dishes, dark in the corners; green: verdigris that creeps out of them"""
    global h, met, lin, rou
    if not m.any(): return
    d2, id2 = cells(size, 6, 2, m); f2 = np.clip(1 - (d2[..., 0] / .66) ** 2, 0, 1); dr = noise(.0016, 1, (1, 1, .12)); lay(ramp(np.clip(.50 + .60 * (small - .5) + .35 * (big - .5) + .10 * (id2 - .5) + .10 * (dr - .5) - .45 * hollow, 0, 1), cols), m); h -= m * (dent * f2 + .00002 * (dr - .5)); tone(m, r0 + .24 * (small - .5) + .10 * (dr - .5) + .22 * hollow); met = np.where(m > 0, 1 - .4 * hollow, met); used(m, worn)
    if green:
        run = noise(.012, 1, (1, 1, .25)); wet = np.clip(1.1 * hollow + .8 * (1 - far), 0, 1.6); pat = m * st(wet * .60 + .62 * (small - .5) + .42 * (run - .5) + .55 * (big - .5), .20, .52) * (1 - .8 * st(e, .1, .5)); lay(ramp(np.clip(.45 + .9 * (tiny - .5) + .5 * (small - .5), 0, 1), green), pat * .85); rou = rou + (.80 - rou) * pat * .85; met = met * (1 - .85 * pat); h += .00008 * pat * (tiny - .3)
def cut_in(m, d, dark="0c1014", deep=.0004):
    """engraved: d 0..1"""
    global h, lin, rou
    d = np.clip(d, 0, 1) * m; h -= deep * d; lin = lerp(lin, hexa(dark), d * .75); rou = rou + .2 * d
def leather(m, cols):
    global h
    gx = np.abs(noise(.0034, 0) - noise(.0034, 1)); cr = st(np.abs(fbm(.026, 1, 3) - .5), .022, .003); gd, _ = cells(.0016, 9, 2, m); peb = st(gd[..., 1] - gd[..., 0], .02, .30); c = ramp(np.clip(.44 + 1.0 * (small - .5) + .5 * (big - .5) + .15 * (peb - .6), 0, 1), cols); c *= (1 - .45 * cr)[..., None]; lay(c, m); h += m * (.00010 * peb - .00012 * st(.08 - gx, 0, .08) - .00030 * cr); tone(m, .56 + .3 * (small - .5) + .12 * cr - .08 * peb)
def planks(m, cols, wide=.062):
    """boards side by side, each of its own log"""
    global h
    b = pos[..., 1] / wide + .25; n_ = np.floor(b); gap = st(np.minimum(np.modf(b - n_ + 1)[0], 1 - np.modf(b - n_ + 1)[0]) * wide, .0022, .0008); i_ = idh(n_ + 3.0); y_ = pos[..., 1] + .004 * np.sin(pos[..., 2] * 9 + i_ * 40) + .010 * (noise(.12, 2) - .5); gr = n2(y_ / .0011 + 60 * i_, pos[..., 2] / .11, 0); g2 = n2(y_ / .0045 + 30 * i_, pos[..., 2] / .16 + i_, 1); lay(ramp(np.clip(.46 + .34 * (gr - .5) + .55 * (g2 - .5) + .26 * (i_ - .5) + .35 * (big - .5) - .8 * gap, 0, 1), cols), m); h -= m * (.00020 * gr + .0011 * gap); tone(m, .66 + .2 * (gr - .5))
LAMP = {"veil": ([.12, .62, 1.35], ["1a68a8", "70ccf4", "ecfcff"]), "vial": ([.12, .62, 1.35], ["1a68a8", "70ccf4", "ecfcff"]), "gillhook": ([.12, .62, 1.35], ["1a68a8", "70ccf4", "ecfcff"]), "fangback": ([1.8, .52, .06], ["a02c04", "ff8418", "ffe48e"]), "heart": ([.62, 1.15, .10], ["3c7a08", "9adc1c", "f0ffa8"]), "thorn": ([.50, 1.10, .12], ["3c7a08", "9adc1c", "f0ffa8"]), "icemace": ([.10, .80, 1.55], ["1470b8", "58ccf8", "e4fcff"]), "wingbow": ([.25, 1.35, .75], ["128a5a", "5cf0b0", "e6ffee"]), "antler": ([.20, .85, 1.35], ["2a78b0", "8cdcf8", "f2fdff"]), "fenfang": ([.10, 1.0, 1.15], ["0e6a7a", "3cd0dc", "d8ffff"]), "kukri": ([1.7, .95, .18], ["a86a08", "ffc83c", "fff4b4"]), "eclipse": ([1.7, 1.05, .35], ["c07810", "ffd05c", "fffbe4"]), "jelly": ([.15, 1.0, 1.15], ["1a7aa8", "50d8f0", "e4ffff"]), "viperbow": ([.45, 1.5, .10], ["2a7a08", "8af01c", "ecffa0"]), "snap": ([1.9, .62, .08], ["a02c04", "ff8418", "ffe48e"]), "fang": ([.45, 1.5, .10], ["2a7a08", "8af01c", "ecffa0"]), "claw": ([1.7, .80, .10], ["a05a08", "f8b424", "fff0a0"]), "coralwand": ([.12, .95, 1.15], ["0e6a8a", "3cc8e8", "d8fbff"]), "gaff": ([.85, 1.25, .25], ["5a8a10", "c8f04c", "faffc8"]), "storm": ([.25, .85, 1.7], ["1a50c0", "68c0ff", "f0fbff"]), "chime": ([.10, 1.10, .85], ["0c6a6a", "46dcc4", "dcfff6"]), "star": ([.18, .70, 1.45], ["143a9a", "5ab0f4", "e4f8ff"]), "moth": ([1.15, 1.05, .45], ["9a8a30", "f0e08a", "fffde0"]), "carrion": ([1.8, .60, .10], ["a03c08", "f49024", "ffe49a"]), "rites": ([1.8, .60, .10], ["a03c08", "f49024", "ffe49a"]), **{"clam2": ([.10, 1.0, 1.0], ["0e6a7a", "3cd0dc", "d8ffff"])}, "clam": ([.10, 1.0, 1.0], ["0e6a7a", "3cd0dc", "d8ffff"]), "ice": ([.12, .75, 1.35], ["1a5f9a", "6fd0f5", "e0fbff"]), "coil": ([.05, 1.05, .78], ["0c6a5a", "36d6b4", "c8fff0"]), "glass": ([1.05, .16, 1.90], ["4a1090", "a848f0", "f0c8ff"]), "sea": ([.08, .95, 1.10], ["0e6a7a", "3cd0dc", "d8ffff"]), "furnace": ([1.9, .52, .07], ["a02804", "ff7a12", "ffe08a"]), "lily": ([1.5, .95, .30], ["d89a30", "ffdf86", "fffbe0"]), "shell": ([.12, 1.20, .78], ["0c6a5a", "36d6b4", "c8fff0"]), **{k: ([1.7, .72, .10], ["a04c08", "f0a024", "ffe89a"]) for k in ("wing", "amber", "mend", "bell")}, **{k: ([1.05, .20, 2.05], ["4a1090", "a848f0", "f0c8ff"]) for k in ("tusk", "forged")}, "saw": ([.95, 1.05, .55], ["6a7a2a", "d2e08a", "fdffe0"]), "dune": ([1.7, .80, .14], ["a05a10", "f4b43c", "fff0b0"]), "fen": ([.20, .95, 1.30], ["145a7a", "5cc8ee", "e0fbff"])}[WHAT];
STEEL_ = ["5a6674", "a4b0bc", "d8e0e6", "fbfdfe"] if WHAT == "chime" else ["6a7480", "a8b4bc", "d6dee2", "fcfefe"] if folder in ("starwand_n", "darner_n", "stagknife_n") else ["3a4552", "7d8b99", "bcc8d1", "f4f8fa"]; IRON_ = ["141210", "2e2a27", "544d47", "9a9085"] if WHAT in ("furnace", "tusk", "forged", "carrion", "rites", "snap") else ["16151b", "302e3a", "565364", "9a95aa"]; GREEN = ["1c4a40", "3f8a78", "7cbfa8", "c0e2d2"]
metal(K_["STEEL"], STEEL_, "eef4f8"); metal(K_["IRON"], IRON_, "b0a494" if WHAT == "furnace" else "a49cb4", r0=.30); metal(K_["GOLD"], ["3a424a", "828c96", "c0cad2", "f6fafc"] if WHAT == "antler" else ["4a3216", "a0722c", "dcae4c", "fbe294"] if WHAT in ("star", "moth") else ["3a2510", "7a531f", "b98a35", "e6c06a"], "fbfeff" if WHAT == "antler" else "f6d88a", green=GREEN if WHAT in ("ice", "coil", "sea", "shell", "saw", "fen", "clam", "clam2") else None); metal(K_["BRONZE"], ["2a180c", "5a3a18", "8f6428", "c49a4c"], "eec77c", .0095, .00050, .38, green=GREEN if WHAT not in ("amber", "wing", "tusk", "forged", "dune", "star", "moth", "carrion", "rites", "kukri", "snap", "eclipse", "wingbow", "antler") else None)
if K_["HIDE"].any(): leather(K_["HIDE"], {"veil": ["1c0f08", "4c2c16", "80502a", "b88650"], "vial": ["1c0f08", "4c2c16", "80502a", "b88650"], "gillhook": ["1c0f08", "4c2c16", "80502a", "b88650"], "fangback": ["1c0f08", "4c2c16", "80502a", "b88650"], "heart": ["1c0f08", "4c2c16", "80502a", "b88650"], "thorn": ["1c0f08", "4c2c16", "80502a", "b88650"], "icemace": ["0c0e12", "1e242c", "3a444e", "6c7a86"], "wingbow": ["1a120e", "36281e", "5c4838", "8c745c"], "antler": ["16100c", "32261e", "564436", "887260"], "fenfang": ["0c1014", "242a30", "444c52", "747e80"], "kukri": ["1c0e08", "44230f", "70401f", "a87440"], "eclipse": ["08080a", "1a191e", "302e36", "5a5660"], "jelly": ["100e1e", "25223e", "3e3a62", "6e6a94"], "viperbow": ["0a120a", "1c2c1a", "34492c", "66794c"], "snap": ["1a0c08", "3e2016", "683a28", "9a6448"], "fang": ["0a120a", "1c2c1a", "34492c", "66794c"], "claw": ["1a0d08", "422414", "6e4024", "a46e42"], "coralwand": ["100e1e", "25223e", "3e3a62", "6e6a94"], "gaff": ["0a1012", "1a272c", "30444a", "5e787c"], "storm": ["0e1016", "242831", "3e444f", "6e7683"], "chime": ["10141e", "263044", "44546e", "7a8ca4"], "star": ["0c1026", "1c2650", "344680", "6478b0"], "moth": ["0c1812", "1e3a2c", "366050", "6a9480"], "carrion": ["140c08", "33211a", "573a2a", "86624a"], "rites": ["140c08", "33211a", "573a2a", "86624a"], "clam": ["120f0d", "2c241d", "4a3c2f", "7a6650"], "clam2": ["120f0d", "2c241d", "4a3c2f", "7a6650"], "ice": ["10161e", "242e3a", "3e4a58", "6f7f8e"], "wing": ["12182c", "243056", "3c4c76", "6c7ea4"], "amber": ["12182c", "243056", "3c4c76", "6c7ea4"], "mend": ["1c0f0a", "402318", "6a3c28", "9a6448"], "furnace": ["140c08", "2e1c12", "4c3020", "7a5238"], "lily": ["2a140a", "5a2e16", "8a5028", "bc7c48"], "shell": ["160d08", "33200f", "5a3a1e", "8f6438"], "bell": ["1c0f0a", "402318", "6a3c28", "9a6448"], "tusk": ["100b09", "2a1f19", "48372d", "715b4a"], "forged": ["100b09", "2a1f19", "48372d", "715b4a"], "saw": ["0e1416", "223034", "3a4c50", "627a7c"], "dune": ["1c0f08", "46260f", "78461f", "aa7440"], "fen": ["0e0c0c", "2a2220", "48403a", "726860"], "coil": ["160d08", "33200f", "5a3a1e", "8f6438"], "glass": ["08070a", "19171d", "302c37", "57505f"], "sea": ["120f0d", "2c241d", "4a3c2f", "7a6650"]}[WHAT])
if K_["WOOD"].any(): planks(K_["WOOD"], ["14181e", "2c343c", "4c565e", "7c8890"] if WHAT == "ice" else ["1c100a", "3c2413", "63401f", "96693a"])
if K_["DARK"].any(): lay(ramp(small, ["010203", "0a0f16"]), K_["DARK"]); tone(K_["DARK"], .8)
if K_["LIGHT"].any(): f = np.clip(.5 + 1.2 * (fbm(.010, 1, 3) - .5) + .4 * (big - .5), 0, 1); lay(ramp(f, LAMP[1]), K_["LIGHT"]); emi += np.array(LAMP[0], np.float32) * ((.55 + .9 * f) * K_["LIGHT"])[..., None]; tone(K_["LIGHT"], .25)
if K_["CORD"].any(): tw = np.sin(6.283 * (u * 3 + v * 40)); lay(ramp(np.clip(.5 + .28 * tw + .5 * (small - .5), 0, 1), {"amber": ["12182c", "2a3a6e", "5a70a8"], "bell": ["141c44", "2c4a90", "7090c8"], "tusk": ["120d0a", "33281f", "6a5644"], "forged": ["120d0a", "33281f", "6a5644"], "glass": ["0c0a10", "241f2c", "4a4258"], "sea": ["1d1a14", "4c4433", "8a7d60"], "dune": ["0a1618", "24424a", "6c9094"]}.get(WHAT, ["1d1a14", "4c4433", "8a7d60"])), K_["CORD"]); h += K_["CORD"] * .0002 * tw; tone(K_["CORD"], .8)
exec(compile(open(os.path.join(ME, "look_%s.py" % WHAT), encoding="utf8").read(), "look_%s.py" % WHAT, "exec"))
# ---- use: bright edges, scratches, dirt in the corners, shade
w = np.clip(st(e, .10, .42) * st(small + .30 * e, .32, .52), 0, 1) * np.clip(WEAR, 0, 1) * (1 - np.clip((1 - close) * 1.4, 0, .9)); lin = lerp(lin, bare_ * (.80 + .4 * tiny)[..., None], w * .78); light_ = np.clip(K_["LIGHT"] + K_["EYE"], 0, 1); scr = np.zeros_like(h)
for a, sz, g in ((.4, .0045, 0), (1.2, .0060, 1), (2.3, .0040, 2)): a1, a2 = np.cos(a) * pos[..., 1] + np.sin(a) * pos[..., 2], -np.sin(a) * pos[..., 1] + np.cos(a) * pos[..., 2] + pos[..., 0] * .6; q = nd.map_coordinates(G[g], [a1 / .05 + 3, a2 / .0011, np.full_like(a1, 5.5 + a)], order=1, mode="grid-wrap"); scr = np.maximum(scr, st(q, .90, .985) * st(noise(.05, g), .50, .66))
scr *= met; h -= scr * .00004; lin = lerp(lin, bare_ * .6, scr * .28); DUST = hexa({"ice": "7d93a4", "chime": "8d9cac", "coil": "5c4a32", "glass": "1c1626", "sea": "4a5344"}.get(WHAT, "5c4a34")); clear_ = np.clip(light_ + K_["ICE"] + K_["PANE"] + K_["RIMICE"] + K_["GLASS"] + K_["FLAKE"] + K_["DARK"] + K_["AMBER"] + K_["CORE"] + K_["COAL"] + K_["PORC"] * .7 + K_["PETAL"] * .8, 0, 1)
dirt = np.clip((hollow * .95 + (1 - far) * .35) * st(big * .4 + small * .8, .36, .74), 0, .8) * (1 - light_) * (1 - .9 * clear_); lin = lerp(lin, lin * .30 + DUST * .16, dirt); rou += .24 * dirt; met *= 1 - .5 * dirt; shade = (.50 + .50 * np.clip(far * 1.12, 0, 1)) * (.52 + .48 * np.clip(close * 1.08, 0, 1)); shade = np.where(light_ > 0, .85 + .15 * shade, np.where(clear_ > 0, .35 + .65 * shade, shade)); lin *= (shade * (.90 + .20 * big))[..., None]
gm = inside & (light_ > 0) & (rng.random((S, S)) < .06)
if gm.any(): dg = cKDTree(pos[gm]).query(pos.reshape(-1, 3), distance_upper_bound=.04, workers=3)[0].reshape(S, S); dg = np.where(np.isfinite(dg), dg, 1); emi += (np.exp(-dg / .0050) * (1 - light_) * (.5 + small) * (.012 if WHAT in ("dune", "fen", "chime") else .05 if WHAT in ("rites", "snap") else .05 if folder in ("starwand_n", "anvil_n", "stagknife_n") else .04 if WHAT in ("veil", "vial", "gillhook", "fangback", "heart", "thorn") else .03 if WHAT == "eclipse" else .07 if WHAT in ("kukri", "viperbow", "fenfang") else .22))[..., None] * np.array(LAMP[0], np.float32)
# ---- one normal map
dy, dx = np.gradient(nd.gaussian_filter(h, .6)); same = (lab == nd.minimum_filter(lab, 3)) & inside; dx, dy = (np.where(same, q, 0) / px for q in (dx, dy)); nm = np.stack([bn[..., 0] - dx, bn[..., 1] - dy, np.maximum(bn[..., 2], .25)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True); out = os.path.join(HERE, "tex_src", name); os.makedirs(out, exist_ok=True)
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(os.path.join(out, n + ".png"), compress_level=3)
save(np.clip(lin, 0, 1) ** (1 / 2.2), "base_color"); save(nm * .5 + .5, "normal"); save(np.repeat(np.clip(met, 0, 1)[..., None], 3, -1), "metallic"); save(np.repeat(np.clip(rou, .14, .96)[..., None], 3, -1), "roughness"); np.save(os.path.join(out, "emissive_linear.npy"), emi.astype(np.float32)); save(np.clip(emi, 0, 1) ** (1 / 2.2), "emissive")
print("PAINT %s %.0f s: made of" % (name, time.time() - T0), ", ".join("%s %d" % (NAMES[k], n) for k, n in zip(*np.unique(kt, return_counts=True))), "; %.0f%% of the picture used, wear %.3f, dirt %.3f, light %.4f" % (100 * inside.mean(), w[inside].mean(), dirt[inside].mean(), emi[inside].mean()))
