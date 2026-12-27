"""python viper_n/check.py <set> <piece ...>: joints, weights, points; what stayed is the same; the cloth untouched; how far the new parts stay inside the resting cloak"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *  # noqa
from scipy.interpolate import LinearNDInterpolator
s = sys.argv[1]
for p in sys.argv[2:]:
    (A, Ja, _), (B, Jb, _) = (read(os.path.join(S, s + d, "glb", p + "_rigged.glb")) for d in ("_n/src", "_n")); same = [Ja["nodes"][i]["name"] for i in Ja["skins"][0]["joints"]] == [Jb["nodes"][i]["name"] for i in Jb["skins"][0]["joints"]]; mats = [m.get("name") for m in Ja["materials"]] == [m.get("name") for m in Jb["materials"]]
    n = np.linalg.norm(B["N"], axis=1); C = B["P"][B["T"]]; ar = np.linalg.norm(np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]), axis=1); used = {A["names"][j] for j in np.unique(A["J"][A["W"] > .01])}; u2 = {B["names"][j] for j in np.unique(B["J"][B["W"] > .01])}
    print("CHECK", s, p, "joints same", same, "materials same", mats, "points %d -> %d triangles %d -> %d (%+.1f %%)" % (len(A["P"]), len(B["P"]), len(A["T"]), len(B["T"]), 100 * len(B["T"]) / len(A["T"]) - 100), "finite", all(np.isfinite(B[k]).all() for k in ("P", "N", "W", "U_raw")), "weights %.4f..%.4f" % (B["W"].sum(1).min(), B["W"].sum(1).max()), "normals %.3f..%.3f" % (n.min(), n.max()), "uv %.3f..%.3f" % (B["U_raw"].min(), B["U_raw"].max()), "empty triangles", int((ar < 1e-12).sum()), "joints no longer used", sorted(used - u2), "newly used", sorted(u2 - used))
    f = os.path.join(S, s + "_n/src/work", p + "_soft.npz")
    if os.path.exists(f):
        z = np.load(os.path.join(S, s + "_n/src/work", p + "_fine.npz")); a, b = (load_tex(os.path.join(S, s + d, "tex_src", p)) for d in ("_n/src", "_n")); m = raster(z["new"][z["cloth"]].astype(np.float64), SIZE)[0] >= 0; print("   cloth pixels that differ:", {k: int((np.abs(a[k][..., :3] - b[k][..., :3]).max(-1) > .004)[m].sum()) for k in a}, "of", int(m.sum()))
    cl = os.path.join(S, s, "cloak", "cloth.json")
    if os.path.exists(cl):
        R = np.array([[-q["x"], q["y"], q["z"]] for q in json.load(open(cl))["meshes"][0]["renderPositions"]]); f = LinearNDInterpolator(R[:, :2], R[:, 2])
        for nm, M in (("old", A), ("new", B)):
            P = M["P"]; w = (P[:, 2] < 0) if False else np.ones(len(P), bool); g = f(P[:, :2]); back_side = np.sign(np.nanmean(R[:, 2])); d = (g - P[:, 2]) * back_side; ok = ~np.isnan(d) & (P[:, 2] * back_side > 0) & (P[:, 1] < 1.52); (d[ok] > 0).any() and print("   %s: nearest to the cloak from inside %.1f mm; points within 8 mm or beyond it: %d (body side, below 1.52 m), worst %.1f" % (nm, 1000 * d[ok & (d > 0)].min(), int((d[ok] < .008).sum()), 1000 * d[ok].min()))
