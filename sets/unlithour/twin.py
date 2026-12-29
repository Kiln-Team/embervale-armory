"""python unlithour/twin.py: the female chest as a twin of the finished one. The rough pieces (glb/chest_rigged.glb and fem/glb/...) have the same triangles in the same order; the finished chest is the first of them with new
places in the picture. So the twin is the finished chest with every point moved to where the female one has it: same faces, same uv, same weights, and the same pictures. -> ../unlithour_f/glb/chest_fem_rigged.glb"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, struct, sys
import numpy as np
sys.path.insert(0, (gear_paths.WORK + "/py"))
from scipy.spatial import cKDTree
ME = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(os.environ.get("SET_F") or os.path.join(ME, "..", "unlithour_f"), "glb")      # SET_F: the finished set lies elsewhere


def load(f): b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b[28 + n:])
def prims(J): return [p for m in J["meshes"] for p in m["primitives"] if "JOINTS_0" in p["attributes"]]
def view(J, B, a, k=3): c = J["accessors"][a]; v = J["bufferViews"][c["bufferView"]]; assert c["componentType"] == 5126 and v.get("byteStride", 4 * k) == 4 * k; o = v.get("byteOffset", 0) + c.get("byteOffset", 0); return np.frombuffer(B, np.float32, c["count"] * k, o).reshape(-1, k)
def tri(J, B, a): c = J["accessors"][a]; v = J["bufferViews"][c["bufferView"]]; return np.frombuffer(bytes(B), {5123: np.uint16, 5125: np.uint32}[c["componentType"]], c["count"], v.get("byteOffset", 0) + c.get("byteOffset", 0)).astype(int)
def all_(f, name): J, B = load(f); return np.concatenate([view(J, B, p["attributes"][name]) for p in prims(J)])


def main():
    rough, fem = (os.path.join(ME, *x, "glb", "chest_rigged.glb") for x in ((), ("fem",))); P0, N0, P1, N1 = all_(rough, "POSITION"), all_(rough, "NORMAL"), all_(fem, "POSITION"), all_(fem, "NORMAL")
    from collections import Counter
    uv = lambda f: (lambda J, B: np.concatenate([view(J, B, p["attributes"]["TEXCOORD_0"], 2) for p in prims(J)]))(*load(f))
    def corners(f): J, B = load(f); o, n = [], 0; [(o.append(tri(J, B, p["indices"]) + n), n := n + J["accessors"][p["attributes"]["POSITION"]]["count"]) for p in prims(J)]; return np.concatenate(o)
    c0, c1, u0, u1 = corners(rough), corners(fem), uv(rough), uv(fem); assert c0.shape == c1.shape and np.abs(u0[c0] - u1[c1]).max() < 1e-6, "the two rough chests do not match corner for corner"
    # the exporter splits a few points of the seams differently for the two bodies: so the pairs go by the corners of the triangles, not by the points' numbers
    pair = np.full(len(P0), -1); pair[c0] = c1; assert (pair >= 0).all(); print("TWIN one point, two places: %.4f mm at most" % (1000 * np.linalg.norm(P1[c1] - P1[pair[c0]], axis=1).max())); P1, N1 = P1[pair], N1[pair]
    J, B = load(os.path.join(D, "chest_rigged.glb")); T = cKDTree(P0); worst = 0; moved = []
    for p in prims(J):
        a, n = p["attributes"]["POSITION"], p["attributes"]["NORMAL"]; P, N = view(J, B, a).copy(), view(J, B, n).copy(); d, i = T.query(P, 24); worst = max(worst, d[:, 0].max()); ok = d < d[:, :1] + 2e-6; s = np.where(ok, (N0[i] * N[:, None]).sum(-1), -9); b = i[np.arange(len(P)), s.argmax(1)]
        spread = np.where(ok, np.linalg.norm(P1[i] - P1[b][:, None], axis=-1), 0).max(); assert spread < 5e-4, ("one place goes to two", spread)
        Q = P1[b] + (P - P0[b]); view_ = lambda ac, x: B.__setitem__(slice(*(lambda o: (o, o + x.size * 4))(J["bufferViews"][J["accessors"][ac]["bufferView"]].get("byteOffset", 0) + J["accessors"][ac].get("byteOffset", 0))), x.astype(np.float32).tobytes()); view_(a, Q)
        # the normal turns as the rough one's does
        r0, r1 = N0[b], N1[b]; v = np.cross(r0, r1); c = (r0 * r1).sum(-1, keepdims=True); M = N * c + np.cross(v, N) + v * (v * N).sum(-1, keepdims=True) / np.maximum(1 + c, .05); view_(n, M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9)); J["accessors"][a].update(min=Q.min(0).tolist(), max=Q.max(0).tolist()); moved.append(np.linalg.norm(Q - P, axis=1).max())
    assert worst < 1e-4, worst; j = json.dumps(J).encode(); j += b" " * (-len(j) % 4); out = os.path.join(D, "chest_fem_rigged.glb"); open(out, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(B)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(B), b"BIN\0") + bytes(B))
    print("TWIN %d points, found again within %.4f mm, moved at most %.1f mm; same faces, uv and weights" % (len(T.data), worst * 1000, max(moved) * 1000))


if __name__ == "__main__": main()
