"""blender --python unlithour/view.py -- <out folder> <view ...>: the set on both bodies side by side (the common chest on the left of the picture, the female one right), gown and veil hung by drape.py in every pose, the staff in the right hand; prints the clearances.
NOCLOAK=1 hides the veil, NOSHOT=1 only measures, Q=.6 smaller pictures"""
import json, os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
from kit3 import *  # noqa
from mathutils.bvhtree import BVHTree
import drape
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; WANT = A[1:]; Q = float(os.environ.get("Q", 1)); os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.world = bpy.data.worlds.new("w"); DX = .78; FINE = os.path.join(ME, '..', 'unlithour_f') if os.environ.get('FINE') else None


def dress(mat, d, back=None):
    mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); L = nt.links.new
    for f, c, s in (("base_color", 1, "Base Color"), ("metallic", 0, "Metallic"), ("roughness", 0, "Roughness")): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, f + ".png")); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; L(t.outputs[0], bs.inputs[s])
    if FINE: t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, "normal.png")); t.image.colorspace_settings.name = "Non-Color"; q = nt.nodes.new("ShaderNodeNormalMap"); L(t.outputs[0], q.inputs["Color"]); L(q.outputs[0], bs.inputs["Normal"])
    if not os.path.exists(os.path.join(d, "emissive_linear.npy")): return
    e = np.load(os.path.join(d, "emissive_linear.npy")); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); g.pack(); x = nt.nodes.new("ShaderNodeTexImage"); x.image = g; L(x.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.
def two(mat, front, back):
    mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); g = nt.nodes.new("ShaderNodeNewGeometry"); m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; c = [i for i in m.inputs if i.type == "RGBA"]; c[0].default_value = (*front, 1); c[1].default_value = (*back, 1); nt.links.new(g.outputs["Backfacing"], m.inputs[0]); nt.links.new(next(o for o in m.outputs if o.type == "RGBA"), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .8


def sheet_(name, R, C, uv, mat, x):
    f = [(i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j) for i in range(R - 1) for j in range(C - 1)]; me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)] * (R * C), [], f); l = me.uv_layers.new(name="UVMap"); [setattr(l.data[q.index], "uv", tuple(uv[q.vertex_index])) for q in me.loops]; [setattr(q, "use_smooth", True) for q in me.polygons]; o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); o.location.x = x; return o


FIG = []
for fem, x in ((0, -DX), (1, DX)):
    arms = []; F = NS(x=x, who="female" if fem else "male", O={})
    for k in ("helm", "chest", "hands", "legs", "feet"):
        d0 = os.path.join(ME, "fem") if fem and k == "chest" else ME; d = FINE or d0; N_ = new(os.path.join(d, "glb", (k + "_fem" if FINE and fem and k == "chest" else k) + "_rigged.glb")); arm = next(o for o in N_ if o.type == "ARMATURE"); arms.append(arm); mat = bpy.data.materials.new(k); dress(mat, os.path.join(d, "tex_src", k))
        for o in N_:
            if o.type == "MESH" and o.vertex_groups: o.data.materials.clear(); o.data.materials.append(mat); F.O[k] = o
            elif o.type == "MESH": bpy.data.objects.remove(o)
        if k == "chest": z = np.load(os.path.join(d0, "work", "chest_soft.npz")); fr = np.load(os.path.join(d0, "work", "gown_free.npz"))["free"]; R, C = z["P0"].shape[:2]; P_, le = drape.calm(z["P0"]); F.gown = NS(P=P_, W=z["W0"], J=z["J0"], free=np.minimum(fr, 1) * le, o=sheet_("gown", R, C, np.load(os.path.join(d, "work", "chest_soft.npz"))["U0"].reshape(-1, 2), mat, x))
    z = np.load(os.path.join(ME, "work", "cloak_mesh.npz")); R, C = int(z["rows"]), int(z["cols"]); P = np.stack([-z["pos"][:, 0], -z["pos"][:, 2], z["pos"][:, 1]], -1).reshape(R, C, 3); mat = bpy.data.materials.new("cloak"); (dress(mat, os.path.join(FINE, "tex_src", "cloak")) if FINE else two(mat, (.058, .022, .115), (.0110, .0090, .0165))); F.veil = NS(P=P, free=z["free"] if "free" in z else np.ones((R, C)), o=sheet_("cloak", R, C, z["uv"] * ([1, -1] if FINE else [1, 1]) + ([0, 1] if FINE else [0, 0]), mat, x))
    s = -1; dd, n = Vector((s * .5, 0, -.86)).normalized(), Vector((-s * .86, 0, -.5)).normalized(); c = Vector((s * .575, .070, .937)) + n * .030 - dd * .012; Z = Vector((0, -1, 0)); Yq = -dd; Xq = Yq.cross(Z); M = Matrix((Xq, Yq, Z)).transposed().to_4x4(); M.translation = c; mat = bpy.data.materials.new("staff"); dress(mat, os.path.join(FINE or ME, "tex_src", "staff"))
    for o in [o for o in new(os.path.join(FINE or ME, "glb", "staff.glb")) if o.type == "MESH"]: o.data.transform(M @ o.matrix_world); o.matrix_world = Matrix(); o.parent = None; o.data.materials.clear(); o.data.materials.append(mat); weigh(o, arms[0], lambda c: {"j074": 1.}); F.O["staff"] = o
    F.arms = arms; FIG.append(F); [setattr(a.location, "x", a.location.x + x) for a in arms]
Y, X, Z1 = (0, 1, 0), (1, 0, 0), (0, 0, 1)


def pose(R, wind=(0, 0, 0)):
    for F in FIG:
        for arm in F.arms:
            arm.data.pose_position = "POSE"; [b.matrix_basis.identity() for b in arm.pose.bones]; bpy.context.view_layer.update(); PB = {b.name.split("_")[0]: b for b in arm.pose.bones}; M3 = arm.matrix_world.to_3x3().inverted()
            for j, turns in R:
                if j not in PB: continue
                for ax, g in turns: b = PB[j]; h = b.head.copy(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, (M3 @ Vector(ax)).normalized()) @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
        arm = F.arms[1]; mw = arm.matrix_world.copy(); mw.translation.x -= F.x; F.M = {b.name.split("_")[0]: np.array(mw @ b.matrix @ b.bone.matrix_local.inverted() @ mw.inverted()) for b in arm.pose.bones}
        g = F.gown; W = np.zeros(g.P.shape[:2] + (len(names := sorted({int(q) for q in np.unique(g.J)})),))
        for k in range(4):
            for i, q in enumerate(names): W[..., i] += g.W[..., k] * (g.J[..., k] == q)
        g.now, g.target = drape.run(g.P, W, ["j%03d" % q for q in names], F.M, F.who, g.free, wind=wind); g.o.data.vertices.foreach_set("co", g.now.astype(np.float32).ravel()); g.o.data.update()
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
    cam.location = at + d * 7; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.data.ortho_scale = tall * max(W / H, 1); sc.render.resolution_x, sc.render.resolution_y = int(W * Q), int(H * Q); sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True); print("VIEW", name)


def only(i):
    for j, F in enumerate(FIG):
        for o in [*F.O.values(), F.gown.o, F.veil.o]: o.hide_render = i is not None and j != i or (o is F.veil.o and bool(os.environ.get("NOCLOAK")))


def world(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); q = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", q); e.to_mesh_clear(); M = np.array(e.matrix_world); return q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


def clear(v):
    """what comes near what, in millimetres; below zero = inside"""
    for F in FIG:
        P = {k: world(o) - [F.x, 0, 0] for k, o in F.O.items()}; poly = lambda k, ok=None: [tuple(f.vertices) for f in F.O[k].data.polygons if ok is None or ok[list(f.vertices)].all()]; ch = F.O["chest"]; J_ = {g.index: g.name[:4] for g in ch.vertex_groups}; ARM = ("j040", "j041", "j042", "j043", "j044", "j070", "j071", "j072", "j073", "j074"); own = np.array([sum(e.weight for e in q.groups if J_[e.group] in ARM) for q in ch.data.vertices]); rest = np.array([ch.matrix_world @ q.co for q in ch.data.vertices]) - [F.x, 0, 0]
        T = {"trunk": BVHTree.FromPolygons([Vector(q) for q in P["chest"]], poly("chest", own < .3)), "helm": BVHTree.FromPolygons([Vector(q) for q in P["helm"]], poly("helm"))}; R, C = F.gown.now.shape[:2]; T["gown"] = BVHTree.FromPolygons([Vector(q) for q in F.gown.now.reshape(-1, 3)], [(i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j) for i in range(R - 1) for j in range(C - 1)])
        hd = F.O["hands"]; g = {x.index for x in hd.vertex_groups if x.name[:4] in ("j042", "j072")}; fore = np.array([sum(e.weight for e in q.groups if e.group in g) for q in hd.data.vertices]); hr = np.array([hd.matrix_world @ q.co for q in hd.data.vertices]) - [F.x, 0, 0]; bell = (fore > .97) & (np.abs(hr[:, 0]) < 9); hz = np.array([F.O["helm"].matrix_world @ q.co for q in F.O["helm"].data.vertices]) - [F.x, 0, 0]; parts = {"sleeves": P["hands"][bell], "hands": P["hands"][fore < .5], "hennin and veil": P["helm"][(hz[:, 2] > 1.80)], "head": P["helm"][(hz[:, 2] > 1.61) & (hz[:, 2] <= 1.80)], "staff": P["staff"]}
        for a, b in (("sleeves", "trunk"), ("sleeves", "gown"), ("hands", "gown"), ("hands", "trunk"), ("hennin and veil", "trunk"), ("head", "trunk"), ("staff", "helm"), ("staff", "trunk"), ("staff", "gown")):
            best, deep = (9, None), 0
            for q in parts[a][::3]:
                p_, m_, i_, d_ = T[b].find_nearest(Vector(q))
                if p_ is None: continue
                if b == "gown": c_ = Vector((0, .02, q[2])); d_ = -d_ if d_ < .10 and (Vector(q) - c_).length < (p_ - c_).length and abs((Vector(q) - p_).normalized().dot(m_)) > .8 else d_
                else: d_ = -d_ if d_ < .05 and (Vector(q) - p_).dot(m_) < -.85 * d_ else d_
                deep += d_ < 0
                if d_ < best[0]: best = (d_, p_)
            if best[0] < float(os.environ.get("NEAR", .030)): print("VIEW gap %s %s: %s to %s %.0f mm (%d of %d inside) at" % (v, F.who, a, b, best[0] * 1000, deep, len(parts[a][::3])), [round(x, 2) for x in best[1]])
        g0 = F.gown.now; th = np.arctan2(g0[-2, :, 0], g0[-2, :, 1] - .024); lip = ((g0[-1, :, :2] - g0[-2, :, :2]) * np.stack([np.sin(th), np.cos(th)], -1)).sum(1); print("VIEW %s %s: hem's lip outwards at %d of %d points, at most %.0f mm; above the ring before it at %d" % (v, F.who, (lip > .001).sum(), len(lip), lip.max() * 1000, (g0[-1, :, 2] > g0[-2, :, 2]).sum()))
        lo = F.gown.now[..., 2].min(); g_ = F.gown.now; print("VIEW %s %s: slit %s mm wide at" % (v, F.who, [round(1000 * float(np.linalg.norm(g_[r_, 0] - g_[r_, -1]))) for r_ in (2, 6, 10, -2)]), [round(float(g_[r_, 0, 2]), 2) for r_ in (2, 6, 10, -2)]); top = P["helm"][:, 2].max(); print("VIEW %s %s: hem lowest %.3f m, helm top %.3f m, gown half width at 0.92 m %.3f" % (v, F.who, lo, top, np.abs(F.gown.now[np.abs(F.gown.now[..., 2] - .92) < .03][:, 0]).max() if (np.abs(F.gown.now[..., 2] - .92) < .03).any() else 0))


FIST = [("j%03d" % j, [(Y, -g if j > 70 else g)]) for b in (75, 45) for k, g in ((4, 62), (5, 78), (6, 45)) for j in ((b + k, b + k + 4, b + k + 8, b + k + 12) if b == 75 else ())] + [("j076", [(X, 25), (Y, -30)])]; HALF = [("j%03d" % j, [(Y, g)]) for k, g in ((4, 16), (5, 24), (6, 16)) for j in (45 + k, 49 + k, 53 + k, 57 + k)]
POSES = {"stand": [("j040", [(Y, 16), (X, -6)]), ("j042", [(X, -16)]), ("j070", [(Y, -6), (X, -8)]), ("j072", [(X, -84)])],
    "drop": [("j040", [(Y, 18), (X, 2)]), ("j042", [(X, -8)]), ("j070", [(Y, -18), (X, 2)]), ("j072", [(X, -8)])],
    # guard: the arm as in the swallow's guardout; guardin: her close one, elbow against the ribs
    "guard": [("j015", [(Z1, -22)]), ("j017", [(Z1, 14)]), ("j002", [(X, -30)]), ("j003", [(X, 30)]), ("j006", [(X, 16)]), ("j040", [(Y, 8), (X, -40)]), ("j042", [(X, -62), (Z1, -34)]), ("j070", [(Y, -14), (X, 26)]), ("j072", [(X, -70)])],
    "guardin": [("j015", [(Z1, -22)]), ("j017", [(Z1, 14)]), ("j002", [(X, -30)]), ("j003", [(X, 30)]), ("j006", [(X, 16)]), ("j040", [(Y, 8), (X, -40)]), ("j042", [(X, -62), (Z1, -34)]), ("j070", [(Y, -30), (X, 30)]), ("j072", [(X, -70)])],
    "cast": [("j015", [(Z1, 16)]), ("j017", [(Z1, -10), (X, -6)]), ("j002", [(X, -34)]), ("j003", [(X, 26)]), ("j006", [(X, 20)]), ("j007", [(X, 10)]), ("j070", [(Y, 8), (X, -96)]), ("j072", [(X, -34)]), ("j040", [(Y, -4), (X, -72)]), ("j042", [(X, -26)]), ("j043", [(X, -30)])],
    "run": [("j001", [(X, 10)]), ("j015", [(Z1, -12)]), ("j002", [(X, -62)]), ("j003", [(X, 58)]), ("j006", [(X, 24)]), ("j007", [(X, 62)]), ("j008", [(X, 20)]), ("j040", [(Y, 20), (X, 36)]), ("j070", [(Y, -18), (X, -30)]), ("j042", [(X, -78)]), ("j072", [(X, -74)])],
    "crouch": [("j001", [(X, 24)]), ("j002", [(X, -108)]), ("j003", [(X, 112)]), ("j004", [(X, -28)]), ("j006", [(X, -84)]), ("j007", [(X, 120)]), ("j008", [(X, -10)]), ("j017", [(X, -18)]), ("j040", [(Y, 20), (X, -40)]), ("j070", [(Y, -18), (X, -28)]), ("j042", [(X, -60)]), ("j072", [(X, -50)])]}
POSES["lookup"] = [("j016", [(X, -14)]), ("j017", [(X, -26)])] + POSES["stand"]; POSES["lookdown"] = [("j016", [(X, 14)]), ("j017", [(X, 26)])] + POSES["stand"]; POSES["turn"] = [("j016", [(Z1, 68 * .35)]), ("j017", [(Z1, 68 * .65), (X, 12)])] + POSES["stand"]
import clothsim
for q_ in ("sprint", "sprint2"): POSES[q_] = [("j%03d" % j, t) for j, t in clothsim.POSES[q_]]
WIND = {"run": (0, 7., 0), "sprint": (0, 7., 0), "sprint2": (0, 7., 0)}
still = [v for v in WANT if v not in POSES]
if still:
    pose(POSES["stand"] + FIST + HALF); clear("stand"); H = 2.62
    for v in still:
        if v == "front": shot(v, (0, -1, .04), (0, 0, 1.19), H, 1700, 1400)
        if v == "back": shot(v, (0, 1, .06), (0, 0, 1.19), H, 1700, 1400)
        if v == "tq": shot(v, (.62, -1, .10), (0, 0, 1.19), H, 1900, 1400)
        if v == "near": shot(v, (0, -1, .05), (0, 0, 1.36), 1.16, 2000, 940)
        if v == "nearback": shot(v, (0, 1, .10), (0, 0, 1.36), 1.16, 2000, 940)
        if v in ("side", "sidefar"):
            for i, F in enumerate(FIG): only(i); shot(v + "%d" % i, (-1 if v == "side" else 1, -.02, .04), (F.x, .02, 1.19), H, 900, 1400)
            only(None)
        if v == "head":
            only(1)
            for n_, d in (("front", (0, -1, .02)), ("tq", (.75, -1, .10)), ("side", (-1, -.04, .03)), ("back", (.6, 1, .20))): shot("head_" + n_, d, (DX, .06, 1.86), .86, 900, 900)
            shot("face", (.30, -1, .03), (DX, .0, 1.735), .30, 900, 900); only(None)
        if v == "collar": only(1); shot(v, (.42, -1, .42), (DX, .02, 1.60), .70, 900, 900); shot("cap", (.9, -.6, .25), (DX + .18, .02, 1.42), .52, 900, 900); only(None)
        if v == "lace": only(1); shot(v, (.25, -1, .05), (DX, -.10, 1.16), .56, 900, 900); only(None)
        if v == "sleeve": only(1); shot(v, (.85, -.8, .1), (DX + .42, .06, 1.06), .62, 900, 900); shot("sleeve2", (-.75, -1, -.10), (DX - .42, -.10, 1.12), .66, 900, 900); only(None)
        if v == "staff":
            only(1); shot(v, (0, -1, .03), (DX - .42, -.1, 1.88), .86, 900, 900); shot("staff2", (-.8, -1, .16), (DX - .42, -.1, 1.88), .86, 900, 900); only(None)
        if v == "hem": only(1); shot(v, (.4, -1, .15), (DX, 0, .32), .92, 1100, 900); only(None)
for v in WANT:
    if v in POSES:
        pose(POSES[v] + FIST + HALF, WIND.get(v, (0, 0, 0))); clear(v); shot(v, {"turn": (-.5, 1, .25), "lookup": (-1, -.35, .1), "run": (-.6, -1, .1), "sprint": (.25, 1, .12), "sprint2": (-1, .15, .08), "crouch": (-.5, -1, .1)}.get(v, (-.35, -1, .10)), (0, 0, {"crouch": 1.0}.get(v, 1.23)), 2.66, 1800, 1400)
