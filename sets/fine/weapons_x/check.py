"""python check.py <old glb> <new glb> <grip from> <grip to> [...]: bounds, triangles, grip section, joints and charms of a weapon before and after, read from the files themselves"""
import json, os, struct, sys
import numpy as np
from scipy.spatial import cKDTree
CT = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load(f):
    """points (z up), triangles, each point's strongest joint"""
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:]
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; c = NC[a["type"]]; t = np.dtype(CT[a["componentType"]]); return np.ndarray((a["count"], c), t, raw, v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride") or c * t.itemsize, t.itemsize)).copy()
    P, J, tri = [], [], 0
    for m in j["meshes"]:
        for p in m["primitives"]:
            P.append(acc(p["attributes"]["POSITION"])); tri += j["accessors"][p["indices"]]["count"] // 3
            if "JOINTS_0" in p["attributes"]: q, w = acc(p["attributes"]["JOINTS_0"]), acc(p["attributes"]["WEIGHTS_0"]); J.append(q[np.arange(len(q)), w.argmax(1)])
    P = np.concatenate(P); return np.stack([P[:, 0], -P[:, 2], P[:, 1]], -1), tri, np.concatenate(J) if J else None


if __name__ == "__main__":
    old, new = sys.argv[1:3]; g = [float(x) for x in sys.argv[3:]]; (a, ta, ja), (b, tb, jb) = load(old), load(new); print("==", new, "triangles", ta, "->", tb, "" if tb < 45000 else "TOO MANY")
    for t, P in (("before", a), ("after ", b)): print("  ", t, "min", np.round(P.min(0), 4), "max", np.round(P.max(0), 4), "length %.4f" % np.ptp(P[:, 2]))
    for lo, hi in zip(g[::2], g[1::2]):
        for t, P in (("before", a), ("after ", b)): q = P[(P[:, 2] > lo) & (P[:, 2] < hi) & (np.hypot(P[:, 0], P[:, 1]) < .034)]; print("   grip %.3f..%.3f" % (lo, hi), t, "centre x %.4f y %.4f" % tuple((q[:, :2].min(0) + q[:, :2].max(0)) / 2), "half width x %.4f y %.4f" % tuple(np.ptp(q[:, :2], axis=0) / 2))
    if ja is not None: print("   joints used", np.unique(ja), np.unique(jb))
    f, f2 = (os.path.join(os.path.dirname(x), "..", "work", os.path.basename(x).replace("_rigged", "")[:-4] + "_chains.json") for x in (old, new))
    if os.path.exists(f) and os.path.exists(f2): c1, c2 = json.load(open(f)), json.load(open(f2)); V = np.array([v for c in c1 for v in c["verts"]]); print("   chains", len(c1), len(c2), "same" if c1 == c2 else "DIFFERENT", "; points gone from the model: %d of %d" % ((cKDTree(b).query(V)[0] > .002).sum(), len(V)))
