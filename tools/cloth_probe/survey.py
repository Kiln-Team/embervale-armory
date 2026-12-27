"""Every model dump on disk with cloth data: counts and the consistency checks of the fabric."""
import glob, os, sys, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_loose

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
seen = {}
for f in sorted(glob.glob(os.path.join(ROOT, "export_*", "models", "*.json")) + glob.glob(os.path.join(ROOT, "export_*", "**", "*.json"), recursive=True)):
    if f.endswith((".hierarchy.json", "material1.json", "material2.json")) or ".material" in f: continue
    try: m = load_loose(f)
    except Exception as e: continue
    if not isinstance(m, dict) or not m.get("cloth"): continue
    name = m.get("debugName") or os.path.basename(f)
    if name in seen: continue
    seen[name] = f
    c = m["cloth"]
    print("==", name, os.path.relpath(f, ROOT).replace("\\", "/"))
    print("  hasSkinning", c["hasSkinning"], "meshes", len(c["meshes"]), "totSimTri", c["totalSimulationTriangleCount"], "totRenderVtx", c["totalRenderVertexCount"],
          "| model meshes clothMeshIndex", [x["clothMeshIndex"] for x in m["meshes"]], "vtx", [x["vertexCount"] for x in m["meshes"]], "fmt", sorted(set(x["vertexFormat"] for x in m["meshes"])), "lods", [(l["meshOffset"], l["meshCount"]) for l in m["lods"]])
    col = m.get("collider") or {}
    print("  collider: skin", col.get("hasSkinning"), "ignore", col.get("ignoreClothCollider"), "spheres", len(col.get("spheres") or []), "capsules", len(col.get("capsules") or []), "instances", len(col.get("instances") or []), "| sleeves", len(m.get("sleeves") or []), "| chain", bool(m.get("chain")), "| palette", m.get("jointCount"), "hier", m.get("hierarchyJointCount"))
    for i, cm in enumerate(c["meshes"]):
        d = cm["data"]; fb = d["fabric"]
        n = fb["numParticles"]
        print("  mesh", i, {k: v for k, v in cm.items() if k != "data"})
        print("   particles", n, "simPos", len(d["simulationPositions"]), "invM", len(d["simulationInvMasses"]), "stiff", len(d["simulationStiffnesses"]), "w", len(d["simulationVertexWeights"]),
              "simTri", len(d["simulationTriangles"]), "bsDeltas", len(d["simulationBlendshapeDeltas"]), "skin", len(d["simulationSkinningData"]), "skinnedIdx", len(d["skinnedVertexIndices"]),
              "renderPos", len(d["renderPositions"]), "uv", len(d["renderUvs"]), "renderTri", len(d["renderTriangles"]), "r2s", len(d["renderSimulationVertexIndices"]))
        print("   fabric: phases", len(fb["phaseIndices"]), fb["phaseIndices"], "\n    sets", fb["sets"], "\n    rest", len(fb["restValues"]), "stiffVals", len(fb["stiffnessValues"]), "indices", len(fb["indices"]), "anchors", len(fb["anchors"]), "tethers", len(fb["tetherLengths"]), "tri", len(fb["triangles"]))
        P = [(p["x"], p["y"], p["z"]) for p in d["simulationPositions"]]
        dist = lambda a, b: math.dist(P[a], P[b])
        # checks
        ok_idx = len(fb["indices"]) == 2 * len(fb["restValues"])
        sets = fb["sets"]
        print("   CHECK indices == 2*rest:", ok_idx, "| sets monotone:", all(a <= b for a, b in zip(sets, sets[1:])), "last set:", sets[-1] if sets else None, "rest:", len(fb["restValues"]))
        worst = 0.0
        for k, r in enumerate(fb["restValues"]):
            a, b = fb["indices"][2 * k], fb["indices"][2 * k + 1]
            worst = max(worst, abs(dist(a, b) - r))
        print("   CHECK rest == |p_a - p_b| : worst diff %.2e m (of %d)" % (worst, len(fb["restValues"])))
        # sets: independent (no shared particle within a set)?
        bounds = sets if (sets and sets[0] != 0) else sets[1:]
        start = 0; indep = True; sizes = []
        for e in bounds:
            used = collections.Counter(fb["indices"][2 * start:2 * e])
            if used and max(used.values()) > 1: indep = False
            sizes.append(e - start); start = e
        print("   set sizes", sizes, "| each set particle-disjoint:", indep)
        tri_same = [t for tri in d["simulationTriangles"] for t in (tri["x"], tri["y"], tri["z"])] == fb["triangles"]
        print("   CHECK fabric.triangles == simulationTriangles flat:", tri_same, "| max idx", max(fb["triangles"]), "| renderTri max", max(max(t["x"], t["y"], t["z"]) for t in d["renderTriangles"]))
        # tethers
        an = fb["anchors"]; tl = fb["tetherLengths"]
        w = d["simulationVertexWeights"]; im = d["simulationInvMasses"]
        print("   weights: min %.3f max %.3f zero %d | invMass: min %.3f max %.3f zero %d distinct %d" % (min(w), max(w), sum(1 for x in w if x == 0), min(im), max(im), sum(1 for x in im if x == 0), len(set(round(x, 4) for x in im))))
        if an:
            per = len(an) // n
            wa = max(abs(dist(i % n, an[i]) - tl[i]) for i in range(len(an)))
            anchor_zero = sum(1 for a in set(an) if im[a] == 0)
            print("   tethers per particle", per, "| CHECK tether == straight dist particle->anchor: worst %.2e | distinct anchors %d of which invMass 0: %d | tether 0 count %d" % (wa, len(set(an)), anchor_zero, sum(1 for x in tl if x == 0)))
        print("   skinnedVertexIndices", d["skinnedVertexIndices"][:40])
        print("   zero-invmass particles", [i for i, x in enumerate(im) if x == 0][:40])
        r2s = d["renderSimulationVertexIndices"]
        RP = [(p["x"], p["y"], p["z"]) for p in d["renderPositions"]]
        print("   r2s: max", max(r2s), "distinct", len(set(r2s)), "| CHECK renderPos == simPos[r2s]: worst %.2e" % max(math.dist(RP[i], P[r2s[i]]) for i in range(len(r2s))))
        ys = [p[1] for p in P]; print("   y range %.3f..%.3f, x %.3f..%.3f, z %.3f..%.3f" % (min(ys), max(ys), min(p[0] for p in P), max(p[0] for p in P), min(p[2] for p in P), max(p[2] for p in P)))
print(len(seen), "models with cloth")
