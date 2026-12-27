"""Blender (headless): the Noon Lion chest: Meshy's cuirass and lion pauldron (mirrored for the left) over the sleeves
and collar of the game's own tank shirt, all bound to the game chest's joints.

  blender --background --factory-startup --python make_chest.py -- <cuirass sub> <cuirass id> <pauldron sub> <pauldron id> [--plain]

Blender frame: the wearer faces -Y, up +Z, metres; the right arm is at -x. Slot 0: ours, slot 1: the shirt (the order of
the source model's materials decides which, see SHIRT_SLOT). --plain: geometry and grey pictures only (no textures yet).
Writes glb/chest_rigged.glb, tex_src/chest/*, work/chest_*.png."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nl_common import *  # noqa: F401,F403,E402

args = sys.argv[sys.argv.index("--") + 1:]
PLAIN = "--plain" in args
csub, cid, psub, pid = args[:4]
OUT = os.path.join(HERE, "tex_src", "chest")
for d in (OUT, os.path.join(HERE, "work"), os.path.join(HERE, "glb")):
    os.makedirs(d, exist_ok=True)
C, P_ = "NL_C_noon_lion_cuirass", "NL_P_noon_lion_pauldron"

bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_chest.glb"))
arm = next(o for o in game if o.type == "ARMATURE")
arm.data.pose_position = "REST"
shirt = next(o for o in game if o.type == "MESH" and o.name.endswith("mesh0"))
for o in game:
    if o.type == "MESH" and o is not shirt:
        bpy.data.objects.remove(o, do_unlink=True)

# ---- the cuirass: heights by its own belt and neck rim, each height's middle and depth from the shirt under it
cui = piece(C, csub, cid, 16000)
S, Z0 = 0.408, 1.151                                        # the belt (z -0.23) at 1.057, the neck rim (0.95) at 1.54
CLEAR = 0.014
sv = np.array([shirt.matrix_world @ v.co for v in shirt.data.vertices])
sv = sv[np.abs(sv[:, 0]) < 0.16]
cv = np.array([v.co for v in cui.data.vertices]) * S
cv[:, 2] += Z0
zs = np.arange(1.04, 1.50, 0.04)
mid, dep = [], []
for z in zs:
    a, b = sv[np.abs(sv[:, 2] - z) < .03], cv[(np.abs(cv[:, 2] - z) < .03) & (np.abs(cv[:, 0]) < .10)]
    lo, hi = a[:, 1].min() - CLEAR, a[:, 1].max() + CLEAR
    # the plate's wall is thick: its inner side is what must clear the shirt
    mid.append(((lo + hi) / 2) - (b[:, 1].min() + b[:, 1].max()) / 2)
    dep.append((hi - lo + 0.030) / (b[:, 1].max() - b[:, 1].min()))
mid = np.convolve(np.pad(mid, 2, "edge"), np.ones(5) / 5, "valid")
dep = np.convolve(np.pad(np.clip(dep, .95, 1.35), 2, "edge"), np.ones(5) / 5, "valid")
print("CHEST depth scale", dep.round(2).tolist(), "shift", mid.round(3).tolist())
for v, q in zip(cui.data.vertices, cv):
    c0 = np.interp(q[2], zs, mid)
    k = np.interp(q[2], zs, dep)
    own = 0.0
    v.co = Vector((q[0] * 1.06, (q[1] - own) * k + c0, q[2]))

# ---- the pauldrons: right one as it is, turned out along the arm; the left its mirror
pr = piece(P_, psub, pid, 13000)
PS, TILT, YAW = 0.285, math.radians(22), math.radians(0)
AT = Vector((-0.290, 0.074, 1.445))                         # where the plates' axis stands on the shoulder
m = Matrix.Translation(AT) @ Matrix.Rotation(YAW, 4, "Z") @ Matrix.Rotation(TILT, 4, "Y") @ Matrix.Scale(PS, 4) @ Matrix.Translation((0.12, 0.0, -0.10))
pr.data.transform(m)
pl = pr.copy()
pl.data = pr.data.copy()
bpy.context.collection.objects.link(pl)
pl.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
pl.data.flip_normals()
if not PLAIN:
    place_uv(cui, 0.0, 0.5)
    place_uv(pr, 0.5, 0.5)
    place_uv(pl, 0.5, 0.5)

# ---- the shirt: what the plate covers goes, sleeves and collar stay
import bmesh
bm = bmesh.new()
bm.from_mesh(shirt.data)
mw = shirt.matrix_world
ax0, ax1 = Vector((0.183, 0.074, 1.437)), Vector((0.351, 0.116, 1.235))   # the upper arm, shoulder to elbow
adir = (ax1 - ax0).normalized()


def along(c):
    q = Vector((abs(c.x), c.y, c.z)) - ax0
    return q.dot(adir)


def is_arm(c):
    return along(c) > 0.045 and abs(c.x) > 0.20 + 0.45 * max(0, 1.33 - c.z)


gone = [f for f in bm.faces if all((mw @ v.co).z < 1.455 and not is_arm(mw @ v.co) and (abs((mw @ v.co).x) < 0.165 or (mw @ v.co).z < 1.27) for v in f.verts)]
for v in bm.verts:                                           # collar and breast drawn in behind the plate's neck rim
    c = mw @ v.co
    if not is_arm(c):
        k = 1 - 0.17 * (1 - smooth(abs(c.x), 0.12, 0.20))
        v.co = mw.inverted() @ Vector((c.x * k, 0.060 + (c.y - 0.060) * k, c.z - 0.012 * (1 - smooth(abs(c.x), 0.12, 0.20))))
for v in bm.verts:                                           # the sleeve drawn in where the plates cover it
    c = mw @ v.co
    if is_arm(c):
        s = -1 if c.x < 0 else 1
        t_ = along(c)
        foot = ax0 + adir * t_
        foot = Vector((foot.x * s, foot.y, foot.z))
        k = 1 - 0.24 * smooth(t_, 0.045, 0.10) * (1 - smooth(t_, 0.24, 0.33))
        v.co = mw.inverted() @ (foot + (c - foot) * k)
bmesh.ops.delete(bm, geom=list(set(gone)), context="FACES")
bm.to_mesh(shirt.data)
bm.free()
print("CHEST shirt faces removed", len(set(gone)), "left", len(shirt.data.polygons))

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
    """rigid breast on the chest joint, a soft waist, the fauld on the pelvis and a little on the thighs"""
    up = smooth(c.z, 1.13, 1.30)
    low = 1 - smooth(c.z, 1.03, 1.12)
    w = {"j015": up, "j013": (1 - up) * (1 - low), pelvis: low}
    if legs:
        t = 0.45 * (1 - smooth(c.z, 0.78, 1.0)) * low
        s = smooth(c.x, -0.05, 0.05)
        w[pelvis] = low - t
        for k, x in (("l", s), ("r", 1 - s)):
            w[legs[k]] = w.get(legs[k], 0) + t * x
    return w


def w_pauldron(side):
    clav, upper = ("j070", "j071") if side < 0 else ("j040", "j041")

    def f(c):
        down = 1 - smooth(c.z, 1.30, 1.47)                   # lion on the shoulder, plates with the arm
        return {upper: 0.20 + 0.75 * down, clav: (0.80 - 0.75 * down) * .7, "j015": (0.80 - 0.75 * down) * .3}
    return f


bind(cui, w_cuirass)
bind(pr, w_pauldron(-1))
bind(pl, w_pauldron(1))

# ---- one mesh, two slots
shirt_mat, ours = shirt.data.materials[0], bpy.data.materials.new("game_material_ours")
SHIRT_SLOT = 1
ours.name, shirt_mat.name = "game_material_0", "game_material_1"
for o in (cui, pr, pl):
    o.data.materials.clear()
    o.data.materials.append(ours)
    for p in o.data.polygons:
        p.use_smooth = True

if not PLAIN:
    half = SIZE // 2
    c4, p4 = metal_maps(C, csub, cid, half, SIZE, leather=True), metal_maps(P_, psub, pid, half, SIZE)
    base, norm, metal, rough = (np.concatenate([a, b], 1) for a, b in zip(c4[:4], p4[:4]))
    emis = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    pc = texel_places(cui.data)
    have = ~np.isnan(pc[..., 0])
    q = np.where(have[..., None], pc, 9)
    SUN = np.array([0.0, float(np.interp(0, [0], [0])) + Z0 + S * 0.245])
    r = np.hypot(q[..., 0] - SUN[0], q[..., 2] - SUN[1])
    on = have & (q[..., 1] < 0) & (r < 0.062)                # the stone in the middle of the sun wheel
    emis += light(np.where(on, 2.6 * np.clip(1 - r / 0.062, 0, 1) ** .7, 0).astype(np.float32), 2.6)
    pp = texel_places(pr.data)
    raw = resized(load(os.path.join(MESHY, P_, psub, pid + "_tex0_base_color.png")), half, SIZE)[..., :3]
    yellow = (raw[..., 0] > .45) & (raw[..., 1] > .80 * raw[..., 0]) & (raw[..., 2] < .75 * raw[..., 0])
    seen = np.where(np.isnan(pp[..., :1]), 9, pp)[:, half:]
    for e in ((-0.028, -0.32, 0.577), (0.183, -0.32, 0.577)):  # the lion's eyes, measured on Meshy's front and side views
        c = np.array(m @ Vector(e))
        dd = np.linalg.norm(seen - c, axis=-1)
        eye = yellow & (dd < 0.022)
        print("CHEST eye texels", int(eye.sum()), "nearest", round(float(dd.min()), 3))
        emis[:, half:] += light(np.where(eye, 3.4, 0).astype(np.float32), 3.4)
    print("CHEST sun texels", int(on.sum()))
    np.save(os.path.join(OUT, "emissive_linear.npy"), emis)
    for n, a in (("base_color", base), ("normal", norm), ("metallic", metal), ("roughness", rough), ("emissive", srgb(emis))):
        save(a, os.path.join(OUT, n + ".png"))

bpy.ops.object.select_all(action="DESELECT")
for o in (cui, pr, pl, shirt, arm):
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", "chest_rigged.glb"), export_format="GLB", use_selection=True)
for o in (cui, pr, pl, shirt):
    pts = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    print("CHEST", o.name, len(pts), len(o.data.polygons), pts.min(0).round(3).tolist(), pts.max(0).round(3).tolist())

# ---- pictures, with the helm on
helm = next((o for o in new(os.path.join(HERE, "glb", "helm_rigged.glb")) if o.type == "MESH" and "helm" in o.name), None)
if helm:
    hm = bpy.data.materials.new("helm_view")
    helm.data.materials.clear()
    helm.data.materials.append(hm)
    textured(hm, os.path.join(HERE, "tex_src", "helm"), 2)
shirt_mat.use_nodes = True
next(x for x in shirt_mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.35, .06, .04, 1)
if not PLAIN:
    textured(ours, OUT, 2)
W = os.path.join(HERE, "work", "chest_%s.png")
render([(W % "front", (0, -1, 0)), (W % "tq", (.8, -1, .25)), (W % "side", (1, 0, 0)), (W % "back", (0, 1, .05))], (0, 0, 1.36), 1.25)
render([(W % "eyes", (-.25, -1, .1))], (-0.20, 0, 1.52), .40)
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
render([(W % "bent_front", (0, -1, 0)), (W % "bent_back", (.5, 1, .1))], (0, 0, 1.36), 1.35)
