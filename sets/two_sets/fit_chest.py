"""Blender (headless): the Wolfskin vest or the Sporecap robe, bound to the game chest's joints; the skirt goes with the
thighs. The robe lies over the sleeves of the game's own tank shirt, the vest on the bare body (the item hides nothing).

  blender --background --factory-startup --python fit_chest.py -- wolfskin|sporecap <sub> <task id>

From ../greenwood/make_coat.py (frame, slots). Writes ../<set>/glb/chest_rigged.glb, tex_src/chest/*, work/chest_*.png."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ME = os.path.dirname(os.path.abspath(__file__))
SET = sys.argv[sys.argv.index("--") + 1]
sys.path.insert(0, os.path.join(ME, "..", "noon_lion"))
from nl_common import *  # noqa: F401,F403,E402

sys.path.insert(0, ME)
from common2 import CHEST, fur_maps  # noqa: E402
HERE = os.path.normpath(os.path.join(ME, "..", SET))
csub, cid = sys.argv[sys.argv.index("--") + 2:][:2]
K = CHEST[SET]
OUT = os.path.join(HERE, "tex_src", "chest")
for d in (OUT, os.path.join(HERE, "work"), os.path.join(HERE, "glb")):
    os.makedirs(d, exist_ok=True)
C = K["folder"]

bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_chest.glb"))
arm = next(o for o in game if o.type == "ARMATURE")
arm.data.pose_position = "REST"
shirt = next(o for o in game if o.type == "MESH" and o.name.endswith("mesh0"))
for o in game:
    if o.type == "MESH" and o is not shirt:
        bpy.data.objects.remove(o, do_unlink=True)

# ---- the coat: heights by its own belt and shoulders, each height's middle and depth from the shirt under it
cui = piece(C, csub, cid, 30000)
S, Z0 = K["scale"], K["z0"]                                        # the belt (z 0) at 1.06, the shoulders (0.95) at 1.535
CLEAR = K["clear"]
sv = np.array([shirt.matrix_world @ v.co for v in shirt.data.vertices])
sv = sv[np.abs(sv[:, 0]) < 0.16]
cv = np.array([v.co for v in cui.data.vertices]) * S
cv[:, 2] += Z0
if "belt" in K:                                              # its own stretch above and below the belt
    at, z_, up_, low_ = K["belt"]
    q = cv[:, 2] / S - at
    cv[:, 2] = z_ + q * np.where(q > 0, up_, low_)
zs = np.arange(1.04, 1.50, 0.04)
mid, dep = [], []
for z in zs:
    a, b = sv[np.abs(sv[:, 2] - z) < .03], cv[(np.abs(cv[:, 2] - z) < .03) & (np.abs(cv[:, 0]) < .10)]
    lo, hi = a[:, 1].min() - CLEAR, a[:, 1].max() + CLEAR
    # the plate's wall is thick: its inner side is what must clear the shirt
    mid.append(((lo + hi) / 2) - (b[:, 1].min() + b[:, 1].max()) / 2)
    dep.append((hi - lo + 0.020) / (b[:, 1].max() - b[:, 1].min()))
mid = np.convolve(np.pad(mid, 2, "edge"), np.ones(5) / 5, "valid")
dep = np.convolve(np.pad(np.clip(dep, .95, K.get("deep", 1.35)), 2, "edge"), np.ones(5) / 5, "valid")
print("CHEST depth scale", dep.round(2).tolist(), "shift", mid.round(3).tolist())
for v, q in zip(cui.data.vertices, cv):
    c0 = np.interp(q[2], zs, mid)
    k = np.interp(q[2], zs, dep)
    own = 0.0
    v.co = Vector((q[0] * K["wide"], (q[1] - own) * k + c0, q[2]))

# ---- under it: a plain shirt of our own instead of the game jacket's sleeves and collar
bpy.data.objects.remove(shirt, do_unlink=True)
sys.path.append(os.path.join(ME, ".."))
import undershirt as under  # noqa: E402
UNDER = K.get("under", "harvest")
shirt = under.undershirt(UNDER, wide=K.get("under_wide", 0), top=K.get("under_top", 9))

# ---- weights
joint = {b.name.split("_")[0]: b.name for b in arm.data.bones}


def bind(o, weigh):
    o.vertex_groups.clear()
    g = {}
    for v in o.data.vertices:
        w = weigh(v.co)
        t = sum(w.values())
        for j, x in w.items():
            if x / t > 0.004:
                g.setdefault(j, o.vertex_groups.new(name=joint[j]) if j not in g else g[j]).add([v.index], x / t, "REPLACE")
    o.parent = arm
    o.modifiers.new("arm", "ARMATURE").object = arm


legs = {}
for b in arm.data.bones:                                     # the thighs, for the fauld: two joints left and right under the pelvis
    h = b.head_local
    if 0.85 < h.z < 1.02 and 0.05 < abs(h.x) < 0.16:
        legs.setdefault("r" if h.x < 0 else "l", b.name.split("_")[0])
pelvis = min((b for b in arm.data.bones if abs(b.head_local.x) < .01 and .9 < b.head_local.z < 1.1), key=lambda b: abs(b.head_local.z - 1.0)).name.split("_")[0]
print("CHEST thighs", legs, "pelvis", pelvis)


def w_cuirass(c):
    """breast on the chest joint, shoulder leaves partly with the arms, a soft waist, the skirt on pelvis and thighs"""
    up = smooth(c.z, 1.13, 1.30)
    low = 1 - smooth(c.z, 1.03, 1.12)
    w = {"j015": up, "j013": (1 - up) * (1 - low), pelvis: low}
    cap = 0.55 * smooth(abs(c.x), 0.17, 0.26) * up
    if cap:
        w["j015"] = up - cap
        w["j040" if c.x > 0 else "j070"] = cap * .6
        w["j041" if c.x > 0 else "j071"] = cap * .4
    if legs:
        t = (0.85 - 0.45 * smooth(c.y, -0.02, 0.10)) * (1 - smooth(c.z, 0.66, 1.0)) * low
        s = smooth(c.x, -0.05, 0.05)
        w[pelvis] = low - t
        for k, x in (("l", s), ("r", 1 - s)):
            w[legs[k]] = w.get(legs[k], 0) + t * x
    return w


bind(cui, w_cuirass)
bind(shirt, under.weight)

# ---- one mesh, two slots
shirt_mat, ours = shirt.data.materials[0], bpy.data.materials.new("game_material_ours")
SHIRT_SLOT = 1
ours.name, shirt_mat.name = "game_material_0", "game_material_1"
for o in (cui,):
    o.data.materials.clear()
    o.data.materials.append(ours)
    for p in o.data.polygons:
        p.use_smooth = True

base, norm, metal, rough = fur_maps(C, csub, cid, SIZE, SIZE, K)
maps = [("base_color", base), ("normal", norm), ("metallic", metal), ("roughness", rough)]
if K.get("spores"):
    from common2 import spores
    Q = texel_places(cui.data, SIZE)
    emis = spores(base, (np.abs(np.nan_to_num(Q[..., 2], nan=9) - K["belt"][1]) > .035) & ((np.abs(Q[..., 0]) > .10) | (Q[..., 2] > 1.2)))
    np.save(os.path.join(OUT, "emissive_linear.npy"), emis)
    maps.append(("emissive", srgb(emis)))
for n, a in maps:
    save(a, os.path.join(OUT, n + ".png"))

if not K["shirt"]:
    bpy.data.objects.remove(shirt, do_unlink=True)
SHOWN = (cui, shirt) if K["shirt"] else (cui,)
bpy.ops.object.select_all(action="DESELECT")
for o in SHOWN + (arm,):
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", "chest_rigged.glb"), export_format="GLB", use_selection=True)
for o in SHOWN:
    pts = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    print("CHEST", o.name, len(pts), len(o.data.polygons), pts.min(0).round(3).tolist(), pts.max(0).round(3).tolist())

# ---- pictures, with the helm on
helm = os.path.exists(os.path.join(HERE, "glb", K["head"] + "_rigged.glb")) and next((o for o in new(os.path.join(HERE, "glb", K["head"] + "_rigged.glb")) if o.type == "MESH" and K["head"] in o.name), None)
if helm:
    hm = bpy.data.materials.new("helm_view")
    helm.data.materials.clear()
    helm.data.materials.append(hm)
    textured(hm, os.path.join(HERE, "tex_src", K["head"]), 2)
shirt_mat.use_nodes = True
under.painted(shirt_mat, UNDER, textured)
textured(ours, OUT, 2)
if not K["shirt"]:                                           # the bare body under it, for the pictures
    from common2 import dummy_body
    dummy_body(arm)
W = os.path.join(HERE, "work", "chest_%s.png")
render([(W % "front", (0, -1, 0)), (W % "tq", (.8, -1, .25)), (W % "side", (1, 0, 0)), (W % "back", (0, 1, .05))], (0, 0, 1.30), 1.60)
# bent: arms down and one up, the body leaning and twisted (each joint about a world axis through its head)
arm.data.pose_position = "POSE"
bpy.context.view_layer.objects.active = arm
if helm:
    for md in helm.modifiers:
        md.object = arm


def turn(j, axis, deg):
    b = arm.pose.bones[joint[j]]
    bpy.context.view_layer.update()
    h = b.head.copy()
    b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h) @ b.matrix
    bpy.context.view_layer.update()


turn("j013", "X", 12)
turn("j013", "Z", 14)
turn("j071", "Y", 32)
turn("j041", "Y", -75)
turn("j002", "X", 45)
render([(W % "bent_front", (0, -1, 0)), (W % "bent_back", (.5, 1, .1))], (0, 0, 1.30), 1.70)
