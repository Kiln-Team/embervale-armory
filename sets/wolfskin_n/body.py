"""legs_l/bl.sh --python legs_l/view.py -- <set> <legs folder | game> <out stem> [pose ...] [--only]: the finished pieces of a set (<set>_f) with a pair of trousers, posed (stand run crouch).
The skirt follows the thighs as a stand-in for the game's cloth. --only: the trousers and the boots alone. --close: the knees. -> <stem>_<pose>_<view>.png"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys
ME = (gear_paths.ROOT + "/sets/legs_l"); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
from kit3 import *  # noqa
A = sys.argv[sys.argv.index("--") + 1:]; ONLY = "--only" in A; CLOSE = "--close" in A; A = [a for a in A if not a.startswith("--")]; s, legs, stem = A[:3]; stem = os.path.abspath(stem); POSES = A[3:] or ["stand"]; D0 = os.path.join(ME, "..", s + os.environ.get("SFX", "_f")); NEW = os.environ["NEW"]
AN = {"stand": {}, "run": {"j001": 10, "j002": -62, "j003": 58, "j006": 24, "j007": 62, "j008": 20}, "crouch": {"j001": 24, "j002": -108, "j003": 112, "j004": -28, "j006": -84, "j007": 120, "j008": -10}, "walk": {"j002": -28, "j003": 16, "j006": 20, "j007": 22}}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new("w"); ARM = []
for k in ("chest", "hands", "legs", "feet", "hood", "helm", "hat", "pelt"):
    D = NEW if os.path.exists(os.path.join(NEW, "glb", k + "_rigged.glb")) else D0
    if not os.path.exists(os.path.join(D, "glb", k + "_rigged.glb")): continue
    if ONLY and k in ("chest", "hands"): continue
    d = D if 1 else os.path.join(ME, "..", "..", "flameguard", "armour") if legs == "game" else os.path.join(ME, "..", legs); f = os.path.join(d, "game_legs.glb") if (k, legs) == ("legs", "game") else os.path.join(d, "glb", k + "_rigged.glb")
    N_ = new(f); arm = next(o for o in N_ if o.type == "ARMATURE"); ARM.append(arm); O = [o for o in N_ if o.type == "MESH" and o.vertex_groups]; mat = bpy.data.materials.new(k)
    if (k, legs) == ("legs", "game"): [plain(o, (.12, .12, .13)) for o in O]; continue
    textured(mat, os.path.join(d, "tex_src", k), 2)
    nt_ = mat.node_tree; bs_ = next(n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED"); im_ = next(n for n in nt_.nodes if n.type == "TEX_IMAGE" and "base_color" in n.image.filepath); im_.image.alpha_mode = "CHANNEL_PACKED"; pass
    for o in O: o.data.materials.clear(); o.data.materials.append(mat)
    f = os.path.join(d, "work", "chest_soft.npz") if k == "chest" else "none"
    if k == "chest" and os.path.exists(f):
        z = np.load(f); b0 = None
        for i in range(int(z["count"])):
            P, U_ = z["P%d" % i], z["U%d" % i].reshape(-1, 2); a, b = P.shape[:2]; F_ = [[r * b + c, r * b + c + 1, (r + 1) * b + c + 1, (r + 1) * b + c] for r in range(a - 1) for c in range(b - 1)]; me = bpy.data.meshes.new("s"); me.from_pydata(P.reshape(-1, 3).tolist(), [], F_); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([U_[x] for q in F_ for x in q], np.float32).ravel()); me.materials.append(mat); [setattr(q, "use_smooth", True) for q in me.polygons]; o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o); weigh(o, arm, lambda c: w_of(c))
for p in POSES:
    for arm in ARM:
        arm.data.pose_position = "POSE"; bpy.context.view_layer.update(); PB = {b.name.split("_")[0]: b for b in arm.pose.bones}
        for b in arm.pose.bones: b.matrix_basis.identity()
        bpy.context.view_layer.update(); R3 = arm.matrix_world.to_3x3(); ax = (R3.inverted() @ Vector((1, 0, 0))).normalized()
        for j in ("j001", "j002", "j003", "j004", "j006", "j007", "j008"):
            if AN[p].get(j): b = PB[j]; h = b.head.copy(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(AN[p][j]), 4, ax) @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
    if "sun" not in bpy.data.objects: light(); bpy.context.scene.cycles.samples = 32; bpy.context.scene.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; bpy.context.scene.cycles.device = "GPU"
    except Exception: pass
    shoot([("%s_%s_%s.png" % (stem, p, n), d) for n, d in [("front", (.15, -1, .06)), ("back", (.55, 1, .10))]], (0, 0, 1.0), 4.4, 900)
    if p == "stand": shoot([("%s_%s_%s.png" % (stem, p, n), d) for n, d in [("nfront", (.35, -1, .10)), ("nback", (.45, 1, .15))]], (0, 0, 1.52), 2.2, 900)
    me_ = [o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups]
print("VIEW done")
