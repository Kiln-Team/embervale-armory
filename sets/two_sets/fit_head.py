"""Blender (headless): the Wolfskin pelt (face free, ember eyes in the wolf's head) and the Sporecap hat (a dark shell with
two pale eyes under it, the veil over the shoulders), from ../greenwood/make_hood.py.
  blender -b --factory-startup --python fit_head.py -- wolfskin|sporecap <sub> <task id>
Writes ../<set>/glb/<head>_rigged.glb, tex_src/<head>/*, work/<head>_*.png."""
import os, sys
import bpy, numpy as np
from mathutils import Vector
ME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ME, "..", "noon_lion"))
from nl_common import *  # noqa
sys.path.insert(0, ME)
from common2 import HEAD, fur_maps, dummy_body
SET, sub, tid = sys.argv[sys.argv.index("--") + 1:][:3]
K = HEAD[SET]; KEY = K["key"]; WOLF = SET == "wolfskin"; ME = os.path.normpath(os.path.join(ME, "..", SET))
F = K["folder"]; OUT = os.path.join(ME, "tex_src", KEY); N = 2048; STRIP = 64
for d in (OUT, os.path.join(ME, "work"), os.path.join(ME, "glb")): os.makedirs(d, exist_ok=True)
SCALE, (_, BACK, LIFT) = K["scale"], K["at"]
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = next(o for o in new(os.path.join(GEAR, "flameguard", "armour", "game_head.glb")) if o.type == "ARMATURE")
arm.data.pose_position = "REST"
for o in [o for o in bpy.data.objects if o.type == "MESH"]: bpy.data.objects.remove(o, do_unlink=True)
hood = piece(F, sub, tid, K["tris"]); me = hood.data
for v in me.vertices:
    v.co = v.co * SCALE + Vector((0, BACK, LIFT))
    if WOLF and v.co.y > .05: v.co.y += .075 * (1 - smooth(v.co.z, 1.42, 1.66)) * min(1, (v.co.y - .05) / .06)   # over the cloak
    if WOLF and v.co.y > .05: v.co.z -= .085 * (1 - smooth(v.co.z, 1.36, 1.60)) * max(0, 1 - abs(v.co.x) / .15)   # its scalloped edge, down at the middle of the back
def patch(take, move):
    """a second layer from a part of the mesh itself: the faces whose centre take() accepts, each point through move()"""
    import bmesh
    b = bmesh.new(); b.from_mesh(me)
    faces = [f for f in b.faces if take(f.calc_center_median())]
    new_ = bmesh.ops.duplicate(b, geom=faces)["geom"]
    vs = [v for v in new_ if isinstance(v, bmesh.types.BMVert)]
    for v in vs: v.co = move(v.co)
    p = np.array([v.co for v in vs]); print("HEAD patch", len(faces), "faces", p.min(0).round(3), p.max(0).round(3))
    b.to_mesh(me); b.free()


if WOLF:       # fur over the notch in the middle of the back, on top of the cloak
    patch(lambda c: c.y > .05 and abs(c.x) < .12 and 1.52 < c.z < 1.68, lambda c: Vector((c.x * 1.15, c.y + .012, c.z - .12)))
else:          # the veil's opening at the back: strips of the veil beside it, turned about the veil's axis and a little inside
    veil = np.array([v.co for v in me.vertices if v.co.z < 1.70]); axis = float((veil[:, 1].min() + veil[:, 1].max()) / 2)
    print("HEAD veil", veil.min(0).round(3), veil.max(0).round(3), "axis y", round(axis, 3))
    def turned(deg, r):
        c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
        return lambda v: Vector((r * (v.x * c - (v.y - axis) * s), axis + r * (v.x * s + (v.y - axis) * c), v.z))
    patch(lambda c: c.y > axis and .055 < c.x < .20 and c.z < 1.745, turned(32, .97))
    patch(lambda c: c.y > axis and -.20 < c.x < -.055 and c.z < 1.745, turned(-32, .94))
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
EZ = 1.698
parts = [] if WOLF else [part((0, .012, 1.725), (.092, .100, .150), black), part((0, .045, 1.555), (.088, .092, .130), black), part((0, .040, 1.490), (.112, .108, .075), black)] + [part((x * .036, -.084, EZ), (.017, .010, .0075), eye, 20, 10) for x in (1, -1)]
mat = bpy.data.materials.new("game_material_0"); bpy.ops.object.select_all(action="DESELECT")
for o in [hood] + parts:
    o.data.materials.clear(); o.data.materials.append(mat); o.select_set(True)
    for p in o.data.polygons: p.use_smooth = True
bpy.context.view_layer.objects.active = hood; bpy.ops.object.join(); hood.name = KEY
hood.vertex_groups.clear(); joint = {b.name.split("_")[0]: b.name for b in arm.data.bones}
g = {j: hood.vertex_groups.new(name=joint[j]) for j in ("j015", "j016", "j017", "j040", "j070")}
for v in me.vertices:
    c = v.co; hd = smooth(c.z, 1.54, 1.64); ch = (1 - hd) * (1 - smooth(c.z, 1.42, 1.55)); sh = .45 * ch * smooth(abs(c.x), .12, .28)
    for j, x in (("j017", hd), ("j016", 1 - hd - ch), ("j015", ch - sh), ("j040" if c.x > 0 else "j070", sh)):
        if x > .003: g[j].add([v.index], x, "REPLACE")
hood.parent = arm; hood.modifiers.new("arm", "ARMATURE").object = arm
nat = fur_maps(F, sub, tid, N, N - STRIP, K)


def padded(p):
    a = np.zeros((N, N, 4), dtype=np.float32)
    a[STRIP:] = p
    a[..., 3] = 1
    return a


base, norm, rough = padded(nat[0]), padded(nat[1]), padded(nat[3])
base[:STRIP, :, :3], norm[:STRIP, :, :3], rough[:STRIP, :, :3] = .025, (.5, .5, 1), 1
emis = np.zeros((N, N, 3), dtype=np.float32); yy, xx = np.mgrid[0:STRIP, 96:160]
l = 4.0 * np.clip(1 - np.hypot(xx + .5 - 128, yy + .5 - 32) / 27, 0, 1) ** 1.1
emis[:STRIP, 96:160] = l[..., None] * (np.array([.10, .85, 1.0]) + (np.array([.75, 1, 1]) - np.array([.10, .85, 1])) * np.clip(l / 4, 0, 1)[..., None] ** 2)
P = texel_places(me, N)
inv = lambda q: (q - np.array([0, BACK, LIFT])) / SCALE
if os.path.exists(os.path.join(ME, "glow.py")): exec(open(os.path.join(ME, "glow.py")).read())
np.save(os.path.join(OUT, "emissive_linear.npy"), emis)
for n, a in (("base_color", base), ("normal", norm), ("metallic", np.zeros((N, N, 3), dtype=np.float32)), ("roughness", rough), ("emissive", srgb(emis))): save(a, os.path.join(OUT, n + ".png"))
bpy.ops.object.select_all(action="DESELECT"); hood.select_set(True); arm.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(ME, "glb", KEY + "_rigged.glb"), export_format="GLB", use_selection=True)
p = np.array([v.co for v in me.vertices]); print("HEAD", len(p), p.min(0).round(3), p.max(0).round(3))
textured(mat, OUT, 2); W = os.path.join(ME, "work", KEY + "_%s.png")
CH = os.path.join(ME, "glb", "chest_rigged.glb")
for o in new(CH if os.path.exists(CH) else os.path.join(GEAR, "flameguard", "armour", "game_chest.glb")):
    if o.name.startswith("Ico"): o.hide_render = True
if WOLF:                                                     # a face to judge the opening by
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(0, -.005, 1.715)); f = bpy.context.object; f.scale = (.078, .098, .118)
    k = bpy.data.materials.new("face"); k.use_nodes = True; next(x for x in k.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.42, .24, .15, 1); f.data.materials.append(k)
render([(W % "front", (0, -1, 0)), (W % "tq", (.8, -1, .2)), (W % "side", (1, 0, 0)), (W % "back", (0, 1, .05))], (0, 0, 1.60), 1.15)
