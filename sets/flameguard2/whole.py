"""kit3/whole.py without a cloak, with the skin shown pink where nothing covers it: ... --python flameguard2/whole.py -- <set> <head piece> [run]. -> flameguard2/work/<set>_{front,back,side,close}.png; run: thighs swung (the cloth stays as it was sewn)"""
import os, sys
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit3"); sys.path[:0] = [KIT, os.path.join(KIT, "..", "harvest")]
from kit3 import *  # noqa
RUN = sys.argv[-1] == "run"; s, hd = sys.argv[-3:-1] if RUN else sys.argv[-2:]; D = os.path.join(KIT, "..", s); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new("w")
OWN = D; BASE = D[:-5] if D.endswith("_soft") else D; at = lambda *p: os.path.join(D if os.path.exists(os.path.join(D, *p)) else BASE, *p)      # what a _soft set does not have comes from the set itself
for k in [x for x in (hd, "chest", "hands", "legs", "feet") + (("cloak",) if os.path.exists(at("work", "cloak_mesh.npz")) and "flameguard" in s else ()) if x == "cloak" or os.path.exists(at("glb", x + "_rigged.glb"))]:
    mat = bpy.data.materials.new(k)
    if k == "cloak":
        z = np.load(at("work", "cloak_mesh.npz")); me = bpy.data.meshes.new(k); me.from_pydata([(-p[0], -p[2], p[1]) for p in z["pos"].tolist()], [], z["tri"].tolist()); u = me.uv_layers.new(name="UVMap")
        for l in me.loops: q = z["uv"][l.vertex_index]; u.data[l.index].uv = (q[0], 1 - q[1])
        o = bpy.data.objects.new(k, me); bpy.context.collection.objects.link(o); O = [o]
    else:
        O = [o for o in new(at("glb", k + "_rigged.glb")) if o.type == "MESH" and len(o.data.materials)]
        for a in [o for o in bpy.data.objects if o.type == "ARMATURE"]: a.data.pose_position = "POSE" if RUN else "REST"
    if k == "chest" and os.path.exists(os.path.join(D, "work", "chest_soft.npz")):      # the cloth skirt hangs as it was sewn
        import soft; z = np.load(os.path.join(D, "work", "chest_soft.npz")); soft.SHEETS[:] = [(z["P%d" % i], z["U%d" % i], z["N%d" % i], 2) for i in range(int(z["count"]))]; O = O + [soft.show(mat)]
    textured(mat, at("tex_src", k), 2)
    if k != "cloak": S.out = at("tex_src", k); _light = __import__("kit3")._light_up; os.path.exists(os.path.join(S.out, "emissive_linear.npy")) and _light(mat)
    for o in O:
        if len(o.data.materials) and "game_material_1" in o.data.materials[0].name: o.data.materials.clear(); plain(o, (.20, .035, .03) if "noon" in s else (.10, .075, .05)); continue
        o.data.materials.clear(); o.data.materials.append(mat)
    if k in ("cloak", "chest"):                                        # the cut-out hems
        q = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); L_ = [l for l in mat.node_tree.links if l.to_socket == q.inputs["Base Color"]]; t_ = next(x for x in mat.node_tree.nodes if x.type == "TEX_IMAGE" and "base_color" in x.image.filepath); mat.node_tree.links.new(t_.outputs["Alpha"], q.inputs["Alpha"])
if RUN:
    import math
    from mathutils import Matrix, Vector
    def turn(a, bone, deg):
        b = next((b for b in a.pose.bones if b.name.startswith(bone)), None)
        if b: h = a.matrix_world @ b.head; m = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, "X") @ Matrix.Translation(-h); b.matrix = a.matrix_world.inverted() @ m @ a.matrix_world @ b.matrix; bpy.context.view_layer.update()
    for a in [o for o in bpy.data.objects if o.type == "ARMATURE"]:
        for b in a.pose.bones: b.matrix_basis = Matrix()
        bpy.context.view_layer.update(); [turn(a, *q) for q in (("j002", -48), ("j003", 62), ("j006", 32), ("j007", 48))]
if os.environ.get("NECK"):                                           # the head turned, looking up, nodding, from close by
    import math
    from mathutils import Matrix
    light(); sc = bpy.context.scene; AR = [a for a in bpy.data.objects if a.type == "ARMATURE"]
    for a in AR: a.data.pose_position = "POSE"
    for n, yaw, pit in (("rest", 0, 0), ("yaw40", 40, 0), ("up25", 0, -25), ("nod25", 0, 25), ("yaw40up", 40, -20)):
        for a in AR:
            for b in a.pose.bones: b.matrix_basis = Matrix()
            bpy.context.view_layer.update(); b = next(b for b in a.pose.bones if b.name.startswith("j017")); h = a.matrix_world @ b.head; m = Matrix.Translation(h) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(pit), 4, "X") @ Matrix.Translation(-h); b.matrix = a.matrix_world.inverted() @ m @ a.matrix_world @ b.matrix
        bpy.context.view_layer.update(); shoot([(os.path.join(KIT, "..", "flameguard2", "work", "neck_%s_%s.png" % (n, v)), d) for v, d in (("front", (.30, -1, .28)), ("side", (-1, -.15, .30)), ("back", (.45, 1, .42)))], (0, 0, 1.63), 1.15, 640)
    sys.exit()
light(); X = os.path.join(KIT, "..", "flameguard2", "work", s + ("_run" if RUN else "") + "_%s.png"); V_ = [(X % "front", (.45, -1, .10)), (X % "back", (-.6, 1, .15)), (X % "side", (-1, -.12, .05))]; shoot(V_, (0, .02, 1.02), 4.6, 1000)
if not RUN: shoot([(X % "close", (.35, -1, .12))], (0, 0, 1.52), 2.1, 1000)
print("WHOLE", s)
