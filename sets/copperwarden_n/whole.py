"""blender -b --factory-startup --python copperwarden_n/whole.py -- <out folder> <set>[:<cloak folder>[:<hat folder>[:<boots and gloves folder>]]] ...: the whole set worn, a stand-in for the head, front, side and back in daylight -> <out>/<set>_<hat folder>_<boots folder>_{front,back,side,head}.png"""
import bpy, json, os, sys
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def material(T, cut):
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); t = {}
    for f in ("base_color", "normal", "metallic", "roughness"): t[f] = nt.nodes.new("ShaderNodeTexImage"); t[f].image = bpy.data.images.load(os.path.abspath(os.path.join(T, f + ".png"))); t[f].image.colorspace_settings.name = "sRGB" if f == "base_color" else "Non-Color"
    [nt.links.new(t[f].outputs[0], b.inputs[k]) for f, k in (("base_color", "Base Color"), ("metallic", "Metallic"), ("roughness", "Roughness"))]; n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t["normal"].outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    if cut: nt.links.new(t["base_color"].outputs[1], b.inputs["Alpha"])
    e = os.path.join(T, "emissive_linear.npy")
    if os.path.exists(e): e = np.load(e); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); i = nt.nodes.new("ShaderNodeTexImage"); i.image = g; nt.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1
    return m
def flat(c): m = bpy.data.materials.new("p"); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .6; return m
def sheet(P, U, F, mat, sub=0):
    me = bpy.data.meshes.new("s"); me.from_pydata(np.asarray(P).tolist(), [], F); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([U[x] for k in F for x in k], np.float32).ravel()); me.materials.append(mat); [setattr(p, "use_smooth", True) for p in me.polygons]; o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o)
    if sub: b = o.modifiers.new("s", "SUBSURF"); b.levels = b.render_levels = sub
for a in A[1:]:
    s, ck, ht, lb = (a.split(":") + ["", "", ""])[:4]; ck, ht, lb = ck or s, ht or s + "_f", lb or s + "_f"; tag = (s, ht + "_" + lb); bpy.ops.wm.read_factory_settings(use_empty=True)
    for k in ("hat", "chest", "hands", "legs", "feet"):
        d = os.path.join(S, ht if k == "hat" else lb if k in ("hands", "feet") else s + "_f"); before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(d, "glb", k + "_rigged.glb")); mat = material(os.path.join(d, "tex_src", k), k in ("chest", "hat"))
        for o in set(bpy.data.objects) - before:
            if o.type == "ARMATURE": o.data.pose_position = "REST"
            if o.type != "MESH": continue
            if o.name.startswith("Ico"): o.hide_render = True; continue
            for i, m in enumerate(o.data.materials): o.data.materials[i] = flat((.09, .065, .045)) if m and m.name.startswith("game_material_1") else mat
        f = os.path.join(d, "work", "chest_soft.npz")
        if k == "chest" and os.path.exists(f):
            z = np.load(f)
            for i in range(int(z["count"])): P, U = z["P%d" % i], z["U%d" % i].reshape(-1, 2); q, b = P.shape[:2]; sheet(P.reshape(-1, 3), U, [[r * b + c, r * b + c + 1, (r + 1) * b + c + 1, (r + 1) * b + c] for r in range(q - 1) for c in range(b - 1)], mat)
    k = json.load(open(os.path.join(S, s, "cloak", "cloth.json")))["meshes"][0]; P = np.array([[-p["x"], -p["z"], p["y"]] for p in k["renderPositions"]]); U = np.array([[p["x"], 1 - p["y"]] for p in k["renderUvs"]]); nc = int((np.abs(U[:, 1] - U[0, 1]) < 1e-3).sum()); nr = len(P) // nc; sheet(P, U, [[r * nc + c, (r + 1) * nc + c, (r + 1) * nc + c + 1, r * nc + c + 1] for r in range(nr - 1) for c in range(nc - 1)], material(os.path.join(S, ck, "tex_src", "cloak"), True), 2)
    skin = flat((.42, .26, .18))
    for c, r in (((0, .012, 1.750), (.096, .125, .120)), ((0, -.040, 1.680), (.072, .074, .080)), ((0, -.118, 1.705), (.012, .016, .020)), ((.100, .040, 1.705), (.010, .018, .032)), ((-.100, .040, 1.705), (.010, .018, .032)), ((0, .045, 1.58), (.064, .064, .12))): bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=c); o = bpy.context.object; o.scale = r; [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.materials.append(skin)
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.50, .60, .74, 1); bg.inputs[1].default_value = .8; sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3.4; sun.data.color = (1, .94, .84); sun.data.angle = .03; sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70; sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.view_settings.view_transform = "Standard"
    try: pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
    except Exception: pass
    for n, v, at, far, res in (("front", (.35, -1, .10), (0, 0, 1.03), 4.9, (620, 1000)), ("back", (-.30, 1, .15), (0, 0, 1.03), 4.9, (620, 1000)), ("side", (-1, .25, .08), (0, 0, 1.03), 4.9, (620, 1000)), ("head", (.45, -1, .10), (0, 0, 1.70), 1.75, (900, 900)), ("nape", (-.25, 1, .15), (0, .05, 1.45), 2.6, (900, 1000))):
        v = Vector(v).normalized(); sun.rotation_euler = (v + v.cross(Vector((0, 0, 1))) * -.6 + Vector((0, 0, .9))).to_track_quat("Z", "Y").to_euler(); cam.location = Vector(at) + v * far; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = os.path.join(os.path.abspath(A[0]), "%s_%s_%s.png" % (*tag, n)); bpy.ops.render.render(write_still=True)
    print("WHOLE", a, flush=True)
