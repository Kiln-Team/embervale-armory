"""Blender (headless): rough grey test weapons for the move-fit test, one glb each, and one shared 2x2 colour texture.
Shapes are written in the game's weapon space (grip at the origin, length along +y, cutting edge towards +z, thin in
x) and turned into Blender's (x, y, z) = (-gx, -gz, gy), which the glTF export and the pack builder turn back.
Usage: blender -b --factory-startup --python make_shapes.py -- <out dir>"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

out_dir = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out_dir, exist_ok=True)

SIZE = 64
COLORS = {"steel": (0.50, 0.52, 0.55), "dark": (0.16, 0.14, 0.13), "wood": (0.36, 0.25, 0.15),
          "light": (0.72, 0.72, 0.70)}
CELL = {"steel": (0, 0), "dark": (1, 0), "wood": (0, 1), "light": (1, 1)}
img = bpy.data.images.new("fit_tex", SIZE, SIZE, alpha=False)
px = [0.0] * (SIZE * SIZE * 4)
for y in range(SIZE):
    for x in range(SIZE):
        name = next(n for n, c in CELL.items() if c == (x * 2 // SIZE, y * 2 // SIZE))
        i = (y * SIZE + x) * 4
        px[i:i + 4] = (*COLORS[name], 1.0)
img.pixels = px
img.filepath_raw = os.path.join(out_dir, "fit_tex.png")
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
                loop[self.uv].uv = ((cx + 0.5) / 2, (cy + 0.5) / 2)

    def box(self, lo, hi, color):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1),
             (x0, y1, z1)]
        vs = [self.bm.verts.new(g2b(p)) for p in c]
        quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self._paint([self.bm.faces.new([vs[i] for i in q]) for q in quads], color)

    def strip(self, a_pts, b_pts, half_t, color):
        """A flat slab in the y-z plane between two point rows (each (y, z)), 2*half_t thick in x."""
        faces = []
        rows = []
        for (ay, az), (by, bz) in zip(a_pts, b_pts):
            rows.append([self.bm.verts.new(g2b(p)) for p in
                         ((-half_t, ay, az), (half_t, ay, az), (half_t, by, bz), (-half_t, by, bz))])
        for r0, r1 in zip(rows, rows[1:]):
            for k in range(4):
                faces.append(self.bm.faces.new([r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]]))
        faces.append(self.bm.faces.new(rows[0][::-1]))
        faces.append(self.bm.faces.new(rows[-1]))
        self._paint(faces, color)

    def rod(self, y0, y1, radius, color, z=0.0, segments=8):
        made = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius,
                                     depth=y1 - y0, matrix=Matrix.Translation(g2b((0, (y0 + y1) / 2, z))))
        self._paint({f for v in made["verts"] for f in v.link_faces}, color)

    def cone(self, base, tip, radius, color, segments=6):
        """A spike from a base point to a tip (game space)."""
        b, t = g2b(base), g2b(tip)
        d = t - b
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        made = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=radius, radius2=0.002,
                                     depth=d.length, matrix=Matrix.Translation((b + t) / 2) @ rot)
        self._paint({f for v in made["verts"] for f in v.link_faces}, color)

    def ball(self, centre, radius, color, squash_x=1.0):
        m = Matrix.Translation(g2b(centre)) @ Matrix.Diagonal((squash_x, 1, 1, 1))
        made = bmesh.ops.create_icosphere(self.bm, subdivisions=2, radius=radius, matrix=m)
        self._paint({f for v in made["verts"] for f in v.link_faces}, color)

    def disc(self, centre, radius, x0, x1, color, segments=24):
        """A round plate facing x, between x0 and x1, centred at (y, z)."""
        rot = Matrix.Rotation(math.pi / 2, 4, "Y")
        m = Matrix.Translation(g2b(((x0 + x1) / 2, centre[0], centre[1]))) @ rot
        made = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius,
                                     depth=abs(x1 - x0), matrix=m)
        self._paint({f for v in made["verts"] for f in v.link_faces}, color)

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


def hilt(s, guard=0.11, grip=0.15):
    s.box((-0.018, 0.0, -guard), (0.018, 0.035, guard), "dark")
    s.box((-0.014, -grip, -0.018), (0.014, 0.0, 0.018), "wood")
    s.box((-0.024, -grip - 0.045, -0.028), (0.024, -grip, 0.028), "dark")


# falchion: straight back (z -0.03), edge swelling towards the tip, clipped point; 1.05 m
s = Shape("falchion")
edge = [(0.035, 0.035), (0.45, 0.05), (0.75, 0.09), (0.93, 0.10), (1.05, -0.03)]
back = [(0.035, -0.03), (0.45, -0.03), (0.75, -0.03), (0.93, -0.03), (1.05, -0.03)]
s.strip(edge, back, 0.008, "steel")
hilt(s)
s.save()

# rapier: thin 1.2 m blade, cup guard
s = Shape("rapier")
s.strip([(0.03, 0.011), (0.9, 0.008), (1.2, 0.0)], [(0.03, -0.011), (0.9, -0.008), (1.2, 0.0)], 0.005, "steel")
s.ball((0, 0.03, 0), 0.065, "light", squash_x=1.0)
s.box((-0.012, 0.0, -0.13), (0.012, 0.02, 0.13), "dark")
s.box((-0.013, -0.14, -0.015), (0.013, 0.0, 0.015), "wood")
s.ball((0, -0.165, 0), 0.028, "dark")
s.save()

# sickle: a handle and a hooked blade curving forward (+z) and back down; about 0.75 m with the grip
s = Shape("sickle")
s.rod(-0.15, 0.36, 0.017, "wood")
cy, cz, outer = 0.36, 0.22, 0.22
o_pts, i_pts = [], []
for k in range(13):
    a = math.radians(k * 200 / 12)
    inner = outer - 0.075 * (1 - k / 12) ** 0.7 - 0.004
    o_pts.append((cy + outer * math.sin(a), cz - outer * math.cos(a)))
    i_pts.append((cy + inner * math.sin(a), cz - inner * math.cos(a)))
s.strip(o_pts, i_pts, 0.006, "steel")
s.save()

# morning star: shaft, a spiked ball fixed on its end; 0.95 m
s = Shape("morning_star")
s.rod(-0.15, 0.72, 0.018, "wood")
s.rod(0.66, 0.74, 0.028, "dark")
c = (0, 0.82, 0)
s.ball(c, 0.085, "steel")
for d in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1), (0.7, 0.7, 0), (-0.7, 0.7, 0), (0, 0.7, 0.7),
          (0, 0.7, -0.7), (0.7, 0, 0.7), (-0.7, 0, 0.7), (0.7, 0, -0.7), (-0.7, 0, -0.7)]:
    n = Vector(d).normalized()
    s.cone(tuple(Vector(c) + n * 0.07), tuple(Vector(c) + n * 0.15), 0.022, "light")
s.save()

# scythe: a 2.1 m shaft held 0.5 m from its lower end, a 0.9 m blade at a right angle at the top, bowed down
s = Shape("scythe")
s.rod(-0.5, 1.6, 0.02, "wood")
s.rod(1.5, 1.62, 0.03, "dark")
top, bottom = [], []
for k in range(9):
    t = k / 8
    z = 0.02 + 0.88 * t
    y = 1.6 - 0.22 * t * t
    w = 0.11 * (1 - t) ** 0.8 + 0.004
    top.append((y, z))
    bottom.append((y - w, z))
s.strip(top, bottom, 0.006, "steel")
s.save()

# war pick: a 1.8 m shaft held 0.5 m from its lower end, a head across: a long spike forward, a hammer face back
s = Shape("war_pick")
s.rod(-0.5, 1.3, 0.021, "wood")
s.box((-0.035, 1.16, -0.13), (0.035, 1.26, 0.06), "dark")
s.box((-0.045, 1.15, -0.17), (0.045, 1.27, -0.13), "steel")
s.strip([(1.25, 0.06), (1.20, 0.25), (1.08, 0.40)], [(1.17, 0.06), (1.15, 0.25), (1.08, 0.40)], 0.018, "steel")
s.save()

# shield: round, 0.75 m across, placed as the game's round shield (face towards -x, centre below and behind the hand)
s = Shape("shield")
s.disc((-0.10, -0.18), 0.375, -0.07, -0.03, "wood")
s.disc((-0.10, -0.18), 0.385, -0.06, -0.04, "dark", segments=24)
s.ball((-0.07, -0.10, -0.18), 0.09, "steel", squash_x=0.8)
s.box((-0.03, -0.17, -0.20), (0.0, -0.03, -0.16), "dark")
s.save()

# ---- jointed kinds (skinned afterwards onto the game weapon's joints with rebind_to_rig.py --in-place) ----
# bow: grip at the origin, limbs to y +-0.78 curving towards +z, recurved tips, string at z 0.27
s = Shape("bow")
outer, inner = [], []
for k in range(-12, 13):
    y = 0.78 * k / 12
    a = abs(k) / 12
    z = 0.30 * a * a - 0.05 * max(0.0, a - 0.8) / 0.2  # belly forward, the last fifth bends back
    w = 0.030 - 0.016 * a
    outer.append((y, z + w))
    inner.append((y, z - w))
s.strip(outer, inner, 0.016, "wood")
s.box((-0.022, -0.09, -0.035), (0.022, 0.09, 0.035), "dark")
s.strip([(-0.78, 0.262), (0.78, 0.262)], [(-0.78, 0.256), (0.78, 0.256)], 0.003, "light")
s.save()

# staff: shaft from y -0.68 to 0.62, a crescent head above it
s = Shape("staff")
s.rod(-0.68, 0.62, 0.02, "wood")
s.rod(0.56, 0.64, 0.03, "dark")
o_pts, i_pts = [], []
for k in range(13):
    a = math.radians(-120 + k * 240 / 12)
    wdt = 0.035 * math.cos(math.radians(-120 + k * 240 / 12) / 2.7) ** 2 + 0.004
    o_pts.append((0.74 - 0.12 * math.cos(a), 0.12 * math.sin(a)))
    i_pts.append((0.74 - (0.12 - wdt) * math.cos(a), (0.12 - wdt) * math.sin(a)))
s.strip(o_pts, i_pts, 0.008, "steel")
s.ball((0, 0.74, 0), 0.03, "light")
s.save()

# wand: a short rod from y -0.19 to 0.40 with a caged ball at the tip
s = Shape("wand")
s.rod(-0.19, 0.40, 0.012, "wood")
s.rod(-0.19, -0.15, 0.02, "dark")
s.ball((0, 0.45, 0), 0.04, "light")
for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    s.cone((0.025 * d[0], 0.38, 0.025 * d[1]), (0.045 * d[0], 0.52, 0.045 * d[1]), 0.008, "steel", segments=4)
s.save()

# ---- second batch: more shapes on the game's move sets ----
# katana (one-handed sword moves): a slim blade with a slight back curve, small guard, long grip; 1.0 m of blade
s = Shape("katana")
edge, back = [], []
for k in range(11):
    t = k / 10
    y = 0.03 + 0.97 * t
    bend = -0.07 * t * t
    w = 0.030 - 0.012 * t if k < 10 else 0.0
    edge.append((y, bend + w))
    back.append((y, bend - 0.008 if k < 10 else bend))
s.strip(edge, back, 0.006, "steel")
s.box((-0.035, 0.0, -0.045), (0.035, 0.02, 0.045), "dark")
s.box((-0.013, -0.25, -0.017), (0.013, 0.0, 0.017), "wood")
s.save()

# khopesh (one-handed sword moves): a straight forte, then a sickle-like belly; 0.9 m
s = Shape("khopesh")
edge = [(0.03, 0.025), (0.30, 0.025)]
back = [(0.03, -0.025), (0.30, -0.025)]
for k in range(1, 11):
    a = math.radians(k * 110 / 10)
    r_out, r_in = 0.30, 0.30 - 0.055 * (1 - 0.55 * k / 10)
    edge.append((0.30 + r_out * math.sin(a), 0.025 - r_out * (1 - math.cos(a)) + 0.0))
    back.append((0.30 + r_in * math.sin(a), -0.025 - r_in * (1 - math.cos(a)) + 0.055))
s.strip(edge, back, 0.007, "steel")
hilt(s, guard=0.06)
s.save()

# cleaver (one-handed axe moves): a broad oblong blade on a short handle; 0.62 m
s = Shape("cleaver")
s.strip([(0.16, 0.17), (0.60, 0.19), (0.62, 0.12)], [(0.16, -0.02), (0.60, -0.02), (0.62, -0.02)], 0.007, "steel")
s.rod(-0.14, 0.18, 0.018, "wood")
s.save()

# hatchet (one-handed axe moves): a bearded head on a 0.7 m haft
s = Shape("hatchet")
s.rod(-0.16, 0.56, 0.017, "wood")
s.strip([(0.56, -0.03), (0.57, 0.05), (0.60, 0.17), (0.52, 0.20), (0.36, 0.19)],
        [(0.44, -0.03), (0.44, 0.05), (0.45, 0.10), (0.42, 0.13), (0.36, 0.19)], 0.012, "steel")
s.save()

# glaive (greatsword moves): a long shaft with a single-edged blade as its upper third; 2.1 m, grip 0.5 from the end
s = Shape("glaive")
s.rod(-0.5, 0.95, 0.02, "wood")
s.rod(0.90, 0.98, 0.03, "dark")
s.strip([(0.95, 0.03), (1.20, 0.09), (1.45, 0.10), (1.60, -0.02)],
        [(0.95, -0.03), (1.20, -0.03), (1.45, -0.03), (1.60, -0.02)], 0.008, "steel")
s.strip([(1.08, -0.03), (1.12, -0.03)], [(1.02, -0.12), (1.04, -0.12)], 0.006, "steel")
s.save()

# halberd (two-handed moves): axe blade, back hook and top spike on a 2.0 m shaft
s = Shape("halberd")
s.rod(-0.5, 1.25, 0.02, "wood")
s.strip([(1.36, 0.02), (1.40, 0.14), (1.30, 0.24), (1.12, 0.24), (1.02, 0.14)],
        [(1.25, 0.02), (1.24, 0.06), (1.21, 0.08), (1.18, 0.06), (1.15, 0.02)], 0.009, "steel")
s.strip([(1.24, -0.02), (1.22, -0.16)], [(1.16, -0.02), (1.20, -0.16)], 0.008, "steel")
s.cone((0, 1.25, 0), (0, 1.55, 0), 0.03, "steel", segments=4)
s.save()

# maul (two-handed moves): a great block head on a 1.6 m haft
s = Shape("maul")
s.rod(-0.4, 1.05, 0.024, "wood")
s.box((-0.10, 1.02, -0.17), (0.10, 1.22, 0.17), "steel")
s.box((-0.11, 1.03, -0.19), (0.11, 1.21, -0.17), "dark")
s.box((-0.11, 1.03, 0.17), (0.11, 1.21, 0.19), "dark")
s.save()

# great club (two-handed moves): a tapering log with iron studs; 1.7 m
s = Shape("great_club")
for k in range(6):
    y0 = -0.4 + k * 0.28
    s.rod(y0, y0 + 0.28, 0.022 + 0.016 * k, "wood")
for k in range(8):
    a = math.radians(k * 135)
    y = 0.75 + 0.07 * k
    r = 0.022 + 0.016 * ((y + 0.4) / 0.28 - 0.5)
    s.cone((r * 0.8 * math.cos(a), y, r * 0.8 * math.sin(a)), ((r + 0.05) * math.cos(a), y, (r + 0.05) * math.sin(a)),
           0.016, "steel", segments=5)
s.save()

# kukri (dagger moves, one per hand): a short forward-curving blade; 0.45 m
s = Shape("kukri")
edge = [(0.02, 0.018), (0.16, 0.03), (0.30, 0.07), (0.38, 0.065), (0.43, 0.0)]
back = [(0.02, -0.015), (0.16, -0.02), (0.30, -0.035), (0.38, -0.03), (0.43, 0.0)]
s.strip(edge, back, 0.005, "steel")
s.box((-0.011, -0.12, -0.015), (0.011, 0.02, 0.015), "wood")
s.save()

# tomahawk pair is the hatchet at a smaller scale (the pack's "scale")

# flail (one-handed mace moves): modelled stretched out; the pack turns the links and the head back along the handle
# to where the game's chain is bound (chain_slots with a pivot at 0.5)
s = Shape("flail")
s.rod(-0.15, 0.47, 0.018, "wood")
s.rod(0.47, 0.498, 0.027, "dark")
for k in range(2):  # links 20 cm apart (the pack's chain_scale 1.628 on the dagger's 12.3 cm)
    y = 0.502 + 0.2 * k
    s.box((-0.007, y + 0.002, -0.020), (0.007, y + 0.102, 0.020), "steel")
    s.box((-0.020, y + 0.098, -0.007), (0.020, y + 0.196, 0.007), "steel")
s.ball((0, 0.985, 0), 0.07, "steel")
for a in range(6):
    c, sn = math.cos(math.radians(60 * a)), math.sin(math.radians(60 * a))
    s.cone((0.06 * c, 0.985, 0.06 * sn), (0.12 * c, 0.985, 0.12 * sn), 0.02, "dark", segments=5)
s.cone((0, 1.045, 0), (0, 1.105, 0), 0.02, "dark", segments=5)
s.save()
