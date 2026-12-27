"""Blender (headless): the Flameguard set (zone 1) as plain models in the set's colours: dark worked iron, oak, a green
cloth wrap, a brass flame mark. One glb each and one shared 4x4 colour texture.
Shapes are written in the game's weapon space (grip at the origin, length along +y, cutting edge towards +z, thin in
x) and turned into Blender's (x, y, z) = (-gx, -gz, gy), which the glTF export and the pack builder turn back.
Usage: blender -b --factory-startup --python make_models.py -- <out dir>"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

out_dir = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out_dir, exist_ok=True)

SIZE, GRID = 64, 4
COLORS = {"iron": (0.115, 0.115, 0.125), "steel": (0.40, 0.42, 0.45), "oak": (0.30, 0.19, 0.10),
          "cloth": (0.13, 0.27, 0.14), "brass": (0.60, 0.43, 0.15), "ember": (0.95, 0.40, 0.06),
          "bone": (0.74, 0.70, 0.61), "leather": (0.21, 0.13, 0.08), "string": (0.68, 0.63, 0.52),
          "ash": (0.27, 0.26, 0.25), "edge": (0.62, 0.64, 0.66), "soot": (0.05, 0.05, 0.055)}
CELL = {name: (i % GRID, i // GRID) for i, name in enumerate(COLORS)}
img = bpy.data.images.new("flameguard", SIZE, SIZE, alpha=False)
px = [0.0] * (SIZE * SIZE * 4)
by_cell = {c: n for n, c in CELL.items()}
for y in range(SIZE):
    for x in range(SIZE):
        name = by_cell.get((x * GRID // SIZE, y * GRID // SIZE), "soot")
        i = (y * SIZE + x) * 4
        px[i:i + 4] = (*COLORS[name], 1.0)
img.pixels = px
img.filepath_raw = os.path.join(out_dir, "flameguard.png")
img.file_format = "PNG"
img.save()


def g2b(p):
    return Vector((-p[0], -p[2], p[1]))


class Shape:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def _paint(self, faces, color):
        cx, cy = CELL[color]
        for f in faces:
            for loop in f.loops:
                loop[self.uv].uv = ((cx + 0.5) / GRID, (cy + 0.5) / GRID)

    def box(self, lo, hi, color):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1),
             (x0, y1, z1)]
        vs = [self.bm.verts.new(g2b(p)) for p in c]
        quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self._paint([self.bm.faces.new([vs[i] for i in q]) for q in quads], color)

    def strip(self, a_pts, b_pts, half_t, color, half_b=None, x=0.0):
        """A slab in the y-z plane between two point rows (each (y, z)): 2*half_t thick along row a, 2*half_b along
        row b (a blade: a = the edge, thin; b = the back, thick)."""
        half_b = half_t if half_b is None else half_b
        faces, rows = [], []
        for (ay, az), (by, bz) in zip(a_pts, b_pts):
            rows.append([self.bm.verts.new(g2b(p)) for p in
                         ((x - half_t, ay, az), (x + half_t, ay, az), (x + half_b, by, bz), (x - half_b, by, bz))])
        for r0, r1 in zip(rows, rows[1:]):
            for k in range(4):
                faces.append(self.bm.faces.new([r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]]))
        faces.append(self.bm.faces.new(rows[0][::-1]))
        faces.append(self.bm.faces.new(rows[-1]))
        self._paint(faces, color)

    def blade(self, edge, back, color="steel", t_back=0.009, t_edge=0.0015):
        self.strip(edge, back, t_edge, color, half_b=t_back)

    def rod(self, y0, y1, radius, color, z=0.0, segments=8, x=0.0, radius2=None):
        made = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=radius,
                                     radius2=radius if radius2 is None else radius2,
                                     depth=y1 - y0, matrix=Matrix.Translation(g2b((x, (y0 + y1) / 2, z))))
        self._paint({f for v in made["verts"] for f in v.link_faces}, color)

    def cone(self, base, tip, radius, color, segments=6, tip_radius=0.002):
        b, t = g2b(base), g2b(tip)
        d = t - b
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        made = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=radius, radius2=tip_radius,
                                     depth=d.length, matrix=Matrix.Translation((b + t) / 2) @ rot)
        self._paint({f for v in made["verts"] for f in v.link_faces}, color)

    def ball(self, centre, radius, color, squash_x=1.0, subdivisions=2):
        m = Matrix.Translation(g2b(centre)) @ Matrix.Diagonal((squash_x, 1, 1, 1))
        made = bmesh.ops.create_icosphere(self.bm, subdivisions=subdivisions, radius=radius, matrix=m)
        self._paint({f for v in made["verts"] for f in v.link_faces}, color)

    def disc(self, centre, radius, x0, x1, color, segments=24):
        """A round plate facing x, between x0 and x1, centred at (y, z)."""
        rot = Matrix.Rotation(math.pi / 2, 4, "Y")
        m = Matrix.Translation(g2b(((x0 + x1) / 2, centre[0], centre[1]))) @ rot
        made = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius,
                                     depth=abs(x1 - x0), matrix=m)
        self._paint({f for v in made["verts"] for f in v.link_faces}, color)

    def flame(self, y, z, size, x_half, color="brass"):
        """The set's mark: a small flame (a teardrop leaning to one side) on both flat sides, its foot at (y, z)."""
        outline = [(0.0, -0.30), (0.22, -0.34), (0.50, -0.26), (0.72, -0.10), (1.0, 0.12)]
        inner = [(0.0, 0.30), (0.22, 0.36), (0.50, 0.30), (0.72, 0.20), (1.0, 0.12)]
        a = [(y + size * u, z + size * v) for u, v in outline]
        b = [(y + size * u, z + size * v) for u, v in inner]
        self.strip(a, b, x_half, color)

    def wrap(self, y0, y1, radius, color="cloth", bands=4):
        """A cloth wrap on a round grip: slightly wider rings, one after another."""
        step = (y1 - y0) / bands
        for k in range(bands):
            self.rod(y0 + k * step, y0 + (k + 0.86) * step, radius, color, segments=8)

    def save(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        count = len(self.bm.verts)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        mesh.materials.append(bpy.data.materials.new("game_material_0"))
        for o in bpy.context.scene.objects:
            o.select_set(o == obj)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_flat()
        path = os.path.join(out_dir, self.name + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                                  export_apply=True, export_tangents=False)
        print("wrote", path, count, "verts")


# Keeper's Falchion: straight thick back, an edge that swells towards a clipped point, an S guard; 1.05 m
s = Shape("falchion")
edge = [(0.04, 0.036), (0.30, 0.044), (0.55, 0.062), (0.76, 0.090), (0.92, 0.100), (1.00, 0.060), (1.05, -0.028)]
back = [(0.04, -0.030), (0.30, -0.030), (0.55, -0.030), (0.76, -0.030), (0.90, -0.030), (0.98, -0.030), (1.05, -0.030)]
s.blade(edge, back)
s.strip([(0.04, 0.012), (0.70, 0.012)], [(0.04, -0.004), (0.70, -0.004)], 0.0098, "ash")  # the fuller
s.box((-0.020, 0.0, -0.10), (0.020, 0.036, 0.11), "iron")
s.box((-0.016, 0.036, 0.085), (0.016, 0.075, 0.11), "iron")    # guard's tip turned to the blade
s.box((-0.016, -0.04, -0.10), (0.016, 0.0, -0.075), "iron")    # and to the hand on the back side
s.flame(0.006, 0.0, 0.05, 0.0215)
s.rod(-0.15, 0.0, 0.0165, "oak")
s.wrap(-0.13, -0.02, 0.019)
s.rod(-0.19, -0.15, 0.026, "iron", radius2=0.020)
s.save()

# Ashen Sickle: a bent haft and a broad hooked blade; about 0.78 m with the grip
s = Shape("sickle")
s.rod(-0.15, 0.36, 0.0165, "oak")
s.wrap(-0.12, 0.0, 0.019)
s.rod(-0.17, -0.15, 0.022, "iron")
s.rod(0.30, 0.38, 0.023, "iron")
cy, cz, outer = 0.37, 0.23, 0.23
o_pts, i_pts = [], []
for k in range(15):
    a = math.radians(k * 205 / 14)
    inner = outer - 0.085 * (1 - k / 14) ** 0.75 - 0.003
    o_pts.append((cy + outer * math.sin(a), cz - outer * math.cos(a)))
    i_pts.append((cy + inner * math.sin(a), cz - inner * math.cos(a)))
s.strip(i_pts, o_pts, 0.0015, "steel", half_b=0.008)   # sharp on the inside of the hook
s.flame(0.39, 0.03, 0.04, 0.0095)
s.save()

# Cinder Star: an iron-banded shaft, a faceted head with spikes and an ember glowing in its cage; 0.97 m
s = Shape("morning_star")
s.rod(-0.15, 0.70, 0.018, "oak")
s.wrap(-0.12, 0.0, 0.0205)
s.rod(-0.18, -0.15, 0.024, "iron")
for y in (0.20, 0.45):
    s.rod(y, y + 0.03, 0.0215, "iron")
s.rod(0.64, 0.74, 0.03, "iron")
c = (0, 0.83, 0)
s.ball(c, 0.080, "ember", subdivisions=1)
s.rod(c[1] - 0.016, c[1] + 0.016, 0.088, "iron", segments=10)          # three iron bands cage the ember
s.disc((c[1], 0.0), 0.088, -0.016, 0.016, "iron", segments=10)
s.box((-0.088, c[1] - 0.088, -0.016), (0.088, c[1] + 0.088, 0.016), "iron")
for d in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1), (0.7, 0.7, 0), (-0.7, 0.7, 0), (0, 0.7, 0.7),
          (0, 0.7, -0.7), (0.7, 0, 0.7), (-0.7, 0, 0.7), (0.7, 0, -0.7), (-0.7, 0, -0.7), (0.7, -0.6, 0), (-0.7, -0.6, 0),
          (0, -0.6, 0.7), (0, -0.6, -0.7)]:
    n = Vector(d).normalized()
    s.cone(tuple(Vector(c) + n * 0.07), tuple(Vector(c) + n * 0.16), 0.024, "steel", segments=4)
s.save()

# Pyre Scythe: a 2.1 m shaft held 0.5 m from its lower end, a 0.95 m blade across the top, bowed down, with a
# soot-black back and a brazier ring where the blade meets the shaft
s = Shape("scythe")
s.rod(-0.5, 1.6, 0.02, "oak")
s.wrap(-0.10, 0.10, 0.0225)
s.wrap(0.48, 0.62, 0.0225)
s.rod(-0.54, -0.5, 0.027, "iron")
s.rod(1.48, 1.64, 0.031, "iron")
s.cone((0, 1.64, 0), (0, 1.74, 0), 0.028, "iron", segments=6)
top, bottom = [], []
for k in range(11):
    t = k / 10
    z = 0.02 + 0.93 * t
    y = 1.60 - 0.24 * t * t
    w = 0.125 * (1 - t) ** 0.8 + 0.004
    top.append((y, z))
    bottom.append((y - w, z))
s.strip(bottom, top, 0.0015, "steel", half_b=0.009)
s.strip([(p[0] - 0.012, p[1]) for p in top], top, 0.0105, "soot")
s.strip([(1.62, -0.02), (1.50, -0.02)], [(1.60, -0.14), (1.56, -0.14)], 0.008, "iron")   # the heel behind the shaft
s.flame(1.50, 0.10, 0.07, 0.0105)
s.save()

# Delver's War Pick: a 1.8 m shaft held 0.5 m from its lower end; a long curved spike forward, a hammer face back
s = Shape("war_pick")
s.rod(-0.5, 1.3, 0.021, "oak")
s.wrap(-0.10, 0.10, 0.0235)
s.wrap(0.45, 0.60, 0.0235)
s.rod(-0.54, -0.5, 0.028, "iron")
s.box((-0.036, 1.15, -0.13), (0.036, 1.27, 0.07), "iron")
s.box((-0.048, 1.14, -0.18), (0.048, 1.28, -0.13), "steel")
s.strip([(1.26, 0.07), (1.24, 0.20), (1.18, 0.33), (1.06, 0.44)], [(1.16, 0.07), (1.16, 0.20), (1.12, 0.32), (1.06, 0.44)],
        0.020, "steel", half_b=0.020)
s.cone((0, 1.27, 0), (0, 1.40, 0), 0.026, "iron", segments=4)
for y in (0.95, 1.05):
    s.rod(y, y + 0.03, 0.0245, "iron")
s.flame(1.17, -0.06, 0.06, 0.0375)
s.save()

# Warden's Roundshield: oak planks, an iron rim and boss, a brass flame over the boss; placed as the game's round
# shield (face towards -x, centre below and behind the hand)
s = Shape("shield")
cy, cz = -0.10, -0.18
s.disc((cy, cz), 0.375, -0.07, -0.03, "oak")
s.disc((cy, cz), 0.39, -0.062, -0.038, "iron", segments=24)
for dz in (-0.19, 0.0, 0.19):   # plank seams
    s.box((-0.073, cy - 0.36, cz + dz - 0.004), (-0.069, cy + 0.36, cz + dz + 0.004), "leather")
s.ball((-0.075, cy, cz), 0.095, "iron", squash_x=0.7)
for k in range(8):
    a = math.radians(45 * k + 22.5)
    s.ball((-0.072, cy + 0.30 * math.cos(a), cz + 0.30 * math.sin(a)), 0.018, "steel", subdivisions=1)
s.strip([(cy + 0.10 + 0.20 * u, cz + 0.20 * v) for u, v in [(0.0, -0.30), (0.22, -0.34), (0.50, -0.26), (0.72, -0.10), (1.0, 0.12)]],
        [(cy + 0.10 + 0.20 * u, cz + 0.20 * v) for u, v in [(0.0, 0.30), (0.22, 0.36), (0.50, 0.30), (0.72, 0.20), (1.0, 0.12)]],
        0.004, "brass", x=-0.074)
s.box((-0.03, -0.17, -0.20), (0.0, -0.03, -0.16), "leather")
s.save()

# Kindling Bow (skinned afterwards onto the game bow's joints): grip at the origin, limbs to y +-0.74 curving towards
# +z, iron-shod recurved tips, a cloth grip, string at z 0.27
s = Shape("bow")
outer, inner = [], []
for k in range(-12, 13):
    y = 0.74 * k / 12
    a = abs(k) / 12
    z = 0.30 * a * a - 0.05 * max(0.0, a - 0.8) / 0.2
    w = 0.030 - 0.015 * a
    outer.append((y, z + w))
    inner.append((y, z - w))
s.strip(outer, inner, 0.015, "oak")
s.box((-0.021, -0.09, -0.034), (0.021, 0.09, 0.034), "cloth")
for sign in (-1, 1):
    s.box((-0.018, sign * 0.105 - 0.012, -0.034), (0.018, sign * 0.105 + 0.012, 0.034), "iron")
    s.box((-0.017, sign * 0.72 - 0.035, 0.225), (0.017, sign * 0.72 + 0.035, 0.275), "iron")
s.strip([(-0.74, 0.262), (0.74, 0.262)], [(-0.74, 0.256), (0.74, 0.256)], 0.003, "string")
s.save()

# Flamekeeper's Flail: modelled stretched out; the pack turns the links and the head back along the handle to where
# the game's chain is bound (same heights as the test flail: handle to 0.498, two 20 cm links, head at 0.985)
s = Shape("flail")
s.rod(-0.15, 0.47, 0.018, "oak")
s.wrap(-0.12, 0.0, 0.0205)
s.rod(-0.18, -0.15, 0.024, "iron")
s.rod(0.30, 0.33, 0.0215, "iron")
s.rod(0.44, 0.498, 0.027, "iron")
for k in range(2):
    y = 0.502 + 0.2 * k
    s.box((-0.007, y + 0.002, -0.020), (0.007, y + 0.102, 0.020), "iron")
    s.box((-0.020, y + 0.098, -0.007), (0.020, y + 0.196, 0.007), "iron")
s.ball((0, 0.985, 0), 0.068, "ember", subdivisions=1)
s.rod(0.985 - 0.014, 0.985 + 0.014, 0.076, "iron", segments=10)
s.disc((0.985, 0.0), 0.076, -0.014, 0.014, "iron", segments=10)
s.box((-0.076, 0.985 - 0.076, -0.014), (0.076, 0.985 + 0.076, 0.014), "iron")
for a in range(6):
    c, sn = math.cos(math.radians(60 * a)), math.sin(math.radians(60 * a))
    s.cone((0.06 * c, 0.985, 0.06 * sn), (0.135 * c, 0.985, 0.135 * sn), 0.022, "steel", segments=4)
s.cone((0, 1.045, 0), (0, 1.12, 0), 0.022, "steel", segments=4)
s.save()

# Keeper's Ember (only its picture is used): an ember held in an iron claw
s = Shape("ember")
s.ball((0, 0.10, 0), 0.07, "ember", subdivisions=1)
s.ball((0, 0.10, 0), 0.045, "brass", subdivisions=1)
for k in range(4):
    a = math.radians(90 * k + 45)
    cx, cz = math.cos(a), math.sin(a)
    s.cone((0.085 * cx, 0.0, 0.085 * cz), (0.055 * cx, 0.19, 0.055 * cz), 0.018, "iron", segments=4)
s.rod(-0.03, 0.02, 0.07, "iron", radius2=0.085)
s.save()
