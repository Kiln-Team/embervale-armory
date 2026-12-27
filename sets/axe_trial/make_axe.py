"""Blender (headless): the Meshy wolf-head hand axe (A3 Howler Axe, tex1) made ready for the game, with an emissive map.

  blender --background --factory-startup --python make_axe.py -- [--probe] [--no-render]

Reads   ../meshy_text/A3_howler_axe/tex1/<id>.glb and its base_color / metallic / roughness / normal PNGs.
Writes  (next to this script)
  axe_trial.glb             the axe in the pack's weapon frame (as fit/hatchet.glb: grip at the origin, length along
                            glTF +y, cutting edge towards +z, thin in x), LENGTH metres long, emissive in its material
  tex_src/base_color.png    the base colour with the pale upper haft darkened to aged wood
  tex_src/emissive_linear.npy the emissive map as LINEAR float RGB (rows from the bottom, 2048): values above 1 are
                            meant (the mace trial's route: emissive_bc6h.py makes the game's BC6H float levels of it)
  tex_src/emissive.png      the same as an 8-bit sRGB picture, cut off at 1 (for viewing and for the glb)
  tex_src/emissive_mask.png the shapes alone (white = a part's full glow, whatever its level)
  axe_trial_views.png       front, side, back, 3/4 in normal light, the float map at strength 1
  axe_trial_dark.png        the same views of the emissive map ALONE (an emission-only material against a faint sky)
  work/                     close-ups and debug pictures (--probe: only close-ups of the untouched model);
                            work/dist5m_*.png: the axe at the size it has on a 1080p screen from 5 m (enlarged 6x)

How the glowing parts are found: every texel's place on the model is known (the UV triangles are rasterised into a
position map), so regions are chosen in model space (metres, the weapon frame) and not by guessing texture pixels:
  edge    texels within EDGE_MM of the outer arc of the blade's silhouette (y-z plane)
  eyes    the socket under the brow ridge on each side of the wolf head, found on the mesh as the deep crease there
          (ray-cast occlusion); an almond along the crease that covers it and the eyeball's dome
          (--eyes-only: stop after painting that candidate on a clay head, work/eye/candidate_sheet.png)
  runes   the orange studs of the base colour inside the carved strip on both faces of the upper haft
  jaws    texels inside the mouth's box that are hidden from the outside (ray-cast occlusion), faint
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.normpath(os.path.join(HERE, "..", "meshy_text", "A3_howler_axe", "tex1"))
SRC_ID = "01a2a3c8-3993-7588-9527-f00598469226"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROBE = "--probe" in argv
EYE_SHOTS = "--eye-shots" in argv   # render only the head close-ups (work/eye_closeups_*.png), not the other sheets
PUPIL = "--pupil" in argv           # a dark vertical slit pupil in each eye (tried, see EYE_PUPIL_MM)
EYES_ONLY = "--eyes-only" in argv   # find the eye sockets, paint them on a clay head (work/eye/candidate_*.png), stop
RENDER = "--no-render" not in argv

LENGTH = 0.80        # metres, butt spike to the top (the proven fit hatchet is 0.76)
GRIP_FROM_BUTT = 0.23  # the hand's place (the origin) above the spike's tip: in the leather wrap
EMBER = (1.0, 0x6a / 255.0, 0x14 / 255.0)  # #ff6a14, sRGB (the base colour's burn under the glow)
# the glow, LINEAR light values (1.0 = the most an 8-bit picture can say; the game's emissive maps are BC6H float).
# A part's level is its red channel. Game run 18 (all at 1.0): seen at night only, the eyes too small to make out;
# run 19 (the mace's orb at 4.0): clear by day and night.
EMBER_LIN = np.array([1.0, 0.1441, 0.0070])   # #ff6a14 as linear light
EDGE_HOT = np.array([1.0, 0.4342, 0.0296])    # #ffb030 as linear light: the very edge leans to yellow
EDGE_CORE_MM = 5.0   # full glow this near the cutting edge ...
EDGE_FADE_MM = 9.0   # ... fading out to here (run 18: 3 and 6)
EDGE_HOT_MM = 2.5    # the yellow lean fades out over this distance from the edge
EDGE_PEAK = 3.0
# the eyes are found on the mesh (section 4): the hollow under the brow ridge on each side of the head
EYE_RAY = 0.030      # a texel's hollowness = the share of its sky that the head itself hides within this distance
EYE_HOLLOW = 0.30    # texels more hidden than this are the socket's crease (the eyeball's dome in it is open)
EYE_MIN_HALF = (0.0078, 0.0040)   # the almond is at least this (half length, half height): run 18's oval x 1.5
EYE_MAX_HALF = (0.0125, 0.0062)
EYE_SHRINK = 0.60    # the glowing eye against the whole socket's almond: the eyeball and a little of the crease,
                     # so dark metal lids frame it all round (the full almond read as a flat sticker)
EYE_RIM = 0.5        # the level at the eye's rim, deep ember red; EYE_PEAK is the core's
EYE_CORE_SHIFT = 0.22  # the hot core sits this share of the half length towards the inner corner (the snout)
EYE_PUPIL_MM = 0.9   # --pupil: the slit's width
EYE_SCORCH = 0.85    # how much darker the base colour is under the eye; a soot ring fades out round it
JAW_FRONT = 0.10     # the mouth's glow at the teeth, as a share of JAW_PEAK deep in the throat
EYE_LIFT = 0.35      # the almond's middle sits this share of its half height above the crease (the lower lid's rim)
EYE_PEAK = 4.0
JAW_PEAK = 0.8
RUNE_PEAK = 2.0      # the haft's cut-outs
JAW_BURN = 0.30      # the jaws' share in the mask that burns the base colour dark
SIZE = 2048

WORK = os.path.join(HERE, "work")
TEX = os.path.join(HERE, "tex_src")
os.makedirs(WORK, exist_ok=True)
os.makedirs(TEX, exist_ok=True)


def log(*a):
    print("AXE", *a)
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
ob.name = "axe_trial"
me = ob.data

nv = len(me.vertices)
co = np.empty(nv * 3, dtype=np.float64)
me.vertices.foreach_get("co", co)
co = co.reshape(nv, 3)
# Blender (x, y, z) -> the file's glTF (x, y, z) = (x, z, -y): Meshy's axe stands along y, blade and wolf along x
m = np.stack([co[:, 0], co[:, 2], -co[:, 1]], axis=1)
# which x side is the blade: the thin, far-reaching side (the wolf head is thick)
far = np.abs(m[:, 0]) > 0.6 * np.abs(m[:, 0]).max()
neg, pos = far & (m[:, 0] < 0), far & (m[:, 0] > 0)
thick_neg = np.ptp(m[neg, 2]) if neg.any() else 9
thick_pos = np.ptp(m[pos, 2]) if pos.any() else 9
blade_sign = -1.0 if thick_neg < thick_pos else 1.0
log("blade on the file's %sx side (thickness there %.3f, other side %.3f)" % ("-" if blade_sign < 0 else "+",
                                                                             min(thick_neg, thick_pos),
                                                                             max(thick_neg, thick_pos)))
scale = LENGTH / np.ptp(m[:, 1])
# a quarter turn about y (no mirror): edge -> +z, thin -> x
w = np.stack([-blade_sign * m[:, 2], m[:, 1], blade_sign * m[:, 0]], axis=1) * scale
# the haft's axis: the middle of the leather wrap's cross-section (a slice at the grip)
w[:, 1] -= w[:, 1].min() + GRIP_FROM_BUTT
sl = np.abs(w[:, 1]) < 0.04
axis_x = (w[sl, 0].min() + w[sl, 0].max()) / 2
axis_z = (w[sl, 2].min() + w[sl, 2].max()) / 2
w[:, 0] -= axis_x
w[:, 2] -= axis_z
haft_r = max(np.ptp(w[sl, 0]), np.ptp(w[sl, 2])) / 2
log("scale %.4f, haft radius at the grip %.4f m, box x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (
    scale, haft_r, w[:, 0].min(), w[:, 0].max(), w[:, 1].min(), w[:, 1].max(), w[:, 2].min(), w[:, 2].max()))
# weapon frame (glTF) -> Blender: (x, -z, y)
me.vertices.foreach_set("co", np.stack([w[:, 0], -w[:, 2], w[:, 1]], axis=1).ravel())
me.update()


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
    img.pixels.foreach_get(px)  # as stored for 8-bit files (no conversion), rows from the bottom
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


def vnoise(P, cell, seed):
    """smooth value noise in model space (no UV seams): P (N, 3) metres -> (N,) in 0..1"""
    q = P.astype(np.float64) / cell
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(P))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = np.sin((i[:, 0] + dx) * 127.1 + (i[:, 1] + dy) * 311.7 + (i[:, 2] + dz) * 74.7 + seed) * 43758.5453
                h = h - np.floor(h)
                wgt = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += h * wgt
    return out


def coal_rgb(level):
    """A glow level (the red channel, linear) -> linear RGB of a burning coal: deep ember red when faint, amber in
    the middle, yellow-white at the hottest."""
    level = np.asarray(level, dtype=np.float64)[..., None]
    red, amber, white = np.array([1.0, 0.045, 0.001]), np.array([1.0, 0.22, 0.012]), np.array([1.0, 0.68, 0.26])
    t1 = np.clip((level - 0.4) / 1.4, 0, 1)
    t2 = np.clip((level - 1.8) / 2.2, 0, 1) ** 1.3
    return level * ((red * (1 - t1) + amber * t1) * (1 - t2) + white * t2)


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
tri_uv = uvl[tl].reshape(nt, 3, 2) * SIZE - 0.5   # pixel centres at integers
tri_p = w[tv].reshape(nt, 3, 3)
tri_n = np.cross(tri_p[:, 1] - tri_p[:, 0], tri_p[:, 2] - tri_p[:, 0])
tri_n /= np.maximum(np.linalg.norm(tri_n, axis=1, keepdims=True), 1e-12)

cache = os.path.join(WORK, "texel_pos.npz")
if os.path.exists(cache) and np.load(cache)["key"].tolist() == [nt, LENGTH, GRIP_FROM_BUTT]:
    z = np.load(cache)
    tex_pos, tex_tri = z["pos"], z["tri"]
else:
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
        eps = -0.75 / max(abs(den) ** 0.5, 1.0)  # a little over the triangle's rim: no holes along UV seams
        inside = (l0 >= eps) & (l1 >= eps) & (l2 >= eps)
        strict = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        take = inside & (strict | (tex_tri[ys, xs] < 0))
        if not take.any():
            continue
        p = l0[..., None] * tri_p[i, 0] + l1[..., None] * tri_p[i, 1] + l2[..., None] * tri_p[i, 2]
        tex_pos[ys[take], xs[take]] = p[take]
        tex_tri[ys[take], xs[take]] = i
    np.savez(cache, pos=tex_pos, tri=tex_tri, key=np.array([nt, LENGTH, GRIP_FROM_BUTT]))
covered = tex_tri >= 0
log("texels on the model: %.1f %%" % (100.0 * covered.mean()))
PX, PY, PZ = tex_pos[..., 0], tex_pos[..., 1], tex_pos[..., 2]
tex_n = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
tex_n[covered] = tri_n[tex_tri[covered]]

r, g, b = base[..., 0], base[..., 1], base[..., 2]
mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
lum = 0.3 * r + 0.59 * g + 0.11 * b
radial = np.sqrt(PX ** 2 + PZ ** 2)

# ---------------------------------------------------------------- render helpers
def make_material(base_image, emissive_image, strength, linear_emissive=False):
    mat = bpy.data.materials.new("axe_trial")
    mat.use_nodes = True
    nt_ = mat.node_tree
    bsdf = next(n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(image, x, y):
        n = nt_.nodes.new("ShaderNodeTexImage")
        n.image = image
        n.location = (x, y)
        return n
    t = tex(base_image, -600, 300)
    nt_.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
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
    # as in the game: an emissive map shows itself and lights nothing else
    try:
        mat.emission_sampling = "NONE"
    except (AttributeError, TypeError):
        pass
    return mat


def make_glow_only(emissive_image):
    """The emissive map and nothing else: no surface that could catch light, so what shows is what glows."""
    mat = bpy.data.materials.new("axe_trial_glow_only")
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
    sc.cycles.samples = 48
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
        # no bounce light: what is seen is only what glows itself (and the faint sky)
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
    cam.data.ortho_scale = height * max(1.0, res[0] / res[1])
    d = W(direction).normalized()
    cam.location = W(center) + d * 3.0
    q = d.to_track_quat("Z", "Y")
    cam.rotation_euler = q.to_euler()
    # roll so the weapon's +y is up in the picture
    upv = W(up)
    cam_up = q @ Vector((0, 1, 0))
    cam_right = q @ Vector((1, 0, 0))
    roll = math.atan2(upv.dot(cam_right), upv.dot(cam_up))
    cam.rotation_euler = (q @ __import__("mathutils").Quaternion((0, 0, 1), -roll)).to_euler()
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    return path


def sheet(paths, out, cols=None):
    imgs = []
    for p in paths:
        im = bpy.data.images.load(p)
        a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        imgs.append(a.reshape(im.size[1], im.size[0], 4))
    cols = cols or len(imgs)
    rows = []
    for k in range(0, len(imgs), cols):
        rows.append(np.concatenate(imgs[k:k + cols], axis=1))
    full = np.concatenate(rows[::-1], axis=0)
    o = bpy.data.images.new("sheet", full.shape[1], full.shape[0], alpha=False)
    o.pixels.foreach_set(full.ravel())
    o.filepath_raw = out
    o.file_format = "PNG"
    o.save()


top = float(w[:, 1].max())
VIEWS = (("front", (1, 0, 0)), ("side", (0, 0, 1)), ("back", (-1, 0, 0)), ("threeq", (0.75, 0.25, 0.6)))
CLOSE = (("head_front", (0, top - 0.09, -0.03), (1, 0, 0), 0.24), ("head_back", (0, top - 0.09, -0.03), (-1, 0, 0), 0.24),
         ("muzzle", (0, top - 0.09, -0.08), (0, 0, -1), 0.18), ("head_below", (0, top - 0.09, -0.08), (0.3, -1, -0.6), 0.2),
         ("haft_front", (0, top - 0.28, 0), (1, 0, 0), 0.30), ("haft_back", (0, top - 0.28, 0), (-1, 0, 0), 0.30),
         ("blade", (0, top - 0.13, 0.11), (1, 0.0, 0.25), 0.34), ("edge_on", (0, top - 0.13, 0.11), (0.25, 0, 1), 0.34))

if PROBE:
    ob.data.materials.clear()
    ob.data.materials.append(make_material(base_img, None, 0))
    setup_scene(False)
    ps = [shoot(os.path.join(WORK, "probe_%s.png" % n), c, d, h, res=(700, 700)) for n, c, d, h in CLOSE]
    sheet(ps, os.path.join(WORK, "probe_closeups.png"), cols=4)
    zc = (0, top - 0.075, -0.085)
    ps = [shoot(os.path.join(WORK, "zoom_%s.png" % n), zc, d, 0.14, res=(900, 900))
          for n, d in (("xpos", (1, 0, 0)), ("xneg", (-1, 0, 0)))]
    sheet(ps, os.path.join(WORK, "probe_zoom.png"))
    raise SystemExit(0)

# ---------------------------------------------------------------- regions (weapon frame, metres)
def smooth01(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


metal = sat < 0.22
# measured on the close-ups (work/probe_*.png, orthographic, so picture pixels are metres)
HEAD = covered & (PZ < -0.040) & (PY > top - 0.17)                    # the wolf head, beyond the haft's socket
UPPER_HAFT = covered & (radial < 0.050) & (PY > top - 0.42) & (PY < top - 0.115)  # collar down to the wrap's band
TOP_DISC = covered & (radial < 0.045) & (PY > top - 0.03) & (tex_n[..., 1] > 0.5)
STRIP = covered & (np.abs(PZ) < 0.016) & (PY > top - 0.372) & (PY < top - 0.162) & (np.abs(PX) > 0.008)

# --- 1. the base colour: pale bare wood -> aged dark wood; tan paint on the wolf's metal -> metal
wood = (UPPER_HAFT | TOP_DISC) & ~metal
dark_ref = wood & (PY > top - 0.40) & (PY < top - 0.34) & (np.abs(PZ) > 0.018)   # the haft's dark part, beside the strip
pale_ref = wood & (PY > top - 0.24) & (PY < top - 0.16) & (np.abs(PZ) > 0.018)
D = np.array([np.median(base[..., k][dark_ref]) for k in range(3)])
L_dark, L_pale = float(np.median(lum[dark_ref])), float(np.median(lum[pale_ref]))
log("dark wood %s (lum %.3f), pale wood lum %.3f, texels: wood %d" % (np.round(D * 255), L_dark, L_pale, wood.sum()))
t = smooth01(lum, L_dark * 1.15, L_dark + 0.45 * (L_pale - L_dark)) * wood
grain = np.clip(lum / L_pale, 0.55, 1.25) ** 1.3          # the pale wood's own grain, kept as light and dark
for k in range(3):
    base[..., k] = base[..., k] * (1 - t) + (D[k] * 1.05 * grain) * t
head_tan = HEAD & (sat > 0.25) & (lum > 0.2)
metal_ref = HEAD & metal
L_metal = float(np.median(lum[metal_ref]))
L_tan = float(np.median(lum[head_tan])) if head_tan.any() else 1.0
log("wolf head: %d tan texels made metal (lum %.3f -> %.3f)" % (head_tan.sum(), L_tan, L_metal))
tw = smooth01(sat, 0.18, 0.32) * (HEAD & (lum > 0.15))
grey = np.clip(lum * (L_metal / max(L_tan, 1e-3)), 0, 1)
for k in range(3):
    base[..., k] = base[..., k] * (1 - tw) + grey * tw

# --- 2. the cutting edge: the outer arc of the blade's silhouette in the y-z plane
ybin = np.round(w[:, 1] / 0.001).astype(int)
y0b = ybin.min()
zmax = np.full(ybin.max() - y0b + 1, -9.0)
np.maximum.at(zmax, ybin - y0b, w[:, 2])
ys_arc = (np.arange(len(zmax)) + y0b) * 0.001
ok = zmax > 0.06
for _ in range(3):  # a running maximum over 3 mm closes bins the mesh's vertices skip
    zmax = np.maximum(zmax, np.maximum(np.roll(zmax, 1), np.roll(zmax, -1)))
arc_y, arc_z = ys_arc[ok], zmax[ok]
# denser points along the arc
dd = np.concatenate([[0], np.cumsum(np.hypot(np.diff(arc_y), np.diff(arc_z)))])
ss = np.arange(0, dd[-1], 0.0004)
arc = np.stack([np.interp(ss, dd, arc_y), np.interp(ss, dd, arc_z)], axis=1).astype(np.float32)
log("edge arc: y %.3f..%.3f, %.3f m long, reach z %.3f" % (arc_y.min(), arc_y.max(), dd[-1], arc_z.max()))
cand = covered & (PZ > 0.05) & (PY > arc_y.min() - 0.01) & (PY < arc_y.max() + 0.01)
cand &= PZ > np.interp(PY, arc_y, arc_z) - 0.03
ci = np.argwhere(cand)
cp = np.stack([PY[cand], PZ[cand]], axis=1)
dist = np.empty(len(cp), dtype=np.float32)
for s in range(0, len(cp), 20000):
    q = cp[s:s + 20000]
    dist[s:s + 20000] = np.sqrt(((q[:, None, :] - arc[None, :, :]) ** 2).sum(-1).min(1))
edge = np.zeros((SIZE, SIZE), dtype=np.float32)
edge[ci[:, 0], ci[:, 1]] = 1 - smooth01(dist, EDGE_CORE_MM / 1000.0, EDGE_FADE_MM / 1000.0)
edge_hot = np.zeros((SIZE, SIZE), dtype=np.float32)
edge_hot[ci[:, 0], ci[:, 1]] = 1 - smooth01(dist, 0.0005, EDGE_HOT_MM / 1000.0)

# --- 3. the runes: the cut-outs of the metal fretwork strip on both faces of the upper haft (enclosed by metal)
runes = np.zeros((SIZE, SIZE), dtype=np.float32)
CELL = 0.0003
for side in (1, -1):
    sel = STRIP & (PX * side > 0)
    gy = np.round((PY[sel] - (top - 0.372)) / CELL).astype(int)
    gz = np.round((PZ[sel] + 0.016) / CELL).astype(int)
    H, Wd = gy.max() + 1, gz.max() + 1
    cnt = np.zeros((H, Wd)); met = np.zeros((H, Wd))
    np.add.at(cnt, (gy, gz), 1); np.add.at(met, (gy, gz), metal[sel])
    known = cnt > 0
    is_metal = np.where(known, met / np.maximum(cnt, 1) > 0.5, False)
    for _ in range(4):  # cells no texel fell into take a neighbour's answer
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            kn, im = np.roll(known, sh, (0, 1)), np.roll(is_metal, sh, (0, 1))
            fillc = ~known & kn
            is_metal[fillc] = im[fillc]
            known = known | fillc
    # metal grown by one cell: no leaking through a one-cell crack
    wall = is_metal.copy()
    for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        wall |= np.roll(is_metal, sh, (0, 1))
    open_ = ~wall
    reach = np.zeros_like(open_)
    reach[0, :] = reach[-1, :] = reach[:, 0] = reach[:, -1] = True
    reach &= open_
    while True:
        grow = reach.copy()
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            grow |= np.roll(reach, sh, (0, 1))
        grow &= open_
        if (grow == reach).all():
            break
        reach = grow
    gap = ~is_metal & ~reach
    # the cell next to the outside (the grown wall's rim) is not a gap
    near_out = reach.copy()
    for _ in range(2):
        g2 = near_out.copy()
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            g2 |= np.roll(near_out, sh, (0, 1))
        near_out = g2
    gap &= ~near_out
    # crumbs go: only cut-outs that survive losing a two-cell rim stay (then they get the rim back)
    core = gap.copy()
    for _ in range(2):
        c2 = core.copy()
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            c2 &= np.roll(core, sh, (0, 1))
        core = c2
    for _ in range(3):
        c2 = core.copy()
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            c2 |= np.roll(core, sh, (0, 1))
        core = c2
    gap &= core
    log("rune strip, face %+d: %d x %d cells, %.1f %% metal, %.1f %% cut-outs" % (side, H, Wd, 100 * is_metal.mean(),
                                                                                 100 * gap.mean()))
    dbg = np.zeros((H, Wd, 3), dtype=np.float32)
    dbg[is_metal] = (0.5, 0.5, 0.5); dbg[reach] = (0.1, 0.1, 0.4); dbg[gap] = (1, 0.4, 0.1)
    save_px(np.repeat(np.repeat(dbg.transpose(1, 0, 2), 2, 0), 2, 1), os.path.join(WORK, "strip_face%s.png" % ("p" if side > 0 else "n")))
    idx = np.argwhere(sel)
    runes[idx[:, 0], idx[:, 1]] = gap[gy, gz] & ~metal[sel]

# --- 4. the eyes: the socket under the brow ridge on each side, found on the mesh
# (The first version put ovals on a dark crease that Meshy PAINTED on the brow, 14 mm too high; the sculpted eye is a
# small dome in a hollow below the brow ridge, above the cheek.) Where to look: the head's sides between the crown
# and the mouth, behind the muzzle. In there the socket is the one deep crease: texels whose sky is hidden by the head
# itself (brow above, lid rim below). The almond is laid along that crease's long axis and covers crease and eyeball.
bvh = BVHTree.FromPolygons([tuple(p) for p in w], [tuple(t_) for t_ in tv.reshape(nt, 3)])
rng = np.random.default_rng(7)
dirs64 = rng.normal(size=(64, 3)); dirs64 /= np.linalg.norm(dirs64, axis=1, keepdims=True)
EYE_SEARCH = HEAD & (np.abs(PX) > 0.010) & (PY > top - 0.062) & (PY < top - 0.040) & (PZ < -0.078) & (PZ > -0.108)
ei = np.argwhere(EYE_SEARCH)
hol = np.zeros(len(ei), dtype=np.float32)
for k, (yy, xx) in enumerate(ei):
    p = Vector(tex_pos[yy, xx].tolist()); n = Vector(tex_n[yy, xx].tolist())
    hit = tot = 0
    for d in dirs64:
        dv = Vector(d.tolist())
        if dv.dot(n) < 0.1:
            continue
        tot += 1
        if bvh.ray_cast(p + n * 0.0003, dv, EYE_RAY)[0] is not None:
            hit += 1
    hol[k] = hit / max(tot, 1)
hollow = np.zeros((SIZE, SIZE), dtype=np.float32)
hollow[ei[:, 0], ei[:, 1]] = hol
eyes = np.zeros((SIZE, SIZE), dtype=np.float32)        # the eye's shape, 0..1 with a soft rim
eye_level = np.zeros((SIZE, SIZE), dtype=np.float32)   # its glow, linear
soot = np.zeros((SIZE, SIZE), dtype=np.float32)        # the ring of soot round it, 0..1
EYE_FOUND = {}
for side in (1, -1):
    sel = EYE_SEARCH & (PX * side > 0) & (hollow > EYE_HOLLOW)
    assert sel.sum() > 200, "no eye socket found on side %+d" % side
    wt = (hollow[sel] - EYE_HOLLOW).astype(np.float64)
    q = np.stack([PY[sel], PZ[sel]], axis=1).astype(np.float64)
    cen = (q * wt[:, None]).sum(0) / wt.sum()
    cov = ((q - cen).T * wt) @ (q - cen) / wt.sum()
    val, vec = np.linalg.eigh(cov)
    ax = vec[:, 1] * (-1 if vec[1, 1] > 0 else 1)          # the long axis (y, z), pointing to the snout (-z)
    up = np.array([-ax[1], ax[0]]); up *= 1 if up[0] > 0 else -1   # across it, towards the brow (+y)
    half = (float(np.clip(2.0 * math.sqrt(val[1]), EYE_MIN_HALF[0], EYE_MAX_HALF[0])),
            float(np.clip(2.0 * math.sqrt(val[0]) + 0.002, EYE_MIN_HALF[1], EYE_MAX_HALF[1])))
    socket_half = half
    half = (half[0] * EYE_SHRINK, half[1] * EYE_SHRINK)
    # the crease is the socket's lower rim (the lid under the eyeball): the almond's middle sits a little above it
    cen = cen + up * (socket_half[1] * EYE_LIFT)
    depth = float(np.median(np.abs(PX[sel])))
    dy_, dz_ = PY - cen[0], PZ - cen[1]
    along = dy_ * ax[0] + dz_ * ax[1]
    across = dy_ * up[0] + dz_ * up[1]
    lens = np.clip(1 - (along / half[0]) ** 2, 1e-4, 1)      # an almond: two arcs that meet in a point at each end
    e = np.where(np.abs(along) < half[0], np.abs(across) / (half[1] * lens), 9.0)
    on_side = HEAD & (PX * side > 0.004) & (tex_n[..., 0] * side > 0.10) & (np.abs(np.abs(PX) - depth) < 0.010)
    # a coal seen through a slit: the hot core a little towards the inner corner, falling to deep red at the rim; the
    # rim itself fades out over a few texels (no outline), and the whole is mottled
    shape = (1 - smooth01(e, 0.62, 1.12)) * on_side
    rc = np.sqrt(((along - EYE_CORE_SHIFT * half[0]) / (0.80 * half[0])) ** 2 + (across / (0.85 * half[1])) ** 2)
    heat = (1 - smooth01(rc, 0.0, 1.0)) ** 1.4
    near = on_side & (np.abs(along) < 2.2 * half[0]) & (np.abs(across) < 2.6 * half[1])
    ni = np.argwhere(near)
    Pn = tex_pos[near]
    mott = np.zeros((SIZE, SIZE))
    mott[ni[:, 0], ni[:, 1]] = 0.65 * vnoise(Pn, 0.0011, 3.0 + side) + 0.35 * vnoise(Pn, 0.0004, 11.0 + side)
    lvl = (EYE_RIM + (EYE_PEAK - EYE_RIM) * heat) * (0.55 + 0.9 * mott)
    lvl = np.minimum(lvl, EYE_PEAK)
    if PUPIL:
        slit = (1 - smooth01(np.abs(along - EYE_CORE_SHIFT * half[0]), 0.35 * EYE_PUPIL_MM / 1000, 0.75 * EYE_PUPIL_MM / 1000))
        slit *= 1 - smooth01(np.abs(across), 0.70 * half[1], 0.95 * half[1])
        lvl = lvl * (1 - 0.93 * slit)
    take = shape > eyes
    eye_level = np.where(take, lvl * shape, eye_level).astype(np.float32)
    eyes = np.maximum(eyes, shape)
    # soot: outside the eye, fading out at about twice its size
    es = np.sqrt((along / half[0]) ** 2 + (across / half[1]) ** 2)
    ring = (1 - smooth01(es, 1.0, 2.1)) * near * (0.6 + 0.8 * mott)
    soot = np.maximum(soot, np.clip(ring, 0, 1))
    EYE_FOUND[side] = (cen, ax, half, depth)
    log("eye, side %+d: the glow is %.1f x %.1f mm (the socket's almond %.1f x %.1f mm)" % (
        side, 2000 * half[0], 2000 * half[1], 2000 * socket_half[0], 2000 * socket_half[1]))
    log("eye socket, side %+d: %d crease texels of %d searched; almond centre y top-%.4f z %.4f (|x| about %.4f), "
        "axis (y %.3f, z %.3f) = %.0f degrees down to the snout, half length %.4f, half height %.4f m" % (
            side, int(sel.sum()), int((EYE_SEARCH & (PX * side > 0)).sum()), top - cen[0], cen[1], depth, ax[0], ax[1],
            math.degrees(math.atan2(-ax[0], -ax[1])), half[0], half[1]))
log("eyes: the two sides' centres differ by %.1f mm in y, %.1f mm in z" % (
    1000 * abs(EYE_FOUND[1][0][0] - EYE_FOUND[-1][0][0]), 1000 * abs(EYE_FOUND[1][0][1] - EYE_FOUND[-1][0][1])))

if EYES_ONLY:
    # the candidate on a clay head, before anything is built: the almond bright, the crease it was found by darker
    cand_px = np.zeros((SIZE, SIZE, 3), dtype=np.float32) + 0.55
    cr = (hollow > EYE_HOLLOW)
    cand_px[cr] = (0.15, 0.25, 0.9)
    m3 = eyes[..., None]
    cand_px = cand_px * (1 - m3) + np.array([1.0, 0.25, 0.0], dtype=np.float32) * m3
    ED = os.path.join(WORK, "eye")
    os.makedirs(ED, exist_ok=True)
    cimg = save_px(cand_px, os.path.join(ED, "candidate_tex.png"))
    cimg = bpy.data.images.load(os.path.join(ED, "candidate_tex.png"))
    cm = bpy.data.materials.new("clay")
    cm.use_nodes = True
    cb = next(n for n in cm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    ct = cm.node_tree.nodes.new("ShaderNodeTexImage")
    ct.image = cimg
    cm.node_tree.links.new(ct.outputs["Color"], cb.inputs["Base Color"])
    cb.inputs["Roughness"].default_value = 0.8
    ob.data.materials.clear()
    ob.data.materials.append(cm)
    setup_scene(False)
    hc = (0, top - 0.06, -0.095)
    ps = [shoot(os.path.join(ED, "candidate_%s.png" % n), hc, d_, 0.13, res=(800, 800))
          for n, d_ in (("front", (0, 0, -1)), ("front_above", (0, 0.5, -1)), ("threeq_p", (0.7, 0.15, -0.7)),
                        ("threeq_n", (-0.7, 0.15, -0.7)), ("side_p", (1, 0, 0)), ("side_n", (-1, 0, 0)))]
    sheet(ps, os.path.join(ED, "candidate_sheet.png"), cols=3)
    log("eyes only: wrote work/eye/candidate_sheet.png")
    raise SystemExit(0)

# --- 5. inside the jaws: texels in the mouth's box that the outside does not see
MOUTH = HEAD & (PY > top - 0.106) & (PY < top - 0.074) & (PZ < -0.080) & (PZ > -0.122) & (np.abs(PX) < 0.014)
rng = np.random.default_rng(7)
dirs = rng.normal(size=(24, 3)); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
mi = np.argwhere(MOUTH)
occ = np.zeros(len(mi), dtype=np.float32)
for k, (yy, xx) in enumerate(mi):
    p = Vector(tex_pos[yy, xx].tolist()); n = Vector(tex_n[yy, xx].tolist())
    hit = tot = 0
    for d in dirs:
        dv = Vector(d.tolist())
        if dv.dot(n) < 0.15:
            continue
        tot += 1
        if bvh.ray_cast(p + n * 0.0004, dv, 0.08)[0] is not None:
            hit += 1
    occ[k] = hit / max(tot, 1)
jaws = np.zeros((SIZE, SIZE), dtype=np.float32)
jaws[mi[:, 0], mi[:, 1]] = smooth01(occ, 0.55, 0.85)
# not a flat fill: brightest deep in the throat (the back of the mouth's box), dark towards the teeth, mottled; the
# teeth are open to the outside (and metal in the base colour) and stay out of it
jz = tex_pos[mi[:, 0], mi[:, 1], 2]
deep = smooth01(jz, -0.114, -0.088)
jm = 0.6 * vnoise(tex_pos[mi[:, 0], mi[:, 1]], 0.0016, 5.0) + 0.4 * vnoise(tex_pos[mi[:, 0], mi[:, 1]], 0.0006, 9.0)
not_tooth = 1 - smooth01(lum[mi[:, 0], mi[:, 1]], 0.42, 0.60) * (sat[mi[:, 0], mi[:, 1]] < 0.22)
jaw_level = np.zeros((SIZE, SIZE), dtype=np.float32)
jaw_level[mi[:, 0], mi[:, 1]] = (JAW_PEAK * smooth01(occ, 0.55, 0.85) * (JAW_FRONT + (1 - JAW_FRONT) * deep ** 1.6)
                                  * (0.55 + 0.9 * jm) * not_tooth)
jaw_level = np.minimum(jaw_level, JAW_PEAK)
log("texels: edge %d, runes %d, eyes %d, jaws %d of %d in the mouth's box" % ((edge > 0.5).sum(), (runes > 0.5).sum(),
                                                                         (eyes > 0.5).sum(), (jaws > 0.5).sum(), len(mi)))

# ---------------------------------------------------------------- the emissive map (linear float) and the base colour
edge_rgb = (EDGE_PEAK * edge)[..., None] * (EMBER_LIN * (1 - edge_hot[..., None]) + EDGE_HOT * edge_hot[..., None])
parts = (edge_rgb, (RUNE_PEAK * runes)[..., None] * EMBER_LIN, coal_rgb(eye_level), coal_rgb(jaw_level))
emis = np.maximum.reduce(parts)     # where two parts meet (eye over jaw) the brighter one shows
mask = np.maximum(np.maximum(edge, runes), np.maximum(eyes, jaws * JAW_BURN))
burn_mask = np.maximum(edge, runes)     # eyes and mouth are scorched instead (below)
for name, lvl in (("edge", EDGE_PEAK * edge), ("runes", RUNE_PEAK * runes), ("eyes", eye_level), ("jaws", jaw_level)):
    lit_ = covered & (lvl > 0.02)
    log("glow %-5s linear red: max %.2f, median of its lit texels %.2f, texels %d (above 1.0: %d)" % (
        name, float(lvl[covered].max()), float(np.median(lvl[lit_])) if lit_.any() else 0, int(lit_.sum()),
        int((covered & (lvl > 1.0)).sum())))
# the glow spreads a few texels over the UV islands' rims, so smaller mip levels do not lose it at seams
known = covered.copy()
for _ in range(6):
    best = np.zeros_like(emis)
    bestm = np.zeros_like(mask)
    bestb = np.zeros_like(mask)
    any_ = np.zeros_like(known)
    for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        kn = np.roll(known, sh, (0, 1))
        cand_ = np.roll(np.where(known[..., None], emis, 0), sh, (0, 1))
        better = cand_.sum(-1) > best.sum(-1)
        best[better] = cand_[better]
        bestm = np.maximum(bestm, np.roll(np.where(known, mask, 0), sh, (0, 1)))
        bestb = np.maximum(bestb, np.roll(np.where(known, burn_mask, 0), sh, (0, 1)))
        any_ |= kn
    newc = ~known & any_
    emis[newc] = best[newc]
    mask[newc] = bestm[newc]
    burn_mask[newc] = bestb[newc]
    known |= newc
emis = emis.astype(np.float32)
np.save(os.path.join(TEX, "emissive_linear.npy"), emis)
# under the glow the base colour is burnt dark, as the game's glowing parts are (light comes from the emissive map)
burn = np.clip(burn_mask, 0, 1)[..., None] * 0.6
base[..., :3] = base[..., :3] * (1 - burn) + np.array(EMBER) * 0.25 * burn
# eyes and mouth: scorched dark metal under the glow (no orange paint), a faint ring of soot round each eye
scorch = np.clip(np.maximum(eyes * EYE_SCORCH, np.maximum(soot * 0.45, jaws * 0.55)), 0, 1)[..., None]
base[..., :3] = base[..., :3] * (1 - scorch) + np.array([0.030, 0.024, 0.020]) * scorch

save_px(base[..., :3], os.path.join(TEX, "base_color.png"))
save_px(to_srgb(emis), os.path.join(TEX, "emissive.png"))
save_px(mask, os.path.join(TEX, "emissive_mask.png"), srgb=False)
# for Blender's pictures: the float map as it is
fimg = bpy.data.images.new("emissive_float", SIZE, SIZE, alpha=False, float_buffer=True)
fimg.colorspace_settings.name = "Non-Color"
fimg.pixels.foreach_set(np.concatenate([emis, np.ones((SIZE, SIZE, 1), np.float32)], axis=-1).ravel())
fimg.filepath_raw = os.path.join(WORK, "emissive_float.exr")
fimg.file_format = "OPEN_EXR"
fimg.save()
# checks in numbers: nothing glows outside the four parts' places
glow = covered & (emis.sum(-1) > 0)
stray = glow & ~(cand | STRIP | HEAD)
log("CHECK map max %s; glowing texels %d (%.2f %% of the map), above 1.0: %d; outside blade edge, haft strip and wolf head: %d" % (
    np.round(emis.reshape(-1, 3).max(0), 3), int(glow.sum()), 100.0 * glow.mean(), int((emis.max(-1) > 1.0).sum()),
    int(stray.sum())))

# ---------------------------------------------------------------- material, export, pictures
base_out = bpy.data.images.load(os.path.join(TEX, "base_color.png"))
emis_png = bpy.data.images.load(os.path.join(TEX, "emissive.png"))
ob.data.materials.clear()
ob.data.materials.append(make_material(base_out, emis_png, 1.0))
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "axe_trial.glb"), export_format="GLB", use_selection=True)
log("wrote axe_trial.glb")

if RENDER:
    # the pictures use the float map at strength 1: the light values that go into the game's texture
    emis_f = bpy.data.images.load(os.path.join(WORK, "emissive_float.exr"))
    ob.data.materials.clear()
    ob.data.materials.append(make_material(base_out, emis_f, 1.0, linear_emissive=True))
    lit_mat, glow_mat = ob.data.materials[0], make_glow_only(emis_f)
    mid = (0, (top + float(w[:, 1].min())) / 2, 0.035)
    # 5 m away on a 1080p screen with a 60 degree vertical field of view: 1080 / (2 * 5 * tan 30) = 187 pixels a metre
    FAR_PX = int(round(0.86 * 1080 / (2 * 5.0 * math.tan(math.radians(30)))))
    for dark in (False, True):
        setup_scene(dark)
        ob.data.materials.clear()
        ob.data.materials.append(glow_mat if dark else lit_mat)
        tag = "dark" if dark else "light"
        if not EYE_SHOTS:
            ps = [shoot(os.path.join(WORK, "%s_%s.png" % (tag, n)), mid, d, 0.86, res=(600, 1000)) for n, d in VIEWS]
            sheet(ps, os.path.join(HERE, "axe_trial_dark.png" if dark else "axe_trial_views.png"))
            ps = [shoot(os.path.join(WORK, "%s_close_%s.png" % (tag, n)), c, d, h, res=(700, 700)) for n, c, d, h in CLOSE]
            sheet(ps, os.path.join(WORK, "closeups_%s.png" % tag), cols=4)
        hc = (0, top - 0.06, -0.095)
        ps = [shoot(os.path.join(WORK, "eye", "%s_%s.png" % (tag, n)), hc, d_, 0.13, res=(800, 800))
              for n, d_ in (("front", (0, 0, -1)), ("front_above", (0, 0.5, -1)), ("threeq_p", (0.7, 0.15, -0.7)),
                            ("threeq_n", (-0.7, 0.15, -0.7)), ("side_p", (1, 0, 0)), ("side_n", (-1, 0, 0)))]
        sheet(ps, os.path.join(WORK, "eye_closeups_%s.png" % tag), cols=3)
        if EYE_SHOTS:
            continue
        ps = [shoot(os.path.join(WORK, "far_%s_%s.png" % (tag, n)), mid, d, 0.86, res=(int(FAR_PX * 0.6), FAR_PX)) for n, d in VIEWS]
        sheet(ps, os.path.join(WORK, "far_%s.png" % tag))
        im = bpy.data.images.load(os.path.join(WORK, "far_%s.png" % tag))
        a_ = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
        im.pixels.foreach_get(a_)
        a_ = a_.reshape(im.size[1], im.size[0], 4)
        o_ = bpy.data.images.new("far6", im.size[0] * 6, im.size[1] * 6, alpha=False)
        o_.pixels.foreach_set(np.repeat(np.repeat(a_, 6, 0), 6, 1).ravel())
        o_.filepath_raw = os.path.join(WORK, "dist5m_%s.png" % tag)
        o_.file_format = "PNG"
        o_.save()
log("done")
