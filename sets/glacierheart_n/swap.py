"""Numpy only: solid parts of a finished chest (<set>_f) taken out and new ones put in; everything else stays as it is, byte for byte (points, weights, places in the picture, pixels, cloth).
read / write: the glb's one primitive as arrays; room(): the free pixels; pack(): places for new islands in them; paint helpers: one texel = one point of a surface that is known as a formula."""
import json, os, struct
import numpy as np
from numba import njit
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image
S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); SIZE = 2048
game = lambda P: np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)      # Blender -> the glb's frame
back = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def read(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; p = J["meshes"][0]["primitives"][0]; A = p["attributes"]
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; assert "byteStride" not in v
        return np.frombuffer(B, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c).copy()
    M = dict(P=acc(A["POSITION"]), N=acc(A["NORMAL"]), U=acc(A["TEXCOORD_0"]), J=acc(A["JOINTS_0"]), W=acc(A["WEIGHTS_0"]), T=acc(p["indices"]).astype(np.int64).reshape(-1, 3)); M["U"][:, 1] = 1 - M["U"][:, 1]      # v from the bottom up, as everywhere here
    M["U_raw"] = acc(A["TEXCOORD_0"]); M["names"] = [J["nodes"][k]["name"] for k in J["skins"][0]["joints"]]; return M, J, B


def write(f, M, J, B):
    """the same file with this primitive's arrays; the other views (pictures, bones) are copied"""
    J = json.loads(json.dumps(J)); p = J["meshes"][0]["primitives"][0]; A = p["attributes"]; wide = len(M["P"]) > 65535
    new = {A["POSITION"]: M["P"].astype("<f4"), A["NORMAL"]: M["N"].astype("<f4"), A["TEXCOORD_0"]: M["U_raw"].astype("<f4"), A["JOINTS_0"]: M["J"].astype("u1"), A["WEIGHTS_0"]: M["W"].astype("<f4"), p["indices"]: M["T"].reshape(-1, 1).astype("<u4" if wide else "<u2")}
    byview = {J["accessors"][i]["bufferView"]: (i, a) for i, a in new.items()}; out = b""
    for k, v in enumerate(J["bufferViews"]):
        o = v.get("byteOffset", 0); d = B[o:o + v["byteLength"]]
        if k in byview: i, a = byview[k]; d = a.tobytes(); J["accessors"][i]["count"] = len(a) * (a.shape[1] if a.shape[1] == 1 else 1)
        out += b"\0" * (-len(out) % 4); v["byteOffset"] = len(out); v["byteLength"] = len(d); out += d
    J["accessors"][p["indices"]]["componentType"] = 5125 if wide else 5123; a = J["accessors"][A["POSITION"]]; a["min"], a["max"] = M["P"].min(0).astype(float).tolist(), M["P"].max(0).astype(float).tolist(); out += b"\0" * (-len(out) % 4); J["buffers"][0]["byteLength"] = len(out)
    h = json.dumps(J, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4); open(f, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(h) + len(out)) + struct.pack("<II", len(h), 0x4E4F534A) + h + struct.pack("<II", len(out), 0x004E4942) + out)


def parts(P, T):
    """loose parts by touching points -> a number for each triangle"""
    _, same = np.unique(P.round(5), axis=0, return_inverse=True); q = same.ravel()[T]; k = q.max() + 1; return connected_components(coo_matrix((np.ones(2 * len(q)), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), (k, k)), False)[1][q[:, 0]]


@njit(cache=True)
def raster(uv, S):
    who = np.full((S, S), -1, np.int32); bc = np.zeros((S, S, 3), np.float32)
    for t in range(len(uv)):
        a, b, c = uv[t, 0] * S - .5, uv[t, 1] * S - .5, uv[t, 2] * S - .5; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        for y in range(max(int(np.floor(min(a[1], b[1], c[1]))), 0), min(int(np.ceil(max(a[1], b[1], c[1]))), S - 1) + 1):
            for x in range(max(int(np.floor(min(a[0], b[0], c[0]))), 0), min(int(np.ceil(max(a[0], b[0], c[0]))), S - 1) + 1):
                l0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d; l1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d; l2 = 1 - l0 - l1
                if l0 >= -1e-4 and l1 >= -1e-4 and l2 >= -1e-4: who[y, x] = t; bc[y, x, 0] = l0; bc[y, x, 1] = l1; bc[y, x, 2] = l2
    return who, bc


@njit(cache=True)
def _box(uv, S, busy):
    for t in range(len(uv)):
        x0, y0 = int(np.floor(uv[t, :, 0].min() * S)), int(np.floor(uv[t, :, 1].min() * S)); x1, y1 = int(np.ceil(uv[t, :, 0].max() * S)), int(np.ceil(uv[t, :, 1].max() * S))
        if x1 - x0 < 4 or y1 - y0 < 4: busy[max(y0, 0):min(y1, S), max(x0, 0):min(x1, S)] = True


def busy(uvs, pad=3):
    """pixels that belong to the triangles that stay (thin ones too), with a margin"""
    m = np.zeros((SIZE, SIZE), bool)
    for uv in uvs: m |= raster(uv.astype(np.float64), SIZE)[0] >= 0; _box(uv.astype(np.float64), SIZE, m)
    return nd.binary_dilation(m, iterations=pad) if pad else m


def pack(taken, sizes, pad=3, step=2):
    """each (w, h) in pixels, the greatest first, to the first free place (may be turned) -> [(x, y, turned)] or None; the margin is inside the place"""
    I = np.zeros((SIZE + 1, SIZE + 1), np.int64); T = taken.copy(); out = [None] * len(sizes)
    for k in sorted(range(len(sizes)), key=lambda i: -sizes[i][0] * sizes[i][1]):
        I[1:, 1:] = T.cumsum(0).cumsum(1); best = None
        for t in (0, 1):
            w, h = (sizes[k][::-1] if t else sizes[k]); w, h = int(w) + 2 * pad, int(h) + 2 * pad
            if w >= SIZE or h >= SIZE: continue
            f = I[h:, w:] - I[:-h, w:] - I[h:, :-w] + I[:-h, :-w] == 0; y, x = np.nonzero(f[::step, ::step])
            if len(y): q = np.argmin(y + x * .001); c = (y[q], x[q] * step, y[q] * step, t, w, h); best = c if best is None or c[0] < best[0] else best
        if best is None: return None
        _, x, y, t, w, h = best; T[y:y + h, x:x + w] = True; out[k] = (x + pad, y + pad, t)
    return out


def load_tex(d):
    im = {n: np.asarray(Image.open(os.path.join(d, n + ".png")), np.float32)[::-1] / 255 for n in ("base_color", "normal", "metallic", "roughness")}; im["emissive"] = np.load(os.path.join(d, "emissive_linear.npy")).astype(np.float32); return im      # all from the bottom up


def save_tex(d, im, old=None, touched=None):
    """touched: only these pixels are written, the others keep the bytes they had in the folder old"""
    os.makedirs(d, exist_ok=True)
    for n in ("base_color", "normal", "metallic", "roughness"):
        a = (np.clip(im[n], 0, 1) * 255 + .5).astype(np.uint8)[::-1]
        if old: b = np.asarray(Image.open(os.path.join(old, n + ".png"))).copy(); b[touched[::-1]] = a[touched[::-1]]; a = b
        Image.fromarray(a).save(os.path.join(d, n + ".png"), compress_level=3)
    e = im["emissive"].astype(np.float32); np.save(os.path.join(d, "emissive_linear.npy"), e); Image.fromarray((np.clip(e, 0, 1)[::-1] ** (1 / 2.2) * 255 + .5).astype(np.uint8)).save(os.path.join(d, "emissive.png"), compress_level=3)


_rng = np.random.default_rng(5); _G = [_rng.random((64, 64, 64)).astype(np.float32) for _ in range(4)]
def noise(p, size, g=0): q = np.asarray(p) / size; return nd.map_coordinates(_G[g % 4], [(q[..., i] + 7.3 * i + 3.1 * g).ravel() for i in range(3)], order=1, mode="grid-wrap").reshape(q.shape[:-1])
def fbm(p, size, g=0, n=4): return sum(noise(p, size / 2 ** i, g + i) / 2 ** i for i in range(n)) / sum(1 / 2 ** i for i in range(n))


def tangent_normal(Ph, Pl, Nl):
    """the picture of the fine surface's normals over the coarse one: both given at the texels of a rectangle (rows = v, columns = u) -> normals in the coarse surface's own frame (as gltf_in.tangents_from_uv builds it)"""
    du, dv = np.gradient(Ph, axis=1), np.gradient(Ph, axis=0); lu, lv = np.gradient(Pl, axis=1), np.gradient(Pl, axis=0); n = unit(np.cross(du, dv)); n *= np.sign((n * Nl).sum(-1, keepdims=True) + 1e-9); t = unit(lu - Nl * (lu * Nl).sum(-1, keepdims=True)); b = np.cross(Nl, t); b *= np.sign((b * lv).sum(-1, keepdims=True) + 1e-9)
    q = np.stack([(n * t).sum(-1), (n * b).sum(-1), np.maximum((n * Nl).sum(-1), .12)], -1); return unit(q), n


# ---------------------------------------------------------------- the shoulder, as body_kit and kit3 have it (Blender frame, the wearer looks along -y)
A0, A1, A2 = np.array([.183, .074, 1.437]), np.array([.351, .116, 1.235]), np.array([.521, .077, 1.044]); D1 = unit(A1 - A0); UP0 = np.array([.42, -.05, 1.]); UP0 = unit(UP0 - D1 * (UP0 @ D1)); FW = np.cross(D1, UP0); L1, L2 = np.linalg.norm(A1 - A0), np.linalg.norm(A2 - A1); AT = [0, np.linalg.norm(np.array([.267, .095, 1.336]) - A0), L1, L1 + np.linalg.norm(np.array([.436, .096, 1.139]) - A1), L1 + L2]
def out_sh(a, k=0.0): a = np.asarray(a, float)[..., None]; return UP0 * np.cos(a) + FW * np.sin(a) + D1 * k
def on_sh(t, a, r): return A0 + D1 * np.asarray(t, float)[..., None] + out_sh(a) * np.asarray(r, float)[..., None]


def w_of(c):
    """body_kit.w_of for a point of the wearer's left shoulder -> {joint: share}"""
    t = (c - A0) @ D1; up = float(sm(c[2], 1.15, 1.32)); w = {"j015": up, "j013": 1 - up}; k = float(sm(t, -.055, .055) * sm(abs(c[0]), .13, .215)); w = {j: x * (1 - k) for j, x in w.items()}; a = [1] + [float(sm(t, AT[i] - .045, AT[i] + .045)) for i in range(1, 5)] + [0]
    for i, n in enumerate(("j040", "j041", "j042", "j043", "j044")): w[n] = k * max(a[i] - a[i + 1], 0)
    return {j: x for j, x in w.items() if x > .004}


RIGHT = {"j040": "j070", "j041": "j071", "j042": "j072", "j043": "j073", "j044": "j074"}


class Mesh:
    """new parts gathered: surf = a design (its own points, triangles, places in the picture), laid down any number of times, mirrored too"""
    def __init__(s): s.P, s.N, s.U, s.W, s.T, s.n = [], [], [], [], [], 0
    def add(s, P, N, U, T, weight):
        """P, N in the Blender frame, U from the bottom up; weight: {joint name: share} or a list of them"""
        s.P.append(P); s.N.append(N); s.U.append(U); s.W += weight if isinstance(weight, list) else [weight] * len(P); s.T.append(T + s.n); s.n += len(P)
    def both(s, P, N, U, T, weight):
        s.add(P, N, U, T, weight); m = np.array([-1, 1, 1]); r = lambda w: {RIGHT.get(j, j): x for j, x in w.items()}; s.add(P * m, N * m, U, T[:, ::-1], [r(w) for w in weight] if isinstance(weight, list) else r(weight))
    def into(s, M, gone):
        """M without the triangles gone, with the new ones behind"""
        T = M["T"][~gone]; used = np.unique(T); new = np.full(len(M["P"]), -1); new[used] = np.arange(len(used)); R = {k: M[k][used] for k in ("P", "N", "J", "W", "U_raw")}; o = len(used); U = np.concatenate(s.U); J, W = np.zeros((s.n, 4), np.uint8), np.zeros((s.n, 4), np.float32); at = {n: i for i, n in enumerate(M["names"])}
        for i, w in enumerate(s.W):
            q = sorted(w.items(), key=lambda x: -x[1])[:4]; t = sum(x for _, x in q)
            for c, (n, x) in enumerate(q): J[i, c], W[i, c] = at[n], x / t
        add = dict(P=game(np.concatenate(s.P)), N=game(unit(np.concatenate(s.N))), J=J, W=W, U_raw=np.stack([U[:, 0], 1 - U[:, 1]], -1)); O = dict(M); O.update({k: np.concatenate([R[k], add[k].astype(R[k].dtype)]) for k in R}); O["T"] = np.concatenate([new[T], np.concatenate(s.T) + o]); return O


def smooth_normals(P, T, power=1.0):
    _, same = np.unique(P.round(6), axis=0, return_inverse=True); same = same.ravel(); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); a = np.linalg.norm(f, axis=1, keepdims=True); f = f / np.maximum(a, 1e-15) * a ** power; n = np.zeros((same.max() + 1, 3))
    for i in range(3): np.add.at(n, same[T[:, i]], f)
    return unit(n)[same]


def sheet(rows, cols, wrap=False):
    """triangles of a grid of points, rows * cols"""
    i = np.arange((rows - 1) * cols).reshape(rows - 1, cols)[:, :-1].ravel(); return np.concatenate([np.stack([i, i + 1, i + cols + 1], 1), np.stack([i, i + cols + 1, i + cols], 1)])


def tangents(P, N, U, T):
    """gltf_in.tangents_from_uv, all at once -> tangent, its sign"""
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; d1, d2 = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]; r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; ok = np.abs(r) > 1e-14; r = np.where(ok, 1 / np.where(ok, r, 1), 0)[:, None]; t, b = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * r, (e2 * d1[:, :1] - e1 * d2[:, :1]) * r; A, B_ = np.zeros_like(P), np.zeros_like(P)
    for i in range(3): np.add.at(A, T[:, i], t); np.add.at(B_, T[:, i], b)
    A = unit(A - N * (A * N).sum(1, keepdims=True)); return A, np.where((np.cross(N, A) * B_).sum(1) < 0, -1., 1.)


OVER = 2                                                             # samples along each side of a texel
def bake(im, touched, P, N, U, T, par, surf, paint):
    """one design into the picture. par: the parameters of each point; surf(par) -> the fine surface; paint(par, p, n) -> dict(col linear, rough, metal, emit, bump metres (optional))"""
    lo = np.floor(U.min(0) * SIZE).astype(int) - 3; hi = np.ceil(U.max(0) * SIZE).astype(int) + 3; lo, hi = np.maximum(lo, 0), np.minimum(hi, SIZE); n = int((hi - lo).max()); S_ = n * OVER; who, bc = raster(((U * SIZE - lo) / n)[T].astype(np.float64), S_); h, w = hi[1] - lo[1], hi[0] - lo[0]; who, bc = who[:h * OVER, :w * OVER], bc[:h * OVER, :w * OVER]; ins = who >= 0
    near = nd.distance_transform_edt(~ins, return_distances=False, return_indices=True); Q, bc = who[near[0], near[1]], bc[near[0], near[1]][..., None]; mix = lambda A: (A[T[Q]] * bc).sum(2); q = mix(par); nl = unit(mix(N)); ta, sg = tangents(P, N, U, T); t = mix(ta); t = unit(t - nl * (t * nl).sum(-1, keepdims=True)); b = np.cross(nl, t) * mix(sg[:, None])
    e = np.ptp(par, axis=0) * 6e-4; p = surf(q); d = [surf(q + e * np.eye(2)[i]) - surf(q - e * np.eye(2)[i]) for i in (0, 1)]; nh = unit(np.cross(d[0], d[1])); s = (nh * nl).sum(-1, keepdims=True); nh = np.where(np.isfinite(nh).all(-1, keepdims=True) & (np.abs(s) > 1e-6), nh * np.sign(s), nl); c = paint(q, p, nh)
    if "bump" in c:                                                  # small relief that is only a height
        k = 1 / (np.linalg.norm(np.stack([np.gradient(p[..., i], axis=1) for i in range(3)], -1), axis=-1) + 1e-6), 1 / (np.linalg.norm(np.stack([np.gradient(p[..., i], axis=0) for i in range(3)], -1), axis=-1) + 1e-6); g = nd.gaussian_filter(c["bump"], .7); nh = unit(nh - t * np.clip(np.gradient(g, axis=1) * k[0], -1.2, 1.2)[..., None] - b * np.sign((np.stack([np.gradient(p[..., i], axis=0) for i in range(3)], -1) * b).sum(-1, keepdims=True)) * np.clip(np.gradient(g, axis=0) * k[1], -1.2, 1.2)[..., None])
    nm = np.stack([(nh * t).sum(-1), (nh * b).sum(-1), np.maximum((nh * nl).sum(-1), .15)], -1); f = lambda a: a.reshape(h, OVER, w, OVER, -1).mean((1, 3)); m = nd.binary_dilation(ins, iterations=OVER * 3); m = m.reshape(h, OVER, w, OVER).any((1, 3)); y, x = slice(lo[1], hi[1]), slice(lo[0], hi[0])
    for k, v in (("base_color", np.clip(f(c["col"]), 0, 1) ** (1 / 2.2)), ("normal", unit(f(unit(nm))) * .5 + .5), ("roughness", np.repeat(f(c["rough"]), 3, -1)), ("metallic", np.repeat(f(c["metal"]), 3, -1)), ("emissive", f(c["emit"]))): im[k][y, x][m] = np.concatenate([v, np.ones_like(v[..., :im[k].shape[2] - 3])], -1)[m]      # a picture with cut hems has a fourth channel: whole here
    touched[y, x] |= m


@njit(cache=True)
def _place(T, w, h, y0):
    S = T.shape[0]
    for y in range(y0, S - h + 1, 2):
        x = 0
        while x <= S - w:
            hit = -1
            for yy in (y, y + h - 1, y + h // 2):
                for xx in range(x + w - 1, x - 1, -1):
                    if T[yy, xx]: hit = max(hit, xx); break
            if hit < 0:
                for yy in range(y, y + h):
                    for xx in range(x + w - 1, x - 1, -1):
                        if T[yy, xx]: hit = xx; break
                    if hit >= 0: break
            if hit < 0: return x, y
            x = hit + 1
    return -1, -1


def rearrange(z, stay, sizes, pad=3):
    """the islands that stay moved closer together by whole pixels, unturned, so that the free places between them become great ones; the cloth keeps its place. z = <piece>_fine.npz, stay = triangles; sizes = the new
    islands in pixels -> (for each triangle that stays its step (x, y) in pixels, [(x, y, turned)] of the new ones, (from, to, mask) of every island) or None"""
    isl, uv, cloth = z["isl"][stay], z["new"][stay], z["cloth"][stay]; T = busy([uv[cloth]], pad) if cloth.any() else np.zeros((SIZE, SIZE), bool); order = np.argsort(isl, kind="stable"); ids, first = np.unique(isl[order], return_index=True); groups = np.split(order, first[1:]); items = []
    for i, g in enumerate(groups):
        if cloth[g[0]]: continue
        q = uv[g].reshape(-1, 2) * SIZE; lo = np.floor(q.min(0) + 1e-3).astype(int) - pad; hi = np.ceil(q.max(0) - 1e-3).astype(int) + pad; w, h = hi - lo; n = int(max(w, h)); m = np.zeros((h, w), bool); m |= raster(((uv[g] * SIZE - lo) / n).astype(np.float64), n)[0][:h, :w] >= 0
        if min(w, h) < 14 or m.sum() < 20: m[pad:h - pad, pad:w - pad] = True
        items.append((w * h, "old", i, g, lo, nd.binary_dilation(m, np.ones((3, 3)), iterations=pad)))
    items += [((w + 2 * pad) * (h + 2 * pad) * 4, "new", i, None, (int(w) + 2 * pad, int(h) + 2 * pad), None) for i, (w, h) in enumerate(sizes)]; step = np.zeros((len(uv), 2), int); at = [None] * len(sizes); moves = []; hint = {}
    for a, kind, i, g, lo, m in sorted(items, key=lambda x: -x[0]):
        if kind == "new":
            w, h = lo; c = [(*_place(T, *q, 0)[::-1], t) for t, q in enumerate(((w, h), (h, w)))]; c = [x for x in c if x[0] >= 0]
            if not c: return None
            y, x, t = min(c); w, h = (h, w) if t else (w, h); T[y:y + h, x:x + w] = True; at[i] = (x + pad, y + pad, t)
        else:
            h, w = m.shape; k = (w // 6, h // 6); y0 = max((v for (a_, b_), v in hint.items() if a_ <= k[0] and b_ <= k[1]), default=0); x, y = _place(T, w, h, y0)
            if x < 0: return None
            hint[k] = y; T[y:y + h, x:x + w] |= m; step[g] = np.array([x, y]) - lo; moves.append((lo, (x, y), m))
    return step, at, moves


def move(im, moves):
    out = {k: v.copy() for k, v in im.items()}; done = np.zeros((SIZE, SIZE), bool)
    for (x0, y0), (x1, y1), m in moves:
        h, w = m.shape; ys, xs = np.nonzero(m); ok = (ys + y0 >= 0) & (ys + y0 < SIZE) & (xs + x0 >= 0) & (xs + x0 < SIZE); ys, xs = ys[ok], xs[ok]
        for k in im: out[k][ys + y1, xs + x1] = im[k][ys + y0, xs + x0]
    return out


def moved(M, gone, step):
    """each point's place in the picture after rearrange (a point belongs to one island) -> U_raw, T"""
    U = M["U_raw"].astype(np.float64).copy(); T = M["T"][~gone]; s = np.zeros((len(U), 2), int); s[T.ravel()] = np.repeat(step, 3, 0); assert (s[T] == step[:, None]).all(); U[:, 0] += s[:, 0] / SIZE; U[:, 1] -= s[:, 1] / SIZE; return U.astype(np.float32), M["T"]
