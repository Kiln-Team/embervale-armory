"""bl.sh -b --factory-startup --python viper_n/view.py -- <set> <head folder> <head piece> <chest folder> <out stem> [view,view,... [size]]: a chest on the figure with the rest of its set, the cloak too"""
import bpy, os, sys
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; s, hf, hp, cf, stem = A[:5]; S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); ALONE = os.environ.get("ALONE")
V = {"front": ((0, -1, .08), (0, 0, 1.42), 1.35), "tq": ((.8, -1, .22), (.05, 0, 1.42), 1.35), "side": ((-1, -.08, .10), (0, .05, 1.40), 1.30), "back": ((-.45, 1, .25), (0, 0, 1.42), 1.35), "near": ((.42, -1, .16), (.33, 0, 1.56), .62), "nearb": ((.9, .7, .3), (.33, .05, 1.56), .62), "chest": ((.18, -1, .10), (0, -.1, 1.30), .62), "far": ((.35, -1, .10), (0, 0, 1.0), 2.2), "nearr": ((-.55, -1, .12), (-.36, 0, 1.52), .55), "arm": ((1, -.35, .35), (.52, .09, 1.12), .52), "hand": ((1, -.15, .30), (.59, .09, 1.02), .20), "collar": ((.10, -1, .05), (0, -.05, 1.42), .50), "crown": ((.35, -1, .10), (0, -.05, 1.78), .72), "crownb": ((.45, 1, .15), (0, .1, 1.78), .72), "crowns": ((1, -.12, .12), (0, 0, 1.78), .72), "crownn": ((.25, -1, .05), (.03, -.2, 1.76), .36), "wing": ((-.35, 1, .10), (.42, .12, 1.65), .85), "wingf": ((.35, -1, .10), (.42, .12, 1.65), .85), "wingn": ((-.35, 1, .10), (.45, .12, 1.72), .40), "plume": ((.6, -1, .10), (-.12, .05, 1.98), .45), "sh": ((.75, -1, .30), (.27, .05, 1.38), .50), "bust": ((.30, -1, .06), (0, 0, 1.50), .95), "hip": ((-.6, -1, .10), (-.05, 0, .97), .75), "hipb": ((-1, .55, .10), (-.05, 0, .97), .75), "helmf": ((.30, -1, .10), (0, 0, 1.80), .62), "helmb": ((-.6, 1, .25), (0, 0, 1.80), .62), "helms": ((1, -.35, .15), (0, 0, 1.80), .62), "armsf": ((.15, -1, .15), (0, 0, 1.40), 1.75), "armsb": ((-.2, 1, .25), (0, 0, 1.40), 1.75), "elbo": ((.55, -1, .45), (.45, -.05, 1.38), .75), "elbu": ((.45, -1, -.55), (.42, -.05, 1.32), .75), "elbb": ((.7, 1, .25), (.42, 0, 1.38), .75), "elbr": ((-1, .55, .25), (-.42, .02, 1.42), .75), "elbrf": ((-.75, -1, .10), (-.42, .02, 1.42), .75), "card": ((.12, -1, .06), (0, 0, 1.53), 1.22), "sideo": ((1, -.12, .10), (.3, .05, 1.52), .60)}
want = (A[5] if len(A) > 5 else "front,tq,near,back").split(","); px = int(A[6]) if len(A) > 6 else 1000
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(d, light=1.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    def tex(f, c): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(os.path.join(d, f)), check_existing=False); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; return t
    b = tex("base_color.png", 1); nt.links.new(b.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(b.outputs["Alpha"], bs.inputs["Alpha"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("normal.png", 0).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"]); nt.links.new(tex("metallic.png", 0).outputs[0], bs.inputs["Metallic"]); nt.links.new(tex("roughness.png", 0).outputs[0], bs.inputs["Roughness"])
    f = os.path.join(d, "emissive_linear.npy")
    if os.path.exists(f): e = np.load(f); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); g.update(); g.pack(); t = nt.nodes.new("ShaderNodeTexImage"); t.image = g; nt.links.new(t.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = light
    return m
POSE = os.environ.get("POSE")                                      # out: both arms straight out to the sides; bend: out, elbows bent 100 forward; fore: upper arms forward and down, elbows bent 100 up
def pose(o):
    from mathutils import Matrix
    u, el, to = {"out": ((1, -.05, 0), 0, (0, -1, 0)), "bend": ((1, -.15, -.05), 100, (0, -1, .1)), "fore": ((.25, -.75, -.6), 100, (0, -.2, 1)), "up": ((.55, -.25, .8), 60, (-.6, -.3, .8))}[POSE]; o.data.pose_position = "POSE"; B = o.pose.bones; I = o.matrix_world.inverted().to_3x3()
    for sd, a, b, c in ((1, "j040", "j042", "j044"), (-1, "j070", "j072", "j074")):
        def turn(name, q): h = B[name].head.copy(); B[name].matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ B[name].matrix; bpy.context.view_layer.update()
        w = I @ Vector((u[0] * sd, u[1], u[2])); d = B[b].head - B[a].head; turn(a, d.rotation_difference(w)); t = I @ Vector((to[0] * sd, to[1], to[2])); d = (B[c].head - B[b].head).normalized(); up = (B[b].head - B[a].head).normalized(); side = (t - up * t.dot(up)).normalized(); el_ = np.radians(el); w = up * float(np.cos(el_)) + side * float(np.sin(el_)); turn(b, d.rotation_difference(w))
ARMS = set(range(39, 99))
def torso(o):
    """what the build does (kit3/chains.py torso): the sides of the body let go of the arms"""
    nm = {g.index: g.name for g in o.vertex_groups}; ix = {g.name: g.index for g in o.vertex_groups}; ramp = lambda v, a, b: min(1., max(0., (v - a) / (b - a))); arm = lambda i: nm[i][1:].isdigit() and int(nm[i][1:]) in ARMS
    for v in o.data.vertices:
        p = o.matrix_world @ v.co; k = max(ramp(p.z, 1.22, 1.36), ramp(abs(p.x), .205, .240)); g = [(e.group, e.weight) for e in v.groups]; a = sum(w for i, w in g if arm(i))
        if a <= .004 or k >= 1: continue
        rest = {i: w for i, w in g if not arm(i) and w > 0} or {ix["j013" if p.z < 1.3 else "j015"]: 1.}; t = sum(rest.values())
        for i, w in g: o.vertex_groups[i].add([v.index], w * k if arm(i) else 0, "REPLACE")
        for i, w in rest.items(): o.vertex_groups[i].add([v.index], w / t * (1 - a * k), "REPLACE")
def sheet(P, U, m): a, b = P.shape[:2]; F = [[r * b + c, r * b + c + 1, (r + 1) * b + c + 1, (r + 1) * b + c] for r in range(a - 1) for c in range(b - 1)]; me = bpy.data.meshes.new("s"); me.from_pydata(P.reshape(-1, 3).tolist(), [], F); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([U.reshape(-1, 2)[x] for k in F for x in k], np.float32).ravel()); me.materials.append(m); [setattr(p, "use_smooth", True) for p in me.polygons]; bpy.context.collection.objects.link(bpy.data.objects.new("s", me))
for d, p in [(cf, "chest")] + ([] if ALONE else [(hf, hp)] + [(s + ("_n" if os.environ.get("LIMBS_NEW") and os.path.exists(os.path.join(S, s + "_n", "glb", x + "_rigged.glb")) else "_f"), x) for x in ("hands", "legs", "feet") if not os.environ.get("NOLIMBS")]):
    d = s + "_n/src" if os.environ.get("OLD") and os.path.exists(os.path.join(S, s + "_n/src", "glb", p + "_rigged.glb")) else d; old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(S, d, "glb", p + "_rigged.glb")); m = mat(os.path.join(S, d, "tex_src", p)); sk = bpy.data.materials.new("skin"); sk.use_nodes = True
    for o in set(bpy.data.objects) - old:
        if o.type == "ARMATURE": pose(o) if POSE else setattr(o.data, "pose_position", "REST")
        if o.type == "MESH":
            if o.name.startswith("Ico"): o.hide_render = True; continue
            if p == "chest" and POSE: torso(o)
            for i, q in enumerate(o.data.materials): o.data.materials[i] = sk if q and q.name.startswith("game_material_1") else m
    f = os.path.join(S, d, "work", "chest_soft.npz")
    if p == "chest" and os.path.exists(f): z = np.load(f); [sheet(z["P%d" % i], z["U%d" % i], m) for i in range(int(z["count"]))]
f = os.path.join(S, s, "work", "cloak_mesh.npz")
if os.path.exists(f) and not ALONE and not POSE and os.path.exists(os.path.join(S, s + "_f", "tex_src", "cloak")):
    z = np.load(f); me = bpy.data.meshes.new("cloak"); me.from_pydata([(-p[0], -p[2], p[1]) for p in z["pos"].tolist()], [], z["tri"].tolist()); u = me.uv_layers.new(name="UVMap")
    for l in me.loops: q = z["uv"][l.vertex_index]; u.data[l.index].uv = (q[0], 1 - q[1])
    me.materials.append(mat(os.path.join(S, s + ("_n" if not os.environ.get("OLD") and os.path.exists(os.path.join(S, s + "_n", "tex_src", "cloak", "base_color.png")) else "_f"), "tex_src", "cloak"))); bpy.context.collection.objects.link(bpy.data.objects.new("cloak", me))
sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; wn = w.node_tree; bg = next(x for x in wn.nodes if x.type == "BACKGROUND"); a1, a2, a3 = wn.nodes.new("ShaderNodeTexCoord"), wn.nodes.new("ShaderNodeSeparateXYZ"), wn.nodes.new("ShaderNodeValToRGB"); wn.links.new(a1.outputs["Generated"], a2.inputs[0]); wn.links.new(a2.outputs[2], a3.inputs[0]); wn.links.new(a3.outputs[0], bg.inputs[0])
a3.color_ramp.elements[0].color, a3.color_ramp.elements[1].color = (.30, .30, .30, 1), (.55, .75, 1.1, 1); a3.color_ramp.elements[0].position, a3.color_ramp.elements[1].position = .30, .70; bg.inputs[1].default_value = .9; sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3.2; sun.data.angle = .03; sun.rotation_euler = (.85, .15, -.75); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; sc.render.resolution_x = sc.render.resolution_y = px; sc.view_settings.view_transform = "Standard"
pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
except Exception: pass
for k in want: v, at, sz = V[k]; v = Vector(v).normalized(); cam.data.ortho_scale = sz; cam.location = Vector(at) + v * 4; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = "%s_%s.png" % (stem, k); bpy.ops.render.render(write_still=True)
print("VIEW ok")
