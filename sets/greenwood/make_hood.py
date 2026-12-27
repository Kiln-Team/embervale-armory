"""Blender (headless): the Greenwood Stalker's hood from Meshy's: on the head, its cowl over the shoulders, the antlers a
little smaller, a dark shell inside, green eyes behind the mask.
  blender -b --factory-startup --python make_hood.py -- <sub> <task id>
Writes glb/hood_rigged.glb, tex_src/hood/*, work/hood_*.png."""
import os, sys
import bpy, numpy as np
from mathutils import Vector
ME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ME, "..", "noon_lion"))
from nl_common import *  # noqa
sub, tid = sys.argv[sys.argv.index("--") + 1:][:2]
F = "GS_H_greenwood_hood"; OUT = os.path.join(ME, "tex_src", "hood"); N = 2048; STRIP = 64
for d in (OUT, os.path.join(ME, "work"), os.path.join(ME, "glb")): os.makedirs(d, exist_ok=True)
SCALE, LIFT, BACK = 0.450, 1.700, 0.020
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = next(o for o in new(os.path.join(GEAR, "flameguard", "armour", "game_head.glb")) if o.type == "ARMATURE")
arm.data.pose_position = "REST"
for o in [o for o in bpy.data.objects if o.type == "MESH"]: bpy.data.objects.remove(o, do_unlink=True)
hood = piece(F, sub, tid, 26000); me = hood.data
def antler(c): return min(1, max(0, (abs(c.x) - .30) / .10)) if c.z > .22 else 0
for v in me.vertices:
    c = v.co.copy(); k = antler(c)
    if k:
        root = Vector((.30 if c.x > 0 else -.30, 0.0, .40)); c = c.lerp(root + (c - root) * .74, k)
    v.co = c * SCALE + Vector((0, BACK, LIFT))
    if v.co.y > .02: v.co.y += .105 * (1 - smooth(v.co.z, 1.42, 1.62)) * min(1, (v.co.y - .02) / .05)
uv = me.uv_layers[0]; co = np.empty(len(uv.data) * 2, dtype=np.float32); uv.data.foreach_get("uv", co); co = co.reshape(-1, 2)
s = STRIP / N; co[:, 1] = s + np.clip(co[:, 1], 0, 1) * (1 - s); uv.data.foreach_set("uv", co.ravel())
def part(centre, radii, uvs, segs=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1); o = bpy.context.object
    u = o.data.uv_layers[0]; u.name = "UVMap"
    for l in o.data.loops: u.data[l.index].uv = uvs(o.data.vertices[l.vertex_index].co)
    for v in o.data.vertices: v.co = Vector([a * b for a, b in zip(v.co, radii)]) + Vector(centre)
    return o
h2 = STRIP / N / 2
black = lambda c: (32 / N + c.x * 4 / N, h2 + c.z * 4 / N); eye = lambda c: (128 / N + c.x * 26 / N, h2 + c.z * 26 / N)
EZ = LIFT + .115 * SCALE
parts = [part((0, .012, 1.735), (.088, .088, .140), black)] + [part((x * .046, -.105 + BACK, EZ), (.024, .014, .010), eye, 20, 10) for x in (1, -1)]
mat = bpy.data.materials.new("game_material_0"); bpy.ops.object.select_all(action="DESELECT")
for o in [hood] + parts:
    o.data.materials.clear(); o.data.materials.append(mat); o.select_set(True)
    for p in o.data.polygons: p.use_smooth = True
bpy.context.view_layer.objects.active = hood; bpy.ops.object.join(); hood.name = "hood"
hood.vertex_groups.clear(); joint = {b.name.split("_")[0]: b.name for b in arm.data.bones}
g = {j: hood.vertex_groups.new(name=joint[j]) for j in ("j015", "j016", "j017", "j040", "j070")}
for v in me.vertices:
    c = v.co; hd = smooth(c.z, 1.54, 1.64); ch = (1 - hd) * (1 - smooth(c.z, 1.42, 1.55)); sh = .45 * ch * smooth(abs(c.x), .12, .28)
    for j, x in (("j017", hd), ("j016", 1 - hd - ch), ("j015", ch - sh), ("j040" if c.x > 0 else "j070", sh)):
        if x > .003: g[j].add([v.index], x, "REPLACE")
hood.parent = arm; hood.modifiers.new("arm", "ARMATURE").object = arm
nat = natural_maps(F, sub, tid, N, N - STRIP)


def padded(p):
    a = np.zeros((N, N, 4), dtype=np.float32)
    a[STRIP:] = p
    a[..., 3] = 1
    return a


base, norm, rough = padded(nat[0]), padded(nat[1]), padded(nat[3])
base[:STRIP, :, :3], norm[:STRIP, :, :3], rough[:STRIP, :, :3] = .025, (.5, .5, 1), 1
emis = np.zeros((N, N, 3), dtype=np.float32); yy, xx = np.mgrid[0:STRIP, 96:160]
l = 4.0 * np.clip(1 - np.hypot(xx + .5 - 128, yy + .5 - 32) / 27, 0, 1) ** 1.1
emis[:STRIP, 96:160] = l[..., None] * (np.array([.18, 1.0, .10]) + (np.array([.75, 1, .45]) - np.array([.18, 1, .10])) * np.clip(l / 4, 0, 1)[..., None] ** 2)
np.save(os.path.join(OUT, "emissive_linear.npy"), emis)
for n, a in (("base_color", base), ("normal", norm), ("metallic", np.zeros((N, N, 3), dtype=np.float32)), ("roughness", rough), ("emissive", srgb(emis))): save(a, os.path.join(OUT, n + ".png"))
bpy.ops.object.select_all(action="DESELECT"); hood.select_set(True); arm.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(ME, "glb", "hood_rigged.glb"), export_format="GLB", use_selection=True)
p = np.array([v.co for v in me.vertices]); print("HOOD", len(p), p.min(0).round(3), p.max(0).round(3))
textured(mat, OUT, 2); W = os.path.join(ME, "work", "hood_%s.png")
for q in ("chest",):
    for o in new(os.path.join(GEAR, "flameguard", "armour", "game_%s.glb" % q)):
        if o.name.startswith("Ico"): o.hide_render = True
render([(W % "front", (0, -1, 0)), (W % "tq", (.8, -1, .2)), (W % "side", (1, 0, 0)), (W % "back", (0, 1, .05))], (0, 0, 1.66), 1.05)
