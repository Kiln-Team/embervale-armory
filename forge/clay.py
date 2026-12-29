"""blender -b <forge_mesh.blend> --python clay.py -- <out png stem> [low|high] [views]: the shape alone, for judging it"""
import bpy, sys, math
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; which = A[1] if len(A) > 1 else "high"; want = A[2].split(",") if len(A) > 2 else ["front", "tq"]
COL = dict(STONE=(.42, .39, .35), MORTAR=(.3, .28, .25), IRON=(.10, .10, .11), SOOT=(.03, .03, .03), COPPER=(.75, .38, .13), STEEL=(.4, .4, .42), WOOD=(.32, .18, .08), BARK=(.18, .11, .06), LEATHER=(.2, .09, .04), RED=(.25, .03, .02), PAINT=(.7, .35, .1), ROPE=(.5, .38, .2), COAL=(.03, .03, .03), ASH=(.3, .3, .3), HOT=(1, .3, .05), WATER=(.02, .04, .05), THREAD=(.6, .45, .25))
sc = bpy.context.scene
for m in bpy.data.materials: m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*COL.get(m.name, (1, 0, 1)), 1); b.inputs["Metallic"].default_value = .9 if m.name in ("IRON", "COPPER", "STEEL") else 0; b.inputs["Roughness"].default_value = .5
for o in sc.objects:
    if o.type == "MESH": o.hide_render = o.name != which
VIEW = {"front": ((0, -1, .22), (0, 0, 1.1), 2.9), "tq": ((.75, -1, .38), (0, 0, 1.05), 2.9), "left": ((-1, -.7, .30), (0, 0, 1.05), 2.9), "back": ((.4, 1, .35), (0, 0, 1.05), 2.9), "anvil": ((.35, -1, .55), (.62, -.40, .62), 1.0), "hood": ((.1, -1, .15), (-.34, 0, 1.6), 1.3), "bellows": ((1, -.5, .45), (.7, .3, .8), 1.4), "mouth": ((-.2, -1, .25), (-.34, -.2, .45), 1.4), "fire": ((-.1, -1, .9), (-.34, .1, .85), 1.1)}
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.55, .62, .75, 1); bg.inputs[1].default_value = .7
s = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.data.energy = 4; s.data.angle = .06; s.data.color = (1, .92, .8); s.rotation_euler = (.85, .15, .75 - 1.5); sc.collection.objects.link(s)
g = bpy.data.meshes.new("g"); g.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new("g", g); gm = bpy.data.materials.new("gm"); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[0].default_value = (.14, .15, .09, 1); g.materials.append(gm); sc.collection.objects.link(go)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; sc.render.resolution_x = sc.render.resolution_y = 1000; sc.view_settings.view_transform = "AgX"
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
for v in want: d, c, size = VIEW[v]; d = Vector(d).normalized(); cam.data.lens = 60; cam.location = Vector(c) + d * size * 60 / 36 * 1.02; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = A[0] + "_" + v + ".png"; bpy.ops.render.render(write_still=True)
