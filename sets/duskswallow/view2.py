"""blender --python duskswallow/view2.py -- <out folder> <folder of a finished set, "a" or "a=b" ...> <view ...>: the set worn, from the art review's places (tools/artreview/reference.py: tq near back far) or close (breast helm thigh arm shin side), in a light like the platform's at noon:
sun from the left front, blue sky above, pale stones below. Folders: name=path; pictures <name>_<view>.png. Standing, arms a little down. Works for any set with glb/, tex_src/, work/chest_soft.npz; CLOAK=<cloak_mesh.npz> hangs the cloak item behind, with tex_src/cloak."""
import math, os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
sys.path.append(os.path.join(ME, "..", "pose"))
from kit3 import *  # noqa
import gamelight
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; SETS = [a.split("=", 1) for a in A[1:] if "=" in a]; WANT = [a for a in A[1:] if "=" not in a]; os.makedirs(OUT, exist_ok=True); DARK = os.environ.get("DARK"); LEVEL = os.environ.get("LEVEL")


def dress(mat, d, tex):
    mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); L = nt.links.new
    for f, c, s in (("base_color", 1, "Base Color"), ("metallic", 0, "Metallic"), ("roughness", 0, "Roughness"), ("normal", 0, None), ("emissive", 1, "Emission Color")):
        q = os.path.join(d, f + ".png")
        if not os.path.exists(q): continue
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(q); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"
        if f == "base_color" and tex == "chest": m_ = nt.nodes.new("ShaderNodeMath"); m_.operation = "GREATER_THAN"; m_.inputs[1].default_value = .5; L(t.outputs[1], m_.inputs[0]); L(m_.outputs[0], bs.inputs["Alpha"])
        if s: L(t.outputs[0], bs.inputs[s])
        else: n = nt.nodes.new("ShaderNodeNormalMap"); L(t.outputs[0], n.inputs["Color"]); L(n.outputs[0], bs.inputs["Normal"])
        if s == "Emission Color": bs.inputs["Emission Strength"].default_value = 1.6


bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.world = bpy.data.worlds.new("w"); Y, X = (0, 1, 0), (1, 0, 0); FIG = []
POSE = [("j040", [(Y, 26)]), ("j042", [(X, -14)]), ("j070", [(Y, -26)]), ("j072", [(X, -14)])] + [("j%03d" % j, [(Y, -g if j > 70 else g)]) for b in (75, 45) for k, g in ((4, 42), (5, 48), (6, 30)) for j in (b + k, b + k + 4, b + k + 8, b + k + 12)]
for nm, D in SETS:
    F = []; FIG.append(F); d = D
    for k in ("helm", "chest", "hands", "legs", "feet"):
        mat = bpy.data.materials.new(k); dress(mat, os.path.join(D, "tex_src", k), k); N_ = new(os.path.join(D, "glb", k + "_rigged.glb")); arm = next(o for o in N_ if o.type == "ARMATURE")
        for o in N_:
            if o.type == "MESH" and o.vertex_groups: o.data.materials.clear(); o.data.materials.append(mat); F.append(o)
            elif o.type == "MESH": bpy.data.objects.remove(o)
        arm.data.pose_position = "POSE"; bpy.context.view_layer.update(); PB = {b.name.split("_")[0]: b for b in arm.pose.bones}; M3 = arm.matrix_world.to_3x3().inverted()
        for j, turns in POSE:
            for ax, g in turns if j in PB else (): b = PB[j]; h = b.head.copy(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, (M3 @ Vector(ax)).normalized()) @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
        if k == "chest":
            z = np.load(os.path.join(D, "work", "chest_soft.npz"))
            for i in range(int(z["count"])):
                P = z["P%d" % i]; R, C = P.shape[:2]; me = bpy.data.meshes.new("sash"); f = [(a * C + b, a * C + b + 1, (a + 1) * C + b + 1, (a + 1) * C + b) for a in range(R - 1) for b in range(C - 1)]; me.from_pydata(P.reshape(-1, 3).tolist(), [], f); U = z["U%d" % i].reshape(-1, 2); l = me.uv_layers.new(name="UVMap"); [setattr(l.data[e.index], "uv", tuple(U[e.vertex_index])) for e in me.loops]; [setattr(e, "use_smooth", True) for e in me.polygons]; o = bpy.data.objects.new("sash", me); sc.collection.objects.link(o); me.materials.append(mat); F.append(o)
    if os.environ.get("CLOAK"):
        z = np.load(os.environ["CLOAK"]); me = bpy.data.meshes.new("cloak"); me.from_pydata([(-q[0], -q[2], q[1]) for q in z["pos"].tolist()], [], z["tri"].tolist()); [setattr(q, "use_smooth", True) for q in me.polygons]; o = bpy.data.objects.new("cloak", me); sc.collection.objects.link(o); mat = bpy.data.materials.new("cloak"); dress(mat, os.path.join(D, "tex_src", "cloak"), "cloak"); me.materials.append(mat); F.append(o); ul = me.uv_layers.new(name="UVMap"); [setattr(ul.data[l.index], "uv", (z["uv"][l.vertex_index][0], 1 - z["uv"][l.vertex_index][1])) for l in me.loops]
sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SAMPLES", 80)); sc.cycles.transparent_max_bounces = 16; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = os.environ.get("RAW") != "1"; sc.render.threads_mode = "FIXED"; sc.render.threads = 3; pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
except Exception as e: print("VIEW no gpu", e)
sc.view_settings.view_transform = "Raw"; sc.render.image_settings.color_depth = "16"; w = sc.world; w.use_nodes = True; nt = w.node_tree; bg = next(x for x in nt.nodes if x.type == "BACKGROUND"); g_ = nt.nodes.new("ShaderNodeNewGeometry"); s_ = nt.nodes.new("ShaderNodeSeparateXYZ"); r_ = nt.nodes.new("ShaderNodeValToRGB"); m_ = nt.nodes.new("ShaderNodeMath"); m_.operation = "MULTIPLY_ADD"; m_.inputs[1].default_value = m_.inputs[2].default_value = .5; nt.links.new(g_.outputs["Position"], s_.inputs[0]); nt.links.new(s_.outputs[2], m_.inputs[0]); nt.links.new(m_.outputs[0], r_.inputs[0]); nt.links.new(r_.outputs[0], bg.inputs[0]); e = r_.color_ramp.elements
e[0].position, e[0].color = 0, (.42, .36, .28, 1); e[1].position, e[1].color = 1, (.10, .22, .50, 1); q = e.new(.485); q.color = (.36, .31, .24, 1); q = e.new(.515); q.color = (.42, .50, .60, 1); q = e.new(.70); q.color = (.17, .32, .62, 1); bg.inputs[1].default_value = .03 if DARK else .62
l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy = math.pi * (.05 if DARK else 1.25); l.data.color = (.6, .75, 1) if DARK else (1, .95, .86); l.data.angle = .01; sc.collection.objects.link(l); l.rotation_euler = Vector((-.55, .62, -.80)).to_track_quat("-Z", "Y").to_euler(); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
# name: degrees round the body (0 = front), metres away, height of the eye, height looked at, opening in degrees, size
V = dict(tq=(35, 3.7, 1.5, 1.05, 39, 640, 960), near=(12, 1.6, 1.95, 1.55, 39, 640, 960), back=(180, 3.7, 1.5, 1.05, 39, 640, 960), far=(160, 4.5, 2.2, 1.0, 39, 480, 720), front=(0, 4, 1.4, 1.05, 37, 640, 960), breast=(10, 1.5, 1.6, 1.30, 24, 1000, 900), helm=(-18, 1.3, 1.75, 1.72, 22, 900, 900), side=(75, 1.5, 1.6, 1.35, 26, 900, 900), thigh=(-15, 1.6, 1.1, .86, 24, 900, 800), shin=(20, 1.5, .7, .33, 26, 900, 900), arm=(-60, 1.4, 1.3, 1.15, 28, 900, 900), m4=(35, 4., 1.5, 1.05, 39, 360, 540), m10=(35, 10., 1.6, 1.05, 39, 360, 540), m20=(35, 20., 1.8, 1.05, 39, 360, 540))
for (nm, D), F in zip(SETS, FIG):
    for F2 in FIG: [setattr(o, "hide_render", F2 is not F) for o in F2]
    for v in WANT:
        a, r, ze, za, op, W, H = V[v]; a = math.radians(a); cam.location = (r * math.sin(a), -r * math.cos(a), ze); at = Vector((0, 0, za)); cam.rotation_euler = (at - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(op) if W >= H else 2 * math.atan(math.tan(math.radians(op) / 2)); cam.data.sensor_fit = "VERTICAL"; cam.data.angle_y = math.radians(op); sc.render.resolution_x, sc.render.resolution_y = W, H; f = os.path.join(OUT, "%s_%s.png" % (nm, v)); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
        i = bpy.data.images.load(f); i.colorspace_settings.name = "Non-Color"; q = np.empty(W * H * 4, np.float32); i.pixels.foreach_get(q); q = q.reshape(-1, 4); q[:, :3] = gamelight.srgb(np.clip(q[:, :3] * 1.15, 0, 1)); o = bpy.data.images.new("o", W, H); o.colorspace_settings.name = "Non-Color"; o.pixels.foreach_set(q.ravel()); o.filepath_raw = f; o.file_format = "PNG"; o.save(); [bpy.data.images.remove(k) for k in (o, i)]; print("VIEW", nm, v, flush=True)
