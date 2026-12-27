"""python kit3/swingweapon.py <set> <piece> <game record without .json>: a weapon with swinging parts (soft.swing, save_weapon) as a game model:
glb/<piece>_rigged.glb + work/<piece>_chains.json -> soft/<piece>.json + .render.bin, a dump for make_mod's game_dump + keep_simulation + own_chain."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import copy, json, os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(ME, "..", sys.argv[1]); piece, SRC = sys.argv[2:4]
sys.path[:0] = [ME, gear_paths.EMF]
import chains, encode, gltf_in, rendermodel as rm  # noqa
src = rm.load_record(SRC + ".json"); NL = len(src["lods"]); hier = rm.load_record(SRC + ".hierarchy.json")
rigid, _ = gltf_in.load_groups(os.path.join(D, "glb", piece + "_rigged.glb"), hier)
if len(rigid[0]["pos"]) > encode.MAX_VERTS: rigid = encode.split_groups(rigid)
for r in rigid: r["cloth"] = 0
C_ = json.load(open(os.path.join(D, "work", piece + "_chains.json"))); chains.whole(rigid, C_); used, total = chains.attach(rigid, rigid, C_, "SWING")
blob, f = encode.build(rigid, palette=used + [0] * (total - len(used)), raw_palette=True); m = copy.deepcopy(src)
m.update({k: f[k] for k in ("boundingBox", "boundingSphere", "positionScale", "positionOffset", "meshes", "lods", "vertexData", "skinningData", "indexData", "meshletData", "blendShapeData", "skinningMap", "jointCount")})
for i, c in enumerate(C_): c["name"] = sys.argv[1] + piece
m["chain"] = chains.record(C_, [[]], hier); m["debugName"] = sys.argv[1] + "_" + piece; os.makedirs(os.path.join(D, "soft"), exist_ok=True); stem = os.path.join(D, "soft", piece)
json.dump(m, open(stem + ".json", "w")); open(stem + ".render.bin", "wb").write(blob); print("SWING %d points in %d meshes, %d levels (the game's has %d), palette %d, %d chains" % (sum(len(r["pos"]) for r in rigid), len(rigid), len(f["lods"]), NL, total, len(C_)))
