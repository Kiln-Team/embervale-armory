"""python legs_l/slivers.py <set ...>: spots in the baked shadow of <set>_l_f that are exactly 0 (a sliver of the mesh landed there), and slivers in the finished mesh"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, struct, sys
import numpy as np
sys.path.insert(0, (gear_paths.WORK + "/py"))
from scipy import ndimage as nd
def rd(f):
    b = open(f, "rb").read(); l = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + l]); B = b[28 + l:]; p = g["meshes"][0]["primitives"][0]
    def ac(i, t, n): a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; return np.frombuffer(B, t, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)
    i = p["indices"]; return ac(p["attributes"]["POSITION"], "<f4", 3), ac(p["attributes"]["TEXCOORD_0"], "<f4", 2), ac(i, {5123: "<u2", 5125: "<u4"}[g["accessors"][i]["componentType"]], 1).reshape(-1, 3)
for s in sys.argv[1:]:
    P, U, F = rd(s + "_l_f/glb/legs_rigged.glb"); A = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) / 2 * 1e6; o = np.load(s + "_l_f/work/legs_bake.npz")["occ"].max(-1); z = np.load(s + "_l_f/work/legs_fine.npz"); lab, n = nd.label(o == 0); c = np.bincount(lab.ravel())[1:]; t = np.flatnonzero(A < .01); print(s, "slivers in the mesh", len(t), "uv", U[F[t]].mean(1).round(3).tolist()[:6], "| black spots under 400 pixels", [(int(c[i]), tuple(np.round((x[1].start / 2048, x[0].start / 2048), 3))) for i, x in enumerate(nd.find_objects(lab)) if 20 < c[i] < 400][:12])
