"""A helmet made by Meshy, ready for the game: placed on the head, cut off at the neck, its yellow metal turned into the game's gold, chosen colours lit, bound to head and neck.
  blender -b --factory-startup --python kit3/meshy_helm.py -- <sets/<set>_m>      (reads its helm.json)
helm.json: glb (Meshy's textured model), scale, move [x,y,z], cut (metres: everything below goes), cut_front + front_y (the same for the part in front of front_y), light (paint multiplier), warm [r,g,b], cracks/gold/glow_hue: strengths of light, zones: see there,
chest (a chest glb to look at it with). -> glb/helm_rigged.glb, tex_src/helm/*, work/helm_*.png. Frame: the wearer faces -Y, +Z up, metres."""
import bmesh, bpy, glob, json, os, sys
import numpy as np
from mathutils import Vector
W = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); C = json.load(open(os.path.join(W, "helm.json"))); GEAR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); PIECE = C.get("piece", "helm"); OUT = os.path.join(W, "tex_src", PIECE); SIZE = 2048
SRC = os.path.normpath(os.path.join(W, C["glb"])); stem = SRC[:-4]; sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(GEAR, "flameguard", "armour", "game_head.glb"))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); arm.data.pose_position = "REST"; [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type == "MESH"]
old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=SRC); new = [o for o in bpy.data.objects if o not in old]; helm = next(o for o in new if o.type == "MESH"); M = helm.matrix_world.copy(); helm.parent = None; helm.matrix_world = M
bpy.ops.object.select_all(action="DESELECT"); helm.select_set(True); bpy.context.view_layer.objects.active = helm; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); me = helm.data
S3 = C["scale"] if isinstance(C["scale"], list) else [C["scale"]] * 3
for v in me.vertices: v.co = Vector([a * b + c for a, b, c in zip(v.co, S3, C["move"])])
b = bmesh.new(); b.from_mesh(me); r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, C["cut"]), plane_no=(0, 0, 1), clear_inner=True)      # below the cut the chest's collar hides it
if "cut_front" in C:                                                                      # Meshy's own neck armour in front of the chest's collar goes too
    F = [f for f in b.faces if f.calc_center_median().y < C.get("front_y", 0)]; E_ = {e for f in F for e in f.edges}; V_ = {v for f in F for v in f.verts}
    bmesh.ops.bisect_plane(b, geom=list(V_) + list(E_) + F, plane_co=(0, 0, C["cut_front"]), plane_no=(0, 0, 1)); bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().y < C.get("front_y", 0) and f.calc_center_median().z < C["cut_front"]], context="FACES")
b.to_mesh(me); b.free(); me.uv_layers[0].name = "UVMap"; mat = bpy.data.materials.new("game_material_0"); me.materials.clear(); me.materials.append(mat); helm.name = "helm"; [setattr(p, "use_smooth", True) for p in me.polygons]
helm.vertex_groups.clear(); J = {x.name.split("_")[0]: x.name for x in arm.data.bones}; G = {j: helm.vertex_groups.new(name=J[j]) for j in ("j015", "j016", "j017")}
for v in me.vertices:
    z = v.co.z; front = float(np.clip((C.get("chin", -.07) - v.co.y) / .03, 0, 1)); head = max(float(sm(z, 1.565, 1.64)), front * float(sm(z, 1.535, 1.56))); low = (1 - head) * float(sm(z, 1.53, 1.46))
    [G[j].add([v.index], x, "REPLACE") for j, x in (("j017", head), ("j016", 1 - head - low), ("j015", low)) if x > .002]
helm.parent = arm; helm.modifiers.new("arm", "ARMATURE").object = arm


def load(k):
    f = stem + "_tex0_%s.png" % k; i = bpy.data.images.load(f); i.colorspace_settings.name = "Non-Color"; p = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(i.size[1], i.size[0], 4); q = max(1, p.shape[0] // SIZE)
    return p[:SIZE * q, :SIZE * q].reshape(SIZE, q, SIZE, q, 4).mean((1, 3)) if q > 1 else p


def save(p, n): i = bpy.data.images.new(n, p.shape[1], p.shape[0], alpha=False); i.colorspace_settings.name = "Non-Color"; p = p.copy(); p[..., 3] = 1; i.pixels.foreach_set(np.clip(p, 0, 1).astype(np.float32).ravel()); i.filepath_raw, i.file_format = os.path.join(OUT, n), "PNG"; i.save()


def blur(x, n):
    for ax in (0, 1): c = np.cumsum(np.concatenate([np.take(x, range(-n, 0), ax), x, np.take(x, range(0, n + 1), ax)], ax), ax); x = (np.take(c, range(2 * n, 2 * n + SIZE), ax) - np.take(c, range(0, SIZE), ax)) / (2 * n)
    return x


base, norm, metal, rough = (load(k) for k in ("base_color", "normal", "metallic", "roughness")); os.makedirs(OUT, exist_ok=True); S_ = base.shape[0]; assert S_ == SIZE, base.shape
rgb = base[..., :3]; mx, mn = rgb.max(-1), rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-3); r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
gold = np.clip((sat - .35) / .2, 0, 1) * np.clip((g_ - b_) / np.maximum(r_ - b_, 1e-3) / .35 - .6, 0, 1) * (r_ >= g_)      # yellow, not red
gm = float(np.median(mx[gold > .9])) if (gold > .9).any() else 1; rel = mx / gm; ramp = np.array([(.16, .09, .03), (.55, .36, .14), (.90, .68, .36), (1, .88, .62)]); gc = np.stack([np.interp(rel, [0, .55, 1, 1.35], ramp[:, i]) for i in range(3)], -1)
rest = np.clip(rgb * C.get("light", 1) * np.array(C.get("warm", [1, 1, 1])), 0, .95); k = gold[..., None]; base[..., :3] = gc * k + rest * (1 - k); wide = blur(gold.astype(np.float64), 24); thin = gold * np.clip(1 - wide / .35, 0, 1)
metal[..., :3] = np.maximum(metal[..., :3] * C.get("metal", 1), k); rough[..., :3] = np.clip(np.where(k > .5, .34 + .3 * np.clip(1 - rel, 0, 1)[..., None], rough[..., :3]), .22, .95)
e = thin[..., None] * C.get("cracks", 0) * np.array([1, .50, .12]) + (gold * np.clip(rel - .7, 0, .6))[..., None] * C.get("gold", 0) * np.array([1, .55, .16])
for lo, hi, power, col in C.get("glow_hue", []):                                       # [hue from, hue to (0..1), strength, colour]: painted light becomes real light
    h = np.where(mx == r_, ((g_ - b_) / np.maximum(mx - mn, 1e-3)) % 6, np.where(mx == g_, (b_ - r_) / np.maximum(mx - mn, 1e-3) + 2, (r_ - g_) / np.maximum(mx - mn, 1e-3) + 4)) / 6
    e = e + (np.clip((sat - .35) / .2, 0, 1) * np.clip((mx - .45) / .3, 0, 1) * ((h >= lo) & (h <= hi)))[..., None] * power * np.array(col)
pos = np.full((SIZE, SIZE, 3), np.nan, np.float32); me.calc_loop_triangles(); U = me.uv_layers[0].data
for t in me.loop_triangles:
    q = np.array([U[i].uv for i in t.loops]) * SIZE; x0, y0 = np.clip(np.floor(q.min(0)).astype(int) - 1, 0, SIZE - 1); x1, y1 = np.clip(np.ceil(q.max(0)).astype(int) + 1, 0, SIZE - 1); d = (q[1][1] - q[2][1]) * (q[0][0] - q[2][0]) + (q[2][0] - q[1][0]) * (q[0][1] - q[2][1])
    if abs(d) < 1e-9: continue
    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); a_ = ((q[1][1] - q[2][1]) * (X + .5 - q[2][0]) + (q[2][0] - q[1][0]) * (Y + .5 - q[2][1])) / d; b2 = ((q[2][1] - q[0][1]) * (X + .5 - q[2][0]) + (q[0][0] - q[2][0]) * (Y + .5 - q[2][1])) / d; c_ = 1 - a_ - b2
    w3 = 1.5 / max(1.5, abs(d) ** .5); ok = (a_ > -w3) & (b2 > -w3) & (c_ > -w3); p = np.array([me.vertices[i].co for i in t.vertices]); pos[Y[ok], X[ok]] = a_[ok, None] * p[0] + b2[ok, None] * p[1] + c_[ok, None] * p[2]
x_, y_, z_ = (np.nan_to_num(pos[..., i], nan=-9) for i in range(3)); have = ~np.isnan(pos[..., 0]); lum0 = rgb.mean(-1); ns = {"x": np.abs(x_), "y": y_, "z": z_, "r": np.hypot(x_, z_ - 1.749), "lum": lum0, "sat": sat, "np": np, "have": have}
if C.get("zones"):                                                                       # [[condition on x, y, z and r (from the head's middle), colours dark..light, metal, rough or null, light]]: Meshy paints some helms in one colour
    for z in C["zones"]:
        m = have & eval(z["where"], {}, ns); m = blur(m.astype(np.float64), 2)[..., None]; lo, hi = np.percentile(lum0[m[..., 0] > .5], (4, 96)); q = np.clip((lum0 - lo) / max(hi - lo, 1e-3), 0, 1) ** z.get("gamma", 1); G_ = z["colours"]
        if "along" in z: k2 = np.clip((ns[z["along"][0]] - z["along"][1]) / (z["along"][2] - z["along"][1]), 0, 1)
        ramp3 = lambda G: np.stack([np.interp(q, np.linspace(0, 1, len(G)), np.array(G)[:, i]) for i in range(3)], -1)
        if "along" in z:
            R3 = [ramp3(G) for G in G_]; pz = k2 * (len(R3) - 1); i0 = np.clip(pz.astype(int), 0, len(R3) - 2); fr = (pz - i0)[..., None]; A3 = np.stack(R3); I, K = np.mgrid[0:SIZE, 0:SIZE]; col3 = A3[i0, I, K] * (1 - fr) + A3[i0 + 1, I, K] * fr
        else: col3 = ramp3(G_)
        base[..., :3] = base[..., :3] * (1 - m) + col3 * m; metal[..., :3] = metal[..., :3] * (1 - m) + z.get("metal", 0) * m
        if z.get("rough") is not None: rough[..., :3] = rough[..., :3] * (1 - m) + z["rough"] * m
        e = e * (1 - m) + (col3 ** 2.2 * (.35 + q[..., None])) * z.get("light", 0) * m; print("ZONE", z["where"], round(float((m > .5).mean()), 3))
used = (blur(have.astype(np.float64), 8) > 0) if not have.all() else have; n_ = 16; free = np.argwhere(used[:SIZE // n_ * n_, :SIZE // n_ * n_].reshape(SIZE // n_, n_, SIZE // n_, n_).max((1, 3)) < 1); assert len(free), "no free spot in the picture"
fy, fx = free[0] * n_; base[fy:fy + n_, fx:fx + n_, :3] = .012; metal[fy:fy + n_, fx:fx + n_, :3] = 0; rough[fy:fy + n_, fx:fx + n_, :3] = .95; norm[fy:fy + n_, fx:fx + n_, :3] = (.5, .5, 1); e[fy:fy + n_, fx:fx + n_] = 0
L = C.get("lining", [0, .005, 1.735, .096, .100, .145])                                    # a dark shape inside: nothing shines through slits and small holes
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=(0, 0, 0)); o = bpy.context.object; o.data.uv_layers[0].name = "UVMap"; [setattr(p, "use_smooth", True) for p in o.data.polygons]
for u in o.data.uv_layers[0].data: u.uv = ((fx + n_ / 2) / SIZE, (fy + n_ / 2) / SIZE)
for v in o.data.vertices: v.co = Vector((v.co.x * L[3] + L[0], v.co.y * L[4] + L[1], v.co.z * L[5] + L[2]))
g = o.vertex_groups.new(name=J["j017"]); g.add(range(len(o.data.vertices)), 1, "REPLACE"); o.data.materials.append(mat); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); helm.select_set(True); bpy.context.view_layer.objects.active = helm; bpy.ops.object.join(); me = helm.data
np.save(os.path.join(OUT, "emissive_linear.npy"), e.astype(np.float32)); x = np.ones((SIZE, SIZE, 4), np.float32); q = np.clip(e, 0, 1); x[..., :3] = np.where(q <= .0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - .055)
[save(p, n + ".png") for p, n in ((base, "base_color"), (norm, "normal"), (metal, "metallic"), (rough, "roughness"), (x, "emissive"))]
bpy.ops.object.select_all(action="DESELECT"); helm.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(W, "glb", PIECE + "_rigged.glb"), export_format="GLB", use_selection=True)
P = np.array([v.co for v in me.vertices]); me.calc_loop_triangles(); print("HELM", json.dumps({"points": len(P), "triangles": len(me.loop_triangles), "low": P.min(0).round(3).tolist(), "high": P.max(0).round(3).tolist(), "gold": round(float((gold > .5).mean()), 3), "lit": round(float((e.max(-1) > .1).mean()), 4), "loose": sum(1 for v in me.vertices if not v.groups)}))
# ---- how it looks
mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
def tex(n, c): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(OUT, n)); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; return t.outputs["Color"]
nt.links.new(tex("base_color.png", 1), bs.inputs["Base Color"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("normal.png", 0), nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"]); nt.links.new(tex("emissive.png", 1), bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.6
nt.links.new(tex("metallic.png", 0), bs.inputs["Metallic"]); nt.links.new(tex("roughness.png", 0), bs.inputs["Roughness"])
def plain(o, c): m = bpy.data.materials.new("p"); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*c, 1); o.data.materials.clear(); o.data.materials.append(m)
if C.get("chest"):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.normpath(os.path.join(W, C["chest"]))); [plain(o, (.5, .48, .45)) for o in bpy.data.objects if o not in old and o.type == "MESH"]
sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); wn = w.node_tree; a1, a2, a3 = wn.nodes.new("ShaderNodeTexCoord"), wn.nodes.new("ShaderNodeSeparateXYZ"), wn.nodes.new("ShaderNodeValToRGB")
wn.links.new(a1.outputs["Generated"], a2.inputs[0]); wn.links.new(a2.outputs[2], a3.inputs[0]); wn.links.new(a3.outputs[0], bg.inputs[0]); a3.color_ramp.elements[0].color, a3.color_ramp.elements[1].color = (.12, .13, .10, 1), (.95, 1, 1.1, 1); a3.color_ramp.elements[0].position, a3.color_ramp.elements[1].position = .35, .75; bg.inputs[1].default_value = .8
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 2.6; sun.rotation_euler = (.8, .2, -.6); sc.collection.objects.link(sun); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.ortho_scale = "ORTHO", C.get("view", .80)
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.render.resolution_x = sc.render.resolution_y = 640; sc.view_settings.view_transform = "Standard"
for n, d in (("front", (0, -1, .05)), ("tq", (.75, -1, .15)), ("side", (-1, 0, .05)), ("back", (.3, 1, .15))):
    d = Vector(d).normalized(); cam.location = Vector((0, 0, C.get("aim", 1.74))) + d * 4; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(W, "work", "helm_%s.png" % n); bpy.ops.render.render(write_still=True)
