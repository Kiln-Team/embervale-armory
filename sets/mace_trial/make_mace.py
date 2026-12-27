"""Blender (headless): the Meshy "Armillary Sun" mace (M4, tex2) made ready for the game as a TWO-HANDED hammer, with an
emissive map. The method is sets/axe_trial/make_axe.py's.

  blender --background --factory-startup --python make_mace.py -- [--no-render]

Reads   ../meshy_text/M4_armillary_sun/tex2/<id>.glb and its base_color / metallic / roughness / normal PNGs.
Writes  (next to this script)
  mace_trial.glb              the mace in the pack's weapon frame, as fit/maul.glb (the two-handed hammer seen held and
                              swung in game run 4): grip at the origin, length along glTF +y, the head's wide plane
                              (the long spikes) in y-z, LENGTH metres long
  tex_src/base_color.png      the base colour, a little darker under the orb's glow
  tex_src/emissive_linear.npy the emissive map as LINEAR float RGB (rows from the bottom, 2048): values above 1 are meant
  tex_src/emissive.png        the same as an 8-bit sRGB picture, cut off at 1 (for viewing and for the glb)
  tex_src/emissive_mask.png   orb (white) and stud dots (grey) alone
  mace_trial_views.png        front, side, back, 3/4 in normal light
  mace_trial_dark.png         the same views of the emissive map ALONE (an emission-only material against a faint sky:
                              no surface catches light, so a ring that shows there would be a ring that glows)
  work/                       close-ups and debug pictures

How the glowing parts are found: every texel's place on the model is known (the UV triangles are rasterised into a
position map), so regions are chosen in model space (metres, the weapon frame):
  orb     texels on the ball in the middle of the rings: nearer to the head's centre than ORB_R (measured: the ball's
          surface ends at 0.119 m, the rings begin beyond it) and facing outwards
  studs   the domes in a row on one side of the upper shaft: the part of each dome that stands STUD_FROM..STUD_FULL of
          the dome's height above the shaft, so each stud is a small dot and not a lit shaft
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.normpath(os.path.join(HERE, "..", "meshy_text", "M4_armillary_sun", "tex2"))
SRC_ID = "01a2a438-e2d0-7654-9c2c-410ebd6b8611"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RENDER = "--no-render" not in argv

LENGTH = 1.60          # metres, pommel spike to top spike (fit/maul.glb: 1.62)
GRIP_FROM_BUTT = 0.40  # the hand's place (the origin) above the pommel's tip (fit/maul.glb: 0.40): top of the wrap
HAFT_SLIM = 0.72       # everything below the head's collar is made this much thinner about the shaft's axis: Meshy's
                       # wrap is 7.9 cm thick at this length, too fat for a hand (the maul's haft is 4.8 cm); 1.0 = as is
HAFT_TOP = 0.60        # the head's collar begins here (metres above the grip); the slimming fades out over 5 cm below it
# the glow, LINEAR light values (1.0 = the most an 8-bit picture can say; the game's emissive maps are BC6H float)
AMBER = np.array([1.0, 0.4342, 0.0296])    # #ffb030 as linear light
HOT = np.array([1.0, 0.72, 0.28])          # the hottest spots lean to yellow-white
ORB_PEAK = 4.0         # the orb's brightest texels (red channel); see the notes in the report for why 4
ORB_FLOOR = 0.14       # the darkest cracks keep this share of the peak, so the whole ball glows
ORB_GAMMA = 1.6        # > 1: more of the ball in the middle values, the hot spots stand out
EMBER = np.array([1.0, 0.1441, 0.0070])    # #ff6a14 as linear light, the studs
STUD_GLOW = 0.45       # faint next to the orb
STUD_FROM, STUD_FULL = 0.55, 0.90
ORB_BURN = 0.35        # how much darker the base colour is under the orb's glow
SIZE = 2048

WORK = os.path.join(HERE, "work")
TEX = os.path.join(HERE, "tex_src")
os.makedirs(WORK, exist_ok=True)
os.makedirs(TEX, exist_ok=True)


def log(*a):
    print("MACE", *a)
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
ob.name = "mace_trial"
me = ob.data

nv = len(me.vertices)
co = np.empty(nv * 3, dtype=np.float64)
me.vertices.foreach_get("co", co)
co = co.reshape(nv, 3)
# Blender (x, y, z): Meshy's mace stands along z, the long spikes reach along x, the studs sit on -y.
# Weapon frame (glTF): x thin, y length, z wide = a quarter turn about the length (no mirror): (by, bz, bx)
assert np.ptp(co[:, 2]) > 2 * np.ptp(co[:, 0]) > 2 * 0.5 * np.ptp(co[:, 1]), "the model does not stand as expected"
scale = LENGTH / np.ptp(co[:, 2])
w = np.stack([co[:, 1], co[:, 2], co[:, 0]], axis=1) * scale
w[:, 1] -= w[:, 1].min() + GRIP_FROM_BUTT
sl = np.abs(w[:, 1]) < 0.04   # the shaft's axis: the middle of the wrap's cross-section at the grip
w[:, 0] -= (w[sl, 0].min() + w[sl, 0].max()) / 2
w[:, 2] -= (w[sl, 2].min() + w[sl, 2].max()) / 2
fade = np.clip((w[:, 1] - (HAFT_TOP - 0.05)) / 0.05, 0, 1)
slim = HAFT_SLIM + (1 - HAFT_SLIM) * fade * fade * (3 - 2 * fade)
w[:, 0] *= slim
w[:, 2] *= slim
grip_r = max(np.ptp(w[sl, 0]), np.ptp(w[sl, 2])) / 2
top, butt = float(w[:, 1].max()), float(w[:, 1].min())
log("scale %.4f, grip radius %.4f m, box x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (
    scale, grip_r, w[:, 0].min(), w[:, 0].max(), butt, top, w[:, 2].min(), w[:, 2].max()))
me.vertices.foreach_set("co", np.stack([w[:, 0], -w[:, 2], w[:, 1]], axis=1).ravel())  # weapon frame -> Blender
me.update()


def W(p):
    """weapon frame (x thin, y length, z wide) -> Blender"""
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


def to_linear(s):
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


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
if os.path.exists(cache) and np.load(cache)["key"].tolist() == [nt, LENGTH, GRIP_FROM_BUTT, HAFT_SLIM]:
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
    np.savez(cache, pos=tex_pos, tri=tex_tri, key=np.array([nt, LENGTH, GRIP_FROM_BUTT, HAFT_SLIM]))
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


def smooth01(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- regions (weapon frame, metres)
# --- the orb: Meshy painted it bright orange; its texels give the ball's centre and size
HEAD = covered & (PY > top - 0.62)
orange = HEAD & (sat > 0.75) & (lum > 0.30) & (r > 0.6)
C = np.array([np.median(PX[orange]), np.median(PY[orange]), np.median(PZ[orange])])
# the centre again as the middle of the orange texels' box (a median leans to the side with more texels)
C = np.array([(np.percentile(a[orange], 1) + np.percentile(a[orange], 99)) / 2 for a in (PX, PY, PZ)])
D = np.sqrt((PX - C[0]) ** 2 + (PY - C[1]) ** 2 + (PZ - C[2]) ** 2)
facing = ((PX - C[0]) * tex_n[..., 0] + (PY - C[1]) * tex_n[..., 1] + (PZ - C[2]) * tex_n[..., 2]) / np.maximum(D, 1e-6)
hist, edges = np.histogram(D[HEAD & (D < 0.30)], bins=30, range=(0, 0.30))
log("orb centre x %.3f y %.3f z %.3f (top %.3f); orange texels %d, their distance 50/90/99 %%: %.3f %.3f %.3f" % (
    C[0], C[1], C[2], top, orange.sum(), *np.percentile(D[orange], (50, 90, 99))))
log("head texels by distance from the centre (cm: count/1000): " + " ".join(
    "%d:%d" % (round(edges[k] * 100), hist[k] // 1000) for k in range(30)))
ohist, _ = np.histogram(D[orange & (D < 0.30)], bins=30, range=(0, 0.30))
log("orange texels by distance (cm: count/1000):               " + " ".join(
    "%d:%d" % (round(edges[k] * 100), ohist[k] // 1000) for k in range(30)))
ORB_R = float(np.percentile(D[orange], 90)) * 1.035
# the ball's own surface faces straight away from its centre; the bronze prongs that stand on it do not (their
# sides face sideways, their tips lie beyond ORB_R), so they stay dark
orb = (HEAD & (D < ORB_R) & (facing > 0.7)).astype(np.float32)
log("orb radius used %.3f m; orb texels %d" % (ORB_R, int(orb.sum())))

# the molten pattern, from the base colour's own light and dark, as 0..1
lin_lum = 0.2126 * to_linear(r) + 0.7152 * to_linear(g) + 0.0722 * to_linear(b)
lo_, hi_ = np.percentile(lin_lum[orb > 0], (3, 99.5))
pat = np.clip((lin_lum - lo_) / (hi_ - lo_), 0, 1)
shape = ORB_FLOOR + (1 - ORB_FLOOR) * pat ** ORB_GAMMA
hot = smooth01(pat, 0.70, 1.0)[..., None]
orb_rgb = ORB_PEAK * shape[..., None] * (AMBER * (1 - hot) + HOT * hot)
log("orb glow (linear red): median %.2f, 10 %% %.2f, 90 %% %.2f, max %.2f; share of the ball above 1.0: %.0f %%" % (
    np.median(orb_rgb[..., 0][orb > 0]), *np.percentile(orb_rgb[..., 0][orb > 0], (10, 90)),
    orb_rgb[..., 0][orb > 0].max(), 100 * (orb_rgb[..., 0][orb > 0] > 1).mean()))

# --- the studs: the row of domes on the upper shaft (between the wrap's collar and the head's collar)
prof_y = np.arange(butt, top, 0.005)
prof_r = np.array([radial[covered & (np.abs(PY - y) < 0.004)].max(initial=0) for y in prof_y])
log("largest radius along the length (y cm: r mm): " + " ".join(
    "%d:%d" % (round(y * 100), round(rr * 1000)) for y, rr in zip(prof_y[::4], prof_r[::4])))
SHAFT = covered & (PY > 0.15) & (PY < HAFT_TOP - 0.03)
# the shaft has flat faces: its face's distance from the axis, taken on the far side from the studs (+x), and how far
# the domes stand out beyond the same face on the studs' side (-x). Height is measured along -x, so the shaft's
# corners (farther from the axis than its faces) are not taken for studs.
shaft_r = float(np.percentile(PX[SHAFT & (PX > 0) & (np.abs(PZ) < 0.004)], 50))
stud_h = float(np.percentile(-PX[SHAFT], 99.9)) - shaft_r
height = (-PX - shaft_r) / max(stud_h, 1e-6)
studs = (smooth01(height, STUD_FROM, STUD_FULL) * (SHAFT & (np.abs(PZ) < 0.7 * shaft_r))).astype(np.float32)
# count the dots: lit texels joined along the length
lit_y = np.sort(PY[studs > 0.5])
n_studs = 1 + int((np.diff(lit_y) > 0.008).sum()) if len(lit_y) else 0
log("shaft radius %.4f m, studs stand %.4f m above it; %d stud dots at y %s; texels: %d" % (
    shaft_r, stud_h, n_studs, np.round(lit_y[np.concatenate([[True], np.diff(lit_y) > 0.008])], 3).tolist() if len(lit_y) else [],
    int((studs > 0.5).sum())))

# ---------------------------------------------------------------- the emissive map (linear float) and the base colour
emis = orb[..., None] * orb_rgb + studs[..., None] * (STUD_GLOW * EMBER)
mask = np.maximum(orb, studs * 0.5)
# the glow spreads a few texels over the UV islands' rims, so smaller mip levels do not lose it at seams
known = covered.copy()
for _ in range(6):
    best = np.zeros_like(emis)
    bestm = np.zeros_like(mask)
    any_ = np.zeros_like(known)
    for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        kn = np.roll(known, sh, (0, 1))
        cand = np.roll(np.where(known[..., None], emis, 0), sh, (0, 1))
        better = cand.sum(-1) > best.sum(-1)
        best[better] = cand[better]
        bestm = np.maximum(bestm, np.roll(np.where(known, mask, 0), sh, (0, 1)))
        any_ |= kn
    newc = ~known & any_
    emis[newc] = best[newc]
    mask[newc] = bestm[newc]
    known |= newc
emis = emis.astype(np.float32)
np.save(os.path.join(TEX, "emissive_linear.npy"), emis)
# the ball's base colour a little darker (the light comes from the emissive map; the sun's light on a bright
# orange would flatten the pattern); the stud dots burnt dark like the axe's glowing parts
burn = (orb * ORB_BURN + np.clip(studs, 0, 1) * 0.5)[..., None]
base[..., :3] = base[..., :3] * (1 - np.clip(burn, 0, 1))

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

# checks in numbers: nothing glows outside the ball and the stud row
stray = (emis.sum(-1) > 0) & covered & ~((D < ORB_R) & HEAD) & ~(SHAFT & (PX < -shaft_r))
ring = covered & HEAD & (D > ORB_R + 0.004)
log("CHECK texels that glow outside the orb and the stud row: %d; glowing texels on rings, spikes and collar (beyond the ball): %d of %d" % (
    int(stray.sum()), int((emis.sum(-1)[ring] > 0).sum()), int(ring.sum())))


# ---------------------------------------------------------------- material, export, pictures
def make_material(base_image, emissive_image, strength, linear_emissive=False):
    mat = bpy.data.materials.new("mace_trial")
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
    mat = bpy.data.materials.new("mace_trial_glow_only")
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
    upv = W(up)
    cam_up = q @ Vector((0, 1, 0))
    cam_right = q @ Vector((1, 0, 0))
    roll = math.atan2(upv.dot(cam_right), upv.dot(cam_up))
    cam.rotation_euler = (q @ Quaternion((0, 0, 1), -roll)).to_euler()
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


base_out = bpy.data.images.load(os.path.join(TEX, "base_color.png"))
emis_png = bpy.data.images.load(os.path.join(TEX, "emissive.png"))
ob.data.materials.clear()
ob.data.materials.append(make_material(base_out, emis_png, 1.0))
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "mace_trial.glb"), export_format="GLB", use_selection=True)
log("wrote mace_trial.glb")

if RENDER:
    # the pictures use the float map at strength 1: the light values that go into the game's texture
    emis_f = bpy.data.images.load(os.path.join(WORK, "emissive_float.exr"))
    ob.data.materials.clear()
    ob.data.materials.append(make_material(base_out, emis_f, 1.0, linear_emissive=True))
    VIEWS = (("front", (1, 0, 0)), ("side", (0, 0, 1)), ("back", (-1, 0, 0)), ("threeq", (-0.75, 0.25, 0.6)))
    hc = (float(C[0]), float(C[1]), float(C[2]))
    sy = (0.15 + HAFT_TOP - 0.03) / 2
    CLOSE = (("head_front", hc, (1, 0, 0), 0.66), ("head_side", hc, (0, 0, 1), 0.66), ("head_back", hc, (-1, 0, 0), 0.66),
             ("head_above", hc, (-0.4, 0.8, 0.5), 0.66), ("orb", hc, (0.8, 0.1, 0.6), 0.30),
             ("studs", (0, sy, 0), (-1, 0, 0), 0.50), ("studs_side", (0, sy, 0), (-0.3, 0, 1), 0.50),
             ("grip", (0, -0.12, 0), (-1, 0, 0.3), 0.62))
    lit_mat, glow_mat = ob.data.materials[0], make_glow_only(emis_f)
    for dark in (False, True):
        setup_scene(dark)
        ob.data.materials.clear()
        ob.data.materials.append(glow_mat if dark else lit_mat)
        tag = "dark" if dark else "light"
        mid = (0, (top + butt) / 2, 0)
        ps = [shoot(os.path.join(WORK, "%s_%s.png" % (tag, n)), mid, d, 1.68, res=(600, 1400)) for n, d in VIEWS]
        sheet(ps, os.path.join(HERE, "mace_trial_dark.png" if dark else "mace_trial_views.png"))
        ps = [shoot(os.path.join(WORK, "%s_close_%s.png" % (tag, n)), c, d, h, res=(700, 700)) for n, c, d, h in CLOSE]
        sheet(ps, os.path.join(WORK, "closeups_%s.png" % tag), cols=4)
log("done")
