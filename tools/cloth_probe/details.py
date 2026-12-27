"""Tether length against straight / along-edge distance, the mage's alpha channel, the model's own collider."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys, math, json, collections, heapq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, gear_paths.EMF)
from load import load_loose
from fabric_classes import MODELS, ROOT
import rendermodel as rm
for name in MODELS:
    base = os.path.join(ROOT, "export_2026-12-22", "models", name)
    m = load_loose(base + ".json"); blob = open(base + ".render.bin", "rb").read()
    print("==", name)
    for ci, cm in enumerate(m["cloth"]["meshes"]):
        d = cm["data"]; fb = d["fabric"]
        P = [(p["x"], p["y"], p["z"]) for p in d["simulationPositions"]]; W = d["simulationInvMasses"]; w = d["simulationVertexWeights"]
        T = [(t["x"], t["y"], t["z"]) for t in d["simulationTriangles"]]
        nb = collections.defaultdict(set)
        for a, b, c in T: nb[a] |= {b, c}; nb[b] |= {a, c}; nb[c] |= {a, b}
        dist = {i: 0.0 for i in range(len(P)) if W[i] == 0}
        h = [(0.0, i) for i in dist]; heapq.heapify(h)
        while h:
            dd, u = heapq.heappop(h)
            if dd > dist.get(u, 1e9): continue
            for v in nb[u]:
                nd = dd + math.dist(P[u], P[v])
                if nd < dist.get(v, 1e9): dist[v] = nd; heapq.heappush(h, (nd, v))
        rs, re_ = [], []
        for i in range(len(P)):
            t = fb["tetherLengths"][i]
            if t <= 0: continue
            s = math.dist(P[i], P[fb["anchors"][i]])
            rs.append(t / s); re_.append(t / dist[i])
        q = lambda v, f: sorted(v)[int(f * (len(v) - 1))]
        print("  mesh %d tether / straight: min %.3f median %.3f max %.3f | tether / along edges: min %.3f median %.3f max %.3f | longest tether %.3f m" % (ci, min(rs), q(rs, .5), max(rs), min(re_), q(re_, .5), max(re_), max(fb["tetherLengths"])))
        print("   particle invMass values", sorted(set(W)), "| y of fixed particles %.3f..%.3f, of free %.3f..%.3f" % (min(P[i][1] for i in range(len(P)) if W[i] == 0), max(P[i][1] for i in range(len(P)) if W[i] == 0), min(P[i][1] for i in range(len(P)) if W[i] > 0), max(P[i][1] for i in range(len(P)) if W[i] > 0)))
        # weight against the shortest way to a fixed particle
        mid = [(round(w[i], 2), round(dist[i], 3)) for i in range(len(P)) if 0 < w[i] < 1]
        print("   particles with a weight between 0 and 1 (weight, way to the nearest fixed one in m):", sorted(mid)[:14])
        print("   free particles with weight 1: nearest to a fixed one %.3f m" % min([dist[i] for i in range(len(P)) if w[i] == 1 and W[i] > 0] or [0]))
        # model mesh alpha
        mi = [k for k, x in enumerate(m["meshes"]) if x["clothMeshIndex"] == ci + 1][0]
        dm = rm.decode_mesh(m, blob, mi, raw_palette=True); r2s = d["renderSimulationVertexIndices"]
        tab = collections.Counter((dm["col"][i][3], round(w[r2s[i]], 2)) for i in range(len(r2s)))
        print("   (alpha of the render vertex, weight of its particle): count", sorted(tab.items())[:12])
    col = m["collider"]
    print("  model collider: hasSkinning %s ignoreClothCollider %s" % (col["hasSkinning"], col["ignoreClothCollider"]))
    for s in col["spheres"]: print("   sphere", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s["center"].items()}, "r %.3f" % s["radius"], s["skinningData"])
    for s in col["capsules"]: print("   capsule", json.dumps(s)[:300])
    for s in col["instances"]: print("   instance", s)
    print("  sleeves", m["sleeves"])
