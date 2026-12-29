"""python unlithour/cordgap.py [<cloak folder>]: how far the hanging cloak keeps from the chest's girdle cord (run 132: it showed through), millimetres, against the cord's own skinned mesh: both chests, both bodies' shapes,
upright and with the chest leaning back and forward over the hips, as idle stances do. Wanted: 15 or more"""
import json, os, struct, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
import clothsim as c
X_ = (1, 0, 0); STANDS = {"upright": [], "back 3": [(13, [(X_, -3)])], "back 6": [(13, [(X_, -3)]), (15, [(X_, -3)])], "forward 6": [(13, [(X_, 3)]), (15, [(X_, 3)])], "turned 8": [(13, [((0, 0, 1), 4)]), (15, [((0, 0, 1), 4)])]}


def cord(f, M=None):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); out = []; T = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}; K = {"VEC3": 3, "VEC4": 4, "SCALAR": 1}
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(b, T[a["componentType"]], a["count"] * K[a["type"]], 28 + n + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], -1)
    names = [j["nodes"][k]["name"] for k in j["skins"][0]["joints"]]; num = np.array([int("".join(q for q in s.split("_")[0] if q.isdigit()) or -1) for s in names])
    for m in j["meshes"]:
        for p in m["primitives"]:
            q = p["attributes"]; P = c.bl(acc(q["POSITION"])); J, W = num[acc(q["JOINTS_0"]).astype(int)], acc(q["WEIGHTS_0"]).astype(float); W = W / W.sum(1, keepdims=True); k = (P[:, 2] > 1.02) & (P[:, 2] < 1.10) & (np.abs(P[:, 0]) < .15) & (P[:, 1] > .05); out.append((P[k], J[k], W[k]))
    P, J, W = (np.concatenate([o[i] for o in out]) for i in range(3)); far = np.array([P[np.abs(P[:, 0] - x) < .012][:, 1].max() for x in P[:, 0]]); k = P[:, 1] > far - .008; P, J, W = P[k], J[k], W[k]      # its outer side only
    return P if M is None else np.einsum("nk,nkab,nb->na", W, M[J], np.c_[P, np.ones(len(P))])[:, :3]


def gap(X, m, C):
    """for every point of the cord the cloak covers: how far behind it the sheet lies"""
    T = X[m["T"]]; a, b, d = T[:, 0], T[:, 1], T[:, 2]; ok = (T[..., 2].max(1) > .98) & (T[..., 2].min(1) < 1.14); a, b, d = a[ok], b[ok], d[ok]; g = np.full(len(C), np.nan); den = (b[:, 0] - a[:, 0]) * (d[:, 2] - a[:, 2]) - (d[:, 0] - a[:, 0]) * (b[:, 2] - a[:, 2]); den = np.where(np.abs(den) < 1e-10, 1e-10, den)
    for i, p in enumerate(C):
        u = ((p[0] - a[:, 0]) * (d[:, 2] - a[:, 2]) - (d[:, 0] - a[:, 0]) * (p[2] - a[:, 2])) / den; v = ((b[:, 0] - a[:, 0]) * (p[2] - a[:, 2]) - (p[0] - a[:, 0]) * (b[:, 2] - a[:, 2])) / den; h = (u >= 0) & (v >= 0) & (u + v <= 1)
        if h.any(): g[i] = (a[h, 1] + u[h] * (b[h, 1] - a[h, 1]) + v[h] * (d[h, 1] - a[h, 1])).min() - p[1]
    return 1000 * g


def measure(folder, stands=STANDS, say=True):
    ms, ex = c.load("%s/cloth.json|%s/shapes.json" % (folder, folder)); m = c.join(ms); low = {}
    for who, f in (("male", "glb"), ("female", "fem/glb")):
        for s, t in stands.items():
            pose = c.ARMS + t; X = c.run(m, ex, pose, who, sec=2.2, feel=dict(damping=.6, reach=2.)); g = gap(X, m, cord(os.path.join(ME, f, "chest_rigged.glb"), c.mats(pose))); g = g[~np.isnan(g)]; low[who, s] = g.min()
            hem = X[m["P"][:, 2] < .62][:, 1].max(); say and print("%-6s %-10s cord to cloak: least %4.0f mm, tenth %4.0f, middle %4.0f; hem stands %.3f back, %d turned over" % (who, s, g.min(), np.quantile(g, .1), np.median(g), hem, (c.look(X, m)["d"] < 0).sum()))
    return low


if __name__ == "__main__": measure(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ME, "cloak"))
