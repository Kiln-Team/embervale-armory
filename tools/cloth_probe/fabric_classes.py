"""Per set of the fabric: what kind of pair each constraint is (mesh edge, across a shared edge, two edges apart...),
its direction, and how often a particle is used inside a set."""
import os, sys, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_loose
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
MODELS = ["armor_m_mid_high_01_chest_tint", "armor_w_ear_tank_01_chest", "armor_w_mid_adventurer_01_chest_tint"]

def meshes(name):
    m = load_loose(os.path.join(ROOT, "export_2026-12-22", "models", name + ".json"))
    return m, [cm["data"] for cm in m["cloth"]["meshes"]]

def topo(d):
    P = [(p["x"], p["y"], p["z"]) for p in d["simulationPositions"]]
    T = [(t["x"], t["y"], t["z"]) for t in d["simulationTriangles"]]
    edges = collections.defaultdict(list)  # edge -> opposite vertices
    for a, b, c in T:
        for u, v, o in ((a, b, c), (b, c, a), (c, a, b)):
            edges[(min(u, v), max(u, v))].append(o)
    nb = collections.defaultdict(set)
    for u, v in edges: nb[u].add(v); nb[v].add(u)
    return P, T, edges, nb

if __name__ == "__main__":
    for name in MODELS:
        m, ds = meshes(name)
        for mi, d in enumerate(ds):
            P, T, edges, nb = topo(d); fb = d["fabric"]
            across = set()
            for (u, v), opp in edges.items():
                if len(opp) == 2: across.add((min(opp), max(opp)))
            print("==", name, mi, "particles", len(P), "tris", len(T), "edges", len(edges), "inner edges", sum(1 for o in edges.values() if len(o) == 2), "border", sum(1 for o in edges.values() if len(o) == 1), "nonmanifold", sum(1 for o in edges.values() if len(o) > 2))
            start = 0; allpairs = collections.Counter(); kinds_tot = collections.Counter()
            for si, e in enumerate(fb["sets"]):
                kinds = collections.Counter(); deg = collections.Counter(); vert = 0.0; lens = []
                for k in range(start, e):
                    a, b = fb["indices"][2 * k], fb["indices"][2 * k + 1]
                    pr = (min(a, b), max(a, b)); allpairs[pr] += 1
                    deg[a] += 1; deg[b] += 1
                    if pr in edges: kd = "edge"
                    elif pr in across: kd = "across"
                    elif nb[a] & nb[b]: kd = "2ring"
                    else: kd = "far"
                    kinds[kd] += 1; kinds_tot[kd] += 1
                    L = math.dist(P[a], P[b]); lens.append(L)
                    vert += abs(P[a][1] - P[b][1]) / L if L else 0
                n = e - start
                # is the set a list of paths walked in order? consecutive constraints sharing a particle
                chainlinks = sum(1 for k in range(start, e - 1) if fb["indices"][2 * k + 1] == fb["indices"][2 * k + 2])
                print("  set %2d n %3d kinds %-38s maxdeg %d  mean|dy|/len %.2f  len %.3f..%.3f  b[k]==a[k+1]: %d" % (si, n, dict(kinds), max(deg.values()), vert / n, min(lens), max(lens), chainlinks))
                start = e
            print("  total kinds", dict(kinds_tot), "| duplicate pairs", sum(1 for v in allpairs.values() if v > 1),
                  "| mesh edges covered %d/%d" % (sum(1 for p in edges if p in allpairs), len(edges)),
                  "| across pairs covered %d/%d" % (sum(1 for p in across if p in allpairs), len(across)))
