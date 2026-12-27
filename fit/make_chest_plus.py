"""A game chest piece with two shoulder plates and a breast plate of our own added (a still glb, in place)."""
import sys
import bpy

src, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("armor")]
for o in list(bpy.data.objects):
    if o not in meshes:
        bpy.data.objects.remove(o, do_unlink=True)
mat = bpy.data.materials["game_material_1"]
added = []
for side in (1, -1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.1, location=(side * 0.21, 0.02, 1.52))
    o = bpy.context.object
    o.scale = (1.25, 1.15, 0.6)
    o.rotation_euler = (0, side * 0.5, 0)
    added.append(o)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.185, 1.36))
o = bpy.context.object
o.scale = (0.27, 0.035, 0.2)
added.append(o)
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
print("chest_plus:", len(bpy.context.object.data.vertices), "vertices")
