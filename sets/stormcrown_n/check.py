"""python stormcrown_n/check.py: the new helm and chest against the current ones: joints, bounds, counts; the skirt's grid, points, pins and its picture; the chains"""
import json, os, struct, sys
import numpy as np
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); O, N = "stormcrown_f/work/n_before", "stormcrown_n_f"
def glb(f):
    r = open(f, "rb").read(); n = struct.unpack_from("<I", r, 12)[0]; J = json.loads(r[20:20 + n]); b = r[28 + n:]
    def acc(i): a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]; return np.frombuffer(b, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    p = [p for m in J["meshes"] for p in m["primitives"] if "JOINTS_0" in p["attributes"]]; sk = J["skins"][0]; return dict(P=np.concatenate([acc(q["attributes"]["POSITION"]) for q in p]), t=sum(J["accessors"][q["indices"]]["count"] // 3 for q in p), j=[J["nodes"][k]["name"] for k in sk["joints"]], ib=acc(sk["inverseBindMatrices"]), W=np.concatenate([acc(q["attributes"]["WEIGHTS_0"]) for q in p]), J=np.concatenate([acc(q["attributes"]["JOINTS_0"]) for q in p]), mats=len(p))
for p in ("helm", "chest"):
    a, b = (glb("%s/glb/%s_rigged.glb" % (d, p)) for d in (O, N)); print(p, "vertices %d -> %d, triangles %d -> %d (%+.0f %%), prims %d %d; joints same %s, rest pose same %s" % (len(a["P"]), len(b["P"]), a["t"], b["t"], 100 * (b["t"] / a["t"] - 1), a["mats"], b["mats"], a["j"] == b["j"], np.allclose(a["ib"], b["ib"], atol=1e-5))); print("   low", a["P"].min(0).round(3), b["P"].min(0).round(3), "high", a["P"].max(0).round(3), b["P"].max(0).round(3)); u = [set(np.unique(x["J"][x["W"] > .01])) for x in (a, b)]; print("   joints used same:", u[0] == u[1], sorted(u[0] ^ u[1]))
z = [np.load(d + "/work/chest_soft.npz") for d in (O, N)]; print("skirt sheets:", all(np.array_equal(z[0][k], z[1][k]) for k in z[0].files if k[0] != "U"), "(points, normals, pins, freedom, joints, weights byte for byte)")
A = [np.asarray(Image.open(d + "/tex_src/chest/base_color.png").convert("RGBA"), float)[::-1] for d in (O, N)]; S = 2048
for i in range(int(z[0]["count"])):
    q = []
    for k in (0, 1): U = z[k]["U%d" % i]; g = np.linspace(0, 1, 9); c = np.array([[((1 - s) * (1 - t) * U[r, c] + s * (1 - t) * U[r + 1, c] + (1 - s) * t * U[r, c + 1] + s * t * U[r + 1, c + 1]) for t in g for s in g] for r in range(U.shape[0] - 1) for c in range(U.shape[1] - 1)]).reshape(-1, 2); q.append(A[k][np.clip((c[:, 1] * S).astype(int), 0, S - 1), np.clip((c[:, 0] * S).astype(int), 0, S - 1)])
    print("   sheet %d: mean colour off %.1f of 255, cut away %.1f %% -> %.1f %%, the same there in %.1f %%" % (i, np.abs(q[0][:, :3] - q[1][:, :3]).mean(), 100 * (q[0][:, 3] < 128).mean(), 100 * (q[1][:, 3] < 128).mean(), 100 * ((q[0][:, 3] < 128) == (q[1][:, 3] < 128)).mean()))
def diff(a, b, at=""):
    if isinstance(a, dict) and isinstance(b, dict): return [x for k in sorted(set(a) | set(b)) for x in diff(a.get(k), b.get(k), at + "/" + k)]
    if a == b: return []
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        try: d = np.abs(np.array(a, float) - np.array(b, float)); return ["%s off by %.2g" % (at, d.max())]
        except Exception: return [x for i, (c, d) in enumerate(zip(a, b)) for x in diff(c, d, "%s/%d" % (at, i))]
    return ["%s %s | %s" % (at, str(a)[:50], str(b)[:50])]
for f in ("cloth.json", "chest.json"):
    if os.path.exists(N + "/soft/" + f): r = diff(*(json.load(open(d + "/soft/" + f)) for d in (O, N))); print(f, len(r), "differences"); print("\n".join("   " + x for x in r[:14]))
