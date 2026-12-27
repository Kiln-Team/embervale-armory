"""python fine/back.py <set ...>: what lies under the cloak on the upper back is pressed towards the body, so that it does not come through the cloth when it hangs close: everything nearer to the resting cloak than KEEP
goes in, the outermost most, the layers keep their order. A loose piece that lies outside the cloak (a fur collar) stays as it is. Writes the positions of <set>_f/glb/chest_rigged.glb in place; the untouched file stays in <set>_f/work/chest_deep.glb and is always the start."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, shutil, struct, sys
import numpy as np
sys.path.insert(0, (gear_paths.WORK + "/py")); from scipy.interpolate import LinearNDInterpolator; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
KEEP, SOFT = .042, .35; H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for s in sys.argv[1:]:
    out, src = (os.path.join(H, s + "_f", *p) for p in (("glb", "chest_rigged.glb"), ("work", "chest_deep.glb"))); cl = os.path.join(H, s, "cloak", "cloth.json")
    if not (os.path.exists(out) and os.path.exists(cl)): print("BACK", s, "has no chest or cloak of its own"); continue
    if not os.path.exists(src): shutil.copy(out, src)
    R = np.array([[-p["x"], p["y"], p["z"]] for p in json.load(open(cl))["meshes"][0]["renderPositions"]]); f = LinearNDInterpolator(R[:, :2], R[:, 2]); top = R[:, 1].max(); half = lambda y: np.interp(y, *zip(*[(y0, np.abs(R[np.abs(R[:, 1] - y0) < .03, 0]).max()) for y0 in np.linspace(R[:, 1].min(), top, 20)]))
    b = bytearray(open(src, "rb").read()); n = struct.unpack_from("<I", b, 12)[0]; J = json.loads(b[20:20 + n]); base = 20 + n + 8; done = set(); moved = 0; most = 0
    for m in J["meshes"]:
        for p in m["primitives"]:
            i = p["attributes"]["POSITION"]
            if i in done or "JOINTS_0" not in p["attributes"]: continue
            done.add(i); a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; assert a["componentType"] == 5126 and v.get("byteStride", 12) == 12; o = base + v.get("byteOffset", 0) + a.get("byteOffset", 0)
            P = np.frombuffer(b, np.float32, a["count"] * 3, o).reshape(-1, 3).copy(); z = f(P[:, :2].astype(float)); z = np.where(np.isnan(z), 9, z)
            sg = -1 if np.median(R[:, 2]) < 0 else 1; d = (P[:, 2] - z) * sg; w = np.clip((half(P[:, 1]) - np.abs(P[:, 0])) / .035, 0, 1) * np.clip((top - P[:, 1]) / .03, 0, 1) * np.clip((P[:, 1] - 1.0) / .08, 0, 1)
            q = J["accessors"][p["indices"]]; I = np.frombuffer(b, {5123: np.uint16, 5125: np.uint32}[q["componentType"]], q["count"], base + J["bufferViews"][q["bufferView"]].get("byteOffset", 0) + q.get("byteOffset", 0)).reshape(-1, 3).astype(np.int64)
            _, same = np.unique(P.round(5), axis=0, return_inverse=True); same = same.ravel(); T = same[I]; k = same.max() + 1; lab = connected_components(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (k, k)), False)[1][same]
            over = (z < 8) & (d > .004) & (w > 0); cnt = np.bincount(lab, minlength=lab.max() + 1); out_ = np.bincount(lab, over, minlength=len(cnt)) / cnt; far = np.zeros(len(cnt)); np.maximum.at(far, lab, np.where((z < 8) & (w > 0), d, -1)); w = w * ~((far > .030) | (out_ > .5))[lab]
            hit = (z < 8) & (d > -KEEP) & (d < .045) & (w > 0); dz = np.where(hit, (1 - SOFT) * (d + KEEP) * w, 0); P[:, 2] -= (sg * dz).astype(np.float32); moved += int(hit.sum()); most = max(most, dz.max())
            b[o:o + P.nbytes] = P.tobytes(); a["min"], a["max"] = P.min(0).tolist(), P.max(0).tolist()
    t = json.dumps(J, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); rest = bytes(b[20 + n:]); q = struct.pack("<4sIIII", b"glTF", 2, 20 + len(t) + len(rest), len(t), 0x4E4F534A) + t + rest; open(out, "wb").write(q)
    print("BACK %s: %d points in by up to %.0f mm" % (s, moved, most * 1000))
