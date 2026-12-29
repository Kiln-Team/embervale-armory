"""blender -b --factory-startup --python dunesting_n/draft.py -- <glb> <out.png> <view: ax,ay,az;cx,cy,cz;size> ...: the bare shape, each material a plain colour, the views side by side"""
import bpy, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kinds_n import *  # noqa
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(A[0])); sc = bpy.context.scene
COL = dict(EDGE=(.75, .6, .38), SHELL=(.10, .035, .018), JOINT=(.25, .08, .03), GLOW=(1, .55, .05), BRASS=(.55, .36, .12), HORN=(.06, .045, .04), HIDE=(.16, .08, .05), SASH=(.6, .3, .05), SASH2=(.3, .1, .04), CORD=(.1, .06, .04), ICE=(.35, .65, .85), RIBBON=(.1, .9, .7), SILVER=(.6, .63, .68), BIRCH=(.7, .7, .68), GEM=(.4, .3, .9), LAME=(.18, .06, .025)); M = []
for n in NAMES:
    m = bpy.data.materials.new(n); m.use_nodes = True; q = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (*COL[n], 1); q.inputs["Roughness"].default_value = .38; q.inputs["Metallic"].default_value = float(n in ("BRASS", "SILVER"))
    if n in ("GLOW", "RIBBON"): q.inputs["Emission Color"].default_value = (*COL[n], 1); q.inputs["Emission Strength"].default_value = .7
    M.append(m)
for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Ico")]:
    me = o.data; me.materials.clear(); [me.materials.append(m) for m in M]; uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    for f in me.polygons: c = uv[list(f.loop_indices)].mean(0); f.material_index = min(range(len(NAMES)), key=lambda i: max(KIND[NAMES[i]][0] - c[0], 0, c[0] - KIND[NAMES[i]][2]) + max(KIND[NAMES[i]][1] - c[1], 0, c[1] - KIND[NAMES[i]][3]))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.5, .55, .6, 1); bg.inputs[1].default_value = .7; sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3.5; sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; sc.view_settings.view_transform = "Standard"; R = 800; sc.render.resolution_x = sc.render.resolution_y = R; pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
except Exception: pass
P = []
for i, v in enumerate(A[2:]):
    d, c, s = v.split(";"); d = Vector([float(x) for x in d.split(",")]).normalized(); c = Vector([float(x) for x in c.split(",")]); cam.data.ortho_scale = float(s); cam.location = c + d * 4; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); r = Vector((0, 0, 1)).cross(d).normalized(); sun.rotation_euler = (d + r * -.7 + d.cross(r) * .9).to_track_quat("Z", "Y").to_euler()
    f = os.path.abspath(A[1])[:-4] + "_%d.png" % i; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); a = np.empty(R * R * 4, np.float32); im.pixels.foreach_get(a); P.append(a.reshape(R, R, 4)); os.remove(f)
S = np.concatenate(P, 1); im = bpy.data.images.new("o", S.shape[1], S.shape[0]); im.pixels.foreach_set(S.ravel()); im.filepath_raw = os.path.abspath(A[1]); im.file_format = "PNG"; im.save()
