"""python ivoryrook/softchest.py [fem]: ../kit3/softchest.py for this set: the chest with its skirt of cloth as a game model, ../ivoryrook_f/soft/chest.json + .render.bin + cloth.json, or with fem
the female body's: chestfem.* and clothfem.json. Our differences: the skirt under the plates is calmed (drape.calm); every point of it has its own freedom (work/skirt_free.npz: hardly any under the plates), and the female one takes the finished common one's places on the picture."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import copy, json, math, os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); GEAR = os.path.normpath(os.path.join(ME, "..", "..")); FEM = "fem" in sys.argv; D = os.path.join(ME, "..", "ivoryrook_f"); SRC = os.path.join(ME, "fem", "work") if FEM else os.path.join(D, "work"); END = "fem" if FEM else ""
sys.path[:0] = [ME, os.path.join(ME, "..", "kit3"), os.path.join(GEAR, "clothtest"), os.path.join(GEAR, "tools", "cloth_probe"), gear_paths.EMF]
import drape, chains, encode, gltf_in, make_clothtest as ct, rendermodel as rm  # noqa
TANK = os.path.join(GEAR, "export_2026-12-22", "models", "armor_w_ear_tank_01_chest")
tank = rm.load_record(TANK + ".json"); NL = len(tank["lods"]); hier = rm.load_record(TANK + ".hierarchy.json")
game = lambda P: np.stack([-P[..., 0], P[..., 2], -P[..., 1]], -1)
def depth(q, a, ra, b, rb):
    a, b = np.array(a), np.array(b); k = np.clip(((q - a) @ (b - a)) / max(1e-9, (b - a) @ (b - a)), 0, 1); return np.linalg.norm(q - (a + (b - a) * k[:, None]), axis=1) - (ra + (rb - ra) * k)


BODIES = json.load(open(os.path.join(GEAR, "sets", "cloak_trial", "work", "body_colliders.json")))


def gap(q, c):
    return np.min([np.linalg.norm(q - np.array(s[0]), axis=1) - s[1] for s in c["spheres"]] + [depth(q, *s) for s in c["capsules"]], axis=0)


def outside(P, N, pin, room=.006):
    """the free rows moved outwards, level, until they hang clear of both bodies' shapes; the first free rows only part of the way"""
    q = P.reshape(-1, 3).copy(); n = N.reshape(-1, 3) * [1, 0, 1]; n = n / np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]; k = np.clip((np.repeat(np.arange(P.shape[0]), P.shape[1]) - pin + 1) / 3, 0, 1)
    for _ in range(40): d = np.min([gap(q, c) for c in BODIES.values()], axis=0); q = q + n * (np.maximum(0, room - d) * .6)[:, None]
    return (P.reshape(-1, 3) + (q - P.reshape(-1, 3)) * k[:, None]).reshape(P.shape)


z = dict(np.load(os.path.join(SRC, "chest_soft.npz"))); z["U0"] = np.load(os.path.join(D, "work", "chest_soft.npz"))["U0"]; FREE = np.load(os.path.join(ME, *(("fem",) if FEM else ()), "work", "skirt_free.npz"))["free"]; z["P0"], leash = drape.calm(z["P0"]); FREE = np.minimum(FREE, 1) * leash; g = {"material": 0, "cloth": 1, "lods": [[] for _ in range(NL)], "pos": [], "nrm": [], "uv": [], "col": [], "skin": []}
for i in range(int(z["count"])):
    P, N, U, J, W, pin = game(z["P%d" % i]), game(z["N%d" % i]), z["U%d" % i], z["J%d" % i], z["W%d" % i], int(z["pin%d" % i]); P = outside(P, N, pin) if P.shape[1] > 3 else P; np.save(os.path.join(ME, 'work', 'gown_grid%s.npy' % END), P); R, C = P.shape[:2]; o = len(g["pos"])
    T = np.array(ct.grid_triangles(R, C, 1)); q = P.reshape(-1, 3); m = N.reshape(-1, 3); fn = np.cross(q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]]); out = float((fn * m[T[:, 0]]).sum()) > 0
    for l in range(NL):                                              # the coarser levels leave out every second line where the grid allows it
        s = 2 if l >= 2 and (R - 1) % 2 == 0 and (C - 1) % 2 == 0 else 1; t = ct.grid_triangles(R, C, s); g["lods"][l] += [tuple(o + x for x in (k[::-1] if out else k)) for k in t]          # the game winds a face against its normal
    n = ct.vertex_normals([tuple(x) for x in q], [tuple(x) for x in (T if out else T[:, ::-1])], 1.0)
    g["pos"] += [tuple(map(float, x)) for x in q]; g["nrm"] += n; g["uv"] += [(float(a), float(1 - b)) for a, b in U.reshape(-1, 2)]
    g["col"] += [(255, 255, 255, 0 if r < pin else 255 if not pin else max(5, round(float(FREE[r, c_]) * min(255, 255 * (r - pin + 1) / 4)))) for r in range(R) for c_ in range(C)]
    g["skin"] += [([int(a) for a, b in zip(j, w) if b > 0], [float(b) for b in w if b > 0]) for j, w in zip(J.reshape(-1, 4), W.reshape(-1, 4))]
g["tan"] = gltf_in.tangents_from_uv(g["pos"], g["nrm"], g["uv"], g["lods"][0])
rigid, _ = gltf_in.load_groups(os.path.join(D, "glb", "chest_fem_rigged.glb" if FEM else "chest_rigged.glb"), hier)
for r in rigid: r["cloth"] = 0; r["lods"] = [r["lods"][0]] * NL; r.setdefault("col", [(255, 255, 255, 0)] * len(r["pos"])); r["col"] = [(*c[:3], 0) for c in r["col"]]
freed = 0
for r in rigid + [g]: r["skin"], n_ = chains.torso(r["pos"], r["skin"]); freed += n_
print("SOFT %d points let go of the arms" % freed)
C_ = json.load(open(os.path.join(SRC, "chest_chains.json"))); used, total = chains.attach(rigid + [g], rigid, C_)
blob, f = encode.build(rigid + [g], palette=used + [0] * (total - len(used)), raw_palette=True); m = copy.deepcopy(tank)
m.update({k: f[k] for k in ("boundingBox", "boundingSphere", "positionScale", "positionOffset", "meshes", "lods", "vertexData", "skinningData", "indexData", "meshletData", "blendShapeData", "skinningMap", "jointCount")})
for l, t in zip(m["lods"], tank["lods"]): l["pixelSize"] = t["pixelSize"]
if C_:                                                               # each chain swings clear of four balls: the hips and the thigh on its side
    F = {j: chains.joint_frame(hier, j)[1] for j in (1, 2, 3, 6, 7)}; side = {1 if F[a][0] > 0 else -1: (a, b) for a, b in ((2, 3), (6, 7))}; balls = []
    for i, c in enumerate(C_):
        c["collider"] = i; c["name"] = "ivoryrook"
        if c["joint"] not in (1, 10):                                    # higher up: one ball in the chest or the shoulder behind it
            o = np.array([0, c["points"][:, 1].mean(), -.02]) if abs(c["points"][0][0]) < .10 else chains.joint_frame(hier, c["joint"])[1]; balls.append([(o, min(.16, float(np.linalg.norm(c["points"] - o, axis=1).min()) - .012), c["joint"])]); continue
        a, b = side[1 if c["points"][0][0] > 0 else -1]; want = [(F[a] * [1, 1, 1], a), (F[a] * .7 + F[b] * .3, a), (F[a] * .35 + F[b] * .65, a), (F[1] - [0, .02, 0], 1)]
        balls.append([(p, min(.16 if j == 1 else .115, float(np.linalg.norm(c["points"] - p, axis=1).min()) - .012), j) for p, j in want])
    m["chain"] = chains.record(C_, balls, hier)
m["debugName"] = "ivoryrook" + "_chest"; os.makedirs(os.path.join(D, "soft"), exist_ok=True); stem = os.path.join(D, "soft", "chest" + END); json.dump(m, open(stem + ".json", "w")); open(stem + ".render.bin", "wb").write(blob)
again = [x for x in encode.groups_from_model(rm.load_record(stem + ".json"), blob, raw_palette=True) if x["cloth"]][0]
rec = ct.record(again, m["skinningMap"], max(tank["cloth"]["meshes"][0]["data"]["simulationInvMasses"]), lambda s, first: (0, 0, 0)); json.dump({"meshes": [rec]}, open(os.path.join(D, "soft", "cloth%s.json" % END), "w"))
Q = np.array(again["pos"]); print("SOFT %d rigid vertices in %d meshes, cloth: %d vertices, %d particles, %d fixed, %d triangles, box %s %s" % (sum(len(r["pos"]) for r in rigid), len(rigid), len(Q), len(rec["simulationPositions"]), len(rec["skinnedVertexIndices"]), len(g["lods"][0]), Q.min(0).round(3), Q.max(0).round(3)))


def report(tag, q):
    for who, c in BODIES.items():
        d = gap(q, c); print("SOFT %s against the %s shapes: %d of %d inside, deepest %.3f m, nearest quarter %.3f" % (tag, who, (d < 0).sum(), len(q), -min(0, d.min()), np.quantile(d, .25)))


free = np.array(rec["simulationInvMasses"]) > 0; report("free cloth", np.array([[p[k] for k in "xyz"] for p in rec["simulationPositions"]])[free])
under = np.concatenate([np.array(r["pos"]) for r in rigid]); report("the stiff skirt", under[(under[:, 1] < 1.0) & (np.abs(under[:, 0]) < .33)])
