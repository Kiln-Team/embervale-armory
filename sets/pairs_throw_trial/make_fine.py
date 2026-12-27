"""python make_fine.py: the pairs and the thrown trap again from the weapons that went through the finishing pass (../<folder>_f): glb/<key>_f.glb. They wear the single
weapons' pictures, so they have to be made anew whenever one of those gets a new layout. FINE: key -> finished folder, piece, size, the old model without charms."""
import json, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.dirname(HERE)
FINE = {"fenfang": ("fenstalker", "knife", 1.0, None), "kukri": ("dunewalker", "kukri", 1.0, None), "darner": ("glasswing", "knife", 1.0, None), "stagknife": ("silverhart", "knife", 1.0, None), "fang": ("viper", "fang", 1.0, None),
        "snaphatchet": ("snapdec", "hatchet", .86, "springjaw/glb/hatchet.glb"), "jawtrap": ("springjaw", "trap", .72, None)}


def read(f):
    r = open(f, "rb").read(); n = struct.unpack("<I", r[12:16])[0]; g = json.loads(r[20:20 + n]); b = r[28 + n:]; (p,) = [p for m in g["meshes"] for p in m["primitives"]]
    def view(i): a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]; d = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]); assert v.get("byteStride", d.itemsize * k) == d.itemsize * k; return np.frombuffer(b, d, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k).copy()
    return view(p["attributes"]["POSITION"]), view(p["attributes"]["NORMAL"]), view(p["attributes"]["TEXCOORD_0"]), view(p["indices"]).astype(np.uint32).reshape(-1, 3)


def write(f, P, N, U, T):
    parts = [x.astype(d).tobytes() for x, d in ((P, "<f4"), (N, "<f4"), (U, "<f4"), (T, "<u4"))]; at = np.concatenate([[0], np.cumsum([len(x) for x in parts])]).tolist()
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": os.path.basename(f)[:-4]}], "materials": [{"name": "m"}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}], "buffers": [{"byteLength": at[-1]}],
         "bufferViews": [{"buffer": 0, "byteOffset": at[i], "byteLength": len(parts[i]), "target": 34963 if i == 3 else 34962} for i in range(4)],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(P), "type": "VEC3", "min": P.min(0).tolist(), "max": P.max(0).tolist()}, {"bufferView": 1, "componentType": 5126, "count": len(N), "type": "VEC3"}, {"bufferView": 2, "componentType": 5126, "count": len(U), "type": "VEC2"}, {"bufferView": 3, "componentType": 5125, "count": T.size, "type": "SCALAR"}]}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); b = b"".join(parts); open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(b)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(b), b"BIN\0") + b)


def still(P, N, U, T, old):
    """without the parts the old model does not have"""
    _, w = np.unique(np.round(P, 4), axis=0, return_inverse=True); w = w.ravel(); lab = np.arange(w.max() + 1)
    while True:
        new = lab.copy(); m = lab[w[T]].min(1)
        for c in range(3): np.minimum.at(new, w[T[:, c]], m)
        if (new == lab).all(): break
        lab = new
    part = lab[w[T[:, 0]]]; O = read(old)[0]; keep = np.zeros(len(T), bool)
    for k in np.unique(part):
        i = part == k; q = P[np.unique(T[i])]; q = q[:: max(len(q) // 200, 1)]; far = np.sqrt(((q[:, None] - O[None]) ** 2).sum(2).min(1)); keep[i] = np.median(far) < .006
    T = T[keep]; i, t = np.unique(T, return_inverse=True); print("  left out %d of %d triangles (charms)" % ((~keep).sum(), len(keep))); return P[i], N[i], U[i], t.reshape(-1, 3)


if __name__ == "__main__":
    for key, (d, piece, scale, old) in FINE.items():
        P, N, U, T = read(next(f for f in (os.path.join(SETS, d + "_f", "glb", piece + x) for x in (".glb", "_rigged.glb")) if os.path.exists(f)))
        if old: P, N, U, T = still(P, N, U, T, os.path.join(SETS, old))
        for h in (("",) if key == "jawtrap" else ("_r", "_l")): m = np.array([-1 if h == "_l" else 1, 1, 1], np.float32); write(os.path.join(HERE, "glb", key + h + "_f.glb"), P * scale * m, N * m, U, T[:, [0, 2, 1]] if h == "_l" else T)
        print(key, len(P), "points", len(T), "triangles")
