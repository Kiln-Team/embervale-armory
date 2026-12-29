"""python ivoryrook/pull.py: after "go.sh legs make", before "fine": the thigh and knee plates, with the breeches in them, drawn in towards the leg until they lie inside the body's own cloth shapes, which is all the skirt is kept off
(outside them the plates came through it: 28 mm at the knee on the female body, 20 mm at the thigh on the male one). What lies under another stays under it; the bare leg does not show under closed trousers. Only points move."""
import json, os, struct, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(ME, "glb", "legs_rigged.glb"); KEEP = os.path.join(ME, "work", "legs_before.glb")
Z_ = [.440, .470, .495, .520, .550, .580, .620, .660, .700, .750, .800, .860]
LIM = np.array(json.loads(os.environ["LIM"])) if os.environ.get("LIM") else np.array([.100, .083, .078, .084, .094, .109, .113, .106, .102, .103, .115, .160])      # how far from the leg's bone, metres
AX = np.array([[-.161, .078, .127], [-.150, .016, .543], [-.099, .019, .960]]); CORE = .050
b = open(f, "rb").read()
if "again" in sys.argv: b = open(KEEP, "rb").read()
else: open(KEEP, "wb").write(b)
b = bytearray(b); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); o0 = 28 + n; worst = 0
for m in j["meshes"]:
    for p in m["primitives"]:
        if "JOINTS_0" not in p["attributes"]: continue
        a = j["accessors"][p["attributes"]["POSITION"]]; v = j["bufferViews"][a["bufferView"]]; assert v.get("byteStride", 12) == 12; o = o0 + v.get("byteOffset", 0) + a.get("byteOffset", 0); P = np.frombuffer(bytes(b[o:o + 12 * a["count"]]), "<f4").reshape(-1, 3).astype(float)
        z = P[:, 1]; s = np.where(P[:, 0] > 0, 1., -1.); c = np.stack([-np.interp(z, AX[:, 2], AX[:, 0]) * s, -np.interp(z, AX[:, 2], AX[:, 1])], 1); d = P[:, [0, 2]] - c; r = np.linalg.norm(d, axis=1); zs = np.arange(.42, .90, .01); top = np.array([r[np.abs(z - q) < .012].max(initial=.06) for q in zs]); top = np.convolve(np.pad(np.maximum.reduce([top, np.r_[top[1:], 0], np.r_[0, top[:-1]]]), 1, "edge"), [.25, .5, .25], "valid")
        hi = np.maximum(np.interp(z, zs, top), CORE + .01); lim = np.minimum(np.interp(z, Z_, LIM), hi); on = (z > Z_[0]) & (z < Z_[-1]) & (r > CORE); fade = np.clip((z - Z_[0]) / .03, 0, 1) * np.clip((Z_[-1] - z) / .04, 0, 1); k = np.clip((r - CORE) / (hi - CORE), 0, 1); q = CORE + (lim - CORE) * k + np.maximum(r - hi, 0); q = r + (q - r) * fade; q = np.where(on, np.minimum(q, r), r); worst = max(worst, (r - q).max()); P[:, [0, 2]] = c + d * (q / np.maximum(r, 1e-6))[:, None]
        b[o:o + 12 * a["count"]] = P.astype("<f4").tobytes(); a["min"], a["max"] = P.min(0).tolist(), P.max(0).tolist()
t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); body = bytes(b[20 + n:]); open(f, "wb").write(b[:4] + struct.pack("<II", 2, 20 + len(t) + len(body)) + struct.pack("<I", len(t)) + b"JSON" + t + body); print("PULL legs drawn in by at most %.0f mm" % (worst * 1000))
