"""blender -b --factory-startup --python kit3/graft.py -- <set>: moving cloth and swinging charms for a chest that is finished: ../<set>/glb/
chest_rigged.glb keeps its shape (without the faces CUT names), its uv is squeezed into the upper part of the texture, the new parts wear the strip
below (graft_tex.py first). -> ../<set>_soft/glb/chest_rigged.glb, work/chest_soft.npz, chest_chains.json; softchest.py next."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from kit3 import *  # noqa
import kit3 as k3, kit_mesh, soft, graft_places as g
from soft import soft_panel
name = sys.argv[-1]; HERE = os.path.join(ME, "..", name + "_soft"); begin(HERE, "chest"); OLD = [o for o in new(os.path.join(ME, "..", name, "glb", "chest_rigged.glb"))]; old = max((o for o in OLD if o.type == "MESH"), key=lambda o: len(o.data.vertices))
for k_ in ("M1", "M2", "S1", "S2", "S3", "S5"): setattr(S.p, k_, getattr(g, k_))
p = S.p; kit_mesh.use(ROPE=p.S3, IRON=p.S1, STRAND=p.S3, WHEAT=p.S1); CUT = {"greenwood": .90, "sporecap": .90, "harvest": .985, "copperwarden": .985}.get(name); mw = old.matrix_world.copy()
W_ = [mw @ v.co for v in old.data.vertices]; TREE = BVHTree.FromPolygons(W_, [tuple(f.vertices) for f in old.data.polygons])


def surf(a, z, off=.008):
    """a point just outside the old chest's front, at the angle a"""
    n = Vector(nr(np.array(float(a)))); b = Vector(on_body(a, z, 0.)); h = TREE.ray_cast(b + n * .25, -n, .27); return np.array(h[0] if h[0] else b + n * .05) + np.array(n) * off


def hang(a, z, L, n, draw, lean=.14): m = nr(np.array(float(a))); soft.swing(surf(a, z), -Z_ + m * lean, L, n, lambda P: draw(P, P[-1], unit(P[-1] - P[0]), m))
def chain(P, r=.0032, place=None): tube(np.linspace(P[0], P[-1], 13), r, place or p.S1, "chain", 5, 12)


def under(P, deep, low=.80):
    """points at the height of the old skirt or plates moved in until they lie behind them"""
    Q = P.reshape(-1, 3)
    for i, q in enumerate(Q):
        if q[2] < low: continue
        r = np.array([q[0], q[1] - .02, 0]); n = r / np.linalg.norm(r); o = q + n * .20; h = TREE.ray_cast(Vector(o), Vector(-n), .32)
        if h[0]:
            x = np.array(h[0]) - n * deep; Q[i] = x if (x - q) @ n < 0 else q
    return Q.reshape(P.shape)


def yoke(r, top=1.050):
    k = len(kit_mesh.V); [panel(m, hf, top, .900, -.002, r, .004, .003, 9) for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84))]
    for i in range(k, len(kit_mesh.V)): kit_mesh.V[i] = under(np.array(kit_mesh.V[i], float), .016)


def skirt(front, side, back, pin=6, z=(.440, .500, .450), off=.012, point=(.10, .05, .05), top=1.040, low=.80, ruffle=.018):
    k = len(soft.SHEETS); soft_panel(0, .42, top, z[0], off + .003, front, .050, .010, 4, pin=pin, point=point[0], grow=0, cols=11)
    for sd in (1, -1): soft_panel(sd * 1.12, .70, top, z[1], off, side, .056, ruffle, 5, pin=pin, point=point[1], grow=0, cols=13); soft_panel(sd * 2.48, .66, top, z[2], off, back, .056, ruffle, 5, pin=pin, point=point[2], grow=0, cols=13, free=.12)
    for i in range(k, len(soft.SHEETS)): P, uv, n, q = soft.SHEETS[i]; soft.SHEETS[i] = (under(np.array(P, float), .009, low), uv, n, q)


if name == "noon_lion":
    yoke(p.M1); skirt(p.M1, p.M1, p.M1, 7, top=1.030)
    def sun(P, e, q, n):
        chain(P); s = unit(np.cross(q, n)); f = unit(np.cross(s, q)); f = f if f.dot(n) > 0 else -f; c = e + q * .030; lathe([(0, -.006), (.020, -.005), (.022, .003), (.017, .006)], p.S1, c, f, 22); lathe([(.017, .003), (.013, .009), (0, .012)], p.S5, c, f, 20, "lamp")
        for i in range(12): a = TAU * i / 12; o = q * math.cos(a) + s * math.sin(a); t = np.linspace(0, 1, 6)[:, None]; tusk(c + o * (.019 + (.024 if i % 2 else .015) * t), .0052, p.S1, None, 6, .6)
    for a, L in ((.44, .085), (.70, .120), (-.44, .110), (-.72, .080)): hang(a, .800, L, 4, sun, .20)
elif name == "greenwood":
    yoke(p.M2); skirt(p.M2, p.M1, p.M1, 5)
    def acorn(P, e, q, n): chain(P, .0034, p.S3); lathe([(0, -.012), (.007, -.008), (.019, .002), (.022, .012), (.018, .016)], p.S1, e, q, 16); lathe([(.018, .013), (.0185, .028), (.013, .044), (.004, .052), (0, .058)], p.S2, e, q, 16)
    for a, L in ((.34, .130), (.52, .180), (-.36, .190), (-.54, .120)): hang(a, 1.060, L, 4, acorn)
elif name == "wolfskin":
    yoke(p.M1); skirt(p.M1, p.M2, p.M2, 7, (.430, .520, .470), .006, low=.70)
    def tail(P, e, q, n):
        chain(P[:2], .0060, p.S3); t = np.linspace(0, 1, len(P)); rows = 13
        for i in range(rows):
            x = .10 + .84 * i / (rows - 1); c = np.array([np.interp(x, t, P[:, k]) for k in range(3)]); s = unit(np.cross(q, n)); m = np.cross(s, q); a = np.linspace(0, TAU, 9)[:-1] + .4 * (i % 2); o = s * np.cos(a)[:, None] + m * np.sin(a)[:, None]; r = .026 * math.sin(math.pi * min(.16 + .80 * x, 1)) ** .7; fur(c + o * r, o, q, .062, .0135, p.S5 if x > .78 else p.M2, 50 + i, .30)
    def fangs(P, e, q, n): chain(P, .0030, p.S3); s = unit(np.cross(q, n)); [tusk(P[0] + (P[-1] - P[0]) * x + s * sg * .004 + np.array([(s * sg * .30 + q) * .046 * k for k in np.linspace(0, 1, 8)]), .0095, p.S2, p.S1, 8) for x, sg in ((.45, 1), (.68, -1), (.98, 1))]
    for a, L in ((1.02, .330), (-1.12, .300)): hang(a, 1.070, L, 6, tail, .22)
    for a, L in ((.36, .150), (-.40, .185)): hang(a, 1.070, L, 4, fangs)
elif name in ("harvest", "copperwarden"):
    yoke(p.M2); k = len(soft.SHEETS); soft_panel(0, .60, 1.070, .490, .026, p.M1, .050, .006, 4, pin=8, grow=0, cols=13)
    for sd in (1, -1): soft_panel(sd * 1.17, .57, 1.070, .560, .018, p.M2, .050, .016, 5, pin=4, grow=0, cols=13); soft_panel(sd * 2.44, .70, 1.070, .540, .018, p.M2, .050, .016, 5, pin=4, grow=0, cols=13, free=.12)
    T = np.linspace(-.27, .27, 13); zz = np.linspace(.965, .835, 8); q = np.broadcast_to(T, (8, 13)); P = skin(q, zz, .030) + nr(q) * (.010 + .046 * (1.070 - zz[:, None]) / .5 + .014 * np.sin(np.pi * np.linspace(.15, 1, 8))[:, None] * np.cos(np.linspace(-1.4, 1.4, 13))[None])[..., None]      # a new pocket on the new apron
    slab(P, .005, p.M1, "pocket", np.stack(np.broadcast_arrays(np.linspace(.12, .88, 13)[None], np.linspace(.45, .15, 8)[:, None]), -1), nr(q)); tube(P[0], .0040, p.S3, "hem", 5, 6); [stud(P[1, j], nr(np.array(T[j])), .0050, p.S1, 8) for j in (0, 12)]
elif name == "sporecap":
    yoke(p.M1); skirt(p.M1, p.M1, p.M1, 5, (.400, .440, .400))
    def shroom(P, e, q, n): chain(P, .0030, p.S3); u = -q; lathe([(0, .012), (.012, .009), (.024, -.002), (.030, -.016), (.026, -.018), (.008, -.012)][::-1], p.S5, e, u, 18, "lamp"); lathe([(.0075, -.010), (.0062, -.030), (.0085, -.046), (0, -.050)][::-1], p.S2, e, u, 12)
    for a, L in ((.32, .130), (.50, .190), (-.30, .205), (-.50, .140)): hang(a, 1.060, L, 4, shroom)
extra = build("extra"); weigh_parts(extra, S.arm); soft.save(S.arm)
# the old chest: without what CUT takes away, its uv above the strip
M = [x.name if x else "" for x in old.data.materials]; main = next(i for i, x in enumerate(M) if "game_material_0" in x) if len(M) > 1 else 0; print("GRAFT", name, "materials", M, "points", len(old.data.vertices))
MESH = [o for o in OLD if o.type == "MESH" and len(o.data.materials) and "game_material_" in o.data.materials[0].name]; first = lambda o: "game_material_0" in o.data.materials[0].name; mains, others = [o for o in MESH if first(o)], [o for o in MESH if not first(o)]; print("GRAFT keeps", [(o.name, len(o.data.vertices), o.data.materials[0].name) for o in MESH]); assert old in mains
for o in mains + (others if name == "sporecap" else []):                 # its undershirt wears the Harvest Warden's chest, which is squeezed too (harvest_soft)
    u = o.data.uv_layers.active; u.name = "UVMap"
    for d in u.data: d.uv[1] = g.H + .001 + (1 - g.H - .001) * d.uv[1]
if CUT:
    b = bmesh.new(); b.from_mesh(old.data); long = None
    if name in ("harvest", "copperwarden"):                          # only from the pieces that hang long: apron, shirt tails, towel; not from the pouches
        up, seen = {}, {}
        def root(i):
            while up.setdefault(i, i) != i: up[i] = up[up[i]]; i = up[i]
            return i
        for v in b.verts: up[root(v.index)] = root(seen.setdefault(tuple(round(x, 5) for x in v.co), v.index))
        for e in b.edges: up[root(e.verts[0].index)] = root(e.verts[1].index)
        low = {}
        for v in b.verts: r = root(v.index); low[r] = min(low.get(r, 9), (mw @ v.co).z)
        long = {r for r, z_ in low.items() if z_ < .845}; box = {}
        for v in b.verts: box.setdefault(root(v.index), []).append(mw @ v.co)
        size_ = lambda P: max(max(q[k] for q in P) - min(q[k] for q in P) for k in range(3)); top_ = lambda P: max(q.z for q in P)
        loose = {r for r, P in box.items() if top_(P) < 1.0 and size_(P) < .05 and abs(P[0].x) < .17} | {r for r in long if top_(box[r]) < 1.13}; print("GRAFT", len(loose), "small or hanging pieces go whole"); print("GRAFT", len(low), "pieces,", len(long), "hang long")
    dead = [f for f in b.faces if (lambda c: c.z < CUT and abs(c.x) < .36)(mw @ f.calc_center_median()) and (long is None or root(f.verts[0].index) in long) or (long is not None and root(f.verts[0].index) in loose)]; bmesh.ops.delete(b, geom=dead, context="FACES"); b.to_mesh(old.data); b.free(); print("GRAFT cut", len(dead), "faces")
for o in MESH:
    for m in o.modifiers:
        if m.type == "ARMATURE": m.object = S.arm
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
mat = old.data.materials[main]; extra.data.materials.clear(); extra.data.materials.append(mat); bpy.data.objects.remove(S.shirt, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in mains]; extra.select_set(True); bpy.context.view_layer.objects.active = old; bpy.ops.object.join(); old.name = "chest"
for n in [o.name for o in list(bpy.data.objects) if o not in others and o not in (old, S.arm, S.legs) and not o.name.startswith("soft")]: print("GRAFT leaves out", n); bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
export(os.path.join(HERE, "glb", "chest_rigged.glb"), [old] + others, S.arm); print("GRAFT", name, len(old.data.vertices), "points", sum(len(q.vertices) - 2 for q in old.data.polygons), "triangles")
mat = bpy.data.materials.new("show"); old.data.materials[main] = mat; textured(mat, S.out, 2); k3._light_up(mat); bpy.context.scene.world = bpy.context.scene.world or bpy.data.worlds.new("w"); light(); soft.show(mat); plain(S.legs, (.055, .048, .042)); X = os.path.join(HERE, "work", "chest_%s.png"); shoot([(X % n, d) for n, d in (("front", (0, -1, .08)), ("tq", (.85, -1, .20)), ("side", (-1, -.1, .10)), ("back", (.25, 1, .20)))], (0, .02, 1.12), 3.2, 900); print("KIT done")
