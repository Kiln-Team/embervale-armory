"""Blender (headless): a plain test sword held at the origin, blade along +Z (glTF +Y), cross guard along Y (glTF Z),
with a four-colour texture. Usage: blender -b --factory-startup --python make_sword.py -- <out.glb> <texture.png>"""
import sys

import bmesh
import bpy

out_glb, out_png = sys.argv[sys.argv.index("--") + 1:][:2]

# texture: four patches in a 2x2 grid (steel, bronze, leather, gold)
SIZE = 64
COLORS = {"steel": (0.62, 0.66, 0.70), "bronze": (0.55, 0.36, 0.16), "leather": (0.22, 0.12, 0.07),
          "gold": (0.80, 0.62, 0.20)}
CELL = {"steel": (0, 0), "bronze": (1, 0), "leather": (0, 1), "gold": (1, 1)}
img = bpy.data.images.new("sword_tex", SIZE, SIZE, alpha=False)
px = [0.0] * (SIZE * SIZE * 4)
for y in range(SIZE):
    for x in range(SIZE):
        name = next(n for n, c in CELL.items() if c == (x * 2 // SIZE, y * 2 // SIZE))
        r, g, b = COLORS[name]
        i = (y * SIZE + x) * 4
        px[i:i + 4] = (r, g, b, 1.0)
img.pixels = px
img.filepath_raw = out_png
img.file_format = "PNG"
img.save()

mesh = bpy.data.meshes.new("test_sword")
bm = bmesh.new()
uv = bm.loops.layers.uv.new("UVMap")


def part(verts, faces, color):
    cx, cy = CELL[color]
    u, v = (cx + 0.5) / 2, (cy + 0.5) / 2
    vs = [bm.verts.new(p) for p in verts]
    for f in faces:
        face = bm.faces.new([vs[i] for i in f])
        for loop in face.loops:
            loop[uv].uv = (u, v)


def box(lo, hi, color):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    verts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1),
             (x0, y1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    part(verts, faces, color)


# blade: a broad leaf with a ridge, from z 0.03 to 1.0; cross-section diamond (x thickness, y width)
rings = [(0.03, 0.045, 0.012), (0.30, 0.060, 0.012), (0.62, 0.085, 0.010), (0.86, 0.060, 0.007)]
verts, faces = [], []
for z, half_w, half_t in rings:
    verts += [(0, -half_w, z), (half_t, 0, z), (0, half_w, z), (-half_t, 0, z)]
verts.append((0, 0, 1.0))  # tip
for r in range(len(rings) - 1):
    a, b = r * 4, r * 4 + 4
    for k in range(4):
        faces.append((a + k, a + (k + 1) % 4, b + (k + 1) % 4, b + k))
top = (len(rings) - 1) * 4
for k in range(4):
    faces.append((top + k, top + (k + 1) % 4, len(verts) - 1))
faces.append((3, 2, 1, 0))
part(verts, faces, "steel")
box((-0.02, -0.17, 0.0), (0.02, 0.17, 0.035), "bronze")      # cross guard
box((-0.015, -0.02, -0.15), (0.015, 0.02, 0.0), "leather")   # grip
box((-0.03, -0.035, -0.20), (0.03, 0.035, -0.15), "gold")    # pommel
bm.normal_update()
bm.to_mesh(mesh)
bm.free()
obj = bpy.data.objects.new("test_sword", mesh)
bpy.context.scene.collection.objects.link(obj)
mat = bpy.data.materials.new("game_material_0")
mesh.materials.append(mat)
for o in bpy.context.scene.objects:
    o.select_set(o == obj)
bpy.context.view_layer.objects.active = obj
bpy.ops.object.shade_flat()
bpy.ops.export_scene.gltf(filepath=out_glb, export_format="GLB", use_selection=True, export_yup=True,
                          export_apply=True, export_tangents=False)
print("wrote", out_glb, out_png)
