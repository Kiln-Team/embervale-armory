import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys, bpy
from mathutils import Vector
A = (gear_paths.ROOT + "/flameguard/armour/game_%s.glb")
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in ("chest", "legs", "hands", "feet", "head"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=A % n)
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.type == "ARMATURE" and n == "chest":
            for b in o.data.bones:
                p = o.matrix_world @ b.head_local
                if abs(p.x) > -1 and int(b.name[1:4]) < 100: print("J", b.name, b.parent.name if b.parent else "-", [round(c, 3) for c in p])
        if o.type == "MESH" and o.name.startswith("armor"):
            v = [o.matrix_world @ x.co for x in o.data.vertices]
            print("P", n, o.name, len(v), [(round(min(c[i] for c in v), 2), round(max(c[i] for c in v), 2)) for i in range(3)], [m.name for m in o.data.materials])
            for k, m in enumerate(o.data.materials):
                m.diffuse_color = {"chest": (.5, .5, .6, 1), "legs": (.6, .5, .4, 1), "hands": (.4, .6, .4, 1), "feet": (.6, .4, .4, 1), "head": (.6, .6, .3, 1)}[n]
                if m.name.startswith("game_material_1"): m.diffuse_color = (.9, .3, .3, 1)
        elif o.type == "MESH":
            o.hide_render = True
sc = bpy.context.scene
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type, cam.data.ortho_scale = "ORTHO", 2.1
sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.show_cavity = True
sc.render.resolution_x = sc.render.resolution_y = 800
for n, d in (("f", (0, -1, 0)), ("s", (1, 0, 0)), ("b", (0, 1, 0))):
    d = Vector(d); cam.location = Vector((0, 0, 1)) + d * 5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = (gear_paths.ROOT + "/sets/noon_lion/work/game_%s.png") % n
    bpy.ops.render.render(write_still=True)
