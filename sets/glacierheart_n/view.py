"""bl.sh -b --factory-startup --python glacierheart_n/view.py -- <set> <head folder> <head piece> <chest folder> <out stem> [view,view,... [size]]: a chest on the figure with the rest of its set, the cloak too"""
import bpy, os, sys
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; s, hf, hp, cf, stem = A[:5]; S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); ALONE = os.environ.get("ALONE")
V = {"front": ((0, -1, .08), (0, 0, 1.42), 1.35), "tq": ((.8, -1, .22), (.05, 0, 1.42), 1.35), "side": ((-1, -.08, .10), (0, .05, 1.40), 1.30), "back": ((-.45, 1, .25), (0, 0, 1.42), 1.35), "near": ((.42, -1, .16), (.33, 0, 1.56), .62), "nearb": ((.9, .7, .3), (.33, .05, 1.56), .62), "chest": ((.18, -1, .10), (0, -.1, 1.30), .62), "far": ((.35, -1, .10), (0, 0, 1.0), 2.2), "nearr": ((-.55, -1, .12), (-.36, 0, 1.52), .55), "arm": ((1, -.35, .35), (.52, .09, 1.12), .52), "hand": ((1, -.15, .30), (.59, .09, 1.02), .20), "collar": ((.10, -1, .05), (0, -.05, 1.42), .50), "sideo": ((1, -.12, .10), (.3, .05, 1.52), .60)}
want = (A[5] if len(A) > 5 else "front,tq,near,back").split(","); px = int(A[6]) if len(A) > 6 else 1000
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(d, light=1.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    def tex(f, c): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(os.path.join(d, f)), check_existing=False); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; return t
    b = tex("base_color.png", 1); nt.links.new(b.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(b.outputs["Alpha"], bs.inputs["Alpha"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("normal.png", 0).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"]); nt.links.new(tex("metallic.png", 0).outputs[0], bs.inputs["Metallic"]); nt.links.new(tex("roughness.png", 0).outputs[0], bs.inputs["Roughness"])
    f = os.path.join(d, "emissive_linear.npy")
    if os.path.exists(f): e = np.load(f); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); g.update(); g.pack(); t = nt.nodes.new("ShaderNodeTexImage"); t.image = g; nt.links.new(t.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = light
    return m
def sheet(P, U, m): a, b = P.shape[:2]; F = [[r * b + c, r * b + c + 1, (r + 1) * b + c + 1, (r + 1) * b + c] for r in range(a - 1) for c in range(b - 1)]; me = bpy.data.meshes.new("s"); me.from_pydata(P.reshape(-1, 3).tolist(), [], F); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([U.reshape(-1, 2)[x] for k in F for x in k], np.float32).ravel()); me.materials.append(m); [setattr(p, "use_smooth", True) for p in me.polygons]; bpy.context.collection.objects.link(bpy.data.objects.new("s", me))
for d, p in [(cf, "chest")] + ([] if ALONE else [(hf, hp)] + [(os.environ.get("HANDS", s + "_f"), "hands")] + [(s + "_f", x) for x in ("legs", "feet")]):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(S, d, "glb", p + "_rigged.glb")); m = mat(os.path.join(S, d, "tex_src", p)); sk = bpy.data.materials.new("skin"); sk.use_nodes = True
    for o in set(bpy.data.objects) - old:
        if o.type == "ARMATURE": o.data.pose_position = "REST"
        if o.type == "MESH":
            if o.name.startswith("Ico"): o.hide_render = True; continue
            for i, q in enumerate(o.data.materials): o.data.materials[i] = sk if q and q.name.startswith("game_material_1") else m
    f = os.path.join(S, d, "work", "chest_soft.npz")
    if p == "chest" and os.path.exists(f): z = np.load(f); [sheet(z["P%d" % i], z["U%d" % i], m) for i in range(int(z["count"]))]
f = os.path.join(S, s, "work", "cloak_mesh.npz")
if os.path.exists(f) and not ALONE:
    z = np.load(f); me = bpy.data.meshes.new("cloak"); me.from_pydata([(-p[0], -p[2], p[1]) for p in z["pos"].tolist()], [], z["tri"].tolist()); u = me.uv_layers.new(name="UVMap")
    for l in me.loops: q = z["uv"][l.vertex_index]; u.data[l.index].uv = (q[0], 1 - q[1])
    me.materials.append(mat(os.path.join(S, s + "_f", "tex_src", "cloak"))); bpy.context.collection.objects.link(bpy.data.objects.new("cloak", me))
sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; wn = w.node_tree; bg = next(x for x in wn.nodes if x.type == "BACKGROUND"); a1, a2, a3 = wn.nodes.new("ShaderNodeTexCoord"), wn.nodes.new("ShaderNodeSeparateXYZ"), wn.nodes.new("ShaderNodeValToRGB"); wn.links.new(a1.outputs["Generated"], a2.inputs[0]); wn.links.new(a2.outputs[2], a3.inputs[0]); wn.links.new(a3.outputs[0], bg.inputs[0])
a3.color_ramp.elements[0].color, a3.color_ramp.elements[1].color = (.30, .30, .30, 1), (.55, .75, 1.1, 1); a3.color_ramp.elements[0].position, a3.color_ramp.elements[1].position = .30, .70; bg.inputs[1].default_value = .9; sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3.2; sun.data.angle = .03; sun.rotation_euler = (.85, .15, -.75); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; sc.render.resolution_x = sc.render.resolution_y = px; sc.view_settings.view_transform = "Standard"
pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
except Exception: pass
for k in want: v, at, sz = V[k]; v = Vector(v).normalized(); cam.data.ortho_scale = sz; cam.location = Vector(at) + v * 4; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = "%s_%s.png" % (stem, k); bpy.ops.render.render(write_still=True)
print("VIEW ok")
