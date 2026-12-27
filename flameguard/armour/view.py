"""Renders a glb's meshes framed on their own, from the front-left: view.py -- <in.glb> <out.png>"""
import sys, math, bpy
from mathutils import Vector
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"]
shapes = {pb.custom_shape for a in arm for pb in a.pose.bones if pb.custom_shape}
meshes = [o for o in bpy.data.objects if o.type == "MESH" and o not in shapes and not o.name.startswith("Icosphere")]
for o in bpy.data.objects:
    if o.type == "MESH" and o not in meshes:
        o.hide_render = True
pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
mid, size = (lo + hi) / 2, max((hi - lo).x, (hi - lo).z, (hi - lo).y)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(cam)
cam.data.type, cam.data.ortho_scale = "ORTHO", size * 1.35
d = Vector((0.55, -1.0, 0.3)).normalized()
cam.location = mid + d * 5
cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
sc = bpy.context.scene
sc.camera = cam
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "SINGLE"
sc.display.shading.single_color = (0.55, 0.55, 0.6)
sc.display.shading.show_cavity = True
sc.render.resolution_x = sc.render.resolution_y = 500
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
