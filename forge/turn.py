"""python turn.py <forge.glb> <turned glb>: the forge by 180 degrees about the upright axis (x and z of points and normals change sign).
The Blender files keep the front at the game's +z, and so do the pictures; placed by hand the game shows a player the -z side."""
import json, struct, sys
import numpy as np
b = open(sys.argv[1], "rb").read(); n = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + n]); at = 28 + n; data = bytearray(b[at:])
for prim in (p for m in j["meshes"] for p in m["primitives"]):
    assert set(prim["attributes"]) == {"POSITION", "NORMAL", "TEXCOORD_0"}
    for name in ("POSITION", "NORMAL"):
        a = j["accessors"][prim["attributes"][name]]; v = j["bufferViews"][a["bufferView"]]; assert a["componentType"] == 5126 and "byteStride" not in v
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0); p = np.frombuffer(data, "<f4", a["count"] * 3, o).reshape(-1, 3) * np.float32([-1, 1, -1]); data[o:o + p.nbytes] = p.tobytes()
        if "min" in a: a["min"], a["max"] = p.min(0).tolist(), p.max(0).tolist()
head = json.dumps(j, separators=(",", ":")).encode(); head += b" " * (-len(head) % 4)
open(sys.argv[2], "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(data)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(data), b"BIN\0") + data)
