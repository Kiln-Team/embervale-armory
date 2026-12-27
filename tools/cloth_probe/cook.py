"""A fabric cooker after NvCloth's ClothFabricCooker.cpp (public source, NVIDIAGameWorks/NvCloth, extensions/src) and
its simple tether cooker, in plain Python, and the comparison with the game's own fabric for the cloth meshes on disk.

cook(points, inv_masses, triangles, gravity=(0,-1,0)) -> dict with the fields of keen.RenderClothFabricResource.
The order of the constraints inside a phase type follows NvCloth's hash map in the original; here the pairs are
taken in sorted order, so the sets (colours) can differ from the game's while the constraints are the same."""
import math, collections, os, sys

VERTICAL, HORIZONTAL, BENDING, SHEARING = "vertical", "horizontal", "bending", "shearing"
SQRT_04 = math.sqrt(0.4)
f32 = lambda x: __import__("struct").unpack("<f", __import__("struct").pack("<f", x))[0]

def classify_pairs(P, W, tris):
    """pair -> phase type, as FabricCookerImpl::cook does it (1-ring: stretch +0.1; 2-ring: shear/bend by ratio)"""
    n = len(P)
    nbr = [[] for _ in range(n)]
    for t in tris:
        for j in range(3):
            for o in (t[(j + 1) % 3], t[(j + 2) % 3]):
                if o not in nbr[t[j]]: nbr[t[j]].append(o)
    E = collections.defaultdict(lambda: [0.0, 0.0, 0.0])  # stretching, bending, shearing
    sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    for i in range(n):
        for m in nbr[i]:
            if W[i] + W[m] > 0: E[(min(i, m), max(i, m))][0] += 0.1
            for k in nbr[m]:
                if k != i and W[i] + W[k] > 0:
                    a, b = sub(P[m], P[i]), sub(P[k], P[m])
                    cr = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
                    area = math.sqrt(sum(c * c for c in cr))
                    d = sub(P[k], P[i]); base = sum(c * c for c in d)
                    ratio = area / base if base > 0 else float("inf")
                    e = E[(min(i, k), max(i, k))]
                    e[2] += max(0.0, 0.15 - abs(0.45 - ratio))
                    e[1] += max(0.0, 0.1 - ratio) * 3
    out = {}
    for pair, (st, be, sh) in E.items():
        if st + be + sh <= 0: continue
        if be > max(st, sh): t = BENDING
        elif sh > max(st, be): t = SHEARING
        else:
            d = sub(P[pair[0]], P[pair[1]]); L = math.sqrt(sum(c * c for c in d)) or 1.0
            t = HORIZONTAL if abs(d[1] / L) < SQRT_04 else VERTICAL
        out[pair] = t
    return out

def cook(P, W, tris):
    types = classify_pairs(P, W, tris)
    cons = sorted(types)                      # the original: hash map order
    adj = collections.defaultdict(list)
    for ci, (a, b) in enumerate(cons): adj[a].append(ci); adj[b].append(ci)
    colour = {}; set_type = []; set_n = []
    # greedy colouring, without the heap order of the original: lowest set of the same type that no neighbour
    # constraint (through a particle that is not fixed) uses
    for ci, (a, b) in enumerate(cons):
        used = set()
        for v in (a, b):
            if W[v] == 0: continue
            for cj in adj[v]:
                if cj in colour and types[cons[cj]] == types[cons[ci]]: used.add(colour[cj])
        c = 0
        while c < len(set_type) and (set_type[c] != types[cons[ci]] or c in used): c += 1
        if c == len(set_type): set_type.append(types[cons[ci]]); set_n.append(0)
        colour[ci] = c; set_n[c] += 1
    indices, rest, sets = [], [], []
    for c in range(len(set_type)):
        for ci in sorted(i for i in colour if colour[i] == c):
            a, b = cons[ci]; indices += [a, b]; rest.append(f32(math.dist(P[a], P[b])))
        sets.append(len(rest))
    fixed = [i for i in range(len(P)) if W[i] == 0]
    anchors, tl = [], []
    if fixed:
        for i in range(len(P)):
            best = min(fixed, key=lambda a: (sum((P[a][k] - P[i][k]) ** 2 for k in range(3)), a))
            anchors.append(best); tl.append(f32(math.dist(P[best], P[i])))
    return {"numParticles": len(P), "phaseIndices": list(range(len(sets))), "sets": sets, "restValues": rest,
            "stiffnessValues": [], "indices": indices, "anchors": anchors, "tetherLengths": tl,
            "triangles": [i for t in tris for i in t], "_setTypes": set_type, "_types": types}

if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from fabric_classes import meshes, MODELS
    for name in MODELS:
        m, ds = meshes(name)
        for mi, d in enumerate(ds):
            P = [(p["x"], p["y"], p["z"]) for p in d["simulationPositions"]]
            T = [(t["x"], t["y"], t["z"]) for t in d["simulationTriangles"]]
            W = d["simulationInvMasses"]; fb = d["fabric"]
            mine = cook(P, W, T)
            game = {}
            start = 0
            for si, e in enumerate(fb["sets"]):
                for k in range(start, e):
                    a, b = fb["indices"][2 * k], fb["indices"][2 * k + 1]
                    game[(min(a, b), max(a, b))] = (si, fb["restValues"][k], a < b)
                start = e
            mp = set(mine["_types"]); gp = set(game)
            print("==", name, mi)
            print("  constraints: game %d, cooked %d, in both %d, only game %d, only cooked %d" % (len(gp), len(mp), len(gp & mp), len(gp - mp), len(mp - gp)))
            # is each game set pure in the cooked type?
            per = collections.defaultdict(collections.Counter)
            for p in gp & mp: per[game[p][0]][mine["_types"][p]] += 1
            impure = {s: dict(c) for s, c in per.items() if len(c) > 1}
            order = []
            for s in sorted(per):
                t = per[s].most_common(1)[0][0]
                if not order or order[-1] != t: order.append(t)
            print("  game sets with one cooked type each: %d of %d; mixed: %s" % (len(per) - len(impure), len(per), impure))
            print("  order of the types in the game's sets:", order)
            gc = collections.Counter(per[s].most_common(1)[0][0] for s in per); mc = collections.Counter(mine["_setTypes"])
            print("  sets per type: game", dict(gc), "| cooked", dict(mc))
            print("  constraints per type (cooked):", dict(collections.Counter(mine["_types"].values())))
            print("  first index < second in the game's pairs: %d of %d" % (sum(1 for v in game.values() if v[2]), len(game)))
            # inside a game set: sorted by (first, second)?
            start = 0; srt = 0
            for e in fb["sets"]:
                prs = [(fb["indices"][2 * k], fb["indices"][2 * k + 1]) for k in range(start, e)]
                srt += prs == sorted(prs); start = e
            print("  game sets sorted by (first, second): %d of %d" % (srt, len(fb["sets"])))
            ri = {(mine["indices"][2 * k], mine["indices"][2 * k + 1]): mine["restValues"][k] for k in range(len(mine["restValues"]))}
            print("  rest values of the shared constraints: worst diff %.2e" % max(abs(ri[p] - game[p][1]) for p in gp & mp))
            # tethers
            if fb["anchors"]:
                sa = sum(1 for i in range(len(P)) if mine["anchors"][i] == fb["anchors"][i])
                wl = max(abs(mine["tetherLengths"][i] - fb["tetherLengths"][i]) for i in range(len(P)))
                longer = sum(1 for i in range(len(P)) if fb["tetherLengths"][i] > mine["tetherLengths"][i] + 1e-6)
                shorter = sum(1 for i in range(len(P)) if fb["tetherLengths"][i] < mine["tetherLengths"][i] - 1e-6)
                # along mesh edges (Dijkstra from the fixed particles)
                import heapq
                nb = collections.defaultdict(set)
                for a, b, c in T:
                    nb[a] |= {b, c}; nb[b] |= {a, c}; nb[c] |= {a, b}
                dist = {i: 0.0 for i in range(len(P)) if W[i] == 0}; src = {i: i for i in dist}
                h = [(0.0, i) for i in dist]; heapq.heapify(h)
                while h:
                    dd, u = heapq.heappop(h)
                    if dd > dist.get(u, 1e9): continue
                    for v in nb[u]:
                        nd = dd + math.dist(P[u], P[v])
                        if nd < dist.get(v, 1e9): dist[v] = nd; src[v] = src[u]; heapq.heappush(h, (nd, v))
                we = max(abs(dist.get(i, 0) - fb["tetherLengths"][i]) for i in range(len(P)))
                over = sum(1 for i in range(len(P)) if fb["tetherLengths"][i] > dist.get(i, 0) + 1e-5)
                print("  tethers: same anchor as the nearest fixed particle %d of %d; length against straight distance: worst %.2e, game longer %d, shorter %d" % (sa, len(P), wl, longer, shorter))
                print("           against the shortest way along mesh edges: worst %.2e, game longer than that: %d, same anchor %d" % (we, over, sum(1 for i in range(len(P)) if src.get(i) == fb["anchors"][i])))
