"""The trial's models from the finished ones, by moving their vertices (no new modelling, textures and UVs unchanged):
python make_models.py   -> glb/<key>.glb, tex_src/seed/emissive_linear.npy, work/models.json
  axe_r, axe_l        ../axe_trial/axe_trial.glb at 0.80 of its size (0.64 m); axe_l mirrored in its thin axis x
  sickle_r, sickle_l  ../weapons_trial/glb/sickle.glb at 0.72 (0.58 m); sickle_l mirrored
  fenfang_r, _l       ../fenstalker/glb/knife.glb; _l mirrored
  hatchet             ../weapons_trial/glb/hatchet.glb at 0.75 (0.50 m), its balance point at the origin (it spins there)
  seed                ../meshy_text/R4_strangler_seed, 0.32 m with loop and leaves, the pod's middle at the origin
Frame as every weapon of the pack: glTF, length +y, cutting edge +z, thin in x."""
import json, os, struct
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SETS = os.path.dirname(HERE)
SEED = os.path.join(SETS, "meshy_text", "R4_strangler_seed", "tex1", "01a2a4ba-dd01-74ca-a612-b7e8a69ed7ff")


def convert(src, dst, scale, mirror=False, centre=None):
    raw = open(src, "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]
    g = json.loads(raw[20:20 + n])
    binc = bytearray(raw[28 + n:28 + n + struct.unpack("<I", raw[20 + n:24 + n])[0]])
    prims = [p for m in g["meshes"] for p in m["primitives"]]
    assert len(prims) == 1 and prims[0].get("mode", 4) == 4
    p = prims[0]

    def view(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        dt = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]])
        return np.ndarray((a["count"], k), dt, binc, v.get("byteOffset", 0) + a.get("byteOffset", 0),
                          (v.get("byteStride", dt.itemsize * k), dt.itemsize)), a
    pos, pa = view(p["attributes"]["POSITION"])
    nrm, _ = view(p["attributes"]["NORMAL"])
    p["attributes"].pop("TANGENT", None)     # make_mod.py works them out from the UVs, also for a mirrored model
    idx, _ = view(p["indices"])
    t = idx[:, 0].reshape(-1, 3).copy()
    c = pos[t].astype(float)
    if centre == "volume":    # the balance point, as a solid of one material: signed tetrahedra
        vol = np.einsum("ij,ij->i", c[:, 0], np.cross(c[:, 1], c[:, 2])) / 6
        mid = (c.sum(1) / 4 * vol[:, None]).sum(0) / vol.sum()
    elif centre == "body":    # the pod without leaves, loop and tendrils: half its surface above, half below
        area = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1) / 2
        y = c.mean(1)[:, 1]
        w = np.argsort(y)
        mid = np.array([0.0, y[w][np.searchsorted(np.cumsum(area[w]) / area.sum(), 0.5)], 0.0])
    else:
        mid = np.zeros(3)
    pos[:] = (pos - mid) * scale
    if mirror:
        pos[:, 0] *= -1
        nrm[:, 0] *= -1
        a = idx[1::3].copy(); idx[1::3] = idx[2::3]; idx[2::3] = a
    pa["min"], pa["max"] = pos.min(0).tolist(), pos.max(0).tolist()
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(binc)))
        f.write(struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(binc), b"BIN\0") + bytes(binc))
    box = [[round(float(x), 3) for x in v] for v in (pa["min"], pa["max"])]
    print(os.path.basename(dst), "box", box, "tris", len(t), "origin was at", mid.round(3).tolist())
    return {"box": box, "scale": scale}


AXE = os.path.join(SETS, "axe_trial", "axe_trial.glb")
W = os.path.join(SETS, "weapons_trial", "glb")
def out(k): return os.path.join(HERE, "glb", k + ".glb")
facts = {
    "axe_r": convert(AXE, out("axe_r"), 0.80), "axe_l": convert(AXE, out("axe_l"), 0.80, True),
    "sickle_r": convert(os.path.join(W, "sickle.glb"), out("sickle_r"), 0.72),
    "sickle_l": convert(os.path.join(W, "sickle.glb"), out("sickle_l"), 0.72, True),
    "fenfang_r": convert(os.path.join(SETS, "fenstalker", "glb", "knife.glb"), out("fenfang_r"), 1.0),
    "fenfang_l": convert(os.path.join(SETS, "fenstalker", "glb", "knife.glb"), out("fenfang_l"), 1.0, True),
    "kukri_r": convert(os.path.join(SETS, "dunewalker", "glb", "kukri.glb"), out("kukri_r"), 1.0), "kukri_l": convert(os.path.join(SETS, "dunewalker", "glb", "kukri.glb"), out("kukri_l"), 1.0, True),
    "darner_r": convert(os.path.join(SETS, "glasswing", "glb", "knife.glb"), out("darner_r"), 1.0), "darner_l": convert(os.path.join(SETS, "glasswing", "glb", "knife.glb"), out("darner_l"), 1.0, True),
    "stagknife_r": convert(os.path.join(SETS, "silverhart", "glb", "knife.glb"), out("stagknife_r"), 1.0), "stagknife_l": convert(os.path.join(SETS, "silverhart", "glb", "knife.glb"), out("stagknife_l"), 1.0, True),
    "fang_r": convert(os.path.join(SETS, "viper", "glb", "fang.glb"), out("fang_r"), 1.0), "fang_l": convert(os.path.join(SETS, "viper", "glb", "fang.glb"), out("fang_l"), 1.0, True),
    "snaphatchet_r": convert(os.path.join(SETS, "springjaw", "glb", "hatchet.glb"), out("snaphatchet_r"), 0.86), "snaphatchet_l": convert(os.path.join(SETS, "springjaw", "glb", "hatchet.glb"), out("snaphatchet_l"), 0.86, True),
    "jawtrap": convert(os.path.join(SETS, "springjaw", "glb", "trap.glb"), out("jawtrap"), 0.72),
    "hatchet": convert(os.path.join(W, "hatchet.glb"), out("hatchet"), 0.75, centre="volume"),
    "seed": convert(SEED + ".glb", out("seed"), 0.32 / 1.906, centre="body"),
}
with open(os.path.join(HERE, "work", "models.json"), "w") as f:
    json.dump(facts, f, indent=1)

# the seed's glow: its pale flesh, seen through the cracks (cream to orange; the leaves are yellow, without blue)
im = np.asarray(Image.open(SEED + "_tex0_base_color.png").convert("RGB").resize((1024, 1024), Image.BOX), dtype=np.float32) / 255
r, gr, b = im[..., 0], im[..., 1], im[..., 2]
mask = np.clip((r - 0.70) / 0.12, 0, 1) * np.clip((b - 0.38) / 0.06, 0, 1) * (r > gr)
glow = mask[..., None] * np.array([0.42, 1.25, 0.10], dtype=np.float32) * 1.4
np.save(os.path.join(HERE, "tex_src", "seed", "emissive_linear.npy"), glow[::-1].astype(np.float32))
Image.fromarray((np.clip(glow, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(os.path.join(HERE, "tex_src", "seed", "emissive.png"))
print("seed glow: %.0f %% of the picture, peak %.2f" % (100 * (mask > 0.5).mean(), glow.max()))
