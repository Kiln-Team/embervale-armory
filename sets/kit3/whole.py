"""Blender: a whole set on the figure, cloak included: blender -b --factory-startup --python kit3/whole.py -- <set> <head piece>. -> <set>/work/whole_{front,back}.png"""
import os, sys
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [KIT, os.path.join(KIT, "..", "harvest")]
from kit3 import *  # noqa
s, hd = sys.argv[-2:]; D = os.path.join(KIT, "..", s); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new("w")
OWN = D; BASE = D[:-5] if D.endswith("_soft") else D; at = lambda *p: os.path.join(D if os.path.exists(os.path.join(D, *p)) else BASE, *p)      # what a _soft set does not have comes from the set itself
for k in [x for x in (hd, "chest", "hands", "legs", "feet", "cloak") if x == "cloak" or os.path.exists(at("glb", x + "_rigged.glb"))]:
    mat = bpy.data.materials.new(k)
    if k == "cloak":
        z = np.load(at("work", "cloak_mesh.npz")); me = bpy.data.meshes.new(k); me.from_pydata([(-p[0], -p[2], p[1]) for p in z["pos"].tolist()], [], z["tri"].tolist()); u = me.uv_layers.new(name="UVMap")
        for l in me.loops: q = z["uv"][l.vertex_index]; u.data[l.index].uv = (q[0], 1 - q[1])
        o = bpy.data.objects.new(k, me); bpy.context.collection.objects.link(o); O = [o]
    else:
        O = [o for o in new(at("glb", k + "_rigged.glb")) if o.type == "MESH" and len(o.data.materials)]
        for a in [o for o in bpy.data.objects if o.type == "ARMATURE"]: a.data.pose_position = "REST"
    if k == "chest" and os.path.exists(os.path.join(D, "work", "chest_soft.npz")):      # the cloth skirt hangs as it was sewn
        import soft; z = np.load(os.path.join(D, "work", "chest_soft.npz")); soft.SHEETS[:] = [(z["P%d" % i], z["U%d" % i], z["N%d" % i], 2) for i in range(int(z["count"]))]; O = O + [soft.show(mat)]
    textured(mat, at("tex_src", k), 2)
    if k != "cloak": S.out = at("tex_src", k); _light = __import__("kit3")._light_up; os.path.exists(os.path.join(S.out, "emissive_linear.npy")) and _light(mat)
    for o in O:
        if len(o.data.materials) and "game_material_1" in o.data.materials[0].name: o.data.materials.clear(); plain(o, (.20, .035, .03) if "noon" in s else (.10, .075, .05)); continue
        o.data.materials.clear(); o.data.materials.append(mat)
light(); X = os.path.join(D, "work", "whole_%s.png"); shoot([(X % "front", (.45, -1, .10)), (X % "back", (-.6, 1, .15)), (X % "side", (-1, -.12, .05))], (0, .02, 1.02), 4.6, 900); print("WHOLE", s)
