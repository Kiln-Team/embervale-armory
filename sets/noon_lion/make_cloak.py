"""The Noon Lion cloak (python, no Blender): its own grid from shoulder to shoulder down to the calves, a cloth record
cooked for it, and its own picture (sun-gold hem and emblem on dark red wool, a torn cut-out edge).

  python make_cloak.py [greenwood|wolfskin|sporecap|harvest]   (another set's cloak, written under ../<set>; after glb/chest_rigged.glb is made: the cloak is laid over the chest's back)

Game frame: x across, y up, the wearer faces +z (the back is at -z), metres. The record is written over a copy of
armor_w_ear_tank_01_chest, whose one cloth mesh wears a two-sided cut-out cloth material in slot 0 and uses the body's
shared collision shapes. Writes cloak/cloak.json + .render.bin, cloak/cloth.json, tex_src/cloak/*.png, work/cloak_*.npz."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import copy
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GEAR = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(GEAR, "clothtest"))
sys.path.insert(0, os.path.join(GEAR, "tools", "cloth_probe"))
sys.path.insert(0, gear_paths.EMF)
import encode  # noqa: E402
import gltf_in  # noqa: E402
import make_clothtest as ct  # noqa: E402
import rendermodel as rm  # noqa: E402

SET = sys.argv[1] if len(sys.argv) > 1 else "noonlion"        # greenwood, wolfskin, sporecap: written under ../<set>
GREEN = SET == "greenwood"
NAME = SET + "_cloak"
if SET != "noonlion":
    HERE = os.path.normpath(os.path.join(HERE, "..", SET))
ROWS, COLS = 27, 13
LENGTH, TOP, BOTTOM = 1.18, 0.40, 0.86                       # metres: down the back, across the shoulders, at the hem
PIN = 2                                                      # rows that never move
CLEAR = 0.022
# the cloak's own collision shapes, for the plates outside the body's shared ones: joint, then two ends (centre, radius).
# A cloth may meet 32 (a capsule counts as two); the body's own are 28.
SHAPES = [(15, (0, 1.36, 0.065), 0.340, (0, 1.15, 0.075), 0.340), (1, (0, 0.98, 0.040), 0.330, (0, 0.86, 0.020), 0.330)]
if GREEN:
    LENGTH, TOP, BOTTOM = 1.08, 0.40, 0.80
    SHAPES = [(15, (0, 1.38, 0.050), 0.340, (0, 1.15, 0.075), 0.340), SHAPES[1]]
if SET == "wolfskin":
    LENGTH, TOP, BOTTOM = 1.00, 0.34, 0.84
    SHAPES = [(15, (0, 1.36, 0.050), 0.255, (0, 1.12, 0.070), 0.315), SHAPES[1]]
if SET == "sporecap":
    LENGTH, TOP, BOTTOM = 1.14, 0.40, 0.80
if SET == "amberback":                                        # over the wing cases
    LENGTH, TOP, BOTTOM = 1.14, 0.38, 0.86
if SET == "fenstalker":                                       # long and narrow, over the scales
    LENGTH, TOP, BOTTOM = 1.10, .38, .80
if SET == "tuskreaver":                                       # a heavy hide, broad at the shoulders
    LENGTH, TOP, BOTTOM = .98, .42, .78
if SET == "mothoracle":                                       # two folded wings with long tails
    LENGTH, TOP, BOTTOM = 1.12, .42, .82
if SET in ("harvest", "copperwarden"):                                          # a short burlap cape
    LENGTH, TOP, BOTTOM = 0.60, 0.30, 0.68
    SHAPES = [(15, (0, 1.36, 0.078), 0.340, (0, 1.15, 0.085), 0.340), (1, (0, 0.98, 0.065), 0.330, (0, 0.86, 0.065), 0.330)]
if SET == "stonecoil":                                        # over the spine's thorns
    LENGTH, TOP, BOTTOM = 1.14, .38, .88
if SET == "bonepicker":                                       # a fall of feathers
    LENGTH, TOP, BOTTOM = 1.00, .42, .84
if SET == "sunlily":                                          # long, to the heels
    LENGTH, TOP, BOTTOM = 1.18, .40, .90
if SET == "dunewalker":
    LENGTH, TOP, BOTTOM = 1.06, .38, .86
if SET == "steppewarden":
    LENGTH, TOP, BOTTOM = 0.60, 0.30, 0.68
    SHAPES = [(15, (0, 1.36, 0.078), 0.340, (0, 1.15, 0.085), 0.340), (1, (0, 0.98, 0.065), 0.330, (0, 0.86, 0.065), 0.330)]
if SET == "emberforged":                                      # between the shoulders' chimneys
    LENGTH, TOP, BOTTOM = 1.10, .36, .90
if SET == "dunesting":
    LENGTH, TOP, BOTTOM = 1.06, .40, .86
if SET == "lapis":                                            # long, to the heels
    LENGTH, TOP, BOTTOM = 1.18, .40, .92
if SET == "viper":                                            # under the cobra's hood
    LENGTH, TOP, BOTTOM = 1.12, .38, .84
if SET == "oasis":
    LENGTH, TOP, BOTTOM = 0.60, 0.30, 0.68
    SHAPES = [(15, (0, 1.36, 0.078), 0.340, (0, 1.15, 0.085), 0.340), (1, (0, 0.98, 0.065), 0.330, (0, 0.86, 0.065), 0.330)]
if SET == "glacierheart":                                     # over the spine of ice
    LENGTH, TOP, BOTTOM = 1.14, .40, .92
if SET == "nightglass":                                       # torn, narrow at the neck between the shards
    LENGTH, TOP, BOTTOM = 1.16, .36, .88
if SET == "aurora":                                           # long, to the heels
    LENGTH, TOP, BOTTOM = 1.18, .40, .94
if SET == "silverhart":
    LENGTH, TOP, BOTTOM = 1.08, .38, .84
if SET == "snowdrift":
    LENGTH, TOP, BOTTOM = 0.60, 0.30, 0.68
    SHAPES = [(15, (0, 1.36, 0.078), 0.340, (0, 1.15, 0.085), 0.340), (1, (0, 0.98, 0.065), 0.330, (0, 0.86, 0.065), 0.330)]
if SET == "regent":                                           # heavy, a train like a king's
    LENGTH, TOP, BOTTOM = 1.18, .40, .98
if SET == "lanternjaw":                                       # a torn fin
    LENGTH, TOP, BOTTOM = 1.06, .36, .84
if SET == "moonjelly":
    LENGTH, TOP, BOTTOM = 1.18, .38, .94
if SET == "glasswing":                                        # between the wings
    LENGTH, TOP, BOTTOM = 1.04, .32, .72
if SET == "kintsugi":                                         # a saint's mantle
    LENGTH, TOP, BOTTOM = 1.18, .38, .96
if SET == "springjaw":                                        # a hunter's, ragged
    LENGTH, TOP, BOTTOM = 1.02, .36, .84
if SET == "stormcrown":                                       # between the rods
    LENGTH, TOP, BOTTOM = 1.10, .34, .90
if SET == "eclipse":                                          # behind the sun
    LENGTH, TOP, BOTTOM = 1.16, .34, .86
if SET == "lilypad":
    LENGTH, TOP, BOTTOM = 0.60, 0.30, 0.68
    SHAPES = [(15, (0, 1.36, 0.078), 0.340, (0, 1.15, 0.085), 0.340), (1, (0, 0.98, 0.065), 0.330, (0, 0.86, 0.065), 0.330)]
TANK = os.path.join(GEAR, "export_2026-12-22", "models", "armor_w_ear_tank_01_chest")


def back_of():
    """back(x, y): the rearmost z of the chest near that place (game frame)"""
    groups = gltf_in.load_static_groups(os.path.join(HERE, "glb", "chest_rigged.glb"), material=0, keep_origin=True, scale=1.0)[0]
    P = np.concatenate([np.array(g["pos"]) for g in groups])
    plate = [np.array(g["pos"]) for g in groups]             # the cuirass alone: the lions' manes lie over the cloak
    plate = [q for q in plate if q[:, 1].min() < 0.9]
    assert len(plate) == 1, len(plate)
    body = plate[0]

    def f(x, y, r=0.035):
        q = body[(np.abs(body[:, 0] - x) < r) & (np.abs(body[:, 1] - y) < r)]
        return q[:, 2].min() if len(q) else 0.0
    return f, P


def behind_shapes(x, y, room=0.006, shapes=None):
    """the z just behind the cloak's own shapes at that place, or 0"""
    z = 0.0
    for _, a, ra, b, rb in shapes or SHAPES:
        for k in np.linspace(0, 1, 12):
            c, r = np.array(a) + (np.array(b) - np.array(a)) * k, ra + (rb - ra) * k + room
            d = r * r - (x - c[0]) ** 2 - (y - c[1]) ** 2
            if d > 0:
                z = min(z, c[2] - math.sqrt(d))
    return z


def grid():
    back, P = back_of()
    print("CLOAK chest box", P.min(0).round(3), P.max(0).round(3))
    X = np.zeros((ROWS, COLS, 3))
    step = LENGTH / (ROWS - 1)
    for c in range(COLS):
        u = c / (COLS - 1) * 2 - 1
        for r in range(ROWS):
            f = r / (ROWS - 1)
            w = TOP + (BOTTOM - TOP) * f ** 0.8
            fold = 0.016 * math.cos(u * math.pi * 3.0) * min(1, f * 3.0)
            y = 1.515 - 0.045 * u * u - r * step * (0.96 if r > 2 else 1)
            x = u * w / 2
            X[r, c] = (x, y, fold)
    # its depth: outside the armour with room, never nearer the body further down than a gentle fall allows
    for c in range(COLS):
        z = 0.0
        for r in range(ROWS):
            x, y, fold = X[r, c]
            want = back(max(-0.24, min(0.24, x)), y) - CLEAR if y > 0.74 else 9
            z = min(want, z) if r else want
            X[r, c, 2] = z
    for _ in range(3):                                       # smooth over rows and columns, only ever outwards
        S = X[..., 2].copy()
        K = np.pad(S, 1, "edge")
        S = (K[:-2, 1:-1] + K[2:, 1:-1] + K[1:-1, :-2] + K[1:-1, 2:] + 2 * K[1:-1, 1:-1]) / 6
        X[..., 2] = np.minimum(X[..., 2], S)
    folds = np.array([[0.016 * math.cos((c / (COLS - 1) * 2 - 1) * math.pi * 3) * min(1, r / (ROWS - 1) * 3) for c in range(COLS)] for r in range(ROWS)])
    X[..., 2] -= 0.016 * np.minimum(1, np.arange(ROWS) / (ROWS - 1) * 3)[:, None] + folds
    if SET in ("bonepicker", "sunlily", "dunewalker", "steppewarden", "emberforged", "dunesting", "lapis", "viper", "oasis", "glacierheart", "nightglass", "aurora", "silverhart", "snowdrift", "regent", "lanternjaw", "moonjelly", "glasswing", "lilypad", "eclipse", "kintsugi", "springjaw", "stormcrown"):      # also behind the body's own shapes, its upper rows eased towards them
        caps = [s for d in json.load(open(os.path.join(GEAR, "sets", "cloak_trial", "work", "body_colliders.json"))).values() for s in [(0, *q) for q in d["capsules"]] + [(0, q[0], q[1], q[0], q[1]) for q in d["spheres"]]] + SHAPES
        for r in range(PIN, ROWS):
            for c in range(COLS):
                X[r, c, 2] = min(X[r, c, 2], behind_shapes(X[r, c, 0], X[r, c, 1], .006, caps))
        for r in range(PIN):
            X[r, :, 2] = np.minimum(X[r, :, 2], X[PIN, :, 2] + .022 * (PIN - r))
    for r in range(PIN + 1, ROWS):                           # the free rows start behind the shapes
        for c in range(COLS):
            X[r, c, 2] = min(X[r, c, 2], behind_shapes(X[r, c, 0], X[r, c, 1]))
    return X


def main():
    X = grid()
    pos = [tuple(map(float, p)) for p in X.reshape(-1, 3)]
    lods = [ct.grid_triangles(ROWS, COLS, s) for s in (1, 2, 2, 2)]
    tank = rm.load_record(TANK + ".json")
    nl = len(tank["lods"])
    lods = (lods + [lods[-1]] * nl)[:nl]
    # the normals' side: away from the body
    nrm = ct.vertex_normals(pos, lods[0], 1.0)
    if sum(n[2] for n in nrm) > 0:
        nrm = [tuple(-a for a in n) for n in nrm]
    uv = [(.004 + .992 * c / (COLS - 1), .004 + .992 * r / (ROWS - 1)) for r in range(ROWS) for c in range(COLS)]      # inside the picture: its edges would take in the opposite side
    alpha = [0 if r < PIN else min(255, int(255 * (r - PIN + 1) / 4)) for r in range(ROWS) for _ in range(COLS)]
    # the skin: palette slots for chest, clavicles; the free cloth hangs from the chest and pelvis
    joints = [15, 40, 70, 13, 1]
    smap = joints
    skin = []
    for r in range(ROWS):
        for c in range(COLS):
            u = c / (COLS - 1) * 2 - 1
            f = r / (ROWS - 1)
            clav = 0.45 * max(0, abs(u) - 0.45) / 0.55 * max(0, 1 - f * 4)
            low = min(1, max(0, (f - 0.25) / 0.3))
            w = {0: (1 - clav) * (1 - low), (1 if X[r, c, 0] > 0 else 2): clav * (1 - low), 4: low}
            w = {k: v for k, v in w.items() if v > 0.004}
            t = sum(w.values())
            skin.append((list(w), [v / t for v in w.values()]))
    g = {"material": 0, "cloth": 1, "lods": lods, "pos": pos, "nrm": nrm, "uv": uv, "col": [(255, 255, 255, a) for a in alpha], "skin": skin}
    g["tan"] = gltf_in.tangents_from_uv(pos, nrm, uv, lods[0])
    blob, fields = encode.build([g], palette=smap, raw_palette=True)
    m = copy.deepcopy(tank)
    m.update({k: fields[k] for k in ("boundingBox", "boundingSphere", "positionScale", "positionOffset", "meshes", "lods", "vertexData",
                                     "skinningData", "indexData", "meshletData", "blendShapeData", "skinningMap", "jointCount")})
    m["debugName"] = NAME
    os.makedirs(os.path.join(HERE, "cloak"), exist_ok=True)
    stem = os.path.join(HERE, "cloak", "cloak")
    json.dump(m, open(stem + ".json", "w"))
    open(stem + ".render.bin", "wb").write(blob)
    again = [x for x in encode.groups_from_model(rm.load_record(stem + ".json"), blob, raw_palette=True) if x["cloth"]][0]
    im = max(tank["cloth"]["meshes"][0]["data"]["simulationInvMasses"])
    rec = ct.record(again, m["skinningMap"], im, lambda s, first: (0, 0, 0))
    deltas = tank["cloth"]["meshes"][0]["data"]["simulationBlendshapeDeltas"]
    print("CLOAK the game's blend shape deltas:", type(deltas[0]).__name__ if deltas else "none", deltas[:3])
    json.dump([dict(joint=j, a=a, ra=ra, b=b, rb=rb) for j, a, ra, b, rb in SHAPES], open(os.path.join(HERE, "cloak", "shapes.json"), "w"))
    json.dump({"meshes": [rec]}, open(os.path.join(HERE, "cloak", "cloth.json"), "w"))
    P = np.array(again["pos"])
    print("CLOAK %d vertices, %d particles, %d fixed, %d triangles, box %s %s" % (len(P), len(rec["simulationPositions"]), len(rec["skinnedVertexIndices"]),
          len(lods[0]), P.min(0).round(3).tolist(), P.max(0).round(3).tolist()))
    # how deep the free cloth starts inside the body's shapes

    def seg(q, a, ra, b, rb):
        q, a, b = map(np.array, (q, a, b))
        k = float(np.clip((q - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1))
        return float(np.linalg.norm(q - (a + (b - a) * k)) - (ra + (rb - ra) * k))
    for who, c in json.load(open(os.path.join(GEAR, "sets", "cloak_trial", "work", "body_colliders.json"))).items():
        c["capsules"] += [[a, ra, b, rb] for _, a, ra, b, rb in SHAPES]
        d = [min([math.dist(q, s[0]) - s[1] for s in c["spheres"]] + [seg(q, *s) for s in c["capsules"]]) for q, w in zip(P.tolist(), rec["simulationInvMasses"]) if w]
        print("CLOAK against the %s shapes: %d of %d free points start inside, deepest %.3f m" % (who, sum(x < 0 for x in d), len(d), -min(0, min(d))))
    np.savez(os.path.join(HERE, "work", "cloak_mesh.npz"), pos=P, tri=np.array(again["lods"][0]), uv=np.array(again["uv"]))


if __name__ == "__main__":
    main()
