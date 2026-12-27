"""A game armour piece with plain plates of our own added (a still glb, in place): make_plus.py -- <game.glb> <out.glb> <piece>.
Blender coordinates: the wearer faces -Y, up is +Z, the arms hang out to the sides in an A-pose."""
import sys
import bpy

src, out, piece = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("armor")]
for o in list(bpy.data.objects):
    if o not in meshes:
        bpy.data.objects.remove(o, do_unlink=True)
mat = meshes[0].data.materials[0]
added = []


def ball(loc, scale, radius, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=radius, location=loc)
    o = bpy.context.object
    o.scale, o.rotation_euler = scale, turn
    added.append(o)


def box(loc, scale, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale, o.rotation_euler = scale, turn
    added.append(o)


if piece == "head":  # a crest from brow to nape and a nose guard
    ball((0, 0.0, 1.875), (0.22, 1.25, 0.5), 0.1)
    box((0, -0.158, 1.715), (0.032, 0.02, 0.13))
elif piece == "hands":  # a plate on the outside of each cuff
    for side in (1, -1):
        ball((side * 0.565, 0.085, 1.09), (0.42, 0.8, 1.35), 0.1, (0, -side * 0.63, 0))
elif piece == "legs":  # knee plates and a plate on each hip
    for side in (1, -1):
        ball((side * 0.145, -0.075, 0.5), (0.95, 0.55, 1.2), 0.07)
        box((side * 0.215, 0.0, 0.88), (0.03, 0.17, 0.2), (0, -side * 0.12, 0))
elif piece == "feet":  # shin plates and toe caps
    for side in (1, -1):
        ball((side * 0.16, -0.035, 0.29), (0.85, 0.5, 1.8), 0.07)
        ball((side * 0.175, -0.145, 0.045), (1.0, 1.1, 0.7), 0.06)
else:
    raise SystemExit("unknown piece " + piece)
for o in added:
    o.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth()
for o in meshes:
    o.parent = None
    for m in list(o.modifiers):
        o.modifiers.remove(m)
bpy.ops.object.select_all(action="DESELECT")
for o in meshes + added:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.context.object.vertex_groups.clear()
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True)
print("plus:", piece, len(bpy.context.object.data.vertices), "vertices")
