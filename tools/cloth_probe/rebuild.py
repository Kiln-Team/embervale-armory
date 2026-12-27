"""The whole cloth record of a game piece built again from its RENDER mesh alone (positions, triangles, alpha, skin)
plus cook.py, compared with the game's record field by field."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, gear_paths.EMF)
from load import load_loose
from fabric_classes import MODELS, ROOT
from cook import cook
import rendermodel as rm

def build(pos, tris, alpha, skin, skinning_map, inv_mass, fixed_below=0.01, weld_dist=1e-4):
    """pos/alpha/skin per render vertex (skin: palette slots + weights 0..1), tris of LOD 0"""
    key = {}; r2s = []; P = []
    for i, p in enumerate(pos):  # weld: a vertex within weld_dist of an earlier particle is that particle
        k = tuple(p)
        if k not in key:
            near = [s for s, q in enumerate(P) if math.dist(p, q) < weld_dist]
            if near: key[k] = near[0]
            else: key[k] = len(P); P.append(p)
        r2s.append(key[k])
    first = {}
    for i, s in enumerate(r2s): first.setdefault(s, i)
    members = collections.defaultdict(list)
    for i, s in enumerate(r2s): members[s].append(i)
    w = [max(alpha[i] for i in members[s]) / 255.0 for s in range(len(P))]
    W = [0.0 if x < fixed_below else inv_mass for x in w]
    T = [tuple(r2s[i] for i in t) for t in tris]
    sk = []
    for s in range(len(P)):
        j, wt = skin[first[s]]
        sk.append(sorted((skinning_map[a], round(b * 255)) for a, b in zip(j, wt) if b > 0))
    fb = cook(P, W, T)
    return {"P": P, "r2s": r2s, "w": w, "W": W, "T": T, "skin": sk, "fabric": fb, "skinned": [i for i, x in enumerate(W) if x == 0]}

if __name__ == "__main__":
    for name in MODELS:
        base = os.path.join(ROOT, "export_2026-12-22", "models", name)
        m = load_loose(base + ".json"); blob = open(base + ".render.bin", "rb").read()
        for ci, cm in enumerate(m["cloth"]["meshes"]):
            d = cm["data"]; fb = d["fabric"]
            mi = [k for k, x in enumerate(m["meshes"]) if x["clothMeshIndex"] == ci + 1][0]
            dm = rm.decode_mesh(m, blob, mi, raw_palette=True)
            # exact float positions for the weld: the record's renderPositions (the packed vertex data is quantized)
            pos = [(p["x"], p["y"], p["z"]) for p in d["renderPositions"]]
            im = max(d["simulationInvMasses"])
            b = build(pos, dm["tris"], [c[3] for c in dm["col"]], dm["skin"], m["skinningMap"], im)
            gP = [(p["x"], p["y"], p["z"]) for p in d["simulationPositions"]]
            print("==", name, ci)
            print("  particles: game %d, welded by position %d | same order and place: %s" % (len(gP), len(b["P"]), b["P"] == gP))
            # weld with the quantized render positions instead
            kq = {}; 
            for p in dm["pos"]: kq.setdefault(tuple(round(x, 5) for x in p), len(kq))
            print("  (welding the packed vertex positions rounded to 0.01 mm gives %d particles)" % len(kq))
            print("  render -> particle map same:", b["r2s"] == d["renderSimulationVertexIndices"])
            print("  simulation triangles same:", b["T"] == [(t["x"], t["y"], t["z"]) for t in d["simulationTriangles"]])
            gw = d["simulationVertexWeights"]
            print("  weights from alpha (largest of the welded vertices): worst diff %.4f" % max(abs(a - c) for a, c in zip(b["w"], gw)) if len(gw) == len(b["w"]) else "  weights: counts differ")
            if len(gw) == len(b["w"]):
                mism = [(round(a, 3), round(c, 3)) for a, c in zip(b["w"], gw) if abs(a - c) > 0.01]
                print("   mismatches", mism[:10])
                print("  invMass same (fixed below weight 0.01): %s" % (b["W"] == d["simulationInvMasses"]), "| fixed: game %d, built %d" % (len(d["skinnedVertexIndices"]), len(b["skinned"])))
                gs = [sorted((j, wt) for j, wt in zip(s["jointIndices"], s["jointWeights"]) if wt) for s in d["simulationSkinningData"]]
                same = sum(1 for a, c in zip(b["skin"], gs) if a == c)
                near = sum(1 for a, c in zip(b["skin"], gs) if [x[0] for x in a] == [x[0] for x in c] and all(abs(x[1] - y[1]) <= 1 for x, y in zip(a, c)))
                print("  particle skin from the render skin: same %d, same within 1/255 %d of %d" % (same, near, len(gs)))
                if b["W"] == d["simulationInvMasses"]:
                    g = set((min(fb["indices"][2 * k], fb["indices"][2 * k + 1]), max(fb["indices"][2 * k], fb["indices"][2 * k + 1])) for k in range(len(fb["restValues"])))
                    print("  fabric constraints: game %d built %d common %d" % (len(g), len(b["fabric"]["_types"]), len(g & set(b["fabric"]["_types"]))))
