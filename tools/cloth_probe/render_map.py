"""How the cloth mesh sits in the render mesh: vertex order, the colour channels against the weights, the skin."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, gear_paths.EMF)
from load import load_loose
from fabric_classes import MODELS, ROOT
import rendermodel as rm

for name in MODELS:
    base = os.path.join(ROOT, "export_2026-12-22", "models", name)
    m = load_loose(base + ".json"); blob = open(base + ".render.bin", "rb").read()
    print("==", name, "skinningMap", m["skinningMap"])
    for mi, mesh in enumerate(m["meshes"]):
        if mi >= m["lods"][0]["meshCount"] and mesh["clothMeshIndex"] == 0: continue
        print("  mesh", mi, "cloth", mesh["clothMeshIndex"], "vtx", mesh["vertexCount"], "idx", mesh["indexCount"], "vbyte", mesh["vertexDataByteOffset"], "skinOff", mesh["skinVertexOffset"], "idxOff", mesh["indexOffset"], "material", mesh["materialIndex"])
    for mi, mesh in enumerate(m["meshes"][:m["lods"][0]["meshCount"]]):
        ci = mesh["clothMeshIndex"]
        d = rm.decode_mesh(m, blob, mi, raw_palette=True)
        cols = d["col"]
        if not ci:
            print("  body mesh", mi, "colour channel ranges", [(min(c[k] for c in cols), max(c[k] for c in cols)) for k in range(len(cols[0]))])
            continue
        cd = m["cloth"]["meshes"][ci - 1]["data"]
        RP = [(p["x"], p["y"], p["z"]) for p in cd["renderPositions"]]
        r2s = cd["renderSimulationVertexIndices"]; w = cd["simulationVertexWeights"]; im = cd["simulationInvMasses"]
        print("  cloth mesh", ci, "(model mesh %d): render vertices %d, renderPositions %d" % (mi, len(d["pos"]), len(RP)))
        print("   CHECK vertex i == renderPositions[i]: worst %.2e m" % max(math.dist(d["pos"][i], RP[i]) for i in range(len(RP))))
        print("   CHECK triangles same as renderTriangles:", [tuple(t) for t in d["tris"]] == [(t["x"], t["y"], t["z"]) for t in cd["renderTriangles"]])
        uv = cd["renderUvs"]
        print("   CHECK uv same: worst %.2e" % max(max(abs(d["uv"][i][0] - uv[i]["x"]), abs(d["uv"][i][1] - uv[i]["y"])) for i in range(len(uv))))
        for k in range(len(cols[0])):
            ch = [c[k] for c in cols]
            scale = 255.0 if max(ch) > 1 else 1.0
            worst = max(abs(ch[i] / scale - w[r2s[i]]) for i in range(len(ch)))
            print("   colour channel %d: range %s..%s | against weight of its particle: worst diff %.3f" % (k, min(ch), max(ch), worst))
        # weight against invMass
        print("   weight of particles with invMass 0:", sorted(set(round(w[i], 3) for i in range(len(w)) if im[i] == 0)), "| smallest weight with invMass > 0: %.4f" % min(w[i] for i in range(len(w)) if im[i] > 0))
        hist = collections.Counter(round(x, 1) for x in w); print("   weight histogram", sorted(hist.items()))
        P = [(p["x"], p["y"], p["z"]) for p in cd["simulationPositions"]]
        # skin of the render vertices against simulationSkinningData
        sk = cd["simulationSkinningData"]
        print("   simulationSkinningData joints used", sorted(set(j for s in sk for j, wt in zip(s["jointIndices"], s["jointWeights"]) if wt)), "weight sums", sorted(set(sum(s["jointWeights"]) for s in sk)))
        if d["skin"]:
            same = 0
            for i in range(len(RP)):
                a = sorted((j, round(wt * 255) if wt <= 1 else wt) for j, wt in zip(*d["skin"][i]) if wt) if isinstance(d["skin"][i], tuple) else d["skin"][i]
                b = sorted((j, wt) for j, wt in zip(sk[r2s[i]]["jointIndices"], sk[r2s[i]]["jointWeights"]) if wt)
                if i < 3: print("    vertex", i, "render skin", d["skin"][i], "| particle skin", b)
        print("   skinnedVertexIndices == particles with invMass 0:", cd["skinnedVertexIndices"] == [i for i, x in enumerate(im) if x == 0])
        bs = cd["simulationBlendshapeDeltas"]; print("   blendshape deltas: %d = 3 x %d; distinct values %d, sample %s" % (len(bs), len(bs) // 3, len(set(bs)), bs[:9]))
