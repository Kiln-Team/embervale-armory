"""Inputs of the pack clothtest (the first cloth experiment: does the game take a cloth record we wrote?).

  python -I clothtest/make_clothtest.py        (from the repository's root; then make_mod.py clothtest/clothtest.json)

Writes, next to this file:
  rebuilt_cloth.json   both cloth meshes of the game's adventurer chest (armor_w_mid_adventurer_01_chest_tint) cooked
                       again by tools/cloth_probe rebuild.build() from the RENDER mesh alone (packed positions, LOD 0
                       triangles, vertex alpha, render skin); only the blend shape deltas are the game's (not
                       derivable), and the tethers are walked along the mesh edges (tethers_along_edges)
  cape_dump/<name>.json + .render.bin   the same model with the back cloth (9 x 17 vertices, 36 x 60 cm) laid out
                       again as a cape (9 x 29 vertices, about 60 x 110 cm): the top six rows stay, new rows below
  cape_cloth.json      the cloth record cooked from that changed model's render mesh
The record layout is make_mod's "cloth_data": {"meshes": [keen::RenderClothMeshResource, ...]}.
"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import copy
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEAR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(GEAR, "tools", "cloth_probe"))
sys.path.insert(0, gear_paths.EMF)
import encode  # noqa: E402
import rendermodel as rm  # noqa: E402
from rebuild import build  # noqa: E402

NAME = "armor_w_mid_adventurer_01_chest_tint"
DUMP = os.path.join(GEAR, "export_2026-12-22", "models", NAME)
KEEP_ROWS = 6          # the pinned rows (0, 1), the weight ramp (2 to 4) and the first free row stay as the game has them
ROWS, COLS = 29, 9     # the cape's grid
LENGTH, WIDTH = 1.10, 0.60


def v3(p):
    return {"x": p[0], "y": p[1], "z": p[2]}


def record(group, skinning_map, inv_mass, deltas_of):
    """A RenderClothMeshResource from one mesh group (palette-slot skin). deltas_of(particle, first render vertex) ->
    its three packed blend shape numbers."""
    b = build(group["pos"], group["lods"][0], [c[3] for c in group["col"]], group["skin"], skinning_map, inv_mass)
    first = {}
    for i, s in enumerate(b["r2s"]):
        first.setdefault(s, i)
    skin, deltas = [], []
    for s in range(len(b["P"])):
        slots, weights = group["skin"][first[s]]
        pairs = [(skinning_map[a], int(round(w * 255))) if w > 0 else (0, 0) for a, w in zip(slots, weights)]
        pairs += [(0, 0)] * (4 - len(pairs))
        skin.append({"jointIndices": [p[0] for p in pairs], "jointWeights": [p[1] for p in pairs]})
        deltas += list(deltas_of(s, first[s]))
    fb = {k: v for k, v in b["fabric"].items() if not k.startswith("_")}
    fb["anchors"], fb["tetherLengths"] = tethers_along_edges(b["P"], b["W"], b["T"])
    return {
        "simulationPositions": [v3(p) for p in b["P"]], "simulationInvMasses": b["W"], "simulationStiffnesses": [],
        "simulationVertexWeights": b["w"], "simulationTriangles": [v3(t) for t in b["T"]],
        "simulationBlendshapeDeltas": deltas, "simulationSkinningData": skin, "skinnedVertexIndices": b["skinned"],
        "renderPositions": [v3(p) for p in group["pos"]], "renderUvs": [{"x": t[0], "y": t[1]} for t in group["uv"]],
        "renderTriangles": [v3(t) for t in group["lods"][0]], "renderSimulationVertexIndices": b["r2s"], "fabric": fb}


def tethers_along_edges(P, W, T):
    """Per particle the fixed particle nearest ALONG THE MESH EDGES and that walk's length (0 for the fixed ones).
    cook.py's own tethers are the straight distance to the nearest fixed particle (NvCloth's simple tether cooker,
    as the mage's robe has it); this chest's are NvCloth's geodesic ones: the same anchors as this walk, lengths a
    touch shorter than it (as the game's own cooked cloth has it)."""
    import heapq
    nb = [set() for _ in P]
    for a, b, c in T:
        nb[a] |= {b, c}; nb[b] |= {a, c}; nb[c] |= {a, b}
    dist = {i: 0.0 for i in range(len(P)) if W[i] == 0}
    src = {i: i for i in dist}
    heap = [(0.0, i, i) for i in sorted(dist)]
    heapq.heapify(heap)
    while heap:
        dd, a, u = heapq.heappop(heap)
        if (dd, a) > (dist[u], src[u]):
            continue
        for v in nb[u]:
            nd = dd + math.dist(P[u], P[v])
            if (nd, a) < (dist.get(v, 1e9), src.get(v, 1 << 30)):
                dist[v], src[v] = nd, a
                heapq.heappush(heap, (nd, a, v))
    assert len(dist) == len(P), "a particle is not joined to any fixed particle"
    f32 = lambda x: struct.unpack("<f", struct.pack("<f", x))[0]
    return [src[i] for i in range(len(P))], [f32(dist[i]) for i in range(len(P))]


def grid_of(group):
    """The back cloth's vertices as rows (top first) of nine, left to right."""
    pos = group["pos"]
    order = sorted(range(len(pos)), key=lambda i: -pos[i][1])
    rows = [sorted(order[k:k + COLS], key=lambda i: pos[i][0]) for k in range(0, len(pos), COLS)]
    edges = set()
    for t in group["lods"][0]:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges.add((min(a, b), max(a, b)))
    for r, row in enumerate(rows):  # a true grid: every row and column edge is a mesh edge
        assert len(row) == COLS
        for c in range(COLS):
            assert c == COLS - 1 or (min(row[c], row[c + 1]), max(row[c], row[c + 1])) in edges
            assert r == len(rows) - 1 or (min(row[c], rows[r + 1][c]), max(row[c], rows[r + 1][c])) in edges
    return rows


def grid_triangles(rows, cols, step=1):
    """Two triangles per cell, wound as the game's cloth is, the diagonal turned from cell to cell."""
    at = lambda r, c: r * cols + c
    out = []
    for r in range(0, rows - step, step):
        for c in range(0, cols - step, step):
            a, b, e, d = at(r, c), at(r, c + step), at(r + step, c), at(r + step, c + step)
            if ((r + c) // step) % 2 == 0:
                out += [(e, d, b), (b, a, e)]
            else:
                out += [(e, d, a), (a, d, b)]
    return out


def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / n for x in v)


def vertex_normals(pos, tris, sign):
    acc = [[0.0, 0.0, 0.0] for _ in pos]
    for a, b, c in tris:
        u = [pos[b][k] - pos[a][k] for k in range(3)]
        v = [pos[c][k] - pos[a][k] for k in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        for i in (a, b, c):
            for k in range(3):
                acc[i][k] += n[k] * sign
    return [unit(n) for n in acc]


def cape_group(g, game_deltas):
    """The back cloth's group laid out again as the cape; returns (group, the packed blend shape deltas per vertex)."""
    rows = grid_of(g)
    pos = g["pos"]
    centre = lambda r: tuple(sum(pos[i][k] for i in rows[r]) / COLS for k in range(3))
    top = sum(math.dist(centre(r), centre(r + 1)) for r in range(KEEP_ROWS - 1))
    last = KEEP_ROWS - 1
    c_last, c_end = centre(last), centre(len(rows) - 1)
    down = unit(tuple(c_end[k] - c_last[k] for k in range(3)))      # the game's own slope, carried on
    step = (LENGTH - top) / (ROWS - KEEP_ROWS)
    width0 = pos[rows[last][-1]][0] - pos[rows[last][0]][0]
    new_pos, source = [], []                                         # source: the game vertex a kept vertex is
    for r in range(ROWS):
        for c in range(COLS):
            if r < KEEP_ROWS:
                new_pos.append(pos[rows[r][c]])
                source.append(rows[r][c])
                continue
            f = (r - last) / float(ROWS - 1 - last)
            wide = (width0 + (WIDTH - width0) * f) / width0
            off = [pos[rows[last][c]][k] - c_last[k] for k in range(3)]
            ctr = [c_last[k] + down[k] * step * (r - last) for k in range(3)]
            new_pos.append((ctr[0] + off[0] * wide, ctr[1] + off[1], ctr[2] + off[2]))
            source.append(None)
    lods = [grid_triangles(ROWS, COLS, s) for s in (1, 2, 4, 4, 4, 4)][:len(g["lods"])]
    # the normal's side: the one the game's normals have on the game's own grid, laid out by the same rule
    flat = [pos[i] for row in rows for i in row]
    probe = vertex_normals(flat, grid_triangles(len(rows), COLS), 1.0)
    agree = sum(sum(a * b for a, b in zip(probe[k], g["nrm"][i])) for k, i in enumerate(i for row in rows for i in row))
    nrm = vertex_normals(new_pos, lods[0], 1.0 if agree > 0 else -1.0)
    out = {"material": g["material"], "cloth": g["cloth"], "lods": lods, "pos": new_pos,
           "nrm": [], "tan": [], "col": [], "uv": [], "skin": []}
    deltas = []
    for k, p in enumerate(new_pos):
        r, c = divmod(k, COLS)
        src = source[k]
        near = src if src is not None else min(range(len(pos)), key=lambda i: (math.dist(pos[i], p), i))
        if src is not None:
            out["nrm"].append(g["nrm"][src]); out["tan"].append(g["tan"][src]); out["col"].append(g["col"][src])
        else:
            along = [new_pos[r * COLS + min(c + 1, COLS - 1)][j] - new_pos[r * COLS + max(c - 1, 0)][j] for j in range(3)]
            d = sum(a * b for a, b in zip(along, nrm[k]))
            out["nrm"].append(nrm[k])
            out["tan"].append(unit(tuple(a - d * b for a, b in zip(along, nrm[k]))) + (g["tan"][near][3],))
            out["col"].append((255, 255, 255, 255))                  # alpha 255 = weight 1: free cloth
        t = r * (len(rows) - 1) / float(ROWS - 1)                    # the game's picture stretched over the cape
        r0 = min(int(t), len(rows) - 2)
        u0, u1 = g["uv"][rows[r0][c]], g["uv"][rows[r0 + 1][c]]
        out["uv"].append(tuple(u0[j] + (u1[j] - u0[j]) * (t - r0) for j in range(2)))
        out["skin"].append(g["skin"][near])                          # a new vertex: the nearest game cloth vertex's
        deltas.append(game_deltas[near])
    return out, deltas


def compare(tag, mine, game):
    """Our record against the game's, field by field."""
    print("== " + tag)
    close = lambda a, b, tol: len(a) == len(b) and all(abs(a[i][k] - b[i][k]) <= tol for i in range(len(a)) for k in a[i])
    for f in ("simulationInvMasses", "simulationStiffnesses", "simulationTriangles", "simulationBlendshapeDeltas",
              "simulationSkinningData", "skinnedVertexIndices", "renderTriangles", "renderSimulationVertexIndices"):
        print("  %-32s %s" % (f, "same" if mine[f] == game[f] else "DIFFERENT"))
    for f, tol in (("simulationPositions", 1e-6), ("renderPositions", 1e-6), ("renderUvs", 3e-4)):
        worst = max(abs(a[k] - b[k]) for a, b in zip(mine[f], game[f]) for k in a) if len(mine[f]) == len(game[f]) else -1
        print("  %-32s %s (worst %.2e)" % (f, "same within %g" % tol if close(mine[f], game[f], tol) else "DIFFERENT", worst))
    worst = max(abs(a - b) for a, b in zip(mine["simulationVertexWeights"], game["simulationVertexWeights"]))
    print("  %-32s worst %.4f" % ("simulationVertexWeights", worst))
    mf, gf = mine["fabric"], game["fabric"]

    def pairs(fb):
        return {(min(fb["indices"][2 * k], fb["indices"][2 * k + 1]), max(fb["indices"][2 * k], fb["indices"][2 * k + 1])):
                fb["restValues"][k] for k in range(len(fb["restValues"]))}
    mp, gp = pairs(mf), pairs(gf)
    print("  fabric: particles %d / %d, constraints ours %d game %d in both %d, rest worst %.2e, sets ours %d game %d"
          % (mf["numParticles"], gf["numParticles"], len(mp), len(gp), len(set(mp) & set(gp)),
             max(abs(mp[p] - gp[p]) for p in set(mp) & set(gp)), len(mf["sets"]), len(gf["sets"])))
    print("  fabric.triangles %s, tether anchors same %d of %d, tether length ours/game min %.3f max %.3f"
          % ("same" if mf["triangles"] == gf["triangles"] else "DIFFERENT",
             sum(1 for a, b in zip(mf["anchors"], gf["anchors"]) if a == b), len(gf["anchors"]),
             min(a / b for a, b in zip(mf["tetherLengths"], gf["tetherLengths"]) if b > 0),
             max(a / b for a, b in zip(mf["tetherLengths"], gf["tetherLengths"]) if b > 0)))


def main():
    model = rm.load_record(DUMP + ".json")
    with open(DUMP + ".render.bin", "rb") as f:
        blob = f.read()
    game = [m["data"] for m in model["cloth"]["meshes"]]
    groups = encode.groups_from_model(model, blob, raw_palette=True)
    smap = model["skinningMap"]
    worn = {g["cloth"]: g for g in groups if g["cloth"]}
    assert sorted(worn) == [1, 2]

    def game_deltas(ci):
        d = game[ci]["simulationBlendshapeDeltas"]
        return lambda s, first: d[3 * s:3 * s + 3]

    # item 2: the game's mesh, the record cooked again
    rebuilt = [record(worn[ci + 1], smap, max(game[ci]["simulationInvMasses"]), game_deltas(ci)) for ci in range(2)]
    for ci in range(2):
        compare("rebuilt, cloth mesh %d against the game's" % (ci + 1), rebuilt[ci], game[ci])
    with open(os.path.join(HERE, "rebuilt_cloth.json"), "w", encoding="utf-8") as f:
        json.dump({"meshes": rebuilt}, f)

    # item 3: the back cloth as a cape
    back = worn[1]
    r2s = game[0]["renderSimulationVertexIndices"]
    per_vertex = [game[0]["simulationBlendshapeDeltas"][3 * r2s[i]:3 * r2s[i] + 3] for i in range(len(back["pos"]))]
    cape, cape_deltas = cape_group(back, per_vertex)
    new_groups = [cape if g is back else g for g in groups]
    blob2, fields = encode.build(new_groups, palette=smap, raw_palette=True)
    model2 = copy.deepcopy(model)
    for i, lod in enumerate(fields["lods"]):
        lod["pixelSize"] = model["lods"][i]["pixelSize"]
    model2.update({k: fields[k] for k in ("boundingBox", "boundingSphere", "positionScale", "positionOffset", "meshes",
                                           "lods", "vertexData", "skinningData", "indexData", "meshletData",
                                           "blendShapeData")})
    model2["debugName"] = NAME + "_cape"
    os.makedirs(os.path.join(HERE, "cape_dump"), exist_ok=True)
    stem = os.path.join(HERE, "cape_dump", NAME + "_cape")
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(model2, f)
    with open(stem + ".render.bin", "wb") as f:
        f.write(blob2)
    # the record from the model as it is packed (what make_mod reads back and writes)
    again = encode.groups_from_model(rm.load_record(stem + ".json"), blob2, raw_palette=True)
    worn2 = {g["cloth"]: g for g in again if g["cloth"]}
    cape_rec = [record(worn2[1], smap, max(game[0]["simulationInvMasses"]), lambda s, first: cape_deltas[first]),
                record(worn2[2], smap, max(game[1]["simulationInvMasses"]), game_deltas(1))]
    with open(os.path.join(HERE, "cape_cloth.json"), "w", encoding="utf-8") as f:
        json.dump({"meshes": cape_rec}, f)
    P = worn2[1]["pos"]
    row = lambda r: [P[r * COLS + c] for c in range(COLS)]
    mid = lambda r: [sum(p[k] for p in row(r)) / COLS for k in range(3)]
    d = cape_rec[0]
    print("== cape: %d vertices, %d particles, %d triangles (LODs %s), %d fixed, %d constraints in %d sets"
          % (len(P), len(d["simulationPositions"]), len(d["renderTriangles"]),
             [len(l) for l in worn2[1]["lods"]], len(d["skinnedVertexIndices"]), len(d["fabric"]["restValues"]),
             len(d["fabric"]["sets"])))
    print("   length along the cloth %.3f m, width top %.3f m, bottom %.3f m, y %.3f to %.3f, z %.3f to %.3f"
          % (sum(math.dist(mid(r), mid(r + 1)) for r in range(ROWS - 1)), row(0)[-1][0] - row(0)[0][0],
             row(ROWS - 1)[-1][0] - row(ROWS - 1)[0][0], min(p[1] for p in P), max(p[1] for p in P),
             min(p[2] for p in P), max(p[2] for p in P)))
    print("   kept rows moved by at most %.2e m" % max(math.dist(P[k], back["pos"][i]) for k, i in enumerate(
        i for r in grid_of(back)[:KEEP_ROWS] for i in r)))
    compare("cape model, collar (cloth mesh 2) against the game's", cape_rec[1], game[1])


if __name__ == "__main__":
    main()
