"""Blender (headless): Meshy's Noon Lion helm made ready for the game: set on the head, bound to head, neck and chest,
a near-black shell inside (the wearer's head is hidden), two glowing eyes behind the slits, a glowing sun medallion.

  blender --background --factory-startup --python make_helm.py -- <texture sub folder> <texture task id>

Blender frame as the game head's glb: the wearer faces -Y, up is +Z, metres.
Writes glb/helm_rigged.glb, tex_src/helm/{base_color,normal,emissive}.png, emissive_linear.npy, work/helm_*.png."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
GEAR = os.path.normpath(os.path.join(HERE, "..", ".."))
sub, tid = sys.argv[sys.argv.index("--") + 1:][:2]
SRC = os.path.join(GEAR, "sets", "meshy_text", "NL_H_noon_lion_helm", sub, tid)
OUT = os.path.join(HERE, "tex_src", "helm")
os.makedirs(OUT, exist_ok=True)
SCALE, LIFT, BACK = 0.36, 1.731, 0.0      # skull 0.255 m wide, the slits at the game head's eyes (z 1.749)
SIZE, STRIP = 2048, 64                    # the picture's lowest rows: patches of our own (black, eye)
EYE = (0.062, -0.100, 1.747)
MEDAL_TOP = 1.90

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(GEAR, "flameguard", "armour", "game_head.glb"))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
arm.data.pose_position = "REST"
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    bpy.data.objects.remove(o, do_unlink=True)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC + ".glb")
helm = next(o for o in bpy.data.objects if o not in before and o.type == "MESH")
w = helm.matrix_world.copy()
helm.parent = None
helm.matrix_world = w
bpy.ops.object.select_all(action="DESELECT")
helm.select_set(True)
bpy.context.view_layer.objects.active = helm
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = helm.data
for v in me.vertices:
    v.co = v.co * SCALE + Vector((0, BACK, LIFT))
me.materials.clear()
uv = me.uv_layers[0]
uv.name = "UVMap"
n = len(uv.data)
co = np.empty(n * 2, dtype=np.float32)
uv.data.foreach_get("uv", co)
co = co.reshape(-1, 2)
print("HELM uv range", co.min(0), co.max(0))
k = STRIP / SIZE
co[:, 1] = k + np.clip(co[:, 1], 0, 1) * (1 - k)
uv.data.foreach_set("uv", co.ravel())


def part(name, centre, radii, uvs, segs=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    u = o.data.uv_layers[0]
    u.name = "UVMap"
    for lp in o.data.loops:
        u.data[lp.index].uv = uvs(o.data.vertices[lp.vertex_index].co)
    for v in o.data.vertices:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2])) + Vector(centre)
    return o


half = STRIP / SIZE / 2
black = lambda c: (32 / SIZE + c.x * 4 / SIZE, half + c.z * 4 / SIZE)
eye = lambda c: (128 / SIZE + c.x * 26 / SIZE, half + c.z * 26 / SIZE)
parts = [part("inner", (0, 0.0, 1.735), (0.098, 0.105, 0.150), black)]
for s in (1, -1):
    parts.append(part("eye%+d" % s, (s * EYE[0], EYE[1], EYE[2]), (0.030, 0.012, 0.013), eye, 24, 12))
mat = bpy.data.materials.new("game_material_0")
bpy.ops.object.select_all(action="DESELECT")
for o in [helm] + parts:
    o.data.materials.clear()
    o.data.materials.append(mat)
    o.select_set(True)
bpy.context.view_layer.objects.active = helm
bpy.ops.object.join()
helm.name = "helm"

# ---- weights: the helm on the head joint, the neck plates over neck and chest
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(max((x - a) / (b - a), 0), 1))
helm.vertex_groups.clear()
joint = {b.name.split("_")[0]: b.name for b in arm.data.bones}
g = {j: helm.vertex_groups.new(name=joint[j]) for j in ("j015", "j016", "j017")}
for v in me.vertices:
    z = v.co.z
    front = min(max((-0.08 - v.co.y) / 0.04, 0), 1)          # the visor's chin stays with the head
    head = max(smooth(z, 1.555, 1.625), front * smooth(z, 1.50, 1.55))
    chest = (1 - head) * (1 - smooth(z, 1.42, 1.53))
    for j, x in (("j017", head), ("j016", 1 - head - chest), ("j015", chest)):
        if x > 0.002:
            g[j].add([v.index], x, "REPLACE")
helm.parent = arm
helm.modifiers.new("arm", "ARMATURE").object = arm


# ---- pictures
def load(path, colour):
    img = bpy.data.images.load(path)
    if not colour:
        img.colorspace_settings.name = "Non-Color"
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    if colour:
        img.colorspace_settings.name = "Non-Color"          # keep the file's sRGB numbers
    img.pixels.foreach_get(px)
    return px.reshape(img.size[1], img.size[0], 4)


def squeeze(px):
    """the picture into the rows above the strip"""
    h, wid = px.shape[:2]
    ys = np.clip(((np.arange(SIZE - STRIP) + 0.5) / (SIZE - STRIP) * h).astype(int), 0, h - 1)
    xs = np.clip(((np.arange(SIZE) + 0.5) / SIZE * wid).astype(int), 0, wid - 1)
    out = np.zeros((SIZE, SIZE, 4), dtype=np.float32)
    out[STRIP:] = px[ys][:, xs]
    out[..., 3] = 1
    return out


def save(px, path):
    img = bpy.data.images.new(os.path.basename(path), SIZE, SIZE, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    return img


base = squeeze(load(SRC + "_tex0_base_color.png", True))
norm = squeeze(load(SRC + "_tex0_normal.png", False))
metal = squeeze(load(SRC + "_tex0_metallic.png", False))
rough = squeeze(load(SRC + "_tex0_roughness.png", False))
# ---- metal in the game's own way: its gold trim is a pale (1.0, 0.82, 0.59), its steel a mid grey; sRGB numbers
rgb = base[..., :3]
mx, mn = rgb.max(-1), rgb.min(-1)
sat = (mx - mn) / np.maximum(mx, 1e-3)
isgold = np.clip((sat - 0.35) / 0.25, 0, 1) * (rgb[..., 0] > rgb[..., 2])
lit = np.arange(SIZE)[:, None] >= STRIP
g_med = float(np.median(mx[(isgold > 0.9) & lit]))
s_med = float(np.median(mx[(isgold < 0.1) & lit & (mx > 0.08)]))
print("HELM gold share %.2f median %.2f, steel median %.2f" % (float((isgold > .5).mean()), g_med, s_med))
stops = np.array([0.0, 0.55, 1.0, 1.35])
gold3 = np.array([(0.16, 0.09, 0.03), (0.52, 0.33, 0.13), (0.86, 0.63, 0.31), (1.0, 0.86, 0.60)])
rel = mx / g_med
goldc = np.stack([np.interp(rel, stops, gold3[:, i]) for i in range(3)], -1)
steel = np.clip(rgb * (0.50 / s_med), 0, 0.92)
base[..., :3] = goldc * isgold[..., None] + steel * (1 - isgold[..., None])
rough[..., :3] = np.clip(np.where(isgold[..., None] > .5, 0.36 + 0.30 * np.clip(1 - rel, 0, 1)[..., None], rough[..., :3] * 0.6 + 0.20), 0.25, 0.9)
metal[..., :3] = np.maximum(metal[..., :3], isgold[..., None])
metal[:STRIP, :, :3], rough[:STRIP, :, :3] = 0, 1
save(metal, os.path.join(OUT, "metallic.png"))
save(rough, os.path.join(OUT, "roughness.png"))
base[:STRIP, :, :3] = 0.035
norm[:STRIP, :, :3] = (0.5, 0.5, 1.0)

# where every texel lies on the model
pos = np.full((SIZE, SIZE, 3), np.nan, dtype=np.float32)
me.calc_loop_triangles()
uvs = me.uv_layers[0].data
for t in me.loop_triangles:
    if t.vertices[0] >= len(me.vertices):
        continue
    q = np.array([uvs[i].uv for i in t.loops]) * SIZE
    x0, y0 = np.floor(q.min(0)).astype(int)
    x1, y1 = np.ceil(q.max(0)).astype(int)
    if x1 - x0 > 800 or y1 <= STRIP:
        continue
    x, y = np.meshgrid(np.arange(max(x0, 0), min(x1 + 1, SIZE)), np.arange(max(y0, 0), min(y1 + 1, SIZE)))
    d = (q[1][1] - q[2][1]) * (q[0][0] - q[2][0]) + (q[2][0] - q[1][0]) * (q[0][1] - q[2][1])
    if abs(d) < 1e-9:
        continue
    a = ((q[1][1] - q[2][1]) * (x + .5 - q[2][0]) + (q[2][0] - q[1][0]) * (y + .5 - q[2][1])) / d
    b = ((q[2][1] - q[0][1]) * (x + .5 - q[2][0]) + (q[0][0] - q[2][0]) * (y + .5 - q[2][1])) / d
    c = 1 - a - b
    ok = (a > -.02) & (b > -.02) & (c > -.02)
    p = np.array([me.vertices[i].co for i in t.vertices])
    pos[y[ok], x[ok]] = a[ok, None] * p[0] + b[ok, None] * p[1] + c[ok, None] * p[2]
have = ~np.isnan(pos[..., 0])
P = np.where(have[..., None], pos, -9)
emis = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
gold = np.array([(1.0, 0.25, 0.01), (1.0, 0.45, 0.03), (1.0, 0.80, 0.35)])


def light(level, peak):
    t = np.clip(level / peak, 0, 1)[..., None]
    c = np.where(t < .5, gold[0] + (gold[1] - gold[0]) * t * 2, gold[1] + (gold[2] - gold[1]) * (t * 2 - 1))
    return level[..., None] * c


# the medallion: a disc on the brow, found by its place (centre from the picture of the bare mesh)
lum = base[..., :3].mean(-1)
MED = np.array([0.0, 1.853]); RAD = 0.030
r = np.hypot(P[..., 0] - MED[0], P[..., 2] - MED[1]) / RAD
on = have & (P[..., 1] < -0.02) & (r < 1.15)
core = np.clip(1 - r / 0.42, 0, 1) ** 0.6
rays = np.clip(1.1 - r, 0, 1) * (0.35 + 0.65 * (lum > np.median(lum[on]) if on.any() else 0))
lvl = np.where(on, np.maximum(3.6 * core, 1.7 * rays), 0)
emis += light(lvl.astype(np.float32), 3.6)
# the eyes: a hot middle, a soft rim
yy, xx = np.mgrid[0:STRIP, 96:160]
d = np.hypot(xx + .5 - 128, yy + .5 - 32) / 27
emis[:STRIP, 96:160] = light((4.0 * np.clip(1 - d, 0, 1) ** 1.1).astype(np.float32), 4.0)
np.save(os.path.join(OUT, "emissive_linear.npy"), emis)
save(base, os.path.join(OUT, "base_color.png"))
save(norm, os.path.join(OUT, "normal.png"))
srgb = np.ones((SIZE, SIZE, 4), dtype=np.float32)
e = np.clip(emis, 0, 1)
srgb[..., :3] = np.where(e <= .0031308, e * 12.92, 1.055 * e ** (1 / 2.4) - .055)
save(srgb, os.path.join(OUT, "emissive.png"))
bpy.ops.object.select_all(action="DESELECT")
helm.select_set(True)
arm.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", "helm_rigged.glb"), export_format="GLB", use_selection=True)
pts = np.array([v.co for v in me.vertices])
print("HELM", json.dumps({"vertices": len(pts), "triangles": len(me.loop_triangles), "box": [pts.min(0).round(3).tolist(), pts.max(0).round(3).tolist()],
                          "medallion_texels": int(on.sum()), "unweighted": sum(1 for v in me.vertices if not v.groups)}))

# ---- pictures of it, day and dark
nt = mat.node_tree if mat.use_nodes else (setattr(mat, "use_nodes", True) or mat.node_tree)
bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
def tex(name, colour):
    x = nt.nodes.new("ShaderNodeTexImage")
    x.image = bpy.data.images.load(os.path.join(OUT, name))
    x.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return x
nt.links.new(tex("base_color.png", True).outputs["Color"], bsdf.inputs["Base Color"])
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(tex("normal.png", False).outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
nt.links.new(tex("emissive.png", True).outputs["Color"], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value = 3
nt.links.new(tex("metallic.png", False).outputs["Color"], bsdf.inputs["Metallic"])
nt.links.new(tex("roughness.png", False).outputs["Color"], bsdf.inputs["Roughness"])
sc = bpy.context.scene
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
# a sky bright above and dark below, so metal has something to mirror
wn = world.node_tree
co_, sep, rmp = wn.nodes.new("ShaderNodeTexCoord"), wn.nodes.new("ShaderNodeSeparateXYZ"), wn.nodes.new("ShaderNodeValToRGB")
wn.links.new(co_.outputs["Generated"], sep.inputs[0])
wn.links.new(sep.outputs[2], rmp.inputs[0])
rmp.color_ramp.elements[0].color, rmp.color_ramp.elements[1].color = (0.12, 0.13, 0.10, 1), (0.95, 1, 1.1, 1)
rmp.color_ramp.elements[0].position, rmp.color_ramp.elements[1].position = 0.35, 0.75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.rotation_euler = (0.8, 0.2, -0.6)
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type, cam.data.ortho_scale = "ORTHO", 0.74
sc.render.resolution_x = sc.render.resolution_y = 600
sc.cycles.samples = 16
sc.render.engine = "CYCLES"
sc.view_settings.view_transform = "Standard"
for name, d in (("front", (0, -1, 0)), ("tq", (0.7, -1, 0.15)), ("side", (1, 0, 0)), ("back", (-0.3, 1, 0.1)), ("low", (0.25, -1, -0.5))):
    d = Vector(d).normalized()
    cam.location = Vector((0, 0, 1.73)) + d * 4
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    for mode, sky, power in (("day", 0.9, 2.5), ("dark", 0.02, 0.0)):
        if mode == "dark" and name in ("side", "back"):
            continue
        for lk in list(bg.inputs[0].links):
            wn.links.remove(lk)
        bg.inputs[0].default_value = (sky, sky, sky, 1)
        if mode == "day":
            wn.links.new(rmp.outputs[0], bg.inputs[0])
        sun.data.energy = power
        sc.render.filepath = os.path.join(HERE, "work", "helm_%s_%s.png" % (name, mode))
        bpy.ops.render.render(write_still=True)
