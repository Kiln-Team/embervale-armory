"""blender -b <blend> --python shot.py -- <out png stem> <object> <views> [day|dusk] [px]: the forge with its materials.
Object "high" takes the materials of look.py; any other is shown with the ones it has."""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look
A = os.environ["SHOT"].split() if "SHOT" in os.environ else sys.argv[sys.argv.index("--") + 1:]; which, want, time = A[1], A[2].split(","), A[3] if len(A) > 3 else "day"; px = int(A[4]) if len(A) > 4 else 1000; sc = bpy.context.scene
if which == "high": look.use()
for o in sc.objects:
    if o.type == "MESH": o.hide_render = o.name != which
VIEW = {"front": ((0, -1, .22), (0, 0, 1.12), 2.9), "tq": ((.75, -1, .38), (0, 0, 1.08), 2.9), "left": ((-1, -.7, .30), (0, 0, 1.08), 2.9), "back": ((.4, 1, .35), (0, 0, 1.05), 2.9), "anvil": ((.35, -1, .55), (.62, -.40, .62), 1.0), "hood": ((.1, -1, .15), (-.34, 0, 1.6), 1.3), "bellows": ((1, -.5, .45), (.7, .3, .8), 1.4), "mouth": ((-.2, -1, .25), (-.34, -.2, .45), 1.4), "fire": ((-.1, -1, .62), (-.34, .1, .85), 1.1), "eye": ((.45, -1, .20), (0, 0, .98), 3.0)}
day = time == "day"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.60, .72, .95, 1) if day else (.10, .14, .28, 1); bg.inputs[1].default_value = .75 if day else .30
s = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.data.energy = 4.2 if day else .10; s.data.angle = .02; s.data.color = (1, .90, .76); s.rotation_euler = (.85, .15, -.75); sc.collection.objects.link(s)
f = bpy.data.objects.new("f", bpy.data.lights.new("f", "POINT")); f.data.energy = 3 if day else 9; f.data.color = (1, .42, .12); f.data.shadow_soft_size = .12; f.location = (*look.FIRE[:2], 1.0); sc.collection.objects.link(f)
g = bpy.data.meshes.new("g"); g.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new("g", g); gm = bpy.data.materials.new("gm"); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[0].default_value = (.085, .080, .045, 1); g.materials.append(gm); sc.collection.objects.link(go)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; sc.render.resolution_x = sc.render.resolution_y = px; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .25 if day else .9
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
for v in want: d, c, size = VIEW[v]; d = Vector(d).normalized(); cam.data.lens = 60; cam.location = Vector(c) + d * size * 60 / 36 * 1.02; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = A[0] + "_" + v + ("" if day else "_dusk") + ".png"; bpy.ops.render.render(write_still=True)
