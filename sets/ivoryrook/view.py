"""blender --python ivoryrook/view.py -- <out folder> <view ...>: the set on both bodies side by side (the common chest on the left of the picture, the female one right), cloth hung by drape.py in every pose, sword right, tower shield left; prints the clearances.
NOCLOAK=1 hides the cape, NOARMS=1 the weapons, NOSHOT=1 only measures, Q=.6 smaller pictures"""
import json, os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
from kit3 import *  # noqa
from mathutils.bvhtree import BVHTree
import drape
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; WANT = A[1:]; Q = float(os.environ.get("Q", 1)); os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.world = bpy.data.worlds.new("w"); DX = .78; FINE = (os.environ.get('FINEDIR') or os.path.join(ME, '..', 'ivoryrook_f')) if os.environ.get('FINE') else None


def dress(mat, d, back=None):
    mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); L = nt.links.new
    for f, c, s in (("base_color", 1, "Base Color"), ("metallic", 0, "Metallic"), ("roughness", 0, "Roughness")): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(os.environ['OLDTEX'], os.path.basename(d) + '.png') if f == 'base_color' and os.environ.get('OLDTEX') else os.path.join(d, f + ".png")); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; L(t.outputs[0], bs.inputs[s])
    if FINE: t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, "normal.png")); t.image.colorspace_settings.name = "Non-Color"; q = nt.nodes.new("ShaderNodeNormalMap"); L(t.outputs[0], q.inputs["Color"]); L(q.outputs[0], bs.inputs["Normal"])
    if not os.path.exists(os.path.join(d, "emissive_linear.npy")): return
    e = np.load(os.path.join(d, "emissive_linear.npy")); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); g.pack(); x = nt.nodes.new("ShaderNodeTexImage"); x.image = g; L(x.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.
def two(mat, front, back):
    mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); g = nt.nodes.new("ShaderNodeNewGeometry"); m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; c = [i for i in m.inputs if i.type == "RGBA"]; c[0].default_value = (*front, 1); c[1].default_value = (*back, 1); nt.links.new(g.outputs["Backfacing"], m.inputs[0]); nt.links.new(next(o for o in m.outputs if o.type == "RGBA"), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .8


def sheet_(name, R, C, uv, mat, x):
    f = [(i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j) for i in range(R - 1) for j in range(C - 1)]; me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)] * (R * C), [], f); l = me.uv_layers.new(name="UVMap"); [setattr(l.data[q.index], "uv", tuple(uv[q.vertex_index])) for q in me.loops]; [setattr(q, "use_smooth", True) for q in me.polygons]; o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); o.location.x = x; return o


WK = os.environ.get("WORKDIR") or ME                                # another state of the hung cloth (a copy of work/ and fem/), for a picture of before
FIG = []
for fem, x in ((0, -DX), (1, DX)):
    arms = []; F = NS(x=x, who="female" if fem else "male", O={})
    for k in ("helm", "chest", "hands", "legs", "feet"):
        d0 = os.path.join(WK, "fem") if fem and k == "chest" else WK; d = FINE or d0; N_ = new(os.path.join(d, "glb", (k + "_fem" if FINE and fem and k == "chest" else k) + "_rigged.glb")); arm = next(o for o in N_ if o.type == "ARMATURE"); arms.append(arm); mat = bpy.data.materials.new(k); dress(mat, os.path.join(d, "tex_src", k))
        for o in N_:
            if o.type == "MESH" and o.vertex_groups: o.data.materials.clear(); o.data.materials.append(mat); F.O[k] = o
            elif o.type == "MESH": bpy.data.objects.remove(o)
        if k == "chest": z = np.load(os.path.join(d0, "work", "chest_soft.npz")); fr = np.load(os.path.join(d0, "work", "skirt_free.npz"))["free"]; R, C = z["P0"].shape[:2]; F.gown = NS(P=z["P0"], W=z["W0"], J=z["J0"], free=fr, o=sheet_("gown", R, C, np.load(os.path.join(d, "work", "chest_soft.npz"))["U0"].reshape(-1, 2), mat, x))
    z = np.load(os.path.join(ME, "work", "cloak_mesh.npz")); R, C = int(z["rows"]), int(z["cols"]); P = np.stack([-z["pos"][:, 0], -z["pos"][:, 2], z["pos"][:, 1]], -1).reshape(R, C, 3); mat = bpy.data.materials.new("cloak"); (dress(mat, os.path.join(FINE, "tex_src", "cloak")) if FINE else two(mat, (.030, .020, .012), (.0075, .040, .022))); F.veil = NS(P=P, free=np.ones((R, C)), o=sheet_("cloak", R, C, z["uv"] * ([1, -1] if FINE else [1, 1]) + ([0, 1] if FINE else [0, 0]), mat, x))
    s = -1; dd, n = Vector((s * .5, 0, -.86)).normalized(), Vector((-s * .86, 0, -.5)).normalized(); c = Vector((s * .575, .070, .937)) + n * .030 - dd * .012; Z = Vector((0, -1, 0)); Yq = -dd; Xq = Yq.cross(Z); M = Matrix((Xq, Yq, Z)).transposed().to_4x4(); M.translation = c; mat = bpy.data.materials.new("sword"); dress(mat, os.path.join(FINE or ME, "tex_src", "sword"))
    for o in [o for o in new(os.path.join(FINE or ME, "glb", "sword.glb")) if o.type == "MESH"]: o.data.transform(M @ o.matrix_world); o.matrix_world = Matrix(); o.parent = None; o.data.materials.clear(); o.data.materials.append(mat); weigh(o, arms[0], lambda c: {"j074": 1.}); F.O["sword"] = o
    mat = bpy.data.materials.new("shield"); dress(mat, os.path.join(FINE or ME, "tex_src", "shield"))
    for o in [o for o in new(os.path.join(FINE or ME, "glb", "shield.glb")) if o.type == "MESH"]: o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.data.materials.clear(); o.data.materials.append(mat); F.O["shield"] = o
    F.arms = arms; FIG.append(F); [setattr(a.location, "x", a.location.x + x) for a in arms]
Y, X, Z1 = (0, 1, 0), (1, 0, 0), (0, 0, 1)
FRONT = dict(stand=48, guard=0, block=0, heavy=58, run=74, crouch=35)      # which way the shield looks: degrees from straight ahead to the wearer's left
STAFF = [None]


def place_shield(F, front):
    """the tall shield upright in the left fist, as the game's own shield moves do"""
    arm = F.arms[0]; pb = next(b for b in arm.pose.bones if b.name.split("_")[0] == "j044"); L = arm.matrix_world.copy(); L.translation.x -= F.x; at = L @ pb.matrix @ pb.bone.matrix_local.inverted() @ L.inverted() @ Vector((.590, .060, .905)); d = Vector((math.sin(math.radians(front)), -math.cos(math.radians(front)), 0)); F.O["shield"].matrix_world = Matrix.Translation(at + Vector((F.x, 0, 0))) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")


def pose(R, wind=(0, 0, 0), front=48):
    for F in FIG:
        for arm in F.arms:
            arm.data.pose_position = "POSE"; [b.matrix_basis.identity() for b in arm.pose.bones]; bpy.context.view_layer.update(); PB = {b.name.split("_")[0]: b for b in arm.pose.bones}; M3 = arm.matrix_world.to_3x3().inverted()
            for j, turns in R:
                if j not in PB: continue
                for ax, g in turns: b = PB[j]; h = b.head.copy(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, (M3 @ Vector(ax)).normalized()) @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
        place_shield(F, front); arm = F.arms[1]; mw = arm.matrix_world.copy(); mw.translation.x -= F.x; F.M = {b.name.split("_")[0]: np.array(mw @ b.matrix @ b.bone.matrix_local.inverted() @ mw.inverted()) for b in arm.pose.bones}
        g = F.gown; W = np.zeros(g.P.shape[:2] + (len(names := sorted({int(q) for q in np.unique(g.J)})),))
        for k in range(4):
            for i, q in enumerate(names): W[..., i] += g.W[..., k] * (g.J[..., k] == q)
        NM = os.environ.get("GAME") and os.path.join(WK, "work", "stance_%s_%s.npz" % (NOW[0], F.who))
        if NM and os.path.exists(NM): q = np.load(NM); G_ = np.load(os.path.join(WK, "work", "gown_grid%s.npy" % ("fem" if F.who == "female" else ""))); G_ = np.stack([-G_[..., 0], -G_[..., 2], G_[..., 1]], -1).reshape(-1, 3); near = np.concatenate([((G_[k:k + 64, None] - q["rest"][None]) ** 2).sum(-1).argmin(1) for k in range(0, len(G_), 64)]); g.now = q["x"][near].reshape(g.P.shape)      # the cooked cloth, hung by stance.py
        else: g.now, g.target = drape.run(g.P, W, ["j%03d" % q for q in names], F.M, F.who, g.free, wind=wind)
        g.o.data.vertices.foreach_set("co", g.now.astype(np.float32).ravel()); g.o.data.update()
        v = F.veil; v.now, _ = drape.run(v.P, np.ones(v.P.shape[:2] + (1,)), ["j015"], F.M, F.who, v.free, wind=wind, extra=json.load(open(os.path.join(ME, "cloak", "shapes.json")))); v.o.data.vertices.foreach_set("co", v.now.astype(np.float32).ravel()); v.o.data.update(); v.o.hide_render = bool(os.environ.get("NOCLOAK"))
    bpy.context.view_layer.update()


sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 3; pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
except Exception as e: print("VIEW no gpu", e)
sc.view_settings.view_transform = "AgX"; w = sc.world; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.34, .36, .40, 1); bg.inputs[1].default_value = .55; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; LI = []


def shot(name, d, at, tall, W, H):
    if os.environ.get("NOSHOT"): return
    while LI: bpy.data.objects.remove(LI.pop(), do_unlink=True)
    d = Vector(d).normalized(); at = Vector(at); f = Vector((d.x, d.y, 0)).normalized(); s = Vector((0, 0, 1)).cross(f)
    for x in (-DX, DX):
        for q, e, c, z_ in ((f * 1.9 - s * 1.6 + Vector((0, 0, 1.6)), 150, (1, .93, .84), 1.2), (f * -1.9 + s * 1.5 + Vector((0, 0, 1.2)), 130, (.70, .82, 1), 1.0), (f * 2.4 + s * 1.5 + Vector((0, 0, .1)), 90, (.88, .93, 1), 2.4)): l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy, l.data.color, l.data.size = e * .50, c, z_; l.location = Vector((x if abs(f.x) < .7 else 0, 0, at.z)) + q; l.rotation_euler = (Vector((x if abs(f.x) < .7 else 0, 0, at.z)) - l.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l); LI.append(l)
    if os.environ.get("SUN"):                                         # SUN=1: one white sun from the front right and a dim sky, written linear: gamelight.py makes the colours of the game's noon out of it
        while LI: bpy.data.objects.remove(LI.pop(), do_unlink=True)
        l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = math.pi * 1.15; l.data.angle = .01; l.rotation_euler = Vector((.62, .62, -.80) if d.y < 0 else (.4, .7, -.8)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l); LI.append(l); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .22; sc.view_settings.view_transform = "Raw"; sc.render.image_settings.color_depth = "16"
    cam.location = at + d * 7; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.data.ortho_scale = tall * max(W / H, 1); sc.render.resolution_x, sc.render.resolution_y = int(W * Q), int(H * Q); sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.context.view_layer.update()
    for q in os.environ.get("PICK", "").split():                      # PICK="crouchback:462,597 ...": what lies under a pixel
        if q.split(":")[0] != name: continue
        x, y = (float(v) for v in q.split(":")[1].split(",")); s = cam.data.ortho_scale / max(W, H); R_ = cam.rotation_euler.to_matrix(); o = cam.location + R_ @ Vector(((x - W / 2) * s, (H / 2 - y) * s, 0)); ok, p, n, i, ob, _ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), o, -d)
        if ok: f = ob.data.polygons[i]; l = list(f.vertices); print("VIEW pick", q, ob.name, [round(v, 3) for v in p], "at rest", [tuple(round(c, 3) for c in ob.data.vertices[k].co) for k in l], {ob.vertex_groups[g.group].name[:4]: round(g.weight, 2) for g in ob.data.vertices[l[0]].groups} if ob.vertex_groups else "", [round(c, 3) for c in ob.data.uv_layers[0].data[f.loop_start].uv])
    bpy.ops.render.render(write_still=True); print("VIEW", name)
    if os.environ.get("SUN"):
        import gamelight; i = bpy.data.images.load(sc.render.filepath); i.colorspace_settings.name = "Non-Color"; w_, h_ = i.size; q = np.empty(w_ * h_ * 4, np.float32); i.pixels.foreach_get(q); q = q.reshape(-1, 4); q[:, :3] = gamelight.game(q[:, :3]); o = bpy.data.images.new("o", w_, h_); o.colorspace_settings.name = "Non-Color"; o.pixels.foreach_set(q.ravel()); o.filepath_raw = sc.render.filepath; o.file_format = "PNG"; o.save(); bpy.data.images.remove(o); bpy.data.images.remove(i)


def only(i):
    for j, F in enumerate(FIG):
        for o in [*F.O.values(), F.gown.o, F.veil.o]: o.hide_render = i is not None and j != i or (o is F.veil.o and bool(os.environ.get("NOCLOAK")))


def world(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); q = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", q); e.to_mesh_clear(); M = np.array(e.matrix_world); return q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


def clear(v):
    """what comes near what, in millimetres; below zero = inside"""
    for F in FIG:
        P = {k: world(o) - [F.x, 0, 0] for k, o in F.O.items()}; poly = lambda k, ok=None: [tuple(f.vertices) for f in F.O[k].data.polygons if ok is None or ok[list(f.vertices)].all()]; ch = F.O["chest"]; J_ = {g.index: g.name[:4] for g in ch.vertex_groups}; ARM = ("j040", "j041", "j042", "j043", "j044", "j070", "j071", "j072", "j073", "j074"); own = np.array([sum(e.weight for e in q.groups if J_[e.group] in ARM) for q in ch.data.vertices]); rest = np.array([ch.matrix_world @ q.co for q in ch.data.vertices]) - [F.x, 0, 0]; sk = (rest[:, 2] < 1.068) & (np.abs(rest[:, 0]) < .40) & (own < .1)
        mk = lambda V, f: BVHTree.FromPolygons([Vector(q) for q in V], f); T = {"trunk": mk(P["chest"], poly("chest", (own < .3) & ~sk)), "skirt": mk(P["chest"], poly("chest", sk)), "shoulders": mk(P["chest"], poly("chest", own > .3)), "helm": mk(P["helm"], poly("helm"))}; R, C = F.gown.now.shape[:2]; quads = lambda R, C: [(i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j) for i in range(R - 1) for j in range(C - 1)]; T["cloth"] = mk(F.gown.now.reshape(-1, 3), quads(R, C)); T["cape"] = mk(F.veil.now.reshape(-1, 3), quads(*F.veil.now.shape[:2]))
        hd = F.O["hands"]; g = {x.index for x in hd.vertex_groups if x.name[:4] in ("j042", "j072")}; fore = np.array([sum(e.weight for e in q.groups if e.group in g) for q in hd.data.vertices]); hz = np.array([F.O["helm"].matrix_world @ q.co for q in F.O["helm"].data.vertices]) - [F.x, 0, 0]
        parts = {"hands": P["hands"][fore < .5], "cuffs": P["hands"][fore >= .5], "helm": P["helm"][hz[:, 2] > 1.66], "shoulders": P["chest"][(own > .3) & (rest[:, 2] > 1.38)], "sword": P["sword"], "shield": P["shield"]}
        for a, b in (("shield", "skirt"), ("shield", "cloth"), ("shield", "trunk"), ("shield", "shoulders"), ("shield", "helm"), ("sword", "skirt"), ("sword", "trunk"), ("sword", "shoulders"), ("sword", "helm"), ("hands", "skirt"), ("cuffs", "skirt"), ("cuffs", "trunk"), ("shoulders", "helm"), ("helm", "trunk")):
            best = (9, None)
            for q in parts[a][::2]:
                p_, m_, i_, d_ = T[b].find_nearest(Vector(q))
                if p_ is None: continue
                if b in ("skirt", "cloth"):
                    if abs(p_.z - q[2]) > .03 and d_ > .02 and q[2] > p_.z: continue      # above the skirt, not in it
                    c_ = Vector((0, .02, q[2])); d_ = -d_ if d_ < .10 and (Vector(q) - c_).length < (p_ - c_).length and abs((Vector(q) - p_).normalized().dot(m_)) > .8 else d_
                else: d_ = -d_ if d_ < .05 and (Vector(q) - p_).dot(m_) < -.85 * d_ else d_
                if d_ < best[0]: best = (d_, p_)
            if best[0] < float(os.environ.get("NEAR", .040)): print("VIEW gap %s %s: %s to %s %.0f mm at" % (v, F.who, a, b, best[0] * 1000), [round(x, 2) for x in best[1]])
        lz = np.array([F.O["legs"].matrix_world @ q.co for q in F.O["legs"].data.vertices])[:, 2]; Lg = P["legs"][(lz > .66)][::3]; piv = F.M["j001"]; out = 0; worst = 0.; at_ = None
        for q in Lg:                                                # a thigh that comes out through the plates: its nearest plate looks away from it on the inner side
            p_, m_, i_, d_ = T["skirt"].find_nearest(Vector(q), .06)
            if p_ is None: continue
            ax = Vector((0., .02, q[2])); w = (Vector(q) - p_); u = (p_ - ax); u.z = 0
            if w.length > .001 and w.normalized().dot(u.normalized()) > .75 and w.length > worst: worst = w.length; at_ = q
            out += w.length > .003 and w.normalized().dot(u.normalized()) > .75
        print("VIEW %s %s: thighs outside the tassets %d of %d points, at most %.0f mm" % (v, F.who, out, len(Lg), worst * 1000), None if at_ is None else at_.round(2)); print("VIEW %s %s: cloth hem lowest %.3f m, helm top %.3f m, tassets half width %.3f" % (v, F.who, F.gown.now[..., 2].min(), P["helm"][:, 2].max(), np.abs(P["chest"][sk][:, 0]).max()))


FIST = [("j%03d" % j, [(Y, -g if j > 70 else g)]) for b in (75, 45) for k, g in ((4, 62), (5, 78), (6, 45)) for j in (b + k, b + k + 4, b + k + 8, b + k + 12)] + [("j076", [(X, 25), (Y, -30)]), ("j046", [(X, 25), (Y, 30)])]; HALF = []
POSES = {"stand": [("j040", [(Y, 20), (X, -14)]), ("j042", [(X, -34)]), ("j070", [(Y, -16), (X, -4)]), ("j072", [(X, -14)])],
    "guard": [("j015", [(Z1, -22)]), ("j017", [(Z1, -10)]), ("j002", [(X, -30)]), ("j003", [(X, 30)]), ("j006", [(X, 16)]), ("j040", [(Y, 10), (X, -40)]), ("j042", [(X, -48), (Z1, -24)]), ("j070", [(Y, -14), (X, 26)]), ("j072", [(X, -70)])],
    "block": [("j015", [(Z1, -14)]), ("j017", [(X, 8)]), ("j002", [(X, -30)]), ("j003", [(X, 30)]), ("j006", [(X, 16)]), ("j040", [(Y, 22), (X, -52)]), ("j042", [(X, -58), (Z1, -34)]), ("j070", [(Y, -6), (X, 24)]), ("j072", [(X, -60)])],
    "heavy": [("j015", [(Z1, 10)]), ("j002", [(X, -22)]), ("j003", [(X, 14)]), ("j006", [(X, 18)]), ("j070", [(Y, 128), (X, -10)]), ("j072", [(X, -40)]), ("j040", [(Y, 14), (X, -34)]), ("j042", [(X, -46)])],
    "run": [("j001", [(X, 10)]), ("j015", [(Z1, -12)]), ("j002", [(X, -62)]), ("j003", [(X, 58)]), ("j006", [(X, 24)]), ("j007", [(X, 62)]), ("j008", [(X, 20)]), ("j040", [(Y, 26), (X, 36)]), ("j070", [(Y, -24), (X, -40)]), ("j042", [(X, -78)]), ("j072", [(X, -74)])],
    "crouch": [("j001", [(X, 24)]), ("j002", [(X, -108)]), ("j003", [(X, 112)]), ("j004", [(X, -28)]), ("j006", [(X, -84)]), ("j007", [(X, 120)]), ("j008", [(X, -10)]), ("j017", [(X, -18)]), ("j040", [(Y, 20), (X, -40)]), ("j070", [(Y, -18), (X, -28)]), ("j042", [(X, -60)]), ("j072", [(X, -50)])]}
POSES["lookup"] = [("j016", [(X, -14)]), ("j017", [(X, -26)])] + POSES["stand"]; POSES["lookdown"] = [("j016", [(X, 14)]), ("j017", [(X, 26)])] + POSES["stand"]; POSES["turn"] = [("j016", [(Z1, 68 * .35)]), ("j017", [(Z1, 68 * .65), (X, 12)])] + POSES["stand"]
if os.environ.get("GAME"):                                           # the stances as the game shows them (stance.py), seen as in the pictures of the game
    sys.path.insert(1, os.path.join(ME, "..", "unlithour")); import stance; POSES.update({k: [("j%03d" % j, t) for j, t in v] for k, v in stance.P_.items()})
NOW = [None]; WIND = {"run": (0, 7., 0), "run2": (0, 7., 0)}
ARMS_ = lambda on, i=None: [setattr(F.O[k], "hide_render", not on or (i is not None and FIG[i] is not F)) for F in FIG for k in ("sword", "shield")]
still = [v for v in WANT if v not in POSES]
if still:
    pose(POSES["stand"] + FIST); clear("stand"); H = 2.36; at = 1.03
    for v in still:
        ARMS_(not os.environ.get("NOARMS"))
        if v == "front": shot(v, (0, -1, .04), (0, 0, at), H, 1800, 1300)
        if v == "back": shot(v, (0, 1, .06), (0, 0, at), H, 1800, 1300)
        if v == "bare": [setattr(F.veil.o, "hide_render", True) for F in FIG]; ARMS_(False); shot(v, (0, 1, .06), (0, 0, at), H, 1800, 1300); [setattr(F.veil.o, "hide_render", False) for F in FIG]
        if v == "tq": shot(v, (-.62, -1, .10), (0, 0, at), H, 1900, 1300)
        if v in ("side", "sidefar"):
            for i, F in enumerate(FIG): only(i); ARMS_(not os.environ.get("NOARMS"), i); shot(v + "%d" % i, (-1 if v == "side" else 1, -.02, .04), (F.x, .0, at), H, 900, 1300)
        if v == "near":
            for i, F in enumerate(FIG): only(i); ARMS_(False); shot("near%d" % i, (0, -1, .05), (F.x, 0, 1.30), .86, 1000, 1000)
        if v == "nearback":
            for i, F in enumerate(FIG): only(i); ARMS_(False); shot("nearback%d" % i, (0, 1, .10), (F.x, 0, 1.25), .96, 1000, 1000)
        if v == "head":
            only(1); ARMS_(False)
            for n_, d in (("front", (0, -1, .02)), ("tq", (.75, -1, .12)), ("side", (-1, -.04, .03)), ("back", (.6, 1, .25))): shot("head_" + n_, d, (DX, .02, 1.77), .52, 900, 900)
        if v == "gate": only(1); ARMS_(False); shot(v, (.35, -1, .08), (DX, -.1, 1.33), .30, 900, 900)
        if v == "shoulder": only(1); ARMS_(False); shot(v, (.75, -1, .45), (DX + .23, .02, 1.42), .42, 900, 900)
        if v == "skirt": only(1); ARMS_(False); shot(v, (-.55, -1, .10), (DX, 0, .82), .72, 1000, 900)
        if v == "feet": only(1); ARMS_(False); shot(v, (-.55, -1, .30), (DX, 0, .30), .72, 1000, 900)
        if v == "hand": only(1); ARMS_(False); shot(v, (1, -.55, .15), (DX + .47, .0, 1.03), .42, 900, 900)
        if v in ("shieldfront", "shieldback", "shieldside", "window"):
            only(1); ARMS_(True, 1); [setattr(o, "hide_render", o is not FIG[1].O["shield"]) for o in [*FIG[1].O.values(), FIG[1].gown.o, FIG[1].veil.o]]; o = FIG[1].O["shield"]; m = o.matrix_world.copy(); o.matrix_world = Matrix.Translation((DX, 0, 1.)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"); shot(v, {"shieldfront": (0, -1, .03), "shieldback": (-.35, 1, .12), "shieldside": (.85, -1, .15), "window": (.45, -1, .10)}[v], (DX, 0, 1.11 if v == "window" else .95), .42 if v == "window" else 1.20, 900 if v == "window" else 640, 900 if v == "window" else 1200); o.matrix_world = m
        if v in ("hilt", "sword"):
            only(1); ARMS_(True, 1); [setattr(o, "hide_render", o is not FIG[1].O["sword"]) for o in [*FIG[1].O.values(), FIG[1].gown.o, FIG[1].veil.o]]; o = FIG[1].O["sword"]; e = [m for m in o.modifiers]; par = o.parent; q = world(o); c = q.mean(0); u_, s_, vt = np.linalg.svd(q - c, full_matrices=False); L = Vector(vt[0]); L = L if L.y < 0 else -L; K = Matrix.Translation(Vector((DX, 0, 1.))) @ L.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4() @ Matrix.Translation(-Vector(c)); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n = bpy.data.objects.new("s", me); sc.collection.objects.link(n); n.matrix_world = K @ o.matrix_world; o.hide_render = True; g = world(n); lo = g[:, 2].min(); side = (1, -.12, .10)
            if v == "sword": shot(v, side, (DX, 0, (lo + g[:, 2].max()) / 2), 1.12, 360, 1200)
            else: shot(v, (1, -.45, .16), (DX, 0, lo + .13), .33, 900, 900)
            bpy.data.objects.remove(n)
        only(None)
for v in WANT:
    if v in POSES:
        NOW[0] = v; pose(POSES[v] + FIST, WIND.get(v, (0, 0, 0)), FRONT.get(v, 48)); ARMS_(True); clear(v); shot(v, {"turn": (-.5, 1, .25), "lookup": (-1, -.35, .1), "run": (-1, -.12, .1) if os.environ.get("GAME") else (-.6, -1, .1), "run2": (-1, -.12, .1), "blockback": (0, 1, .1), "crouch": (-.5, -1, .1), "heavy": (-.5, -1, .1)}.get(v, (-.45, -1, .10)), (0, 0, {"crouch": .85, "heavy": 1.16}.get(v, 1.0)), 2.66 if v == "heavy" else 2.44, 1800, 1300)
        if v == "crouch" and os.environ.get("NOGOWN"): [setattr(F.gown.o, "hide_render", True) for F in FIG]; ARMS_(False); shot("crouchbare", (-.5, -1, .1), (0, 0, .85), 1.9, 1800, 1300); shot("crouchbare2", (.4, -1, .5), (0, 0, .85), 1.9, 1800, 1300)
        if os.environ.get("GAME") and "block" in v: ARMS_(False); shot(v + "bare", (0, -1, .12), (0, 0, .75), 1.5, 1800, 1000); ARMS_(True); shot(v + "back", (0, 1, .15), (0, 0, 1.), 2.44, 1800, 1300)
        if os.environ.get("BEHIND"): ARMS_(False); shot(v + "behind", (.12, 1, .22), (0, .05, .80 if v == "crouch" else .95), 1.62, 1800, 1000)
        if v == "crouch": shot("crouchback", (-.5, 1, .15), (0, 0, .85), 2.44, 1800, 1300)
