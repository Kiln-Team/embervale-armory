"""blender -b --factory-startup --python fine/look.py -- <out stem> <piece> <set folder> [set folder ...]: the same piece of several folders, front, three-quarter, near and back, on a body, in the same light"""
import bpy, os, sys
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; stem, piece, dirs = os.path.abspath(A[0]), A[1], A[2:]; HERE = os.path.dirname(os.path.abspath(__file__))
V = {"chest": [("front", (0, -1, .10), (0, 0, 1.08), 1.40), ("tq", (.75, -1, .20), (0, 0, 1.08), 1.40), ("near", (.35, -1, .12), (.06, -.05, 1.30), .55), ("back", (-.35, 1, .15), (0, 0, 1.08), 1.40)]}
O = V["chest"]; O = {"hands": [("front", (0, -1, .15), (-.46, .08, 1.06), .62), ("tq", (-.9, -1, .35), (-.46, .08, 1.06), .62), ("near", (-1, -.3, .25), (-.47, .08, 1.10), .34), ("back", (.2, 1, .3), (-.46, .08, 1.06), .62)], "feet": [("front", (0, -1, .15), (0, 0, .27), .80), ("tq", (-.9, -1, .35), (0, 0, .27), .80), ("near", (-.5, -1, .25), (-.15, -.05, .32), .42), ("back", (.4, 1, .3), (0, 0, .27), .80)],
     "legs": [("front", (0, -1, .05), (0, .03, .62), 1.1), ("tq", (-.8, -1, .15), (0, .03, .62), 1.1), ("near", (-.4, -1, .10), (-.12, 0, .62), .45), ("back", (.4, 1, .1), (0, .03, .62), 1.1)]}.get(piece, O if piece == "chest" else [("front", (0, -1, .05), (0, 0, 1.78), .8), ("tq", (.75, -1, .15), (0, 0, 1.78), .8), ("near", (.4, -1, .05), (0, 0, 1.74), .40), ("back", (.3, 1, .15), (0, 0, 1.78), .8)])
import json
if os.environ.get("VIEWS"): O = json.loads(os.environ["VIEWS"])
for n, d in enumerate(dirs):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=next(f for f in (os.path.join(d, "glb", piece + x) for x in ("_rigged.glb", ".glb")) if os.path.exists(f))); mat = bpy.data.materials.new("m"); mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); T = os.path.join(d, "tex_src", piece)
    def tex(f, c): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(os.path.join(T, f))); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; return t.outputs["Color"]
    bc_ = tex("base_color.png", 1); nt.links.new(bc_, bs.inputs["Base Color"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("normal.png", 0), nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"]); nt.links.new(tex("metallic.png", 0), bs.inputs["Metallic"]); nt.links.new(tex("roughness.png", 0), bs.inputs["Roughness"])
    e = np.load(os.path.join(T, "emissive_linear.npy")); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); t = nt.nodes.new("ShaderNodeTexImage"); t.image = g; nt.links.new(t.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1
    second = bpy.data.materials.new("s"); second.use_nodes = True; next(x for x in second.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.08, .06, .045, 1)
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        if o.name.startswith("Ico"): o.hide_render = True; continue
        for i, m in enumerate(o.data.materials): o.data.materials[i] = second if m and m.name.startswith("game_material_1") else mat
    f = os.path.join(d, "work", piece + "_soft.npz")
    if os.path.exists(f):
        z = np.load(f)
        for i in range(int(z["count"])):
            P, U = z["P%d" % i], z["U%d" % i].reshape(-1, 2); a, b = P.shape[:2]; F = [[r * b + c, r * b + c + 1, (r + 1) * b + c + 1, (r + 1) * b + c] for r in range(a - 1) for c in range(b - 1)]; me = bpy.data.meshes.new("s"); me.from_pydata(P.reshape(-1, 3).tolist(), [], F); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([U[x] for k in F for x in k], np.float32).ravel()); me.materials.append(mat); [setattr(p, "use_smooth", True) for p in me.polygons]; bpy.context.collection.objects.link(bpy.data.objects.new("s", me))
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; wn = w.node_tree; bg = next(x for x in wn.nodes if x.type == "BACKGROUND"); a1, a2, a3 = wn.nodes.new("ShaderNodeTexCoord"), wn.nodes.new("ShaderNodeSeparateXYZ"), wn.nodes.new("ShaderNodeValToRGB"); wn.links.new(a1.outputs["Generated"], a2.inputs[0]); wn.links.new(a2.outputs[2], a3.inputs[0]); wn.links.new(a3.outputs[0], bg.inputs[0])
    a3.color_ramp.elements[0].color, a3.color_ramp.elements[1].color = (.12, .13, .10, 1), (.95, 1, 1.1, 1); a3.color_ramp.elements[0].position, a3.color_ramp.elements[1].position = .35, .75; bg.inputs[1].default_value = .8; sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3; sun.rotation_euler = (.8, .2, -.6); sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.render.resolution_x = sc.render.resolution_y = 800; sc.view_settings.view_transform = "Standard"
    pr = bpy.context.preferences.addons["cycles"].preferences
    try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
    except Exception: pass
    if piece not in ("chest", "hands", "feet", "legs", "helm", "hood", "hat", "pelt"):       # a weapon: framed by its own size, its head seen near
        q = np.array([o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == "MESH" and not o.hide_render for c in o.bound_box]); lo, hi = q.min(0), q.max(0); c = (lo + hi) / 2; L = float((hi - lo).max()); ax = int((hi - lo).argmax()); far = c.copy(); far[ax] = hi[ax] - L * .20 if abs(hi[ax]) > abs(lo[ax]) else lo[ax] + L * .20
        thin = int((hi - lo).argmin()); side = np.eye(3)[thin]; oth = np.eye(3)[3 - thin - ax] if thin != ax else np.eye(3)[(ax + 1) % 3]; O = [("front", side, c, L * 1.08), ("tq", side + oth * .8 + np.eye(3)[ax] * .2, c, L * 1.08), ("near", side + oth * .35, far, L * .45), ("back", -side + oth * .3, c, L * 1.08)]; STILL_ = True
    else: STILL_ = False
    for k, v, at, s in O:
        v = Vector(v).normalized()
        if STILL_: r_ = Vector((0, 0, 1)).cross(v); r_ = (r_ if r_.length > .1 else Vector((1, 0, 0))).normalized(); sun.rotation_euler = (v + r_ * -.7 + v.cross(r_) * .9).to_track_quat("Z", "Y").to_euler()          # over the viewer's left shoulder
        cam.data.ortho_scale = s; cam.location = Vector(at) + v * 4; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = "%s_%d_%s.png" % (stem, n, k); bpy.ops.render.render(write_still=True)
