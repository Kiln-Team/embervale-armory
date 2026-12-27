"""Blender (headless): turnaround pictures and measurements of one Meshy weapon model.

  blender --background --factory-startup --python render_turnaround.py -- <model.glb> <out_dir> [--size 1024] [--flip]

Writes <out_dir>/front.png, side.png, back.png, tq.png (studio light, texture, see-through background) and
front_flat.png (texture alone, no light: shows what is painted into the texture), and <out_dir>/stats.json.
After a glTF import the model's front (the picture it was made from) looks along -Y, up is +Z, so the edge-on depth
is the Y extent. Meshy turns some models half round: --flip takes the +Y side as the front. front, side and back share one scale.
"""
import json
import os
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out_dir = os.path.abspath(argv[0]), os.path.abspath(argv[1])
size = int(argv[argv.index("--size") + 1]) if "--size" in argv else 1024
FLIP = "--flip" in argv        # the design's side looks along +Y in this model (detect_front.py finds these)
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
scene = bpy.context.scene
meshes = [o for o in scene.objects if o.type == "MESH" and o.data.polygons]
pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
lo = Vector([min(p[k] for p in pts) for k in range(3)])
hi = Vector([max(p[k] for p in pts) for k in range(3)])
dims = hi - lo
centre = (lo + hi) / 2

# ---- measurements
stats = {"file": src, "objects": len(meshes),
         "tris": sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons),
         "verts_file": sum(len(o.data.vertices) for o in meshes),
         "bbox": {"width_x": round(dims.x, 4), "depth_y": round(dims.y, 4), "height_z": round(dims.z, 4)},
         "materials": [m.name for m in bpy.data.materials],
         "images": [{"name": i.name, "size": list(i.size)} for i in bpy.data.images]}
longest = max(dims)
stats["depth_over_height"] = round(dims.y / dims.z, 4)
stats["depth_over_longest"] = round(dims.y / longest, 4)
stats["width_over_height"] = round(dims.x / dims.z, 4)

# depth per slice along the longest in-plane axis (the bounding box's depth is often set by one knob)
axis = 2 if dims.z >= dims.x else 0
N = 40
sl = [[1e9, -1e9, 1e9, -1e9] for _ in range(N)]
other = 0 if axis == 2 else 2
for p in pts:
    k = min(N - 1, int((p[axis] - lo[axis]) / dims[axis] * N))
    s = sl[k]
    s[0], s[1] = min(s[0], p.y), max(s[1], p.y)
    s[2], s[3] = min(s[2], p[other]), max(s[3], p[other])
depths = sorted(s[1] - s[0] for s in sl if s[1] > s[0])
stats["slice_axis"] = "z" if axis == 2 else "x"
stats["slice_depth_median_over_longest"] = round(depths[len(depths) // 2] / longest, 4)
stats["slice_depth_min_over_longest"] = round(depths[0] / longest, 4)
stats["slice_depth_profile"] = [round((s[1] - s[0]) / longest, 3) if s[1] > s[0] else 0 for s in sl]
stats["slice_width_profile"] = [round((s[3] - s[2]) / longest, 3) if s[3] > s[2] else 0 for s in sl]

# loose parts: weld the seams' doubled vertices first, then count connected pieces
bm = bmesh.new()
for o in meshes:
    me = o.data.copy()
    me.transform(o.matrix_world)
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=longest * 1e-5)
bm.verts.ensure_lookup_table()
stats["verts_welded"] = len(bm.verts)
seen = [False] * len(bm.verts)
parts = []
for v0 in bm.verts:
    if seen[v0.index]:
        continue
    stack, faces, plo, phi = [v0], set(), [1e9] * 3, [-1e9] * 3
    seen[v0.index] = True
    while stack:
        v = stack.pop()
        for k in range(3):
            plo[k], phi[k] = min(plo[k], v.co[k]), max(phi[k], v.co[k])
        for f in v.link_faces:
            faces.add(f.index)
        for e in v.link_edges:
            w = e.other_vert(v)
            if not seen[w.index]:
                seen[w.index] = True
                stack.append(w)
    parts.append({"tris": len(faces), "size": [round((phi[k] - plo[k]) / longest, 3) for k in range(3)],
                  "centre": [round(((phi[k] + plo[k]) / 2 - centre[k]) / longest, 3) for k in range(3)]})
parts.sort(key=lambda p: -p["tris"])
stats["parts"] = len(parts)
stats["parts_largest"] = parts[:8]
stats["tris_outside_largest_part"] = sum(p["tris"] for p in parts[1:])
stats["open_edges"] = sum(1 for e in bm.edges if len(e.link_faces) == 1)
stats["nonmanifold_edges"] = sum(1 for e in bm.edges if len(e.link_faces) > 2)
bm.free()

# ---- pictures
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.color_type = "TEXTURE"
sh.show_specular_highlight = False
sh.show_shadows = False
sh.show_cavity = False
sh.show_backface_culling = False
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.resolution_x = scene.render.resolution_y = size
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
reach = max((p - centre).length for p in pts)
FILL = 0.92
flat_scale = max(dims.x, dims.y, dims.z) / FILL
VIEWS = [("front", (0, -1, 0), "STUDIO"), ("side", (1, 0, 0), "STUDIO"), ("back", (0, 1, 0), "STUDIO"),
         ("tq", (0.62, -0.62, 0.48), "STUDIO"), ("front_flat", (0, -1, 0), "FLAT")]
for name, d, light in VIEWS:
    d = Vector((-d[0], -d[1], d[2]) if FLIP else d).normalized()
    right = (-d).cross(Vector((0, 0, 1))).normalized()
    up = right.cross(-d)
    if name == "tq":
        xs = [(q - centre).dot(right) for q in pts]
        ys = [(q - centre).dot(up) for q in pts]
        aim = centre + right * ((min(xs) + max(xs)) / 2) + up * ((min(ys) + max(ys)) / 2)
        cam_data.ortho_scale = max(max(xs) - min(xs), max(ys) - min(ys)) / FILL
    else:
        aim = centre
        cam_data.ortho_scale = flat_scale
    cam_data.clip_end = 4 * reach + 10
    cam.location = aim + d * (2 * reach + 1)
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sh.light = light
    scene.render.filepath = os.path.join(out_dir, name + ".png")
    bpy.ops.render.render(write_still=True)
stats["flipped"] = FLIP
stats["pixels_per_unit"] = round(size / flat_scale, 2)
with open(os.path.join(out_dir, "stats.json"), "w") as f:
    json.dump(stats, f, indent=1)
print("STATS " + json.dumps({k: v for k, v in stats.items() if "profile" not in k}))
