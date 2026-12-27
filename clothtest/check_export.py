"""The cloth test's three models as the PATCHED game data holds them (clothtest/export_back, from stage_roundtrip.sh)
checked against the game's own model and against themselves.

  python -I clothtest/check_export.py          (from the repository's root)
"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEAR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GEAR, "tools", "cloth_probe"))
sys.path.insert(0, gear_paths.EMF)
from load import load_loose  # noqa: E402
from cook import cook  # noqa: E402
import rendermodel as rm  # noqa: E402
from make_clothtest import compare  # noqa: E402

BACK = os.path.join(HERE, "export_back", "models")
FEEL = ("gravity", "windStrength", "dragCoefficient", "liftCoefficient", "damping", "linearInertia", "angularInertia",
        "centrifugalInertia", "tetherStiffness", "phasesStiffness", "phasesCompressionLimit", "phasesStretchLimit",
        "motionConstraintsStiffness", "collisionFriction", "solverFrequency", "motionConstraintsUnlimitedRadius",
        "motionConstraintsMaxRadius")
fails = []


def check(ok, what):
    print("  %s %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        fails.append(what)


def load(name):
    m = load_loose(os.path.join(BACK, name + ".json"))
    with open(os.path.join(BACK, name + ".render.bin"), "rb") as f:
        return m, f.read()


def near(a, b, tol):
    """Two JSON values the same, numbers within tol."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(near(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(near(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= tol
    return a == b


def xyz(v):
    return (v["x"], v["y"], v["z"])


def consistent(m, blob, ci, label, weight_tol=1e-6):
    """One cloth mesh of an exported model against that model's own render mesh, and the fabric against the particles."""
    print("== %s: cloth mesh %d against its own model" % (label, ci + 1))
    d = m["cloth"]["meshes"][ci]["data"]
    fb = d["fabric"]
    lod0 = range(m["lods"][0]["meshOffset"], m["lods"][0]["meshOffset"] + m["lods"][0]["meshCount"])
    mis = [k for k in lod0 if m["meshes"][k]["clothMeshIndex"] == ci + 1]
    check(len(mis) == 1, "one LOD 0 mesh wears it")
    mesh = m["meshes"][mis[0]]
    twins = [x for x in m["meshes"] if x["clothMeshIndex"] == ci + 1]
    check(len(twins) == len(m["lods"]) and all(x["vertexDataByteOffset"] == mesh["vertexDataByteOffset"]
                                               and x["vertexCount"] == mesh["vertexCount"] for x in twins),
          "every LOD lists it once, over the same %d vertices (triangles per LOD %s)"
          % (mesh["vertexCount"], [x["indexCount"] // 3 for x in twins]))
    dm = rm.decode_mesh(m, blob, mis[0], raw_palette=True)
    RP = [xyz(p) for p in d["renderPositions"]]
    P = [xyz(p) for p in d["simulationPositions"]]
    n = len(P)
    r2s = d["renderSimulationVertexIndices"]
    check(len(RP) == len(dm["pos"]) and max(math.dist(a, b) for a, b in zip(RP, dm["pos"])) < 1e-6,
          "renderPositions = the %d packed vertices (worst %.1e m)" % (len(RP), max(math.dist(a, b) for a, b in zip(RP, dm["pos"]))))
    check([xyz(t) for t in d["renderTriangles"]] == [tuple(t) for t in dm["tris"]], "renderTriangles = the %d LOD 0 triangles" % len(dm["tris"]))
    check(len(d["renderUvs"]) == len(dm["uv"]) and max(max(abs(u["x"] - t[0]), abs(u["y"] - t[1])) for u, t in zip(d["renderUvs"], dm["uv"])) < 3e-4,
          "renderUvs = the vertices' UVs")
    check(len(r2s) == len(RP) and sorted(set(r2s)) == list(range(n)) and all(math.dist(RP[i], P[r2s[i]]) < 1e-4 for i in range(len(RP))),
          "every render vertex sits on its particle, every one of the %d particles is used" % n)
    check([xyz(t) for t in d["simulationTriangles"]] == [tuple(r2s[i] for i in t) for t in dm["tris"]]
          and fb["triangles"] == [i for t in dm["tris"] for i in (r2s[j] for j in t)], "simulation and fabric triangles = the render triangles on particles")
    w = d["simulationVertexWeights"]
    alpha = [0] * n
    for i, s in enumerate(r2s):
        alpha[s] = max(alpha[s], dm["col"][i][3])
    check(len(w) == n and max(abs(w[s] - alpha[s] / 255.0) for s in range(n)) < weight_tol,
          "weights = vertex alpha / 255 (within %g)" % weight_tol)
    W = d["simulationInvMasses"]
    fixed = [s for s in range(n) if W[s] == 0]
    check(len(W) == n and all((W[s] == 0) == (w[s] < 0.01) for s in range(n)) and len(set(W) - {0}) == 1,
          "inverse mass 0 where the weight is under 0.01, else %s; %d fixed particles" % (sorted(set(W) - {0}), len(fixed)))
    check(d["skinnedVertexIndices"] == fixed and len(fixed) > 0, "skinnedVertexIndices = the fixed particles")
    check(d["simulationStiffnesses"] == [] and len(d["simulationBlendshapeDeltas"]) == 3 * n, "no stiffnesses, 3 blend shape numbers per particle")
    first = {}
    for i, s in enumerate(r2s):
        first.setdefault(s, i)
    sk = d["simulationSkinningData"]
    ok = len(sk) == n
    for s in range(n if ok else 0):
        slots, wts = dm["skin"][first[s]]
        mine = sorted((m["skinningMap"][a], int(round(b * 255))) for a, b in zip(slots, wts) if b > 0)
        ok = ok and mine == sorted((j, x) for j, x in zip(sk[s]["jointIndices"], sk[s]["jointWeights"]) if x) \
            and sum(sk[s]["jointWeights"]) == 255
    check(ok, "particle skin = the render skin in hierarchy joints, weights sum to 255")
    # the fabric
    pairs = len(fb["restValues"])
    check(fb["numParticles"] == n and len(fb["indices"]) == 2 * pairs and all(0 <= i < n for i in fb["indices"]),
          "fabric: %d particles, %d constraints, indices in range" % (n, pairs))
    rest = max(abs(fb["restValues"][k] - math.dist(P[fb["indices"][2 * k]], P[fb["indices"][2 * k + 1]])) for k in range(pairs))
    check(rest < 1e-6, "rest values = the particles' distances (worst %.1e m)" % rest)
    sets = fb["sets"]
    check(sets == sorted(set(sets)) and sets[-1] == pairs and fb["phaseIndices"] == list(range(len(sets))) and fb["stiffnessValues"] == [],
          "%d sets with running ends up to %d, phases 0..%d, no stiffness values" % (len(sets), pairs, len(sets) - 1))
    start, once, order = 0, True, True
    for e in sets:
        seen = set()
        prs = [(fb["indices"][2 * k], fb["indices"][2 * k + 1]) for k in range(start, e)]
        order = order and prs == sorted(prs) and all(a < b for a, b in prs)
        for a, b in prs:
            for v in (a, b):
                if W[v] != 0:
                    once = once and v not in seen
                    seen.add(v)
        start = e
    check(once, "a free particle is in a set at most once")
    check(order, "inside a set the pairs are sorted, first < second")
    got = {(fb["indices"][2 * k], fb["indices"][2 * k + 1]) for k in range(pairs)}
    check(not any(W[a] == 0 and W[b] == 0 for a, b in got), "no constraint between two fixed particles")
    fresh = cook(P, W, [xyz(t) for t in d["simulationTriangles"]])
    check(got == set(fresh["_types"]) and len(got) == pairs, "the constraints are what the cooker gives for the exported particles (%d)" % len(fresh["_types"]))
    A, L = fb["anchors"], fb["tetherLengths"]
    check(len(A) == n and len(L) == n and all(W[a] == 0 for a in A) and all(L[s] == 0 and A[s] == s for s in fixed),
          "one tether per particle to a fixed particle; a fixed one to itself, length 0")
    free = [s for s in range(n) if W[s] != 0]
    ratio = [L[s] / math.dist(P[s], P[A[s]]) for s in free]
    check(min(ratio) > 1 - 1e-5, "tether length / straight distance to its anchor: %.3f to %.3f (never shorter)" % (min(ratio), max(ratio)))
    print("     longest tether %.3f m; y of fixed particles %.3f to %.3f, of free ones %.3f to %.3f"
          % (max(L), min(P[s][1] for s in fixed), max(P[s][1] for s in fixed), min(P[s][1] for s in free), max(P[s][1] for s in free)))
    return d


def main():
    game, _ = load("armor_w_mid_adventurer_01_chest_tint")
    gm = game["cloth"]["meshes"]
    models = {k: load("clothtest_" + k) for k in ("kept", "rebuilt", "cape")}
    for k, (m, blob) in models.items():
        print("== %s: the record around the cloth" % k)
        c = m["cloth"]
        check(len(c["meshes"]) == 2 and c["hasSkinning"] is True, "two cloth meshes, hasSkinning")
        check(c["totalSimulationTriangleCount"] == sum(len(x["data"]["simulationTriangles"]) for x in c["meshes"])
              and c["totalRenderVertexCount"] == sum(len(x["data"]["renderPositions"]) for x in c["meshes"]),
              "totals: %d simulation triangles, %d render vertices" % (c["totalSimulationTriangleCount"], c["totalRenderVertexCount"]))
        check(all(c["meshes"][i][f] == gm[i][f] for i in range(2) for f in FEEL), "the 17 feel numbers of both meshes are the game's")
        check(m["collider"] == game["collider"] and m["sleeves"] == game["sleeves"], "collider (8 spheres, 1 capsule, 2 instances) and sleeves are the game's")
        check(m["hierarchy"] == game["hierarchy"] and m["skinningMap"] == game["skinningMap"] and m["materials"] == game["materials"],
              "skeleton, palette and materials are the game's")
        print("     lods pixelSize", [round(l["pixelSize"], 4) for l in m["lods"]], "| blend shapes", len(m["blendShapes"]), "| game:",
              [round(l["pixelSize"], 4) for l in game["lods"]], len(game["blendShapes"]))
    print("== kept: the cloth record against the game's")
    check(models["kept"][0]["cloth"] == game["cloth"], "the whole cloth record is the game's, value for value")
    for ci in range(2):
        consistent(models["kept"][0], models["kept"][1], ci, "kept (the checks run on the game's own record)", weight_tol=2.5e-3)
    with open(os.path.join(HERE, "rebuilt_cloth.json"), encoding="utf-8") as f:
        ours = json.load(f)["meshes"]
    for ci in range(2):
        d = consistent(models["rebuilt"][0], models["rebuilt"][1], ci, "rebuilt")
        check(near(d, ours[ci], 1e-6), "the exported record is rebuilt_cloth.json (numbers within 1e-6)")
        compare("rebuilt as exported, cloth mesh %d against the game's" % (ci + 1), d, gm[ci]["data"])
        same = ("simulationInvMasses", "simulationStiffnesses", "simulationTriangles", "simulationBlendshapeDeltas",
                "simulationSkinningData", "skinnedVertexIndices", "renderTriangles", "renderSimulationVertexIndices")
        check(all(d[f] == gm[ci]["data"][f] for f in same), "the exact fields are the game's (%d of them)" % len(same))
        check(all(near(d[f], gm[ci]["data"][f], t) for f, t in (("simulationPositions", 1e-6), ("renderPositions", 1e-6),
                                                                  ("renderUvs", 3e-4), ("simulationVertexWeights", 2e-3))),
              "positions within 1e-6 m, UVs within 3e-4, weights within 0.002 of the game's")
        gf, mf = gm[ci]["data"]["fabric"], d["fabric"]
        pr = lambda fb: {(min(fb["indices"][2 * k], fb["indices"][2 * k + 1]), max(fb["indices"][2 * k], fb["indices"][2 * k + 1])) for k in range(len(fb["restValues"]))}
        check(pr(gf) == pr(mf) and mf["anchors"] == gf["anchors"] and mf["triangles"] == gf["triangles"],
              "fabric: the game's constraints, tether anchors and triangles (sets and tether lengths differ, see above)")
    with open(os.path.join(HERE, "cape_cloth.json"), encoding="utf-8") as f:
        ours = json.load(f)["meshes"]
    for ci in range(2):
        d = consistent(models["cape"][0], models["cape"][1], ci, "cape")
        check(near(d, ours[ci], 1e-6), "the exported record is cape_cloth.json (numbers within 1e-6)")
    d = models["cape"][0]["cloth"]["meshes"][0]["data"]
    P = [xyz(p) for p in d["simulationPositions"]]
    print("== cape: %d particles, x %.3f to %.3f, y %.3f to %.3f, z %.3f to %.3f; box of the model %s"
          % (len(P), min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P),
             min(p[2] for p in P), max(p[2] for p in P), json.dumps(models["cape"][0]["boundingBox"])))
    print("\n%s" % ("ALL CHECKS PASSED" if not fails else "%d CHECKS FAILED: %s" % (len(fails), fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
