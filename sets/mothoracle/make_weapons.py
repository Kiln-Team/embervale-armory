"""Blender (headless): the Oracle's weapons: make_weapons.py -- staff|wand. Grip at the origin, z up along the weapon. The staff carries a brass
cage with a lantern moth in it, the wand a cocoon of light between two folded wings. -> glb/<weapon>.glb, work/<weapon>_*.png"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from moth_shape import *  # noqa
from moth_kit import *  # noqa
which = sys.argv[-1]; HERE = ME; OUT = os.path.join(HERE, "tex_src", which); K.use(ROPE=W_CORD, IRON=W_BRASS, STRAND=W_FLUFF, WHEAT=W_BRASS)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new("w"); X_, Y_, Z_ = np.eye(3)


def ring(c, r, th, place=W_BRASS, part="rim"): q = np.linspace(0, 2 * np.pi, 25); tube(np.array(c) + np.stack([r * np.cos(q), r * np.sin(q), 0 * q], -1), th, place, part, 7, 9)
def at(c, d=(0, 0, 1)): return Matrix.Translation(Vector(c)) @ Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4()
def moth(c, sc, D=(0, 0, 1), open_=.9, place=W_GLOW):
    """a small moth of light with its head up, seen from -y and +y"""
    c = np.array(c, float); turned([(0, -1.0), (.20, -.75), (.26, -.30), (.17, .02), (.22, .22), (.16, .46), (0, .58)], "moth", place, Matrix.Translation(Vector(c)) @ Matrix.Diagonal((sc, sc, sc, 1)), 10)
    for sd in (1, -1):
        for el, ln, w0 in ((.45, 1.45, .52), (-.60, 1.05, .46)): q = np.linspace(0, 1, 14); D_ = np.array([sd * math.cos(el) * open_, .42, math.sin(el)]); D_ /= np.linalg.norm(D_); Nw = np.array([sd * .42, -1.0, 0]); Nw -= D_ * D_.dot(Nw); Nw /= np.linalg.norm(Nw); S = np.cross(D_, Nw); C = c + D_ * (sc * (.12 + ln * q))[:, None]; wing_leaf(C, S * (leaf_w(q, w0, .25, .62) * sc)[:, None], np.broadcast_to(Nw, C.shape), W_WING, cup=.10, wave=.0008, thick=.0016)
        q = np.linspace(0, 1, 8); tube(c + sc * np.stack([sd * (.06 + .42 * q ** 1.2), -.05 * q, .50 + .45 * np.sin(q * 1.6)], -1), .035 * sc * (1 - .7 * q) + .0003, W_BRASS, "rim", 5, 9)


if which == "staff":
    z = np.linspace(-.64, .50, 60); sway = lambda z: .008 * np.sin(z * 6.0); w_ = .0135 + .0012 * np.sin(z * 23) + .0022 * np.sin(z * 9 + 1); C = np.stack([sway(z), .5 * sway(z + .4), z], -1); loft(C, X_, Y_, w_, w_, W_WOOD, "wood", 1.6)
    q = np.linspace(0, 1, 60); tube(np.stack([sway(-.60 + 1.08 * q) + .0155 * np.cos(q * 19), .5 * sway(-.20 + 1.08 * q) + .0155 * np.sin(q * 19), -.60 + 1.08 * q], -1), .0032, W_BRASS, "rim", 6, 9)      # a brass vine round the wood
    z = np.linspace(-.105, .105, 40); b = 1 + .05 * np.abs(np.sin(np.linspace(0, 12 * np.pi, 40))); loft(np.stack([sway(z), .5 * sway(z + .4), z], -1), X_, Y_, .0185 * b, .0185 * b, W_DARK, "grip", 5)
    for e in (-.105, .105): ring((sway(e), .5 * sway(e + .4), e), .0190, .0038)
    turned([(0, -.720), (.006, -.690), (.012, -.655), (.0185, -.640), (.0180, -.618), (.0145, -.612)], "rim", W_BRASS, Matrix.Identity(4), 14)
    c = np.array([sway(.62), 0, .655]); turned([(.0150, -.170), (.024, -.158), (.018, -.140), (.030, -.118), (.058, -.104), (.061, -.096), (0, -.094)], "rim", W_BRASS, Matrix.Translation(Vector(c)), 20); turned([(0, .150), (.008, .140), (.011, .126), (.022, .112), (.050, .098), (.058, .088), (.056, .082), (0, .081)], "rim", W_BRASS, Matrix.Translation(Vector(c)), 20)
    for i in range(8): a = i * math.pi / 4 + .39; q = np.linspace(-1, 1, 15); r = .054 + .026 * (1 - q ** 2) ** .8; tube(c + np.stack([r * math.cos(a), r * math.sin(a), .092 * q - .006], -1), .0030, W_BRASS, "rim", 6, 9)
    for z_, r in ((-.040, .0775), (.030, .0785)): ring(c + [0, 0, z_], r, .0026)
    moth(c + [0, 0, -.004], .046, open_=.85); tube(c + np.stack([0 * np.arange(4), 0 * np.arange(4), np.linspace(.030, .084, 4)], -1), .0009, W_CORD, "cord", 5, 9)
    q = np.linspace(0, 2 * np.pi, 17); tube(c + np.stack([.016 * np.cos(q), 0 * q, .163 + .016 * np.sin(q)], -1), .0036, W_BRASS, "rim", 7, 9)
    for sd in (1, -1):                                                                          # the cage sits between two great folded wings, with feelers above
        for el, ln, w0, y_ in ((.95, .235, .062, .012), (.05, .150, .046, .016)): q = np.linspace(0, 1, 20); D = np.array([sd * math.cos(el), .10, math.sin(el)]); D /= np.linalg.norm(D); Nw = np.array([0, -1.0, 0]); Nw = Nw - D * D.dot(Nw); Nw /= np.linalg.norm(Nw); S = np.cross(D, Nw); p0 = c + [sd * .040, y_, -.100]; Cw = p0 + D * (ln * q)[:, None] + np.array([sd * .030, 0, 0]) * np.sin(q * 3.0)[:, None]; wing_leaf(Cw, S * leaf_w(q, w0, .24, .60)[:, None], np.broadcast_to(Nw, Cw.shape), W_WING, cup=.15, wave=.003, thick=.0030, rib=W_BRASS)
        q = np.linspace(0, 1, 26); H = c + np.stack([sd * (.010 + .085 * np.sin(q * 1.5)), -.02 * q, .128 + .062 * q - .020 * q ** 3], -1); antenna(H, (0.2 * sd, .3, 1), .020, W_FLUFF, 22, .0030)
    for i in range(30): a = 2 * math.pi * i / 30; d = np.array([math.cos(a), math.sin(a), 0]); tuft(c + d * .021 + [0, 0, -.150], np.array([0, 0, -1]) + d * .5, d, .060, .0060, W_FLUFF, 40 + i, .25, .25)
    for sd, ln in ((1, .15), (-1, .19)): q = np.linspace(0, 1, 12); tube(c + np.stack([sd * (.020 + .010 * np.sin(q * 3)), -.010 - .008 * q, -.150 - ln * q], -1), .0024, W_CORD, "cord", 5, 9); turned([(0, .008), (.007, 0), (.009, -.014), (0, -.032)], "lamp", W_GLOW, at(c + [sd * (.020 + .010 * math.sin(3)), -.018, -.150 - ln]), 10)
    views, tg, ds = [("front", (0, -1, .02)), ("tq", (.8, -.8, .15)), ("side", (1, .02, .02)), ("back", (.5, 1, .3))], (0, 0, .10), 3.3
else:
    z = np.linspace(-.13, .33, 46); k = (z + .13) / .46; w_ = .0120 - .0035 * k + .0010 * np.sin(z * 40); cx = .006 * np.sin(z * 11); C = np.stack([cx, 0 * z, z], -1); loft(C, X_, Y_, w_, w_, W_WOOD, "wood", 2.4)
    z = np.linspace(-.070, .070, 32); b = 1 + .05 * np.abs(np.sin(np.linspace(0, 9 * np.pi, 32))); loft(np.stack([.006 * np.sin(z * 11), 0 * z, z], -1), X_, Y_, .0150 * b, .0150 * b, W_DARK, "grip", 7)
    for e in (-.070, .070): ring((.006 * math.sin(e * 11), 0, e), .0155, .0030)
    turned([(0, -.168), (.008, -.160), (.012, -.146), (.0155, -.134), (.0150, -.122), (.012, -.118)], "rim", W_BRASS, Matrix.Identity(4), 14)
    q = np.linspace(0, 1, 40); tube(np.stack([.006 * np.sin((.08 + .24 * q) * 11) + .0118 * np.cos(q * 16), .0118 * np.sin(q * 16), .08 + .24 * q], -1), .0022, W_BRASS, "rim", 6, 9)
    c = np.array([.006 * math.sin(.33 * 11), 0, .425]); turned([(.0095, -.105), (.017, -.096), (.013, -.084), (.022, -.070), (.026, -.060), (0, -.058)], "rim", W_BRASS, Matrix.Translation(Vector(c)), 16)
    turned([(0, -.058), (.014, -.050), (.0225, -.026), (.0245, .004), (.0205, .032), (.012, .054), (0, .066)], "lamp", W_GLOW, Matrix.Translation(Vector(c)), 18)                    # the cocoon, in silk threads
    for i in range(5): q = np.linspace(0, 1, 24); u_ = np.interp(q, [0, .2, .45, .75, 1], [.016, .0238, .0262, .0215, .006]); a = q * 5.2 + i * 1.2566; tube(c + np.stack([u_ * np.cos(a), u_ * np.sin(a), -.054 + .118 * q], -1), .0015, W_FLUFF if i % 2 else W_BRASS, "silk", 5, 9)
    turned([(.0075, .056), (.0085, .062), (.004, .072), (.0025, .088), (0, .122)], "rim", W_BRASS, Matrix.Translation(Vector(c)), 12)
    for sd in (1, -1):
        for el, ln, w0 in ((1.12, .125, .030), (.35, .082, .023)): q = np.linspace(0, 1, 18); D = np.array([sd * math.cos(el), .10, math.sin(el)]); D /= np.linalg.norm(D); Nw = np.array([0, -1.0, 0]); Nw = Nw - D * D.dot(Nw); Nw /= np.linalg.norm(Nw); S = np.cross(D, Nw); Cw = c + [sd * .018, .004, -.066] + D * (ln * q)[:, None] + np.array([sd * .012, 0, 0]) * np.sin(q * 3.0)[:, None]; wing_leaf(Cw, S * leaf_w(q, w0, .24, .60)[:, None], np.broadcast_to(Nw, Cw.shape), W_WING, cup=.15, wave=.002, thick=.0022, rib=None)
    for i in range(18): a = 2 * math.pi * i / 18; d = np.array([math.cos(a), math.sin(a), 0]); tuft(c + d * .012 + [0, 0, -.092], np.array([0, 0, -1]) + d * .5, d, .032, .0040, W_FLUFF, 80 + i, .25, .25)
    views, tg, ds = [("front", (0, -1, .02)), ("tq", (.8, -.8, .15)), ("side", (1, .02, .02)), ("back", (.5, 1, .3))], (0, 0, .19), 1.65
o = build(which); mat = bpy.data.materials.new("game_material_0"); o.data.materials.clear(); o.data.materials.append(mat); tb, _ = textured(mat, OUT, 2)
shade(o, mat, OUT, np.zeros((N, N), bool), tb=tb, strength=.50, dist=.04); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", which + ".glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True)
print("KIT", which, len(o.data.vertices), "points", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles"); light(); X = os.path.join(HERE, "work", which + "_%s.png"); shoot([(X % n, d) for n, d in views], tg, ds, 900); print("KIT done")
