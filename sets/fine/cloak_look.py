"""blender -b --factory-startup --python fine/cloak_look.py -- <out folder> <set>[:<cloak folder ending, _f or _cx>] ...: the set's chest from behind with its cloak hanging on it, as a player sees it -> <out>/<set><ending>.png"""
import bpy, json, os, sys
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(HERE, "..")
def img(p, c): i = bpy.data.images.load(os.path.abspath(p)); i.colorspace_settings.name = "sRGB" if c else "Non-Color"; return i
def material(T, alpha):
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); t = {}
    for f in ("base_color", "normal", "metallic", "roughness"): t[f] = nt.nodes.new("ShaderNodeTexImage"); t[f].image = img(os.path.join(T, f + ".png"), f == "base_color")
    nt.links.new(t["base_color"].outputs[0], b.inputs["Base Color"]); nt.links.new(t["metallic"].outputs[0], b.inputs["Metallic"]); nt.links.new(t["roughness"].outputs[0], b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t["normal"].outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    if alpha: nt.links.new(t["base_color"].outputs[1], b.inputs["Alpha"])
    return m
for a in A[1:]:
    s, end = (a.split(":") + ["_cx"])[:2]; bpy.ops.wm.read_factory_settings(use_empty=True); d = os.path.join(S, s + "_f"); bpy.ops.import_scene.gltf(filepath=os.path.join(d, "glb", "chest_rigged.glb")); mat = material(os.path.join(d, "tex_src", "chest"), True); second = bpy.data.materials.new("s"); second.use_nodes = True; next(x for x in second.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.08, .06, .045, 1)
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        if o.name.startswith("Ico"): o.hide_render = True; continue
        for i, m in enumerate(o.data.materials): o.data.materials[i] = second if m and m.name.startswith("game_material_1") else mat
    k = json.load(open(os.path.join(S, s, "cloak", "cloth.json")))["meshes"][0]; P = np.array([[p["x"], p["y"], p["z"]] for p in k["renderPositions"]]); U = np.array([[p["x"], 1 - p["y"]] for p in k["renderUvs"]]); nc = int((np.abs(U[:, 1] - U[0, 1]) < 1e-3).sum()); nr = len(P) // nc
    back = 1 if P[:, 2].mean() < 0 else -1; V = np.stack([P[:, 0] * back * -1, np.abs(P[:, 2]) + .012, P[:, 1]], 1)      # behind the body, seen from behind u runs from left to right
    if (V[nc - 1, 0] - V[0, 0]) > 0: V[:, 0] *= -1
    Fc = [[r * nc + c, (r + 1) * nc + c, (r + 1) * nc + c + 1, r * nc + c + 1] for r in range(nr - 1) for c in range(nc - 1)]; me = bpy.data.meshes.new("c"); me.from_pydata(V.tolist(), [], Fc); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([U[x] for f in Fc for x in f], np.float32).ravel()); me.materials.append(material(os.path.join(S, s + end, "tex_src", "cloak"), True)); [setattr(p, "use_smooth", True) for p in me.polygons]; ob = bpy.data.objects.new("c", me); bpy.context.collection.objects.link(ob); sb = ob.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 2
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.55, .62, .72, 1); bg.inputs[1].default_value = .75; sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3.6; sun.data.color = (1, .93, .82); sun.data.angle = .03; sun.rotation_euler = Vector((.55, 1, .95)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; v = Vector((.18, 1, .12)).normalized(); at = Vector((0, .1, .98)); cam.data.lens = 60; cam.location = at + v * 3.0; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 860, 1000; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.color_mode = "RGB"; sc.render.film_transparent = False
    try: pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
    except Exception: pass
    sc.render.filepath = os.path.join(os.path.abspath(A[0]), s + end + ".png"); 
    try: bpy.ops.render.render(write_still=True)
    except RuntimeError: sc.cycles.device = 'CPU'; sc.cycles.samples = 24; bpy.ops.render.render(write_still=True)      # the graphics card is full
    print("LOOK", s, end, flush=True)
