"""Numbers and maps of the Wolfskin Berserker's and the Sporecap Seer's pieces (Blender side)."""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

ME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ME, "..", "noon_lion"))
from nl_common import MESHY, load, resized  # noqa: E402

# median: the middle brightness the colours are brought to; sat: how much of the colour stays; metal: the share of Meshy's
# own metal map that counts (iron plates), 0 for none
HEAD = {
    "wolfskin": dict(key="pelt", folder="WB_H_wolfskin_hood", scale=0.420, at=(0, -0.012, 1.630), tris=30000, median=.36, sat=.9, metal=0),
    "sporecap": dict(key="cap", folder="SS_H_sporecap_hat", scale=0.360, at=(0, 0.020, 1.700), tris=26000, median=.50, sat=.95, metal=0),
}
CHEST = {
    "wolfskin": dict(folder="WB_C_wolfskin_vest", scale=0.470, z0=1.125, clear=0.004, wide=1.06, shirt=False, head="pelt", median=.36, sat=.95, metal=1),
    "sporecap": dict(folder="SS_C_sporecap_robe", scale=0.600, z0=0, belt=(.33, 1.080, .745, .560), clear=0.026, deep=1.6, wide=1.18, shirt=True, under="harvest", under_wide=.003, under_top=1.485, head="cap", spores=True, median=.42, sat=.95, metal=0),
}
LIMBS = {
    "wolfskin": {
        "hands": dict(folder="WB_G_wolfskin_bracer", xy=.215, z=.140, turn=0, at=(0.05, 0, .952), body=False, median=.38, sat=.95, metal=1),
        "feet": dict(folder="WB_S_wolfskin_greave", x=.360, y=.330, z=.255, lean=1.5, turn=0, at=(0, -.03, 0), median=.38, sat=.95, metal=1)},
    "sporecap": {
        "hands": dict(folder="SS_G_sporecap_bracer", xy=.255, z=.140, turn=0, at=(0, 0, .952), median=.42, sat=.95, metal=0, spores=True),
        "feet": dict(folder="SS_S_sporecap_greave", x=-.430, y=.430, z=.255, lean=.4, turn=0, at=(0, -.02, 0), shaft=.70, median=.42, sat=.95, metal=0, spores=True)},
}


def fur_maps(folder, sub, tid, w, h, k):
    """Meshy's four pictures at w x h: colours brought to one middle brightness and a little calmer, blue shadows made neutral"""
    stem = os.path.join(MESHY, folder, sub, tid + "_tex0_")
    base, norm, metal, rough = (resized(load(stem + n + ".png"), w, h) for n in ("base_color", "normal", "metallic", "roughness"))
    rgb = np.clip(base[..., :3], 0, 1)
    mx = rgb.max(-1)
    med = float(np.median(mx[mx > .02]))
    g = float(np.clip(np.log(k["median"]) / np.log(med), .5, 1.2))
    lift = rgb ** g
    grey = lift.mean(-1, keepdims=True)
    col = grey + (lift - grey) * k["sat"]
    cold = np.clip((col[..., 2] - col[..., 0] + .03) / .04, 0, 1) * (np.abs(col[..., 1] - col[..., 2]) < .12)  # bluish and cool greys
    for i, f in enumerate((1.0, .97, .92)):
        col[..., i] = col[..., i] * (1 - cold) + cold * grey[..., 0] * f
    r_, g_, b_ = col[..., 0].copy(), col[..., 1].copy(), col[..., 2].copy()
    hot = np.clip((r_ - 1.35 * g_) / .08, 0, 1)              # red and orange leather becomes plain brown
    col[..., 1] = np.maximum(g_, g_ + hot * (.70 * r_ - g_))
    col[..., 2] = np.maximum(b_, b_ + hot * (.48 * r_ - b_))
    base[..., :3] = np.clip(col, 0, .92)
    m = np.clip((metal[..., :1] - .35) / .3, 0, 1) * k["metal"]
    metal[..., :3] = m
    rough[..., :3] = np.clip(rough[..., :3], .55, .95) * (1 - m) + m * np.clip(rough[..., :3], .38, .7)
    print("MAPS %s median %.2f, power %.2f, metal %.2f" % (folder, med, g, float((m > .5).mean())))
    for a in (base, norm, metal, rough):
        a[..., 3] = 1
    return base, norm, metal, rough


def spores(base, where):
    """the mushrooms (every warm brown and orange texel in `where`) in pale grey-green, and their own soft teal light"""
    c = base[..., :3]
    warm = np.clip((c[..., 0] - c[..., 2] - .17) / .07, 0, 1) * where
    lum = c.mean(-1)
    base[..., :3] = c * (1 - warm[..., None]) + np.clip(lum * 1.25, 0, .9)[..., None] * np.array([.70, .88, .80]) * warm[..., None]
    print("MAPS mushroom texels %.3f" % float((warm > .5).mean()))
    return ((warm * np.clip(lum * 1.6, .15, 1.0)) * 0.55)[..., None].astype(np.float32) * np.array([.10, .80, .95], dtype=np.float32)


def dummy_body(arm):
    """skin-coloured limbs and trunk under a piece for its pictures: capsules between the joints (they do not bend)"""
    skin = bpy.data.materials.new("skin_view")
    skin.use_nodes = True
    next(x for x in skin.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.42, .24, .15, 1)
    j = {b.name.split("_")[0]: b.head_local.copy() for b in arm.data.bones}
    out = []

    def tube(a, b, r):
        d = b - a
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=(a + b) / 2)
        o = bpy.context.object
        o.scale = (r, r, d.length / 2 + r)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        o.data.materials.append(skin)
        out.append(o)
    for a, b, r in (("j071", "j072", .048), ("j041", "j042", .048), ("j072", "j074", .036), ("j042", "j044", .036)):
        if a in j and b in j:
            tube(j[a], j[b], r)
    tube(Vector((0, .045, 1.05)), Vector((0, .055, 1.36)), .115)
    return out
