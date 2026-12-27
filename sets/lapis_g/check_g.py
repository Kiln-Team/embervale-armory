"""python lapis_g/check_g.py <set ...>: the finished gloves (<set>_g_f) against the present ones (<set>_f): triangles, bones, weights, how far the tips reach"""
import json, os, struct, sys
import numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def load(d):
    b = open(os.path.join(A, d, "glb", "hands_rigged.glb"), "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = np.dtype(t).itemsize * k; st = v.get("byteStride", s); q = np.frombuffer(B, "u1", st * (a["count"] - 1) + s, o); q = np.lib.stride_tricks.as_strided(q, (a["count"], s), (st, 1)).copy(); r = np.frombuffer(q.tobytes(), t).reshape(-1, k).astype(float); return r / {"u1": 255, "<u2": 65535}[t] if a.get("normalized") else r
    tri, P, W, used = 0, [], [], set(); sk = J["skins"][0]["joints"]; names = [J["nodes"][j]["name"] for j in sk]
    for nd in J["nodes"]:
        if "mesh" not in nd or "skin" not in nd: continue
        for p in J["meshes"][nd["mesh"]]["primitives"]:
            a = p["attributes"]; tri += J["accessors"][p["indices"]]["count"] // 3; P.append(acc(a["POSITION"])); w = acc(a["WEIGHTS_0"]); W.append(w); j = acc(a["JOINTS_0"]).astype(int); used |= {names[x] for x in np.unique(j[w > 0])}
    return tri, np.concatenate(P), np.concatenate(W), names, used
for s in sys.argv[1:]:
    t0, P0, W0, N0, U0 = load(s + "_f"); t, P, W, N, U = load(s + "_g_f"); m = lambda q: [float(q[:, 1].min().round(4)), float(np.abs(q[:, 0]).max().round(3))]; lim = max(t0, 30000)
    print("%-11s before %d after %d limit %d %s | bones same %s, new bones used %s | weights %.5f..%.5f, none: %d | lowest y %s -> %s | bad numbers %d" % (s, t0, t, lim, "ok" if t <= lim else "OVER", sorted(N) == sorted(N0), sorted(U - U0), W.sum(1).min(), W.sum(1).max(), int((W.sum(1) == 0).sum()), m(P0)[0], m(P)[0], int((~np.isfinite(P)).sum())))
