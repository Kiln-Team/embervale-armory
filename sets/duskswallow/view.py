"""blender --python duskswallow/view.py -- <out folder> <view ...>: the set on both bodies side by side (the everybody chest on the wearer's right of the picture, the female one left of it), in the poses and light of the proof pictures"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
from kit3 import *  # noqa
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; WANT = A[1:]; Q = float(os.environ.get("Q", 1)); os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.world = bpy.data.worlds.new("w"); DX = .62; FINE = os.path.join(ME, '..', 'duskswallow_f') if os.environ.get('FINE') else None
def dress(mat, d):
    mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); L = nt.links.new
    for f, c, s in (("base_color", 1, "Base Color"), ("metallic", 0, "Metallic"), ("roughness", 0, "Roughness")): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, f + ".png")); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; L(t.outputs[0], bs.inputs[s])
    if FINE: t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, "normal.png")); t.image.colorspace_settings.name = "Non-Color"; q = nt.nodes.new("ShaderNodeNormalMap"); L(t.outputs[0], q.inputs["Color"]); L(q.outputs[0], bs.inputs["Normal"])
    if not os.path.exists(os.path.join(d, "emissive_linear.npy")): return
    e = np.load(os.path.join(d, "emissive_linear.npy")); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); g.pack(); x = nt.nodes.new("ShaderNodeTexImage"); x.image = g; L(x.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = .8
def cloth(mat):
    mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); g = nt.nodes.new("ShaderNodeNewGeometry"); m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; c = [i for i in m.inputs if i.type == "RGBA"]; c[0].default_value = (.012, .013, .022, 1); c[1].default_value = (.20, .022, .016, 1); nt.links.new(g.outputs["Backfacing"], m.inputs[0]); nt.links.new(next(o for o in m.outputs if o.type == "RGBA"), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .8
FIG = []
for fem, x in ((0, -DX), (1, DX)):
    arms = []
    for k in ("helm", "chest", "hands", "legs", "feet"):
        d = os.path.join(ME, "fem") if fem and k == "chest" else ME; d = FINE or d; N_ = new(os.path.join(d, "glb", (k + "_fem" if FINE and fem and k == "chest" else k) + "_rigged.glb")); arm = next(o for o in N_ if o.type == "ARMATURE"); arms.append(arm); mat = bpy.data.materials.new(k); dress(mat, os.path.join(d, "tex_src", k))
        for o in N_:
            if o.type == "MESH" and o.vertex_groups: o.data.materials.clear(); o.data.materials.append(mat)
    z = np.load(os.path.join(ME, "work", "cloak_mesh.npz")); me = bpy.data.meshes.new("cloak"); me.from_pydata([(-q[0], -q[2], q[1]) for q in z["pos"].tolist()], [], z["tri"].tolist()); [setattr(q, "use_smooth", True) for q in me.polygons]; cl = bpy.data.objects.new("cloak", me); sc.collection.objects.link(cl); mat = bpy.data.materials.new("cloak"); (dress(mat, os.path.join(FINE, "tex_src", "cloak")) if FINE else cloth(mat)); me.materials.append(mat); ul = me.uv_layers.new(name="UVMap"); [setattr(ul.data[l.index], "uv", (z["uv"][l.vertex_index][0], 1 - z["uv"][l.vertex_index][1])) for l in me.loops]
    c0 = sum((np.array(p.center) @ np.array([0, 0, 0]) for p in me.polygons), 0.); out = sum(float(np.dot(p.normal, (p.center.x, p.center.y - .02, 0))) for p in me.polygons)
    if out < 0: me.flip_normals()
    weigh(cl, arms[0], lambda c: (lambda up, k, s: {"j001": up + (1 - up) * (1 - k), "j002": (1 - up) * k * s, "j006": (1 - up) * k * (1 - s)})(float(sm(c.z, .95, 1.05)), .55 * float(sm(c.z, .95, .45)), float(sm(c.x, -.10, .10))))
    s = -1; dd, n = Vector((s * .5, 0, -.86)).normalized(), Vector((-s * .86, 0, -.5)).normalized(); c = Vector((s * .575, .070, .937)) + n * .030 - dd * .012; Z = Vector((0, -1, 0)); Yq = -dd; Xq = Yq.cross(Z); M = Matrix((Xq, Yq, Z)).transposed().to_4x4(); M.translation = c; mat = bpy.data.materials.new("rapier"); dress(mat, os.path.join(FINE or ME, "tex_src", "rapier"))
    for o in [o for o in new(os.path.join(FINE or ME, "glb", "rapier.glb")) if o.type == "MESH"]: o.data.transform(M @ o.matrix_world); o.matrix_world = Matrix(); o.parent = None; o.data.materials.clear(); o.data.materials.append(mat); weigh(o, arms[0], lambda c: {"j074": 1.})
    leg = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == arms[3])
    for t_ in (leg, next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == arms[4])): q = cl.modifiers.new("clear", "SHRINKWRAP"); q.target = t_; q.wrap_method = "NEAREST_SURFACEPOINT"; q.wrap_mode = "OUTSIDE"; q.offset = .012
    FIG.append((arms, x)); [setattr(a.location, "x", a.location.x + x) for a in arms]
def pose(R):
    for arms, x in FIG:
        for arm in arms:
            arm.data.pose_position = "POSE"; [b.matrix_basis.identity() for b in arm.pose.bones]; bpy.context.view_layer.update(); PB = {b.name.split("_")[0]: b for b in arm.pose.bones}; M3 = arm.matrix_world.to_3x3().inverted()
            for j, turns in R:
                if j not in PB: continue
                for ax, g in turns: b = PB[j]; h = b.head.copy(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, (M3 @ Vector(ax)).normalized()) @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 3; pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
except Exception as e: print("VIEW no gpu", e)
sc.view_settings.view_transform = "AgX"; w = sc.world; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.34, .36, .40, 1); bg.inputs[1].default_value = .8; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; LI = []
def shot(name, d, at, tall, W, H):
    if os.environ.get('NOSHOT'): return
    while LI: bpy.data.objects.remove(LI.pop(), do_unlink=True)
    d = Vector(d).normalized(); at = Vector(at); f = Vector((d.x, d.y, 0)).normalized(); s = Vector((0, 0, 1)).cross(f)
    for x in (-DX, DX):
        for q, e, c, z_ in ((f * 1.9 - s * 1.6 + Vector((0, 0, 1.6)), 150, (1, .93, .84), 1.2), (f * -1.9 + s * 1.5 + Vector((0, 0, 1.2)), 130, (.70, .82, 1), 1.0), (f * 2.4 + s * 1.5 + Vector((0, 0, .1)), 90, (.88, .93, 1), 2.4)): l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy, l.data.color, l.data.size = e * (.6), c, z_; l.location = Vector((x if abs(f.x) < .7 else 0, 0, at.z)) + q; l.rotation_euler = (Vector((x if abs(f.x) < .7 else 0, 0, at.z)) - l.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l); LI.append(l)
    cam.location = at + d * 7; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.data.ortho_scale = tall * max(W / H, 1); sc.render.resolution_x, sc.render.resolution_y = int(W * Q), int(H * Q); sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True); print("VIEW", name)
def only(i): [setattr(o, "hide_render", i is not None and (o.matrix_world.translation.x > 0) != bool(i)) for o in bpy.data.objects if o.type == "MESH" and False] or [setattr(o, "hide_render", i is not None and o.parent in [a for a in FIG[1 - i][0]]) for o in bpy.data.objects if o.type == "MESH"]
Y, X, Z1 = (0, 1, 0), (1, 0, 0), (0, 0, 1); FIST = [("j%03d" % j, [(Y, -g if j > 70 else g)]) for b in (75, 45) for k, g in ((4, 62), (5, 78), (6, 45)) for j in (b + k, b + k + 4, b + k + 8, b + k + 12)] + [("j076", [(X, 25), (Y, -30)]), ("j046", [(X, 25), (Y, 30)])]
STAND = [("j040", [(Y, 16), (X, -6)]), ("j070", [(Y, -16), (X, -4)]), ("j042", [(X, -16)]), ("j072", [(X, -14)])]
if True: pose(STAND + FIST)
if os.environ.get("NOTAIL"): [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("cloak")]
for v in WANT:
    if v == "front": shot(v, (0, -1, .04), (0, 0, 1.10), 2.36, 1500, 1350)
    if v == "back": shot(v, (0, 1, .06), (0, 0, 1.10), 2.36, 1500, 1350)
    if v == "tq": shot(v, (.62, -1, .10), (0, 0, 1.10), 2.36, 1700, 1350)
    if v == "near": shot(v, (0, -1, .05), (0, 0, 1.30), .98, 1900, 900)
    if v == "nearback": shot(v, (0, 1, .10), (0, 0, 1.30), .98, 1900, 900)
    if v == "side":
        for i, x in ((0, -DX), (1, DX)): only(i); shot("side%d" % i, (-1, -.02, .04), (x, .05, 1.10), 2.36, 900, 1350)
        only(None)
    if v == "head":
        only(0)
        for n_, d in (("front", (0, -1, .02)), ("tq", (.75, -1, .12)), ("side", (-1, -.04, .03)), ("back", (.6, 1, .20))): shot("head_" + n_, d, (-DX, .06, 1.75), .70, 900, 900)
        only(None)

def world(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); q = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", q); e.to_mesh_clear(); M = np.array(e.matrix_world); return q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
POSES = {"guardout": [("j015", [(Z1, -22)]), ("j017", [(Z1, -10)]), ("j002", [(X, -30)]), ("j003", [(X, 30)]), ("j006", [(X, 16)]), ("j040", [(Y, 10), (X, -62)]), ("j042", [(X, -58), (Z1, -30)]), ("j070", [(Y, -14), (X, 26)]), ("j072", [(X, -70)])],
    "guard": [("j015", [(Z1, -22)]), ("j017", [(Z1, -10)]), ("j002", [(X, -30)]), ("j003", [(X, 30)]), ("j006", [(X, 16)]), ("j040", [(Y, 10), (X, -62)]), ("j042", [(X, -58), (Z1, -30)]), ("j070", [(Y, -30), (X, 30)]), ("j072", [(X, -70)])],
    "heavy": [("j015", [(Z1, 10)]), ("j002", [(X, -22)]), ("j003", [(X, 14)]), ("j006", [(X, 18)]), ("j070", [(Y, 128), (X, -10)]), ("j072", [(X, -40)]), ("j040", [(Y, 14), (X, -34)]), ("j042", [(X, -46)])],
    "crouch": [("j001", [(X, 24)]), ("j002", [(X, -108)]), ("j003", [(X, 112)]), ("j004", [(X, -28)]), ("j006", [(X, -84)]), ("j007", [(X, 120)]), ("j008", [(X, -10)]), ("j017", [(X, -18)]), ("j040", [(Y, 20), (X, -40)]), ("j070", [(Y, -18), (X, -28)]), ("j042", [(X, -60)]), ("j072", [(X, -50)])],
    "run": [("j001", [(X, 10)]), ("j015", [(Z1, -12)]), ("j002", [(X, -62)]), ("j003", [(X, 58)]), ("j006", [(X, 24)]), ("j007", [(X, 62)]), ("j008", [(X, 20)]), ("j040", [(Y, 26), (X, 36)]), ("j070", [(Y, -24), (X, -40)]), ("j042", [(X, -78)]), ("j072", [(X, -74)])],
    "glide": [("j001", [(X, 52)]), ("j016", [(X, -12)]), ("j017", [(X, -22)]), ("j002", [(X, 14)]), ("j006", [(X, 20)]), ("j003", [(X, 16)]), ("j007", [(X, 10)]), ("j040", [(Y, -118), (X, -14)]), ("j070", [(Y, 118), (X, -14)]), ("j042", [(X, -12)]), ("j072", [(X, -12)])],
    "lookup": [("j016", [(X, -14)]), ("j017", [(X, -26)])] + STAND, "lookdown": [("j016", [(X, 14)]), ("j017", [(X, 26)])] + STAND, "turn": [("j016", [(Z1, 68 * .35)]), ("j017", [(Z1, 68 * .65), (X, 12)])] + STAND}
if os.environ.get("NOTAIL"): [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("cloak")]
for v in WANT:
    if v in POSES:
        from mathutils.bvhtree import BVHTree
        pose(POSES[v] + FIST)
        bare = np.load(os.path.join(ME, "work", "bare.npz")) if v.startswith("guard") else None
        for who in (0, 1):
            O = {o.data.materials[0].name.split(".")[0]: o for o in bpy.data.objects if o.type == "MESH" and o.parent in FIG[who][0] and o.data.materials and o.data.materials[0].name.split(".")[0] != "cloak"}; P = {k: world(o) for k, o in O.items()}; ch = O["chest"]; J_ = {g.index: g.name[:4] for g in ch.vertex_groups}
            arm_ = np.array([sum(e.weight for e in q.groups if J_[e.group] in ("j040", "j041", "j042", "j070", "j071", "j072", "j043", "j073")) > .5 for q in ch.data.vertices]); own_ = np.array([sum(e.weight for e in q.groups if J_[e.group] in ("j040", "j041", "j042", "j070", "j071", "j072", "j043", "j073")) for q in ch.data.vertices]); tr = BVHTree.FromPolygons([Vector(q) for q in P["chest"]], [tuple(f.vertices) for f in ch.data.polygons if not arm_[list(f.vertices)].any()]); he = BVHTree.FromPolygons([Vector(q) for q in P["helm"]], [tuple(f.vertices) for f in O["helm"].data.polygons])
            g = O["hands"].vertex_groups; idx = {x.index for x in g if x.name[:4] in ("j042", "j072", "j041", "j071")}; P["fists"] = P["hands"][np.array([sum(e.weight for e in q.groups if e.group in idx) < .3 for q in O["hands"].data.vertices])]; hr = np.array([q.co.z for q in O["helm"].data.vertices]); hy = np.array([(O["helm"].matrix_world @ q.co) for q in O["helm"].data.vertices]); P["tail feathers"] = P["helm"][hy[:, 1] > .17]; P["helm above the neck"] = P["helm"][(hy[:, 2] > 1.612) & (hy[:, 1] < .17)]
            if bare is not None: bt = BVHTree.FromPolygons([Vector(q) + Vector((-DX if not who else DX, 0, 0)) for q in bare[('all', 'fem')[who]]], [tuple(map(int, f)) for f in bare['tri']])
            for a, t_, n_ in ((("fists", bt, "the bare hips"),) if bare is not None else ()) + (("rapier", tr, "chest"), ("rapier", he, "helm"), ("fists", tr, "chest"), ("fists", he, "helm"), ("tail feathers", tr, "chest"), ("helm above the neck", tr, "chest")):
                best = (9, None)
                for q in P[a][::2]:
                    p_, m_, i_, d_ = t_.find_nearest(Vector(q))
                    if p_ is None: continue
                    d_ = -d_ if d_ < .05 and (Vector(q) - p_).dot(m_) < -.85 * d_ else d_
                    if d_ < best[0]: best = (d_, p_, i_)
                if best[0] < float(os.environ.get('NEAR', .030)): w_ = (ch if n_ == "chest" else O["helm"]); f_ = w_.data.polygons[0]; print("VIEW gap %s %s: %s to %s %.0f mm at" % (v, ("everybody", "female")[who], a, n_, best[0] * 1000), [round(x, 2) for x in (best[1] - Vector((-DX if not who else DX, 0, 0)))])
        shot(v, {"turn": (-.5, 1, .25), "glide": (-.5, -1, .1), "run": (-.6, -1, .1), "crouch": (-.5, -1, .1)}.get(v, (-.35, -1, .10)), (0, 0, {"crouch": .95}.get(v, 1.25)), 2.7, 1500, 1350)
    if v == "hilt":
        pose(STAND + FIST); only(1)
        for n_, d in (("a", (-1, -.3, .1)), ("b", (.5, -1, .2))): shot("hilt_" + n_, d, (DX - .55, -.05, .90), .62, 900, 900)
        only(None)
