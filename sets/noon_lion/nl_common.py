"""Shared by the Noon Lion fitters (Blender, headless): Meshy's pictures packed side by side into one, its metal
recoloured the game's way (as make_helm.py), texel places, glow colours, preview renders."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
GEAR = os.path.normpath(os.path.join(HERE, "..", ".."))
MESHY = os.path.join(GEAR, "sets", "meshy_text")
SIZE = 2048
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(max((x - a) / (b - a), 0), 1))


def new(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def piece(folder, sub, tid, tris=None):
    """Meshy's mesh, its transform applied, one uv layer UVMap"""
    o = next(o for o in new(os.path.join(MESHY, folder, sub, tid + ".glb")) if o.type == "MESH")
    w = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = w
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.data.materials.clear()
    o.data.uv_layers[0].name = "UVMap"
    if tris and len(o.data.polygons) > tris:
        d = o.modifiers.new("thin", "DECIMATE")
        d.ratio = tris / len(o.data.polygons)
        bpy.ops.object.modifier_apply(modifier="thin")
    return o


def place_uv(o, x0, wide):
    """the piece's picture into the columns x0 .. x0 + wide (0..1), full height"""
    uv = o.data.uv_layers[0]
    co = np.empty(len(uv.data) * 2, dtype=np.float32)
    uv.data.foreach_get("uv", co)
    co = np.clip(co.reshape(-1, 2), 0, 1)
    co[:, 0] = x0 + co[:, 0] * wide
    uv.data.foreach_set("uv", co.ravel())


def load(path):
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"              # the file's own numbers
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(img.size[1], img.size[0], 4)


def resized(px, w, h):
    """box filter where it shrinks by whole factors, nearest otherwise"""
    fy, fx = px.shape[0] // h, px.shape[1] // w
    if fy >= 1 and fx >= 1 and px.shape[0] == fy * h and px.shape[1] == fx * w:
        return px.reshape(h, fy, w, fx, 4).mean((1, 3))
    ys = np.clip(((np.arange(h) + .5) / h * px.shape[0]).astype(int), 0, px.shape[0] - 1)
    xs = np.clip(((np.arange(w) + .5) / w * px.shape[1]).astype(int), 0, px.shape[1] - 1)
    return px[ys][:, xs]


def save(px, path, size=None):
    h, w = px.shape[:2]
    if px.shape[2] == 3:
        px = np.concatenate([px, np.ones((h, w, 1), dtype=np.float32)], -1)
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()


GOLD3 = np.array([(0.16, 0.09, 0.03), (0.52, 0.33, 0.13), (0.86, 0.63, 0.31), (1.0, 0.86, 0.60)])


def metal_maps(folder, sub, tid, w, h, leather=False):
    """Meshy's four pictures at w x h, gold and steel in the game's own values: (base, normal, metallic, roughness, gold share)"""
    stem = os.path.join(MESHY, folder, sub, tid + "_tex0_")
    base, norm, metal, rough = (resized(load(stem + n + ".png"), w, h) for n in ("base_color", "normal", "metallic", "roughness"))
    rgb = base[..., :3].copy()
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    gold = np.clip((sat - 0.35) / 0.25, 0, 1) * (rgb[..., 0] > rgb[..., 2])
    if leather:                                             # brown and not metal in Meshy's own map: stays leather
        gold = gold * np.clip((metal[..., 0] - 0.25) / 0.3, 0, 1)
    gmed = float(np.median(mx[gold > .9])) if (gold > .9).any() else 1.0
    st = (gold < .1) & (mx > .08) & (metal[..., 0] > .5)
    smed = float(np.median(mx[st])) if st.any() else .5
    rel = mx / gmed
    goldc = np.stack([np.interp(rel, [0, .55, 1, 1.35], GOLD3[:, i]) for i in range(3)], -1)
    ismetal = np.clip((metal[..., :1] - .25) / .3, 0, 1)
    steel = np.clip(rgb * (0.50 / smed), 0, .92) * ismetal + rgb * (1 - ismetal)
    base[..., :3] = goldc * gold[..., None] + steel * (1 - gold[..., None])
    rough[..., :3] = np.clip(np.where(gold[..., None] > .5, .36 + .3 * np.clip(1 - rel, 0, 1)[..., None], rough[..., :3] * .6 + .2), .25, .9)
    metal[..., :3] = np.maximum(metal[..., :3], gold[..., None])
    print("MAPS %s gold share %.2f (median %.2f), steel median %.2f, not metal %.2f" % (folder, (gold > .5).mean(), gmed, smed, (ismetal < .5).mean()))
    for a in (base, norm, metal, rough):
        a[..., 3] = 1
    return base, norm, metal, rough, gold


def natural_maps(folder, sub, tid, w, h, median=0.34):
    """the four pictures of a leaf, wood and leather piece: brought to one middle brightness, matt, no metal"""
    stem = os.path.join(MESHY, folder, sub, tid + "_tex0_")
    base, norm, metal, rough = (resized(load(stem + n + ".png"), w, h) for n in ("base_color", "normal", "metallic", "roughness"))
    rgb = np.clip(base[..., :3], 0, 1)
    mx = rgb.max(-1)
    med = float(np.median(mx[mx > .02]))
    g = float(np.clip(np.log(median) / np.log(med), .6, 1.15))
    lift = rgb ** g
    grey = lift.mean(-1, keepdims=True)
    col = np.clip(grey + (lift - grey) * 1.12, 0, .92)
    r_, g_, b_ = col[..., 0].copy(), col[..., 1], col[..., 2].copy()
    leaf = np.clip((g_ - r_) / .06, 0, 1) * (g_ >= b_ * .9)  # greens of every piece towards one olive moss green
    col[..., 0] = r_ + leaf * (.80 * g_ - r_)
    col[..., 2] = b_ + leaf * (.42 * g_ - b_)
    hot = np.clip((r_ - 1.35 * g_) / .08, 0, 1)              # orange leather and vines become plain brown
    col[..., 1] = np.maximum(g_, g_ + hot * (.68 * r_ - g_))
    col[..., 2] = np.maximum(col[..., 2], b_ + hot * (.46 * r_ - b_))
    cold = np.clip((b_ - r_) / .05, 0, 1) * (leaf < .5)      # blue-black seams become brown
    for i, k in enumerate((.95, .78, .55)):
        col[..., i] = col[..., i] * (1 - cold) + cold * np.maximum(g_, b_) * k
    base[..., :3] = col
    metal[..., :3] = 0
    rough[..., :3] = np.clip(rough[..., :3], .55, .95)
    print("MAPS %s median %.2f, power %.2f" % (folder, med, g))
    for a in (base, norm, metal, rough):
        a[..., 3] = 1
    return base, norm, metal, rough


def texel_places(me, size=SIZE, polys=None):
    """(size, size, 3): where every texel lies on the mesh, nan where nothing uses it"""
    pos = np.full((size, size, 3), np.nan, dtype=np.float32)
    me.calc_loop_triangles()
    uvs = me.uv_layers[0].data
    for t in me.loop_triangles:
        if polys is not None and not polys[t.polygon_index]:
            continue
        q = np.array([uvs[i].uv for i in t.loops]) * size
        x0, y0 = np.floor(q.min(0)).astype(int)
        x1, y1 = np.ceil(q.max(0)).astype(int)
        x, y = np.meshgrid(np.arange(max(x0, 0), min(x1 + 1, size)), np.arange(max(y0, 0), min(y1 + 1, size)))
        d = (q[1][1] - q[2][1]) * (q[0][0] - q[2][0]) + (q[2][0] - q[1][0]) * (q[0][1] - q[2][1])
        if abs(d) < 1e-9:
            continue
        a = ((q[1][1] - q[2][1]) * (x + .5 - q[2][0]) + (q[2][0] - q[1][0]) * (y + .5 - q[2][1])) / d
        b = ((q[2][1] - q[0][1]) * (x + .5 - q[2][0]) + (q[0][0] - q[2][0]) * (y + .5 - q[2][1])) / d
        c = 1 - a - b
        ok = (a > -.02) & (b > -.02) & (c > -.02)
        p = np.array([me.vertices[i].co for i in t.vertices])
        pos[y[ok], x[ok]] = a[ok, None] * p[0] + b[ok, None] * p[1] + c[ok, None] * p[2]
    return pos


HOT = np.array([(1.0, 0.25, 0.01), (1.0, 0.45, 0.03), (1.0, 0.80, 0.35)])


def light(level, peak):
    t = np.clip(level / peak, 0, 1)[..., None]
    return level[..., None] * np.where(t < .5, HOT[0] + (HOT[1] - HOT[0]) * t * 2, HOT[1] + (HOT[2] - HOT[1]) * (t * 2 - 1))


def srgb(e):
    e = np.clip(e, 0, 1)
    return np.where(e <= .0031308, e * 12.92, 1.055 * e ** (1 / 2.4) - .055)


def textured(mat, out, strength=1.0):
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")

    def tex(name, colour):
        x = nt.nodes.new("ShaderNodeTexImage")
        x.image = bpy.data.images.load(os.path.join(out, name))
        x.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        return x
    b = tex("base_color.png", True)
    nt.links.new(b.outputs["Color"], bsdf.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("normal.png", False).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    for n, s in (("metallic", "Metallic"), ("roughness", "Roughness")):
        if os.path.exists(os.path.join(out, n + ".png")):
            nt.links.new(tex(n + ".png", False).outputs["Color"], bsdf.inputs[s])
    if os.path.exists(os.path.join(out, "emissive.png")):
        nt.links.new(tex("emissive.png", True).outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = strength
    return b, bsdf


def render(paths_dirs, target, scale, size=700, dark=False):
    """orthographic pictures: [(path, direction from the target)]"""
    sc = bpy.context.scene
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = e
            break
        except TypeError:
            continue
    if "nl_cam" not in bpy.data.objects:
        cam = bpy.data.objects.new("nl_cam", bpy.data.cameras.new("nl_cam"))
        sc.collection.objects.link(cam)
        cam.data.type = "ORTHO"
        w = bpy.data.worlds.new("w")
        sc.world = w
        w.use_nodes = True
        for n, d, e in (("key", (1, -1.2, 1.3), 3.5), ("rim", (-1, 1.2, .9), 3.0), ("fill", (-1.2, -1, .3), 1.2)):
            l = bpy.data.objects.new(n, bpy.data.lights.new(n, "SUN"))
            l.data.energy = e
            l.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler()
            sc.collection.objects.link(l)
    cam = bpy.data.objects["nl_cam"]
    sc.camera = cam
    cam.data.ortho_scale = scale
    bg = next(x for x in sc.world.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value = (.42, .47, .53, 1)
    bg.inputs[1].default_value = .8
    sc.render.resolution_x = sc.render.resolution_y = size
    for path, d in paths_dirs:
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 5
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
