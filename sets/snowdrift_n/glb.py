import json, struct, numpy as np
CT = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
class Glb:
    """a rigged piece with one skinned mesh, one primitive"""
    def __init__(s, f):
        b = open(f, "rb").read(); n = struct.unpack_from("<I", b, 12)[0]; s.J = json.loads(b[20:20 + n]); s.B = b[28 + n:]; s.node = next(x for x in s.J["nodes"] if "mesh" in x and "skin" in x); (s.p,) = s.J["meshes"][s.node["mesh"]]["primitives"]; s.a = {k: s.acc(i).copy() for k, i in s.p["attributes"].items()}; s.T = s.acc(s.p["indices"]).ravel().astype(np.int64).reshape(-1, 3); s.joints = [s.J["nodes"][k]["name"].split("_")[0] for k in s.J["skins"][s.node["skin"]]["joints"]]
    def acc(s, i): a = s.J["accessors"][i]; v = s.J["bufferViews"][a["bufferView"]]; t = CT[a["componentType"]]; c = NC[a["type"]]; assert "byteStride" not in v or v["byteStride"] == np.dtype(t).itemsize * c; return np.frombuffer(s.B, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    def write(s, f, images=None):
        """images: {index: png bytes} in place of the embedded ones"""
        J = json.loads(json.dumps(s.J)); (p,) = J["meshes"][s.node["mesh"]]["primitives"]; new = {p["attributes"][k]: v for k, v in s.a.items()}; new[p["indices"]] = s.T.astype(np.uint32).reshape(-1, 1); out = b""; views = []; im = {m["bufferView"]: i for i, m in enumerate(J.get("images", ())) if "bufferView" in m}; by = {}
        for i, a in enumerate(J["accessors"]): by.setdefault(a["bufferView"], []).append(i)
        for k, v in enumerate(J["bufferViews"]):
            d = s.B[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
            for i in by.get(k, ()):
                if i in new:
                    q = np.ascontiguousarray(new[i]); a = J["accessors"][i]; d = q.tobytes(); a["count"] = len(q); a["componentType"] = {"uint32": 5125, "uint16": 5123, "uint8": 5121, "float32": 5126}[q.dtype.name]
                    if "min" in a: a["min"], a["max"] = q.min(0).tolist(), q.max(0).tolist()
            if images and im.get(k) in images: d = images[im[k]]
            v["byteOffset"] = len(out); v["byteLength"] = len(d); out += d + b"\0" * (-len(d) % 4)
        J["buffers"] = [{"byteLength": len(out)}]; t = json.dumps(J, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
        open(f, "wb").write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(t) + len(out), len(t), 0x4E4F534A) + t + struct.pack("<II", len(out), 0x004E4942) + out)
