"""numpy: pose a rigged glb. mats(g, rot) -> skinning matrices; rot = {joint: (axis in world, degrees)} applied root to tip about the joint's own place"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import numpy as np, sys
sys.path.insert(0, (gear_paths.WORK + "/py")); from glb import Glb
def local(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get("rotation", (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M[:3, :3] = R * np.array(n.get("scale", (1, 1, 1))); M[:3, 3] = n.get("translation", (0, 0, 0)); return M
def rotm(ax, d): ax = np.array(ax, float); ax /= np.linalg.norm(ax); a = np.radians(d); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def world(g, rot={}):
    N = g.J["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", ())}; W = {}; order = []
    def w(i):
        if i not in W: W[i] = (w(par[i]) if i in par else np.eye(4)) @ local(N[i]); order.append(i)
        return W[i]
    [w(i) for i in range(len(N))]; nm = {N[i].get("name", "").split("_")[0]: i for i in range(len(N))}
    kids = lambda i: [i] + [k for c in N[i].get("children", ()) for k in kids(c)]
    for j, L in rot:
        i = nm[j]; o = W[i][:3, 3].copy(); T = np.eye(4); T[:3, :3] = L; T[:3, 3] = o - L @ o
        for k in kids(i): W[k] = T @ W[k]
    return W, nm
def skin(g, rot):
    W0, nm = world(g); W1, _ = world(g, rot); s = g.J["skins"][g.node["skin"]]; IB = g.acc(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); M = np.array([W1[k] @ IB[i] for i, k in enumerate(s["joints"])]); M0 = np.array([W0[k] @ IB[i] for i, k in enumerate(s["joints"])]); V = np.c_[g.a["POSITION"], np.ones(len(g.a["POSITION"]))].astype(float); J, w = g.a["JOINTS_0"].astype(int), g.a["WEIGHTS_0"].astype(float)
    f = lambda M: sum((M[J[:, k]] @ V[..., None])[..., 0] * w[:, k:k + 1] for k in range(4))[:, :3]; return f(M0), f(M)
