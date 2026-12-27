"""COPY of ../weapons_trial/make_weapons.py with two changes (search "greataxe_v2"): slim and horns.
Blender (headless): the textured Meshy weapons of sets/meshy_text made ready for the game, each with an emissive map.
One script for all of them (the method is sets/axe_trial/make_axe.py's); a weapon is an entry in weapon_config.py
(where it lies, how long it is, where the hand is) and a function in weapon_glow.py (which parts glow).

  blender --background --factory-startup --python make_weapons.py -- <key> [--probe] [--no-render] [--quick]

Reads   ../meshy_text/<folder>/<sub>/<id>.glb and its base_color / metallic / roughness / normal PNGs.
Writes  glb/<key>.glb                 the weapon in the pack's weapon frame (glTF: grip at the origin, length along
                                      +y, cutting edge towards +z, thin in x), emissive in its material
        tex_src/<key>/base_color.png  the base colour (burnt or recoloured under the glow where the function says so)
        tex_src/<key>/emissive_linear.npy  the emissive map as LINEAR float RGB (rows from the bottom, 2048): values
                                      above 1 are meant (emissive_bc6h.py makes the game's BC6H float levels of it)
        tex_src/<key>/emissive.png    the same as an 8-bit sRGB picture cut off at 1 (viewing, and the glb)
        work/<key>/                   pictures: light_*.png, dark_*.png (the emissive map ALONE: an emission-only
                                      material, so what shows is what glows), <key>_light.png / <key>_dark.png sheets,
                                      probe_*.png with a views.json (probe_grid.py draws a metre grid on them)
        work/<key>/facts.json         size, grip, glow parts and their levels (README.md's table is made of these)
"""
import importlib
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import weapon_config  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
KEY = argv[0]
PROBE = "--probe" in argv
RENDER = "--no-render" not in argv
QUICK = "--quick" in argv      # fewer samples, sheets only
CFG = weapon_config.WEAPONS[KEY]
SRC_DIR = os.path.normpath(os.path.join(HERE, "..", "meshy_text", CFG["folder"], CFG["sub"]))
SRC_ID = CFG["id"]
SIZE = 2048
WORK = os.path.join(HERE, "work", KEY)
TEX = os.path.join(HERE, "tex_src", KEY)
GLB = os.path.join(HERE, "glb")
for d in (WORK, TEX, GLB):
    os.makedirs(d, exist_ok=True)


def log(*a):
    print("WPN", KEY, *a)
    sys.stdout.flush()


# ---------------------------------------------------------------- load and place
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC_DIR, SRC_ID + ".glb"))
objs = [o for o in bpy.data.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
if len(objs) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.data.objects):
    if o != ob:
        bpy.data.objects.remove(o, do_unlink=True)
ob.name = KEY
me = ob.data
nv = len(me.vertices)
co = np.empty(nv * 3, dtype=np.float64)
me.vertices.foreach_get("co", co)
co = co.reshape(nv, 3)
m = np.stack([co[:, 0], co[:, 2], -co[:, 1]], axis=1)   # Blender -> the file's glTF axes
m -= (m.max(0) + m.min(0)) / 2

AX = {"x": 0, "y": 1, "z": 2}


def axis_matrix(spec):
    """("z", "y", "-x"): weapon x = file z, weapon y = file y, weapon z = -file x"""
    R = np.zeros((3, 3))
    for row, s in enumerate(spec):
        R[row, AX[s[-1]]] = -1.0 if s.startswith("-") else 1.0
    assert abs(np.linalg.det(R) - 1.0) < 1e-6, "axes %s are a mirror, not a turn" % (spec,)
    return R


def turn_x(deg):
    """a turn about the weapon's thin axis x (in the y-z plane), degrees"""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


w = m @ axis_matrix(CFG.get("axes", ("x", "y", "z"))).T
if CFG.get("tilt") == "pca":     # the long axis of the y-z outline becomes y (a blade Meshy laid diagonally)
    q = w[:, 1:3] - w[:, 1:3].mean(0)
    val, vec = np.linalg.eigh(q.T @ q)
    a = vec[:, 1]
    ang = math.degrees(math.atan2(a[1], a[0]))
    ang = ang if abs(ang) <= 90 else ang - math.copysign(180, ang)
    w = w @ turn_x(-ang).T
    log("pca tilt %.1f degrees" % ang)
elif CFG.get("tilt"):
    w = w @ turn_x(float(CFG["tilt"])).T
if CFG.get("tilt2"):
    w = w @ turn_x(float(CFG["tilt2"])).T
def place(w):
    scale = CFG["length"] / np.ptp(w[:, CFG.get("length_axis", 1)])
    w = w * scale
    if "center" in CFG:     # a shield: its box's middle goes to this place
        w += np.array(CFG["center"]) - (w.max(0) + w.min(0)) / 2
    else:
        w[:, 1] -= w[:, 1].min() + CFG["grip_from_butt"]
        half = CFG.get("grip_slice", 0.03)
        sl = np.abs(w[:, 1]) < half
        if CFG.get("grip_axis", True):   # the haft's axis: the middle of the cross-section at the grip
            w[:, 0] -= (w[sl, 0].min() + w[sl, 0].max()) / 2
            w[:, 2] -= (w[sl, 2].min() + w[sl, 2].max()) / 2
        log("grip cross-section %.3f x %.3f m" % (np.ptp(w[sl, 0]), np.ptp(w[sl, 2])))
    return w, scale


scale0 = 1.0
w, s_ = place(w); scale0 *= s_
if CFG.get("grip_fit"):   # the grip's own line (the cross-sections' middles between two heights) is laid along y
    for _ in range(3):
        a_, b_ = CFG["grip_fit"]
        ys = np.arange(a_, b_, 0.01)
        mid = []
        for y0 in ys:
            sl = np.abs(w[:, 1] - y0) < 0.006
            if sl.sum() > 5:
                mid.append((y0, (w[sl, 2].min() + w[sl, 2].max()) / 2))
        mid = np.array(mid)
        k = np.polyfit(mid[:, 0], mid[:, 1], 1)[0]
        log("grip line leans %.2f degrees: turned upright" % math.degrees(math.atan(k)))
        w = w @ turn_x(-math.degrees(math.atan(k))).T
        w, s_ = place(w); scale0 *= s_
scale = scale0
if CFG.get("shift"):
    w += np.array(CFG["shift"])
if CFG.get("slim"):      # greataxe_v2: the haft alone (up to 0.10 m from its axis) made thinner; the blades hang beside it
    k = np.interp(w[:, 1], [p[0] for p in CFG["slim"]], [p[1] for p in CFG["slim"]])
    k = np.where(np.hypot(w[:, 0], w[:, 2]) < 0.10, k, 1.0)
    w[:, 0] *= k
    w[:, 2] *= k
if CFG.get("horns"):     # greataxe_v2: the blades' lower horns drawn up, smoothly from `top` down, their tips by `lift`
    h_ = CFG["horns"]
    sel_ = (np.abs(w[:, 2]) > h_["z"]) & (w[:, 1] < h_["top"])
    s_h = (h_["top"] - w[sel_, 1]) / (h_["top"] - w[sel_, 1].min())
    w[sel_, 1] += h_["lift"] * s_h ** 1.5
if CFG.get("remap_y"):   # piecewise stretch along y: [(from, to), ...]; outside the list the part moves stiffly
    src = np.array([p[0] for p in CFG["remap_y"]]); dst = np.array([p[1] for p in CFG["remap_y"]])
    y = w[:, 1]
    w[:, 1] = np.where(y < src[0], y - src[0] + dst[0], np.where(y > src[-1], y - src[-1] + dst[-1], np.interp(y, src, dst)))
log("scale %.4f, box x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (
    scale, w[:, 0].min(), w[:, 0].max(), w[:, 1].min(), w[:, 1].max(), w[:, 2].min(), w[:, 2].max()))
me.vertices.foreach_set("co", np.stack([w[:, 0], -w[:, 2], w[:, 1]], axis=1).ravel())
me.update()
LO, HI = w.min(0), w.max(0)


def W(p):
    """weapon frame (x thin, y length, z edge) -> Blender"""
    return Vector((p[0], -p[2], p[1]))


# ---------------------------------------------------------------- textures in
def load_px(path, srgb):
    img = bpy.data.images.load(path)
    if not srgb:
        img.colorspace_settings.name = "Non-Color"
    assert img.size[0] == SIZE and img.size[1] == SIZE, img.size[:]
    px = np.empty(SIZE * SIZE * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    return img, px.reshape(SIZE, SIZE, 4)


def save_px(px, path, srgb=True):
    img = bpy.data.images.new(os.path.basename(path), px.shape[1], px.shape[0], alpha=False)
    if not srgb:
        img.colorspace_settings.name = "Non-Color"
    full = np.ones((px.shape[0], px.shape[1], 4), dtype=np.float32)
    if px.ndim == 2:
        full[..., 0] = full[..., 1] = full[..., 2] = px
    else:
        full[..., :px.shape[2]] = px
    img.pixels.foreach_set(full.ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return img


def to_srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


base_img, base = load_px(os.path.join(SRC_DIR, SRC_ID + "_tex0_base_color.png"), True)
base = base.copy()

# ---------------------------------------------------------------- texel -> place on the model
me.calc_loop_triangles()
nt = len(me.loop_triangles)
tl = np.empty(nt * 3, dtype=np.int32)
me.loop_triangles.foreach_get("loops", tl)
tv = np.empty(nt * 3, dtype=np.int32)
me.loop_triangles.foreach_get("vertices", tv)
uvl = np.empty(len(me.loops) * 2, dtype=np.float64)
me.uv_layers.active.data.foreach_get("uv", uvl)
uvl = uvl.reshape(-1, 2)
tri_uv = uvl[tl].reshape(nt, 3, 2) * SIZE - 0.5
tri_p = w[tv].reshape(nt, 3, 3)
tri_n = np.cross(tri_p[:, 1] - tri_p[:, 0], tri_p[:, 2] - tri_p[:, 0])
tri_n /= np.maximum(np.linalg.norm(tri_n, axis=1, keepdims=True), 1e-12)

cache = os.path.join(WORK, "texel_pos.npz")
key = [nt, round(float(np.abs(w).sum()), 4), round(float((w[:, 0] * w[:, 1]).sum()), 5)]
tex_pos = None
if os.path.exists(cache):
    z = np.load(cache)
    if np.allclose(z["key"], key):
        tex_pos, tex_tri = z["pos"], z["tri"]
if tex_pos is None and not PROBE:
    tex_pos = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    tex_tri = np.full((SIZE, SIZE), -1, dtype=np.int32)
    for i in range(nt):
        a, b, c = tri_uv[i]
        x0, x1 = int(math.floor(min(a[0], b[0], c[0]))) - 1, int(math.ceil(max(a[0], b[0], c[0]))) + 1
        y0, y1 = int(math.floor(min(a[1], b[1], c[1]))) - 1, int(math.ceil(max(a[1], b[1], c[1]))) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, SIZE - 1), min(y1, SIZE - 1)
        if x1 < x0 or y1 < y0:
            continue
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
        l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
        l2 = 1 - l0 - l1
        eps = -0.75 / max(abs(den) ** 0.5, 1.0)
        inside = (l0 >= eps) & (l1 >= eps) & (l2 >= eps)
        strict = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        take = inside & (strict | (tex_tri[ys, xs] < 0))
        if not take.any():
            continue
        p = l0[..., None] * tri_p[i, 0] + l1[..., None] * tri_p[i, 1] + l2[..., None] * tri_p[i, 2]
        tex_pos[ys[take], xs[take]] = p[take]
        tex_tri[ys[take], xs[take]] = i
    np.savez(cache, pos=tex_pos, tri=tex_tri, key=np.array(key))


# ---------------------------------------------------------------- render helpers
def make_material(base_image, emissive_image, strength, linear_emissive=False):
    mat = bpy.data.materials.new(KEY)
    mat.use_nodes = True
    nt_ = mat.node_tree
    bsdf = next(n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(image, x, y):
        n = nt_.nodes.new("ShaderNodeTexImage")
        n.image = image
        n.location = (x, y)
        return n
    nt_.links.new(tex(base_image, -600, 300).outputs["Color"], bsdf.inputs["Base Color"])
    for name, socket in (("metallic", "Metallic"), ("roughness", "Roughness")):
        img = bpy.data.images.load(os.path.join(SRC_DIR, "%s_tex0_%s.png" % (SRC_ID, name)), check_existing=True)
        img.colorspace_settings.name = "Non-Color"
        nt_.links.new(tex(img, -600, 0).outputs["Color"], bsdf.inputs[socket])
    img = bpy.data.images.load(os.path.join(SRC_DIR, SRC_ID + "_tex0_normal.png"), check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    nm = nt_.nodes.new("ShaderNodeNormalMap")
    nt_.links.new(tex(img, -900, -300).outputs["Color"], nm.inputs["Color"])
    nt_.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if emissive_image is not None:
        if linear_emissive:
            emissive_image.colorspace_settings.name = "Non-Color"
        nt_.links.new(tex(emissive_image, -600, -600).outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = strength
    try:
        mat.emission_sampling = "NONE"   # as in the game: an emissive map shows itself and lights nothing else
    except (AttributeError, TypeError):
        pass
    return mat


def make_glow_only(emissive_image):
    mat = bpy.data.materials.new(KEY + "_glow_only")
    mat.use_nodes = True
    nt_ = mat.node_tree
    for n in list(nt_.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt_.nodes.remove(n)
    out = next(n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL")
    em = nt_.nodes.new("ShaderNodeEmission")
    t = nt_.nodes.new("ShaderNodeTexImage")
    t.image = emissive_image
    emissive_image.colorspace_settings.name = "Non-Color"
    nt_.links.new(t.outputs["Color"], em.inputs["Color"])
    nt_.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def setup_scene(dark):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 16 if (QUICK or PROBE) else 40
    sc.cycles.use_denoising = True
    sc.cycles.device = "CPU"
    sc.cycles.max_bounces = 4
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.get("w") or bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.012, 0.012, 0.016, 1) if dark else (0.75, 0.75, 0.75, 1)
    bg.inputs["Strength"].default_value = 0.25 if dark else 1.0
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    if dark:
        sc.cycles.max_bounces = 0
        sc.cycles.diffuse_bounces = 0
        sc.cycles.glossy_bounces = 0
    else:
        sc.cycles.diffuse_bounces = 4
        sc.cycles.glossy_bounces = 4
        for k, (d, e) in enumerate((((1, -1, 1.2), 3.0), ((-1, 1, 0.6), 1.5), ((-1, -1, 0.3), 1.5), ((1, 1, 0.5), 1.5))):
            ld = bpy.data.lights.new("sun%d" % k, "SUN")
            ld.energy = e
            lo = bpy.data.objects.new("sun%d" % k, ld)
            sc.collection.objects.link(lo)
            lo.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
    return sc


VIEW_LOG = {}


def shoot(path, center, direction, height, res=(700, 1000), up=(0, 1, 0)):
    """An orthographic picture: `center` and `direction` (towards the camera) in the weapon frame, `height` metres."""
    sc = bpy.context.scene
    cam = bpy.data.objects.get("cam")
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cam.data.ortho_scale = height * max(1.0, res[0] / res[1])
    d = W(direction).normalized()
    cam.location = W(center) + d * 4.0
    q = d.to_track_quat("Z", "Y")
    upv = W(up)
    cam_up = q @ Vector((0, 1, 0))
    cam_right = q @ Vector((1, 0, 0))
    roll = math.atan2(upv.dot(cam_right), upv.dot(cam_up))
    q = q @ Quaternion((0, 0, 1), -roll)
    cam.rotation_euler = q.to_euler()
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    r, u = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    # Blender -> weapon frame: (x, z, -y)
    VIEW_LOG[os.path.basename(path)] = {"center": list(center), "height": height, "res": list(res),
                                        "right": [r.x, r.z, -r.y], "up": [u.x, u.z, -u.y]}
    return path


def sheet(paths, out, cols=None, pad_to=None):
    imgs = []
    for p in paths:
        im = bpy.data.images.load(p)
        a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        imgs.append(a.reshape(im.size[1], im.size[0], 4))
        bpy.data.images.remove(im)
    cols = cols or len(imgs)
    rows = []
    for k in range(0, len(imgs), cols):
        row = imgs[k:k + cols]
        rows.append(np.concatenate(row, axis=1))
    wmax = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 0), (0, wmax - r.shape[1]), (0, 0))) for r in rows]
    full = np.concatenate(rows[::-1], axis=0)
    o = bpy.data.images.new("sheet", full.shape[1], full.shape[0], alpha=False)
    o.pixels.foreach_set(full.ravel())
    o.filepath_raw = out
    o.file_format = "PNG"
    o.save()
    bpy.data.images.remove(o)


def frame(direction, up=(0, 1, 0), margin=1.08, px=1000):
    """centre, height and resolution of a picture of the whole weapon from `direction`"""
    d = Vector(direction).normalized()
    u = Vector(up)
    u = (u - d * u.dot(d)).normalized()
    r = u.cross(d)
    corners = [Vector((x, y, z)) for x in (LO[0], HI[0]) for y in (LO[1], HI[1]) for z in (LO[2], HI[2])]
    ext_u = max(c.dot(u) for c in corners) - min(c.dot(u) for c in corners)
    ext_r = max(c.dot(r) for c in corners) - min(c.dot(r) for c in corners)
    height = ext_u * margin
    res_x = int(min(max(px * ext_r * margin / height, 320), 1500))
    if res_x > px:   # wider than tall: the height grows so that nothing is cut
        height = max(height, ext_r * margin * px / res_x)
    return tuple((LO + HI) / 2), height, (res_x // 2 * 2, px)


VIEWS = CFG.get("views", (("front", (1, 0, 0)), ("side", (0, 0, 1)), ("back", (-1, 0, 0)), ("threeq", (0.75, 0.25, 0.6))))

if PROBE:
    ob.data.materials.clear()
    ob.data.materials.append(make_material(base_img, None, 0))
    setup_scene(False)
    ps = []
    for n, d in (("xpos", (1, 0, 0)), ("xneg", (-1, 0, 0)), ("zpos", (0, 0, 1)), ("zneg", (0, 0, -1))):
        c, h, res = frame(d, px=1400)
        ps.append(shoot(os.path.join(WORK, "probe_%s.png" % n), c, d, h, res=res))
    c, h, res = frame((0, 1, 0), up=(0, 0, 1), px=900)
    shoot(os.path.join(WORK, "probe_top.png"), c, (0, 1, 0), h, res=res, up=(0, 0, 1))
    for n, c, d, h in CFG.get("probe_close", ()):
        shoot(os.path.join(WORK, "probe_close_%s.png" % n), c, d, h, res=(1100, 1100),
              up=(0, 0, 1) if abs(d[1]) > 0.9 else (0, 1, 0))
    with open(os.path.join(WORK, "views.json"), "w") as f:
        json.dump(VIEW_LOG, f)
    raise SystemExit(0)

# ---------------------------------------------------------------- the glow
covered = tex_tri >= 0
tex_n = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
tex_n[covered] = tri_n[tex_tri[covered]]
log("texels on the model: %.1f %%" % (100.0 * covered.mean()))


class Ctx:
    pass


C = Ctx()
C.key, C.cfg, C.size, C.log = KEY, CFG, SIZE, log
C.P, C.N, C.covered, C.base = tex_pos, tex_n, covered, base
C.PX, C.PY, C.PZ = tex_pos[..., 0], tex_pos[..., 1], tex_pos[..., 2]
C.w, C.tv, C.nt, C.lo, C.hi = w, tv, nt, LO, HI
C.work, C.save_px = WORK, save_px
C.bvh = BVHTree.FromPolygons([tuple(p) for p in w], [tuple(t_) for t_ in tv.reshape(nt, 3)])
C.Vector = Vector
r_, g_, b_ = base[..., 0], base[..., 1], base[..., 2]
mx, mn = np.maximum(np.maximum(r_, g_), b_), np.minimum(np.minimum(r_, g_), b_)
C.sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
C.lum = 0.3 * r_ + 0.59 * g_ + 0.11 * b_
C.r, C.g, C.b = r_.copy(), g_.copy(), b_.copy()

import weapon_glow  # noqa: E402
importlib.reload(weapon_glow)
result = weapon_glow.GLOW[CFG["glow"]](C)
# result: {"parts": [(name, rgb (S,S,3) linear float, level (S,S))...], "burn": (S,S) 0..1 or None, "notes": str}
parts = result["parts"]
facts = {"key": KEY, "length": round(float(HI[1] - LO[1]), 3), "box": [[round(float(v), 3) for v in LO], [round(float(v), 3) for v in HI]],
         "grip_from_butt": round(float(-LO[1]), 3), "scale": round(float(scale), 4), "glow": []}
emis = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
for name, rgb, lvl in parts:
    rgb = np.where(covered[..., None], rgb, 0).astype(np.float32)
    emis = np.maximum(emis, rgb)
    lit = covered & (rgb.max(-1) > 0.02)
    mxv = float(rgb.max()) if lit.any() else 0.0
    med = float(np.median(rgb.max(-1)[lit])) if lit.any() else 0.0
    # the lit area in square centimetres: each texel's share of its triangle's area is not known here; count texels
    facts["glow"].append({"part": name, "max": round(mxv, 2), "median": round(med, 2), "texels": int(lit.sum())})
    log("glow %-12s max %.2f, median of its lit texels %.2f, texels %d (above 1.0: %d)" % (
        name, mxv, med, int(lit.sum()), int((rgb.max(-1) > 1.0).sum())))
burn = result.get("burn")
# the glow spreads a few texels over the UV islands' rims, so smaller mip levels do not lose it at seams
known = covered.copy()
for _ in range(6):
    best = np.zeros_like(emis)
    any_ = np.zeros_like(known)
    for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        kn = np.roll(known, sh, (0, 1))
        cand_ = np.roll(np.where(known[..., None], emis, 0), sh, (0, 1))
        better = cand_.sum(-1) > best.sum(-1)
        best[better] = cand_[better]
        any_ |= kn
    newc = ~known & any_
    emis[newc] = best[newc]
    known |= newc
emis = emis.astype(np.float32)
np.save(os.path.join(TEX, "emissive_linear.npy"), emis)
if burn is not None:     # under the glow the base colour is burnt dark (the light comes from the emissive map)
    bk = np.clip(burn, 0, 1)[..., None]
    base[..., :3] = base[..., :3] * (1 - bk) + np.array(result.get("burn_colour", (0.03, 0.024, 0.02))) * bk
# the base colour spreads over the islands' rims too (smaller mip levels would pull in the black between islands)
kb = covered.copy()
for _ in range(8):
    acc = np.zeros_like(base[..., :3]); cnt = np.zeros((SIZE, SIZE), dtype=np.float32)
    for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        kn = np.roll(kb, sh, (0, 1))
        acc += np.roll(np.where(kb[..., None], base[..., :3], 0), sh, (0, 1)); cnt += kn
    newc = ~kb & (cnt > 0)
    base[..., :3][newc] = (acc / np.maximum(cnt, 1)[..., None])[newc]
    kb |= newc
save_px(base[..., :3], os.path.join(TEX, "base_color.png"))
save_px(to_srgb(emis), os.path.join(TEX, "emissive.png"))
fimg = bpy.data.images.new("emissive_float", SIZE, SIZE, alpha=False, float_buffer=True)
fimg.colorspace_settings.name = "Non-Color"
fimg.pixels.foreach_set(np.concatenate([emis, np.ones((SIZE, SIZE, 1), np.float32)], axis=-1).ravel())
fimg.filepath_raw = os.path.join(WORK, "emissive_float.exr")
fimg.file_format = "OPEN_EXR"
fimg.save()
glowing = covered & (emis.max(-1) > 0.02)
facts["glow_share"] = round(100.0 * float(glowing.sum()) / max(int(covered.sum()), 1), 2)
facts["notes"] = result.get("notes", "")
log("CHECK map max %s; glowing texels %d (%.2f %% of the model's texels), above 1.0: %d" % (
    np.round(emis.reshape(-1, 3).max(0), 3), int(glowing.sum()), facts["glow_share"], int((emis.max(-1) > 1.0).sum())))
with open(os.path.join(WORK, "facts.json"), "w") as f:
    json.dump(facts, f, indent=1)

# ---------------------------------------------------------------- extra geometry (a bow's string)
if result.get("extra_mesh"):
    result["extra_mesh"](ob, W)

# ---------------------------------------------------------------- material, export, pictures
base_out = bpy.data.images.load(os.path.join(TEX, "base_color.png"))
emis_png = bpy.data.images.load(os.path.join(TEX, "emissive.png"))
ob.data.materials.clear()
ob.data.materials.append(make_material(base_out, emis_png, 1.0))
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, KEY + ".glb"), export_format="GLB", use_selection=True)
log("wrote glb/%s.glb" % KEY)

if RENDER:
    emis_f = bpy.data.images.load(os.path.join(WORK, "emissive_float.exr"))
    ob.data.materials.clear()
    ob.data.materials.append(make_material(base_out, emis_f, 1.0, linear_emissive=True))
    lit_mat, glow_mat = ob.data.materials[0], make_glow_only(emis_f)
    for dark in (False, True):
        setup_scene(dark)
        ob.data.materials.clear()
        ob.data.materials.append(glow_mat if dark else lit_mat)
        tag = "dark" if dark else "light"
        ps = []
        for n, d in VIEWS:
            c, h, res = frame(d, px=900)
            ps.append(shoot(os.path.join(WORK, "%s_%s.png" % (tag, n)), c, d, h, res=res))
        sheet(ps, os.path.join(WORK, "%s_%s.png" % (KEY, tag)))
        cl = []
        for n, c, d, h in CFG.get("close", ()):
            cl.append(shoot(os.path.join(WORK, "%s_close_%s.png" % (tag, n)), c, d, h, res=(700, 700),
                            up=(0, 0, 1) if abs(d[1]) > 0.9 else (0, 1, 0)))
        if cl:
            sheet(cl, os.path.join(WORK, "%s_close_%s.png" % (KEY, tag)), cols=min(len(cl), 4))
        # the overview picture: one view, a fixed 5 px a centimetre would differ per weapon; the sheet scales them
        n, d = CFG.get("hero", ("hero", (0.85, 0.2, 0.5)))
        c, h, res = frame(d, px=900)
        shoot(os.path.join(WORK, "%s_hero.png" % tag), c, d, h, res=res)
    with open(os.path.join(WORK, "views.json"), "w") as f:
        json.dump(VIEW_LOG, f)
log("done")
