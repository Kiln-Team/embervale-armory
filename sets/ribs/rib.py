"""weights of a chest glb, edited in place in the file's own bytes: nothing else can change"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, struct, sys, os, glob; import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), (gear_paths.WORK + "/py")]
from pose import local, rotm
S = (gear_paths.ROOT + "/sets/"); CT = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
class Chest:
    def __init__(s, f):
        s.b = bytearray(open(f, "rb").read()); n = struct.unpack_from("<I", s.b, 12)[0]; s.J = json.loads(s.b[20:20 + n]); s.o = 28 + n; s.node = [x for x in s.J["nodes"] if "mesh" in x and "skin" in x]; assert len(s.node) == 1, len(s.node); s.node = s.node[0]; s.prims = s.J["meshes"][s.node["mesh"]]["primitives"]; s.skin = s.J["skins"][s.node["skin"]]; s.joints = [s.J["nodes"][k]["name"].split("_")[0] for k in s.skin["joints"]]
        s.n = [s.J["accessors"][p["attributes"]["POSITION"]]["count"] for p in s.prims]; cat = lambda k: np.concatenate([s.acc(p["attributes"][k]) for p in s.prims]); s.P, s.N, s.UV = cat("POSITION").astype(float), cat("NORMAL").astype(float), cat("TEXCOORD_0"); s.Ji, s.W = cat("JOINTS_0").astype(int), cat("WEIGHTS_0").astype(float); off = np.r_[0, np.cumsum(s.n)]; s.T = np.concatenate([s.acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3) + o for p, o in zip(s.prims, off)])
        s.D = np.zeros((len(s.P), len(s.joints))); [np.add.at(s.D, (np.arange(len(s.P)), s.Ji[:, k]), s.W[:, k]) for k in range(4)]
    def view(s, i): a = s.J["accessors"][i]; v = s.J["bufferViews"][a["bufferView"]]; t = CT[a["componentType"]]; c = NC[a["type"]]; assert v.get("byteStride", np.dtype(t).itemsize * c) == np.dtype(t).itemsize * c; return s.o + v.get("byteOffset", 0) + a.get("byteOffset", 0), t, a["count"], c
    def acc(s, i): o, t, n, c = s.view(i); return np.frombuffer(bytes(s.b[o:o + n * c * np.dtype(t).itemsize]), t).reshape(-1, c)
    def write(s, f, D, on):
        """the points `on` get the rows of D; the others keep their bytes"""
        a = 0
        for p, n in zip(s.prims, s.n):
            q = np.flatnonzero(on[a:a + n]); d = D[a:a + n][q]; top = np.argsort(-d, 1, kind="stable")[:, :4]; w = np.take_along_axis(d, top, 1); w[w < .004] = 0; w /= w.sum(1, keepdims=True); top[w == 0] = 0
            for k, v in (("JOINTS_0", top), ("WEIGHTS_0", w)): o, t, m, c = s.view(p["attributes"][k]); A = s.acc(p["attributes"][k]).copy(); assert k == "JOINTS_0" or t == "<f4", t; A[q] = v; x = A.tobytes(); s.b[o:o + len(x)] = x
            a += n
        open(f, "wb").write(s.b)
    def mats(s, rot):
        N = s.J["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", ())}; W = {}
        def w(i):
            if i not in W: W[i] = (w(par[i]) if i in par else np.eye(4)) @ local(N[i])
            return W[i]
        [w(i) for i in range(len(N))]; W0 = {k: v.copy() for k, v in W.items()}; nm = {n.get("name", "").split("_")[0]: i for i, n in enumerate(N)}; kids = lambda i: [i] + [k for c in N[i].get("children", ()) for k in kids(c)]
        for j, L in rot:
            o = W[nm[j]][:3, 3].copy(); T = np.eye(4); T[:3, :3] = L; T[:3, 3] = o - L @ o
            for k in kids(nm[j]): W[k] = T @ W[k]
        s.W0, s.nm = W0, nm; return np.stack([W[k] @ np.linalg.inv(W0[k]) for k in s.skin["joints"]])
    def pose(s, D, rot): M = s.mats(rot); H = np.c_[s.P, np.ones(len(s.P))]; return np.einsum("nj,jab,nb->na", D, M, H, optimize=True)[:, :3]
def raised(up, side, elbow=100):
    """both arms lifted `up` degrees out of hanging, forward (side 0) or sideways (side 90); a fifth of it in the collar bone"""
    R = []
    for sd, col, sh, el in ((1, "j039", "j040", "j042"), (-1, "j069", "j070", "j072")):
        d = np.array([sd * .17, -.21, -.03]); d /= np.linalg.norm(d); a = np.radians(up - 90); h = np.radians(side); want = np.array([sd * np.sin(h) * np.cos(a), np.sin(a), np.cos(h) * np.cos(a)]); ax = np.cross(d, want); t = np.degrees(np.arctan2(np.linalg.norm(ax), d @ want)); R += [(col, rotm(ax, t * .2)), (sh, rotm(ax, t * .8))]; f = np.array([-sd * .6, .6, .5]) if side == 0 else np.array([0, .6, .8]); R.append((el, rotm(np.cross(want, f), elbow)))
    return R
POSES = {"fwd90": raised(90, 0), "fwd150": raised(150, 0), "side90": raised(90, 90), "side150": raised(150, 90), "down": raised(8, 90, 15)}
ARM = {"j%03d" % k for k in (*range(39, 69), *range(69, 98))}
def torso(c):
    """what kit3/chains.torso makes of the weights on the way into the game (cloth chests only)"""
    arms = {"j%03d" % k for k in ARMS_}; A = np.array([j in arms for j in c.joints]); D = c.D; a = D[:, A].sum(1); r = lambda v, x, y: np.clip((v - x) / (y - x), 0, 1); k = np.maximum(r(c.P[:, 1], 1.22, 1.36), r(np.abs(c.P[:, 0]), .205, .240)); on = (a > .004) & (k < 1); R = np.where(A, 0, D); s = R.sum(1); no = s <= 0; R[no] = 0; R[no, [c.joints.index("j013")] * no.sum()] = 1; hi = no & (c.P[:, 1] >= 1.3); R[hi] = 0; R[hi, c.joints.index("j015")] = 1; s = R.sum(1); E = np.where(A, D * k[:, None], R / s[:, None] * (1 - a * k)[:, None]); return np.where(on[:, None], E / E.sum(1, keepdims=True), D)
sys.path.insert(0, S + "kit3"); import re; t_ = open(S + "kit3/chains.py", encoding="utf8").read(); ARMS_ = eval(re.search(r"^ARMS = (.*)$", t_, re.M).group(1).split("#")[0])
from scipy.spatial import cKDTree
def surface(P, T, step=.007):
    """points over the triangles, about one a step"""
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; L = np.maximum(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)), np.linalg.norm(c - b, axis=1)); n = np.clip(np.ceil(L / step), 1, 60).astype(int); out = [P[np.unique(T)]]
    for k in np.unique(n):
        if k < 2: continue
        t = n == k; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij"); q = i + j <= k; u, v = i[q] / k, j[q] / k; out.append((a[t][:, None] + (b - a)[t][:, None] * u[None, :, None] + (c - a)[t][:, None] * v[None, :, None]).reshape(-1, 3))
    return np.concatenate(out)
def measure(c, D, poses=("fwd90", "fwd150", "side90", "side150", "down")):
    """hole: cm2 of the coat's side wall (rest, |x| .12-.205, 1.00-1.25 m, both sides) with no surface within 15 mm of its place seen from the side (6 cm in depth); edges: how many around the armpit are drawn to more than 2.5 times; worst"""
    mid = c.P[c.T].mean(1); nx = np.cross(c.P[c.T[:, 1]] - c.P[c.T[:, 0]], c.P[c.T[:, 2]] - c.P[c.T[:, 0]]); ar = np.linalg.norm(nx, axis=1) / 2; nx = nx / np.maximum(2 * ar, 1e-12)[:, None]; w = (np.abs(mid[:, 0]) > .12) & (np.abs(mid[:, 0]) < .205) & (mid[:, 1] > 1.) & (mid[:, 1] < 1.25) & (np.abs(nx[:, 0]) > .5)
    cell = np.unique(np.c_[np.sign(mid[w, 0]), np.round(mid[w][:, 1:] / .01)], axis=0, return_index=True); wall = mid[w][cell[1]]; E = np.unique(np.sort(np.r_[c.T[:, :2], c.T[:, 1:], c.T[:, [2, 0]]], 1), axis=0); m = c.P[E].mean(1); E = E[(np.abs(m[:, 0]) < .30) & (m[:, 1] > .95) & (m[:, 1] < 1.45)]; l = np.linalg.norm(c.P[E[:, 0]] - c.P[E[:, 1]], axis=1); E, l = E[l > .003], l[l > .003]; r = {}
    M = c.mats([("j010", np.eye(3))])
    for p in poses:
        Q = c.pose(D, POSES[p]); near = (np.abs(Q[c.T][:, :, 0]).min(1) < .3) & (Q[c.T][:, :, 1].min(1) < 1.35); sc = np.array([.25, 1, 1]); d = cKDTree(surface(Q, c.T[near]) * sc).query(wall * sc)[0]; x = np.linalg.norm(Q[E[:, 0]] - Q[E[:, 1]], axis=1) / l; r[p] = (int((d > .015).sum()), int((x > 2.5).sum()), round(float(x.max()), 1))
    return r, len(wall)
