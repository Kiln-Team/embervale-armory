"""blender -b --factory-startup --python fine/weapon_icon.py -- <key ...>  (none: all of fine/icons.json): the bag picture of a finished weapon, sets_v1/icons_f/w_<key>/albedo_mip00.png .. 08:
the framing of tools/models/blender/render_icon.py, but with everything the weapon wears: colour, metal, gloss, normals and glow, and something to mirror"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, sys
import bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.dirname(HERE); J = json.load(open(os.path.join(HERE, "icons.json"))); K = sys.argv[sys.argv.index("--") + 1:] or [k for k in J if J[k][0]]
SRC = open((gear_paths.EMF + "/blender/render_icon.py"), encoding="utf8").read()
def once(a, b):
    global SRC; assert SRC.count(a) == 1, a; SRC = SRC.replace(a, b)
once('meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]', 'meshes = dress([o for o in bpy.context.scene.objects if o.type == "MESH"])')
once('scene.render.film_transparent = True', 'scene.render.film_transparent = True; shine(scene)')
def dress(M):
    out = []
    for o in list(M):
        if o.name.startswith("Ico"): bpy.data.objects.remove(o); continue
        out.append(o)
    m = bpy.data.materials.new("fine"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def tex(f, c): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(T, f)); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; return t.outputs[0]
    nt.links.new(tex("base_color.png", 1), b.inputs["Base Color"]); nt.links.new(tex("metallic.png", 0), b.inputs["Metallic"]); nt.links.new(tex("roughness.png", 0), b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("normal.png", 0), n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    f = os.path.join(T, "emissive_linear.npy")
    if os.path.exists(f):
        E = np.load(f).astype(np.float32); g = bpy.data.images.new("e", E.shape[1], E.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(E.shape[:2] + (4,), np.float32); q[..., :3] = np.clip(E, 0, 1.4); g.pixels.foreach_set(q.ravel()); t = nt.nodes.new("ShaderNodeTexImage"); t.image = g; nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1
    for o in out: o.data.materials.clear(); o.data.materials.append(m); [setattr(p, "material_index", 0) for p in o.data.polygons]
    return out
def shine(sc):                                                       # a bright sky band and a dark ground: metal needs something to mirror
    sc.render.engine = "CYCLES"; sc.cycles.samples = 48; w = sc.world.node_tree; bg = w.nodes["Background"]; c = w.nodes.new("ShaderNodeTexCoord"); s = w.nodes.new("ShaderNodeSeparateXYZ"); r = w.nodes.new("ShaderNodeValToRGB"); w.links.new(c.outputs["Generated"], s.inputs[0]); a = w.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = a.inputs[2].default_value = .5; w.links.new(s.outputs[2], a.inputs[0]); w.links.new(a.outputs[0], r.inputs[0]); w.links.new(r.outputs[0], bg.inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color = .30, (.10, .10, .11, 1); e[1].position, e[1].color = .85, (.55, .57, .62, 1); x = e.new(.60); x.color = (1.1, 1.08, 1.02, 1)
    pr = bpy.context.preferences.addons["cycles"].preferences
    try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
    except Exception: pass
for k in K:
    d, piece, opts = J[k]; T = os.path.join(SETS, d, "tex_src", piece); glb = next(f for f in (os.path.join(SETS, d, "glb", piece + x) for x in ("_rigged.glb", ".glb")) if os.path.exists(f)); out = os.path.join(SETS, "sets_v1", "icons_f", "w_" + k)
    sys.argv = ["x", "--", glb, out] + opts.split(); exec(compile(SRC, "render_icon", "exec"), dict(globals(), __name__="icon")); print("ICON", k)
