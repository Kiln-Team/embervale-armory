"""python kit3/pair_uv.py: pairs and thrown weapons wear the single weapon's material. The swinging version of a single weapon (graft_weapon.py) has its
picture pressed into the upper part, with the charms' strip below, so these models need the same change: <name>_swing.glb beside <name>.glb."""
import json, os, struct, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME); import graft_places as g  # noqa
D = os.path.join(ME, "..", "pairs_throw_trial", "glb")
for n in ("axe_l", "axe_r", "hatchet", "snaphatchet_l", "snaphatchet_r"):
    b = bytearray(open(os.path.join(D, n + ".glb"), "rb").read()); k = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + k]); o = 28 + k; seen = set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            i = p["attributes"]["TEXCOORD_0"]
            if i in seen: continue
            seen.add(i); a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; assert a["componentType"] == 5126 and v.get("byteStride", 8) == 8
            at = o + v.get("byteOffset", 0) + a.get("byteOffset", 0); u = np.frombuffer(bytes(b[at:at + 8 * a["count"]]), "<f4").reshape(-1, 2).copy(); assert u[:, 1].min() > -.01 and u[:, 1].max() < 1.01, (n, u.min(0), u.max(0))
            u[:, 1] *= 1 - g.H - .001; b[at:at + 8 * a["count"]] = u.tobytes()
    open(os.path.join(D, n + "_swing.glb"), "wb").write(b); print(n, sum(j["accessors"][i]["count"] for i in seen), "points")
