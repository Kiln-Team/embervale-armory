"""Blender (headless): the Noon Lion gauntlets and boots: Meshy's vambrace over the game tank gloves, Meshy's lion greave
on the game tank boots, right one as fitted, left one mirrored. With "greenwood" the Greenwood Stalker's root bracers and
stag greaves the same way, written under ../greenwood.

  blender --background --factory-startup --python make_limbs.py -- hands|feet <sub> <task id> [greenwood]

Blender frame: the wearer faces -Y, up +Z, the right side is -x. Slot 0: ours; slot 1 the game piece's own material
(gen_pack.py names it). Writes glb/<piece>_rigged.glb, tex_src/<piece>/*, work/<piece>_*.png."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nl_common import *  # noqa: F401,F403,E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
which, sub, tid = ARGS[:3]
GREEN = "greenwood" in ARGS[3:]
if GREEN:
    HERE = os.path.normpath(os.path.join(HERE, "..", "greenwood"))
FOLDER = ({"hands": "GS_G_greenwood_bracer", "feet": "GS_S_greenwood_greave"} if GREEN else
          {"hands": "NL_G_noon_lion_vambrace", "feet": "NL_S_noon_lion_greave"})[which]
OUT = os.path.join(HERE, "tex_src", which)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_%s.glb" % which))
arm = next(o for o in game if o.type == "ARMATURE")
arm.data.pose_position = "REST"
body = next(o for o in game if o.type == "MESH" and o.name.startswith("armor"))
for o in game:
    if o.type == "MESH" and o is not body:
        bpy.data.objects.remove(o, do_unlink=True)
joint = {b.name.split("_")[0]: b.name for b in arm.data.bones}
head = lambda j: arm.data.bones[joint[j]].head_local.copy()
o = piece(FOLDER, sub, tid, 11000)
mw = body.matrix_world

if which == "hands":
    elbow, wrist = head("j072"), head("j074")
    down = (wrist - elbow).normalized()
    out = Vector((-1, 0.15, 0.10))
    out = (out - down * out.dot(down)).normalized()            # the sun disc's side: the back of the arm
    # meshy: -z towards the hand, -y the sun's side
    R = Matrix((down.cross(out) * 1, -out, -down)).transposed().to_4x4()
    if R.determinant() < 0:
        R = Matrix((-down.cross(out), -out, -down)).transposed().to_4x4()
    XY, Z = 0.285, 0.185
    foot = wrist - down * 0.012
    m = Matrix.Translation(foot) @ R @ Matrix.Diagonal((XY, XY, Z, 1)) @ Matrix.Translation((0, 0.105, 0.952))
    if GREEN:                                                  # an open tube; its leaves (front right) turned to the back of the arm
        m = Matrix.Translation(foot) @ R @ Matrix.Diagonal((.250, .250, .168, 1)) @ Matrix.Rotation(math.radians(-50), 4, "Z") @ Matrix.Translation((0.07, 0, 0.952))

    def narrow(c):                                             # the glove's wide cuff drawn in under the plate
        s = -1 if c.x < 0 else 1
        q = Vector((-abs(c.x), c.y, c.z))
        t = (q - wrist).dot(-down)
        if t < 0.0:
            return c
        ax = wrist - down * t
        d = q - ax
        r = 0.027 + 0.016 * min(1, t / .25)
        if d.length > r:
            d = d * ((r + (d.length - r) * .12) / d.length) if t > .03 else d * (1 - (1 - (r + (d.length - r) * .12) / d.length) * t / .03)
        q = ax + d
        return Vector((-q.x if s > 0 else q.x, q.y, q.z))
    J = lambda t: {("r", "low"): "j073", ("r", "up"): "j072", ("l", "low"): "j043", ("l", "up"): "j042"}[t]

    def weigh(side):
        def f(c):
            q = Vector((-abs(c.x), c.y, c.z))
            t = (q - wrist).dot(-down)
            u = smooth(t, 0.05, 0.20)
            return {J((side, "up")): u, J((side, "low")): 1 - u}
        return f
else:
    knee, ankle = head("j007"), head("j008")
    lean = math.atan2(ankle.y - knee.y, knee.z - ankle.z)
    X, Y, Z = 0.350, 0.33, 0.275
    at = Vector((knee.x - 0.004, -0.008, 0.375))
    m = Matrix.Translation(at) @ Matrix.Rotation(lean * 0.9, 4, "X") @ Matrix.Diagonal((X, Y, Z, 1)) @ Matrix.Translation((0, -0.204, 0))
    if GREEN:
        m = Matrix.Translation(Vector((knee.x - 0.004, 0.030, 0.375))) @ Matrix.Rotation(lean * 0.9, 4, "X") @ Matrix.Diagonal((.360, .350, .265, 1)) @ Matrix.Translation((0, -0.05, 0))

    def narrow(c):                                             # the boot's flared top drawn in behind the greave
        k = smooth(c.z, 0.33, 0.43)
        s = -1 if c.x < 0 else 1
        ax = Vector((s * 0.153, 0.040, c.z))
        d = c - ax
        shin = smooth(c.z, 0.10, 0.20)                         # the shin's front goes back behind the plate
        if d.y < 0:
            d.y *= 1 - 0.42 * shin
            d.x *= 1 - 0.22 * shin
        d.x *= 1 - 0.10 * k
        if GREEN:                                              # the greave is a closed tube: the whole shaft goes inside it
            ax = Vector((s * (0.153 - .02 * smooth(c.z, .2, .45)), 0.062 - .02 * smooth(c.z, .2, .45), c.z))
            k = 1 - 0.55 * smooth(c.z, 0.125, 0.20)
            d = (c - ax) * k
        return ax + d

    def weigh(side):
        return lambda c: {"j007" if side == "r" else "j003": 1.0}

o.data.transform(m)
if m.determinant() < 0:
    o.data.flip_normals()
for v in body.data.vertices:
    v.co = mw.inverted() @ narrow(mw @ v.co)
left = o.copy()
left.data = o.data.copy()
bpy.context.collection.objects.link(left)
left.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
left.data.flip_normals()
for x, side in ((o, "r"), (left, "l")):
    f = weigh(side)
    g = {}
    x.vertex_groups.clear()
    for v in x.data.vertices:
        for j, w in f(v.co).items():
            if w > .004:
                if j not in g:
                    g[j] = x.vertex_groups.new(name=joint[j])
                g[j].add([v.index], w, "REPLACE")
    x.parent = arm
    x.modifiers.new("arm", "ARMATURE").object = arm

theirs, ours = body.data.materials[0], bpy.data.materials.new("ours")
theirs.name, ours.name = "game_material_1", "game_material_0"
for x in (o, left):
    x.data.materials.clear()
    x.data.materials.append(ours)
    for p in x.data.polygons:
        p.use_smooth = True
N = 1024
base, norm, metal, rough = natural_maps(FOLDER, sub, tid, N, N) if GREEN else metal_maps(FOLDER, sub, tid, N, N)[:4]
P = texel_places(o.data, N)
inv = np.array(m.inverted())
Q = np.where(np.isnan(P), 9, P)
Q = Q @ inv[:3, :3].T + inv[:3, 3]                             # back in Meshy's own frame
raw = resized(load(os.path.join(MESHY, FOLDER, sub, tid + "_tex0_base_color.png")), N, N)[..., :3]
emis = np.zeros((N, N, 3), dtype=np.float32)
if GREEN:
    on = np.zeros((N, N), bool)
elif which == "hands":
    r = np.hypot(Q[..., 0], Q[..., 2] - 0.110)
    on = (Q[..., 1] < -.2) & (r < .115)
    emis += light(np.where(on, 2.6 * np.clip(1 - r / .115, 0, 1) ** .7, 0).astype(np.float32), 2.6)
else:
    yellow = (raw[..., 0] > .4) & (raw[..., 1] > .80 * raw[..., 0]) & (raw[..., 2] < .75 * raw[..., 0])
    on = np.zeros((N, N), bool)
    for e in ((-0.075, -0.09, 0.665), (0.075, -0.09, 0.665)):
        on |= yellow & (np.linalg.norm(Q - np.array(e), axis=-1) < .028)
    emis += light(np.where(on, 3.4, 0).astype(np.float32), 3.4)
print("LIMB glowing texels", int(on.sum()))
np.save(os.path.join(OUT, "emissive_linear.npy"), emis)
for n, a in (("base_color", base), ("normal", norm), ("metallic", metal), ("roughness", rough), ("emissive", srgb(emis))):
    save(a, os.path.join(OUT, n + ".png"))
bpy.ops.object.select_all(action="DESELECT")
for x in (o, left, body, arm):
    x.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", which + "_rigged.glb"), export_format="GLB", use_selection=True)
for x in (o, left, body):
    p = np.array([x.matrix_world @ v.co for v in x.data.vertices])
    print("LIMB", x.name, len(p), p.min(0).round(3).tolist(), p.max(0).round(3).tolist())
theirs.use_nodes = True
next(x for x in theirs.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.10, .055, .035, 1)
textured(ours, OUT, 2)
W = os.path.join(HERE, "work", which + "_%s.png")
t = ((-0.44, .08, 1.12), .52) if which == "hands" else ((0, 0, .33), .85)
render([(W % "front", (0, -1, 0)), (W % "tq", (-.8, -1, .25)), (W % "side", (-1, 0, 0)), (W % "back", (0, 1, .1))], *t)
