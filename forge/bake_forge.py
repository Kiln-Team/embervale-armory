"""The dense forge onto the sparse one, in short runs (each under five minutes):
  blender -b <work>/forge_mesh.blend --python bake_forge.py -- <work> uv,ao,normal     UVs -> forge_bake.blend, and the first bakes
  blender -b <work>/forge_bake.blend --python bake_forge.py -- <work> colour,mrc,glow   any of ao normal colour mrc glow -> <work>/bake_<pass>.npy
  python bake_forge.py <work> <tex_src>                                         the pictures the texture tools want"""
import sys, os, math
import numpy as np
SIZE = 4096                                                              # baked at twice the size, halved afterwards: clean edges


def unseen(o):
    """Takes away the faces nobody can see from anywhere: no line from them leaves the forge (stones' sides in the joints, undersides on the ground)."""
    import bmesh, time
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t0 = time.time(); b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); tree = BVHTree.FromBMesh(b); n = 90; k = np.arange(n) + .5; z = 1 - 2 * k / n; a = k * math.pi * (1 + 5 ** .5); r = np.sqrt(1 - z * z)
    D = [Vector(d) for d in np.stack([r * np.cos(a), r * np.sin(a), z], 1)[np.random.default_rng(1).permutation(n)]]; gone = []
    def seen(f):
        c, m = f.calc_center_median(), f.normal
        for p in [c] + [c.lerp(v.co, .85) for v in f.verts]:
            p = p + m * .0008
            for d in D:
                if d.dot(m) < .05 or (d.z < 0 and p.z / -d.z < 6): continue      # the ground is in the way
                if p.z > 0 and tree.ray_cast(p, d, 6)[0] is None: return True
        return False
    # mortar is seen through narrow joints only, which these few lines miss: it stays
    keep = {i for i, x in enumerate(o.data.materials) if x.name in ("MORTAR", "SOOT", "ASH")}; gone = [f for f in b.faces if f.material_index not in keep and not seen(f)]; m = len(b.faces); left = {f.material_index for f in b.faces} - {f.material_index for f in set(b.faces) - set(gone)}; assert not left, "nothing left of %s: turned inside out?" % [o.data.materials[i].name for i in left]; bmesh.ops.delete(b, geom=gone, context="FACES"); b.to_mesh(o.data); b.free(); print("FORGE unseen faces taken away: %d of %d, %.0f s" % (len(gone), m, time.time() - t0))


def blender():
    import bpy
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import look
    W, steps = sys.argv[sys.argv.index("--") + 1:][:2]; sc = bpy.context.scene; low, high = (sc.objects[n] for n in ("low", "high"))
    def get(o, name, k=1, kind=np.float32, key="vector"): a = np.empty(len(o.data.vertices) * k, kind); (o.data.vertices if name == "co" else o.data.attributes[name].data).foreach_get("co" if name == "co" else key, a); return a.reshape(-1, k) if k > 1 else a
    def only(*o): bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
    REACH = dict(STONE=.017, MORTAR=.012, COAL=.007, LEATHER=.012, RED=.008, WOOD=.006, BARK=.018, COPPER=.006, IRON=.005, STEEL=.006, SOOT=.004, ROPE=.004, HOT=.004, WATER=.004, ASH=.010)
    if steps.startswith("uv"):
        unseen(low); me = low.data; mats = [m.name for m in me.materials]; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); area = np.empty(len(me.polygons), np.float32); me.polygons.foreach_get("area", area)
        print("AREA", {n: round(float(area[mi == i].sum()), 2) for i, n in enumerate(mats)})
        only(low); me.uv_layers.new(name="UVMap"); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=.3, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
        # what is never or hardly seen gets less of the picture, what the eye goes to gets more
        uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); ls = np.empty(len(me.polygons), np.int32); lt = ls.copy(); me.polygons.foreach_get("loop_start", ls); me.polygons.foreach_get("loop_total", lt); f_of = np.repeat(np.arange(len(ls)), lt); assert (np.concatenate([np.arange(a, a + n) for a, n in zip(ls, lt)]) == np.arange(len(uv))).all()
        gain = {"MORTAR": .30, "SOOT": .30, "WATER": .6, "ASH": .8, "STEEL": 1.5, "RED": 1.5, "HOT": 1.6, "COPPER": 1.25, "COAL": 1.1}; g = np.array([gain.get(n, 1.) for n in mats])[mi]; c = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("center", c); c = c.reshape(-1, 3); nn = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", nn); nn = nn.reshape(-1, 3); g = np.where((c[:, 1] > .55) & np.isin(mi, [mats.index("STONE")]), g * .62, g); g = np.where((nn[:, 2] < -.8) & (c[:, 2] < .75) & (mi == mats.index("STONE")), g * .5, g)
        # islands keep one size: every face joined to its neighbour through equal UVs takes the island's largest gain
        key = {}; par = np.arange(len(ls))
        def root(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
        for l in range(len(uv)):
            k = (int(vi[l]), round(float(uv[l, 0]), 5), round(float(uv[l, 1]), 5)); f = int(f_of[l])
            if k in key: a, b = root(key[k]), root(f); par[a] = b
            else: key[k] = f
        r = np.array([root(i) for i in range(len(ls))]); big = np.zeros(len(ls)); np.maximum.at(big, r, g); uv *= big[r][f_of][:, None]; me.uv_layers[0].data.foreach_set("uv", uv.ravel()); print("ISLANDS", len(set(r.tolist())))
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION", margin=.0011, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
        me.uv_layers[0].data.foreach_get("uv", uv.reshape(-1)); q = uv.copy() if uv.ndim == 2 else uv.reshape(-1, 2); a = 0
        for s, n in zip(ls, lt): p = q[s:s + n]; a += abs((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) / 2
        print("UV filled %.2f, texels per metre at 2048: %.0f, inside %s %s" % (a, 2048 * math.sqrt(a / area.sum()), q.min(0), q.max(0)))
        im = bpy.data.images.new("bake", SIZE, SIZE, float_buffer=True, is_data=True); m = bpy.data.materials.new("forge"); m.use_nodes = True; n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; n.name = "bake"; m.node_tree.nodes.active = n
        reach = np.zeros(len(me.vertices), np.float32); fv = np.repeat(np.array([REACH.get(n, .006) for n in mats])[mi], lt); np.maximum.at(reach, vi, fv); reach = np.maximum(reach, get(low, "reach", key="value")); me.attributes["reach"].data.foreach_set("value", reach)
        me.materials.clear(); me.materials.append(m); me.polygons.foreach_set("material_index", np.zeros(len(ls), np.int32)); bpy.ops.wm.save_as_mainfile(filepath=W + "/forge_bake.blend", compress=True)
    sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"; im = bpy.data.images["bake"]; b = sc.render.bake; b.margin = 24; b.margin_type = "EXTEND"; b.use_clear = True; me = low.data; done = []
    for what in ("ao", "normal", "colour", "mrc", "glow"):                  # ao first: it wants the parts where they belong
        if what not in steps.split(","): continue
        if what == "ao":                                                     # as it stands in the game: on the ground, all parts together
            g = bpy.data.meshes.new("g"); g.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new("g", g); sc.collection.objects.link(go); high.hide_render = True; low.hide_render = False; w = bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = .55; sc.cycles.samples = 96; only(low); b.use_selected_to_active = False; bpy.ops.object.bake(type="AO"); bpy.data.objects.remove(go)
        else:
            if not done: look.use()
            for o in (low, high) if not done else ():
                co = get(o, "co", 3); c = get(o, "cell", 1, np.int32, "value"); o.data.vertices.foreach_set("co", (co + np.stack([(c % 18) * 3., (c // 18) * 3., 0. * c], 1)).astype(np.float32).ravel()); o.data.update(); o.hide_render = False
            if done: only(high, low)
            else: cage = low.copy(); cage.data = low.data.copy(); sc.collection.objects.link(cage); co = get(cage, "co", 3); no = np.empty(len(co) * 3, np.float32); me.vertices.foreach_get("normal", no); r = get(low, "reach", 1, key="value"); cage.data.vertices.foreach_set("co", (co + no.reshape(-1, 3) * r[:, None]).astype(np.float32).ravel()); cage.data.update(); cage.hide_render = True; done.append(1)
            sc.cycles.samples = 16 if what == "normal" else 8; b.use_selected_to_active = True; b.use_cage = True; b.cage_object = cage; b.max_ray_distance = .06; only(high, low)
            if what == "normal": b.normal_space = "TANGENT"; bpy.ops.object.bake(type="NORMAL")
            else: [look.channel(m, what) for m in high.data.materials]; bpy.ops.object.bake(type="EMIT")
        a = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(SIZE, SIZE, 4); np.save(W + "/bake_%s.npy" % what, a[..., :3].astype(np.float16)); print("BAKED", what, a[..., :3].reshape(-1, 3).mean(0), a[..., :3].max())


def pictures(W, out):
    from PIL import Image
    os.makedirs(out, exist_ok=True)
    def half(a): return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4
    load = lambda k: np.load(W + "/bake_%s.npy" % k).astype(np.float32); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, 1) ** (1 / 2.4) - .055)
    def save(a, name): Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(os.path.join(out, name))
    ao = np.clip(half(load("ao"))[..., 0], 0, 1); m = half(load("mrc")); cav = m[..., 2]; glow = half(half(load("glow"))); full = half(load("glow")); lit = np.clip(full.max(-1), 0, 1); shade = np.clip(ao * 1.05, 0, 1)
    c = half(load("colour")) * (1 - (1 - np.clip(.45 + .62 * shade, 0, 1)) * (1 - lit))[..., None]
    save(srgb(np.clip(c, 0, 1)), "base_color.png"); save(m[..., 0], "metallic.png"); save(m[..., 1], "roughness.png"); save(np.maximum(shade * cav, lit), "ao.png")
    n = half(load("normal")) * 2 - 1; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; save(n * .5 + .5, "normal.png"); glow[glow.max(-1) < .004] = 0; np.save(os.path.join(out, "emissive_linear.npy"), glow.astype(np.float32)); e = np.clip(glow / 4, 0, 1); save(srgb(e), "glow_seen.png")
    print("PICTURES", out, "glow %s peak %.2f, metal %.2f, rough %.2f" % (glow.shape, glow.max(), m[..., 0].mean(), m[..., 1].mean()))


if "--" in sys.argv: blender()
else: pictures(*sys.argv[1:3])
