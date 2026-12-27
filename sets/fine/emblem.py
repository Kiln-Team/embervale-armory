"""blender -b --factory-startup --python fine/emblem.py -- <set folder with glb/ and tex_src/> <piece> <out folder>: a helm straight from the front, as pictures an embroiderer can work from:
emblem_{clay,colour,normal,depth}.png (alpha = the helm)"""
import bpy, os, sys
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; d, piece, out = os.path.abspath(A[0]), A[1], os.path.abspath(A[2]); os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=next(f for f in (os.path.join(d, "glb", piece + x) for x in ("_rigged.glb", ".glb")) if os.path.exists(f))); T = os.path.join(d, "tex_src", piece); sc = bpy.context.scene
M = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Ico")]; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.type == "MESH" and o not in M]
if os.environ.get("TILT"):                                          # TILT=degrees: seen from higher up (a head that looks straight ahead); what is under LOW goes first
    import bmesh; from mathutils import Matrix
    for o in M:
        mw = o.matrix_world.copy(); o.parent = None; [o.modifiers.remove(x) for x in list(o.modifiers)]; o.data.transform(mw); o.matrix_world = Matrix(); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < float(os.environ.get("LOW", 1.56))], context="VERTS"); b.to_mesh(o.data); b.free(); o.data.transform(Matrix.Rotation(np.radians(float(os.environ["TILT"])), 4, "X"))
    bpy.context.view_layer.update(); os.environ["LOW"] = "-9"
P = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in M]); lo, hi = P.min(0), P.max(0); lo[2] = max(lo[2], float(os.environ.get("LOW", 1.56))); c = (lo + hi) / 2; size = max(hi[0] - lo[0], hi[2] - lo[2]) * 1.04
def material(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(x) for x in list(nt.nodes)]; o = nt.nodes.new("ShaderNodeOutputMaterial"); N = nt.nodes.new
    if kind == "clay":
        b = N("ShaderNodeBsdfDiffuse"); b.inputs[0].default_value = (.7, .7, .7, 1); n = N("ShaderNodeNormalMap"); n.inputs[0].default_value = .7; t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(T, "normal.png")); t.image.colorspace_settings.name = "Non-Color"; nt.links.new(t.outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"]); nt.links.new(b.outputs[0], o.inputs[0]); return m
    e = N("ShaderNodeEmission"); nt.links.new(e.outputs[0], o.inputs[0])
    if kind == "colour": t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(T, "base_color.png")); nt.links.new(t.outputs[0], e.inputs[0])
    if kind == "colour" and os.path.exists(os.path.join(T, "emissive_linear.npy")):      # what glows, over its own colour
        E = np.load(os.path.join(T, "emissive_linear.npy")).astype(np.float32); g = bpy.data.images.new("e", E.shape[1], E.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(E.shape[:2] + (4,), np.float32); q[..., :3] = np.clip(E, 0, 1.5) * .7; g.pixels.foreach_set(q.ravel()); t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = g; ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; nt.links.new(t.outputs[0], ad.inputs[0]); nt.links.new(t2.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], e.inputs[0])
    if kind == "normal": g = N("ShaderNodeNewGeometry"); a = N("ShaderNodeVectorMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); nt.links.new(g.outputs["Normal"], a.inputs[0]); nt.links.new(a.outputs[0], e.inputs[0])
    if kind == "depth": g = N("ShaderNodeNewGeometry"); s = N("ShaderNodeSeparateXYZ"); r = N("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = float(lo[1]), float(hi[1]), 1, 0; nt.links.new(g.outputs["Position"], s.inputs[0]); nt.links.new(s.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], e.inputs[0])
    return m
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; next(x for x in w.node_tree.nodes if x.type == "BACKGROUND").inputs[0].default_value = (.42, .42, .42, 1); sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 2.2; sun.data.angle = .3; sun.rotation_euler = (.75, 0, -.5); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = size; cam.location = (c[0], lo[1] - 2, c[2]); cam.rotation_euler = (np.pi / 2, 0, 0)
sc.render.engine = "CYCLES"; sc.render.resolution_x = sc.render.resolution_y = 1200; sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "16"
pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
except Exception: pass
for k in ("clay", "colour", "normal", "depth"):
    m = material(k); [o.data.materials.clear() for o in M]; [o.data.materials.append(m) for o in M]; [p.__setattr__("material_index", 0) for o in M for p in o.data.polygons]
    sc.view_settings.view_transform = "Standard" if k in ("clay", "colour") else "Raw"; sc.cycles.samples = 64 if k == "clay" else 8; sc.render.filepath = os.path.join(out, "emblem_%s.png" % k); bpy.ops.render.render(write_still=True)
print("EMBLEM", piece, "%.3f m" % size)
