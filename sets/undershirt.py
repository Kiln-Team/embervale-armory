"""Blender: a plain shirt worn under a chest piece of ours in place of the game jacket's sleeves and collar (whose shoulder plates are painted into
the game's own texture). The farmer's shirt maker builds it; here it is made slim enough for the bracers and given a high collar.
Its uvs lie on the sleeves of another set's chest texture: the pack points the second material slot at that set's chest (UNDER in sets_v1/armour.py)."""
import importlib.util
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector

ME = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(ME, "harvest")]
import body_kit as B  # noqa: E402

# how thick the sleeve is at each distance from the shoulder: inside the mantle, the bracer's mouth, the bracer, the wrist
ARM = ([-.05, 0, .05, .10, .20, .28, .36, .44, .54], [.060, .066, .066, .062, .055, .048, .041, .036, .033])


def shape_of(name):
    f = {"harvest": "chest_shape", "tuskreaver": "tusk_shape"}[name]
    sp = importlib.util.spec_from_file_location("under_" + name, os.path.join(ME, name, f + ".py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def fold(x):
    """0..1..0..1: a strip of cloth laid back and forth"""
    return 1 - abs((x % 2) - 1)


def undershirt(cloth, wide=0.0, body=.90, collar=.0, top=9.0):
    """-> the shirt object, on the sleeves of the set `cloth`; wide: metres added to the sleeves; body: the trunk drawn in by this factor;
    top: cut open above this height"""
    P = shape_of(cloth)
    o = B.suit(P.TORSO, P.SLEEVE_L, P.SLEEVE_R)
    me = o.data
    uv = me.uv_layers[0].data
    armv = [B.on_arm(v.co)[0] > .045 and abs(v.co.x) > .205 for v in me.vertices]
    for p in me.polygons:                                    # the trunk (seen at the neck only) lies on the sleeve's clean cloth too
        if all(armv[i] for i in p.vertices):
            continue
        r = P.SLEEVE_L
        ang = [math.atan2(me.vertices[i].co.x, -(me.vertices[i].co.y - B.CY)) / (2 * math.pi) + .5 for i in p.vertices]
        for li, i, a in zip(p.loop_indices, p.vertices, ang):
            a += round(ang[0] - a)
            uv[li].uv = B.put(r, .14 + .72 * fold(3 * a), .43 + .44 * fold(2 * (me.vertices[i].co.z - 1.03) / .57))
    for v in me.vertices:
        c = v.co.copy()
        t, foot, d = B.on_arm(c)
        s = -1 if c.x < 0 else 1
        k = float(B.sm(t, .0, .06) * B.sm(abs(c.x), .175, .215))
        q = Vector((abs(c.x), c.y, c.z)) - foot
        want = float(np.interp(t, *ARM)) + wide
        have = float(np.interp(t, [-.045, 0, .06, .16, .28, .42, .49, .505, .54], [.050, .062, .076, .075, .068, .066, .060, .047, .045]))
        slim = foot + q * (want / have)
        up = float(B.sm(c.z, 1.46, 1.53))
        f = body * (1 - up) + 1.0 * up                       # the trunk inside the plate, the collar close to the neck
        trunk = Vector((c.x * f, .030 + (c.y - .030) * f, c.z + collar * up))
        v.co = Vector((slim.x * s, slim.y, slim.z)) * k + trunk * (1 - k)
    bm = bmesh.new()
    bm.from_mesh(me)
    dead = [f for f in bm.faces if f.calc_center_median().z > top or f.calc_center_median().z < (1.14 if abs(f.calc_center_median().x) > .09 else 1.27) and not (B.on_arm(f.calc_center_median())[0] > .02 and abs(f.calc_center_median().x) > .20)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(me)
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("few", "DECIMATE")
    m.ratio = .45
    bpy.ops.object.modifier_apply(modifier="few")
    for p in me.polygons:
        p.use_smooth = True
    mat = bpy.data.materials.new("under")
    me.materials.clear()
    me.materials.append(mat)
    o.name = "undershirt"
    print("CHEST undershirt", cloth, len(me.vertices), "points")
    return o


def weight(c):
    return B.w_of(c, sleeve=abs(c.x) > .205)                # below the armpit the trunk's sides stay with the body


def painted(mat, cloth, textured):
    textured(mat, os.path.join(ME, cloth, "tex_src", "chest"), 2)
