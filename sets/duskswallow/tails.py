"""python duskswallow/tails.py: the coat tails, the set's cloak item: two long points of cloth like a swallow's fork, from hip to hip over the back, in one cloth record. After glb/chest_rigged.glb is made.
Written like noon_lion/make_cloak.py's cloaks (game frame: x across, y up, the back at -z): cloak/cloak.json + .render.bin, cloak/cloth.json, work/cloak_mesh.npz"""
import copy, json, math, os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["make_cloak.py", "duskswallow"]; sys.path.insert(0, os.path.join(ME, "..", "noon_lion"))
import make_cloak as mc
from make_cloak import ct, encode, gltf_in, rm
ROWS, HALF, PIN = 27, 11, 2; COLS = 2 * HALF; TOP, LENGTH = 1.076, .90       # the slit lies between the columns HALF - 1 and HALF


def length(s):
    """how long a flap hangs at s (0 = at the slit behind, 1 = its outer edge): one long point near the outside, a high arch between the two"""
    q = np.linspace(0, 1, 200); return np.interp(s, q, np.convolve(np.pad(np.interp(q, [0, .15, .40, .62, .80, .90, 1], [.24, .29, .47, .70, .93, .80, .62]), 2, "edge"), np.ones(5) / 5, "valid"))


def grid():
    """game frame, the back at -z. Narrow at the belt; below the hip the two flaps swing outwards into their points, in soft folds"""
    def pts(f): return np.concatenate([np.array(g["pos"]) for g in gltf_in.load_static_groups(f, material=0, keep_origin=True, scale=1.0)[0]])
    G = np.concatenate([pts(os.path.join(ME, *f, "glb", "chest_rigged.glb")) for f in ((), ("fem",))]); G = G[np.abs(G[:, 0]) < .30]; ang = np.arctan2(G[:, 0], -(G[:, 2] + .02)); R = np.hypot(G[:, 0], G[:, 2] + .02)      # what lies under it: belt and skirt of both chests
    caps = [s for d in json.load(open(os.path.join(mc.GEAR, "sets", "cloak_trial", "work", "body_colliders.json"))).values() for s in [(0, *q) for q in d["capsules"]] + [(0, q[0], q[1], q[0], q[1]) for q in d["spheres"]]]
    s_ = np.linspace(0, 1, HALF); S_ = np.concatenate([s_[::-1], s_]); SG = np.concatenate([-np.ones(HALF), np.ones(HALF)]); LEN = length(S_); X = np.zeros((ROWS, COLS, 3)); F_ = np.linspace(0, 1, ROWS)
    a = SG * (.025 + 1.18 * S_); top = np.array([R[(np.abs(ang - x) < .10) & (np.abs(G[:, 1] - TOP) < .020)].max() for x in a]) + .0070; top = np.minimum(top, .230)
    low = np.array([max(R[(np.abs(ang - x) < .14) & (G[:, 1] < 1.05)].max(), .17) for x in a]) + .013      # the skirt's widest
    for r, f in enumerate(F_):
        y = TOP - LEN * f; d = TOP - y; rad = top + (np.maximum(low, top) - top) * np.clip(d / .13, 0, 1) ** .8 + .055 * np.clip((d - .13) / .75, 0, 1); k = np.clip((d - .06) / .30, 0, 1); rad = rad + .016 * k * np.cos(S_ * np.pi * 5)
        X[r] = np.stack([rad * np.sin(a) + SG * .150 * np.clip((d - .22) / .70, 0, 1) ** 1.7, y, -.02 - rad * np.cos(a)], -1)
    X[:, :, 2] = np.array([[min(X[r, c, 2], mc.behind_shapes(X[r, c, 0], X[r, c, 1], .008, caps)) if r >= PIN and abs(X[r, c, 0]) < .20 else X[r, c, 2] for c in range(COLS)] for r in range(ROWS)]); return X


def main():
    X = grid(); pos = [tuple(map(float, q)) for q in X.reshape(-1, 3)]; tank = rm.load_record(mc.TANK + ".json"); nl = len(tank["lods"])
    lods = [[t for t in ct.grid_triangles(ROWS, COLS, 1) if len({(i % COLS) >= HALF for i in t}) == 1]] * nl; nrm = ct.vertex_normals(pos, lods[0], 1.0); nrm = [tuple(-a for a in n) for n in nrm] if sum(n[2] for n in nrm) > 0 else nrm
    U = np.concatenate([np.linspace(.004, .490, HALF), np.linspace(.510, .996, HALF)]); uv = [(float(U[c]), .004 + .992 * r / (ROWS - 1)) for r in range(ROWS) for c in range(COLS)]; al = [0 if i // COLS < PIN else int(round(255 * max(.0125, float(np.interp(TOP - q[1], [0, .125, .19, .32], [.0125, .0125, .10, 1.]))))) for i, q in enumerate(pos)]; smap = [1]      # = metres a point may leave its place: over the skirt it stays put, below it swings free
    g = {"material": 0, "cloth": 1, "lods": lods, "pos": pos, "nrm": nrm, "uv": uv, "col": [(255, 255, 255, a) for a in al], "skin": [([0], [1.0])] * len(pos)}; g["tan"] = gltf_in.tangents_from_uv(pos, nrm, uv, lods[0]); blob, f = encode.build([g], palette=smap, raw_palette=True); m = copy.deepcopy(tank)
    m.update({k: f[k] for k in ("boundingBox", "boundingSphere", "positionScale", "positionOffset", "meshes", "lods", "vertexData", "skinningData", "indexData", "meshletData", "blendShapeData", "skinningMap", "jointCount")}); m["debugName"] = "duskswallow_cloak"; os.makedirs(os.path.join(ME, "cloak"), exist_ok=True); stem = os.path.join(ME, "cloak", "cloak"); json.dump(m, open(stem + ".json", "w")); open(stem + ".render.bin", "wb").write(blob)
    again = [x for x in encode.groups_from_model(rm.load_record(stem + ".json"), blob, raw_palette=True) if x["cloth"]][0]; rec = ct.record(again, m["skinningMap"], max(tank["cloth"]["meshes"][0]["data"]["simulationInvMasses"]), lambda s, first: (0, 0, 0)); json.dump([], open(os.path.join(ME, "cloak", "shapes.json"), "w")); json.dump({"meshes": [rec]}, open(os.path.join(ME, "cloak", "cloth.json"), "w"))
    P = np.array(again["pos"]); np.savez(os.path.join(ME, "work", "cloak_mesh.npz"), pos=P, tri=np.array(again["lods"][0]), uv=np.array(again["uv"])); print("TAILS %d points, %d particles, %d fixed, %d triangles, box %s %s" % (len(P), len(rec["simulationPositions"]), len(rec["skinnedVertexIndices"]), len(lods[0]), P.min(0).round(3).tolist(), P.max(0).round(3).tolist()))


if __name__ == "__main__": main()
