"""python chain_check.py: every triangle of the flail lies in one chain range, and each bow point follows about the joint the old bow's nearest point follows"""
import os, sys
import numpy as np
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "fine", "weapons_x")); import check, json, struct
def tris(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:]; out = []; k = 0
    for m in j["meshes"]:
        for p in m["primitives"]:
            a = j["accessors"][p["indices"]]; v = j["bufferViews"][a["bufferView"]]; out.append(np.frombuffer(raw, check.CT[a["componentType"]], a["count"], v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3).astype(int) + k); k += j["accessors"][p["attributes"]["POSITION"]]["count"]
    return np.concatenate(out), k
for name in ("flail", os.path.join("..", "work", "old", "glb", "flail")):
    f = os.path.join(H, "glb", name + ".glb"); f = f if os.path.exists(f) else os.path.join(H, "work", "old", "glb", "flail.glb"); P = check.load(f)[0]; T, k = tris(f); s = np.digitize(P[:, 2], [.5, .7, .9])[T]; print("CHAIN", name, "points", len(P), "triangles across two ranges", int((s.min(1) != s.max(1)).sum()), "points per range", np.bincount(np.digitize(P[:, 2], [.5, .7, .9])))
a, _, ja = check.load(os.path.join(H, "work", "old", "glb", "bow.glb")); b, _, jb = check.load(os.path.join(H, "glb", "bow_rigged.glb"))
print("BOW old joints", np.unique(ja, return_counts=True), "new", np.unique(jb, return_counts=True))
for j in np.unique(ja): print("  joint", j, "old z %.3f..%.3f y %.3f..%.3f" % (*np.percentile(a[ja == j, 2], [0, 100]), *np.percentile(a[ja == j, 1], [0, 100])), ("new z %.3f..%.3f y %.3f..%.3f" % (*np.percentile(b[jb == j, 2], [0, 100]), *np.percentile(b[jb == j, 1], [0, 100]))) if (jb == j).any() else "NONE")
for f in sorted(os.listdir(os.path.join(H, "glb"))): print("VERTS", f, len(check.load(os.path.join(H, "glb", f))[0]), "triangles", check.load(os.path.join(H, "glb", f))[1])
