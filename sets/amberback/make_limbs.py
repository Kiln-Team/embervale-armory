"""Blender (headless): the Amberback's gauntlets, sabatons or legs: make_limbs.py -- hands|feet|legs. The game's plain piece underneath, finer, with
uvs, leather or quilted linen of its own; copper plates laid over it. -> glb/<piece>_rigged.glb, work/<piece>_*.png"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from amber_shape import *  # noqa
from mathutils.bvhtree import BVHTree
which = sys.argv[-1]; HERE = ME; OUT = os.path.join(HERE, "tex_src", which); K.use(ROPE=L_RIM, IRON=L_RIM, STRAND=L_RIM, WHEAT=L_RIM)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_%s.glb" % which)); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
J = {b.name.split("_")[0]: arm.matrix_world @ b.head_local for b in arm.data.bones}
body = next(o for o in game if o.type == "MESH" and o.name.startswith("armor"))
for o in game:
    if o.type == "MESH" and o is not body: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); bpy.context.view_layer.objects.active = body
b = bmesh.new(); b.from_mesh(body.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(body.data); b.free()
m = body.modifiers.new("fine", "SUBSURF"); m.levels = 1; body.modifiers.move(len(body.modifiers) - 1, 0); bpy.ops.object.modifier_apply(modifier="fine")
me = body.data; mw = body.matrix_world.copy(); right = lambda c: Vector((-abs(c.x), c.y, c.z))
E, W_ = Vector((-.351, .116, 1.235)), Vector((-.521, .077, 1.044)); UP = (E - W_).normalized(); OUTW = Vector((-1, .15, .10)); OUTW = (OUTW - UP * OUTW.dot(UP)).normalized(); SIDE = UP.cross(OUTW)
X, Y, Z = Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)); HIP, KNEE, FOOT = (right(J[k]) for k in ("j006", "j007", "j008")); print("LIMB joints", [tuple(round(x, 3) for x in j) for j in (HIP, KNEE, FOOT)])
if which == "hands":                                        # the gauntlet's cuff: wide enough for the quilted sleeve
    nn = [(mw.to_3x3() @ v.normal) for v in me.vertices]; inv = mw.inverted()
    for v in me.vertices:
        c = mw @ v.co; q = right(c); t = (q - W_).dot(UP); vn = nn[v.index]; vn = Vector((vn.x if c.x < 0 else -vn.x, vn.y, vn.z))
        if t > .01:
            ax_ = W_ + UP * t; d = q - ax_; r = d.length; k = float(sm(t, .01, .06)); want = .048 + .034 * float(sm(t, .04, .22)) - (.005 if vn.dot(d) < -.3 * r else 0)
            q = ax_ + d * ((r * (1 - k) + want * k) / r); v.co = inv @ Vector((q.x if c.x < 0 else -q.x, q.y, q.z))
    me.update()
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
uvl = me.uv_layers.new(name="UVMap"); P0 = [mw @ v.co for v in me.vertices]; zs_ = [p.z for p in P0]; Z0, Z1 = min(zs_), max(zs_)
def legx(z): return (KNEE + (HIP - KNEE) * ((z - KNEE.z) / (HIP.z - KNEE.z))) if z > KNEE.z else (FOOT + (KNEE - FOOT) * ((z - FOOT.z) / (KNEE.z - FOOT.z)))
for p in me.polygons:
    p.use_smooth = True; Q = [right(P0[me.loops[li].vertex_index]) for li in p.loop_indices]; c = sum(Q, Vector()) / len(Q); n = (Q[1] - Q[0]).cross(Q[2] - Q[0]); n = n if P0[p.vertices[0]].x < 0 else -n; n = n.normalized() if n.length else n
    if which == "hands":
        t = (c - W_).dot(UP); rad = c - W_ - UP * t; back = (rad if t > .02 else n).dot(OUTW) > 0
        for li, q in zip(p.loop_indices, Q): uvl.data[li].uv = put(L_A if back else L_B, min(max(.5 + (q - W_).dot(SIDE) / .20, .01), .99), min(max(((q - W_).dot(UP) + .235) / .47, .005), .995))
    elif which == "feet" and n.z < -.8 and c.z < .02:
        for li, q in zip(p.loop_indices, Q): uvl.data[li].uv = put(L_SOLE, min(max((q.x + .265) / .18, .02), .98), min(max((q.y + .195) / .37, .02), .98))
    else:
        shaft = which == "legs" or c.z > .125; f = (lambda q: math.atan2(q.x - legx(q.z).x, -(q.y - legx(q.z).y))) if shaft else (lambda q: math.atan2(q.z - .030, q.x + .172)); a0 = f(c)
        for li, q in zip(p.loop_indices, Q):
            a = f(q); a += 2 * math.pi * round((a0 - a) / (2 * math.pi)); x = min(max(.04 + .92 * (a / (2 * math.pi) + .5), 0), 1)
            uvl.data[li].uv = put(L_A, x, min(max((q.z - Z0) / (Z1 - Z0) if which == "legs" else (q.z - .10) / .37, .005), .995)) if shaft else put(L_B, x, min(max((q.y + .195) / .37, .01), .99))
half = BVHTree.FromPolygons(P0, [tuple(p.vertices) for p in me.polygons if P0[p.vertices[0]].x < .002])


def reach(c, d, far=.17):
    h = half.ray_cast(c + d * far, -d, far); return (h[0] - c).dot(d) if h[0] else None


def wrap(axis, d1, d2, mid, wide, off, r, rows=8, cols=21, belly=0.0, drop=0.0, keel=0.0, rimr=.0036, thick=.005, amount=.24):
    """a plate round a limb: axis(k) = its middle line from the upper edge (k 0) to the lower (k 1); mid, wide = the angle it faces and its half width"""
    aa, kk = np.linspace(-wide, wide, cols), np.linspace(0, 1, rows); D = [d1 * math.cos(mid + a) + d2 * math.sin(mid + a) for a in aa]
    R = np.array([[reach(axis(k), d) or np.nan for d in D] for k in kk]); m = np.nanmedian(R); R = np.where(np.isnan(R), m, np.clip(R, m * .75, m * 1.35))
    for _ in range(5): R[:, 1:-1] = np.maximum(R[:, 1:-1], 0) * .4 + .3 * (R[:, :-2] + R[:, 2:]); R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    down = np.array(axis(1.0) - axis(0.0)); down /= np.linalg.norm(down)
    G = np.array([[np.array(axis(k) + d * (R[i, j] + off + belly * math.sin(math.pi * min(k * .8 + .15, 1)) + keel * math.exp(-(a / (.35 * wide)) ** 2))) + down * (drop * (1 - (a / wide) ** 2) * k ** 2) for j, (a, d) in enumerate(zip(aa, D))] for i, k in enumerate(kk)])
    nn = np.broadcast_to(np.array([list(d) for d in D])[None], G.shape); s = min(np.linalg.norm(np.diff(G[rows // 2], axis=0), axis=1).sum() / amount, .96); u0 = .5 - s / 2
    slab(G, thick, r, "plate", np.stack(np.meshgrid(np.linspace(u0, u0 + s, cols), np.linspace(.98, .02, rows)), -1), nn)
    if rimr: tube(np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]]), rimr, L_RIM, "rim", 5, 8)
    return G


def stone(c, f, size, up):
    """a lump of amber in a brass setting, looking along f"""
    f = Vector(f).normalized(); e1 = Vector(up).cross(f).normalized(); e2 = f.cross(e1); aa, bb = np.linspace(0, 2 * np.pi, 21), np.linspace(0, np.pi / 2, 7); pt = lambda a, b, s=1.0: np.array(Vector(c) + (e1 * math.cos(a) + e2 * math.sin(a) * 1.25) * (size * s * math.sin(b)) + f * (size * .8 * math.cos(b)))
    grid(np.stack([np.stack([pt(a, b) for a in aa]) for b in bb]), np.stack([np.stack([np.array(put(L_AMBER, .5 + .46 * math.sin(b) * math.cos(a), .5 + .46 * math.sin(b) * math.sin(a))) for a in aa]) for b in bb]), "amber")
    tube(np.stack([pt(a, np.pi / 2, 1.08) for a in aa]), size * .24, L_RIM, "rim", 6, 9)


line = lambda a, b: (lambda k: a + (b - a) * k)
if which == "hands":
    for i, (t0, t1, o) in enumerate(((.105, .030, .004), (.155, .085, .008), (.215, .135, .013))): wrap(line(W_ + UP * t0, W_ + UP * t1), OUTW, SIDE, 0, 2.0 - .05 * i, o, L_SHELL if i == 2 else L_LAME, belly=.004, drop=.010, keel=.004)
    c = W_ + UP * .185; d = OUTW; stone(c + d * ((reach(c, d) or .05) + .024), d, .0135, UP)
    DOWN = -UP                                                                             # the back of the hand: lames from the wrist to the knuckles
    for i in range(3):
        t0, wd = -.012 + .027 * i, (.036, .041, .043)[i]; ss, kk = np.linspace(-1, 1, 13), np.linspace(0, 1, 5); H = np.full((5, 13), np.nan)
        for a, k in enumerate(kk):
            for b_, s in enumerate(ss):
                h = half.ray_cast(W_ + DOWN * (t0 + .038 * k) + SIDE * (wd * s) + OUTW * .15, -OUTW, .20)
                if h[0]: H[a, b_] = (h[0] - W_).dot(OUTW)
        md = np.nanmedian(H); H = np.where(np.isnan(H), md - .012, np.clip(H, md - .014, md + .012))
        for _ in range(4): H[:, 1:-1] = .5 * H[:, 1:-1] + .25 * (H[:, :-2] + H[:, 2:])
        G = np.array([[np.array(W_ + DOWN * (t0 + .038 * k + .006 * (1 - s * s) * k) + SIDE * (wd * s) + OUTW * (H[a, b_] + .0055 + .0022 * (2 - i) + .003 * k)) for b_, s in enumerate(ss)] for a, k in enumerate(kk)])
        slab(G, .004, L_LAME, "plate", np.stack(np.meshgrid(np.linspace(.3, .66, 13), np.linspace(.98, .02, 5)), -1), np.broadcast_to(np.array(OUTW), G.shape)); tube(np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]]), .0026, L_RIM, "rim", 5, 9)
elif which == "feet":
    ax = lambda z0, z1: (lambda k: Vector((-.153, .062, z0 + (z1 - z0) * k)))
    wrap(ax(.395, .130), Y, X, math.pi, 1.50, .012, L_SHELL, 12, 21, belly=.004)                         # calf
    wrap(ax(.430, .125), Y, X, 0, 1.72, .016, L_SHELL, 14, 27, belly=.008, drop=.016, keel=.012)           # shin
    for i in range(2): wrap(ax(.470 - .036 * i, .410 - .036 * i), Y, X, 0, 1.5 - .1 * i, .033 - .007 * i, L_LAME, 6, 21, drop=-.0, keel=.010, belly=.004)
    for i in range(5):                                                                              # the foot: hoops from the ankle to the toes
        y0, y1 = .010 - .040 * i, -.046 - .037 * i; w = (1.45, 1.5, 1.5, 1.45, 1.35)[i]; wrap((lambda k, y0=y0, y1=y1: Vector((-.172 + .008 * i / 4, y0 + (y1 - y0) * k, .022))), Z, X, 0, w, .004 + .0016 * (4 - i), L_LAME, 5, 17, belly=.002, rimr=.0028, thick=.004)
else:
    ax = lambda k0, k1: (lambda k: KNEE + (HIP - KNEE) * (k0 + (k1 - k0) * k)); d = (HIP - KNEE).normalized(); f = (Y - d * Y.dot(d)).normalized(); s = d.cross(f); s = s if s.x < 0 else -s
    wrap(ax(.60, .14), f, s, .35, 1.45, .009, L_SHELL, 12, 25, belly=.006, drop=.012, keel=.006); wrap(ax(.76, .50), f, s, .35, 1.35, .016, L_LAME, 7, 23, drop=.010)
    for k0, k1, o, w in ((.20, .02, .012, 1.25), (-.02, -.17, .010, 1.15)): wrap(ax(k0, k1), f, s, .10, w, o, L_LAME, 6, 19, drop=.004)
    aa, bb = np.linspace(-1.35, 1.35, 21), np.linspace(-1, 1, 13); r0 = (reach(KNEE, f) or .06) + .012; G = np.array([[np.array(KNEE + f * (r0 * math.cos(a) * (1 - .10 * b * b) + .016 * math.exp(-(a * a + b * b * 1.5) * 2.2)) + s * ((r0 + .008) * math.sin(a) * (1 - .16 * b * b)) - d * (b * .062 * (1 - .22 * (a / 1.35) ** 2))) for a in aa] for b in bb])      # the knee cup
    nn = G - np.array(KNEE); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); slab(G, .006, L_SHELL, "plate", None, nn); tube(np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]]), .0042, L_RIM, "rim", 6, 8)
    stone(KNEE + f * (r0 + .012), f, .0125, d)
extra = build("extra"); L = extra.copy(); L.data = extra.data.copy(); bpy.context.collection.objects.link(L); L.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); L.data.flip_normals()
def w(s):
    def hands(c): u = float(sm((right(c) - W_).dot(UP), .005, .05)); return {("j072" if s else "j042"): u, ("j073" if s else "j043"): 1 - u}
    def feet(c): u = float(sm(c.z, .09, .16)); return {("j007" if s else "j003"): u, ("j008" if s else "j004"): 1 - u}
    def legs(c): u = float(sm(c.z, KNEE.z - .05, KNEE.z + .07)); return {("j006" if s else "j002"): u, ("j007" if s else "j003"): 1 - u}
    return {"hands": hands, "feet": feet, "legs": legs}[which]
weigh(extra, arm, w(True)); weigh(L, arm, w(False)); mat = bpy.data.materials.new("game_material_0")
for o in (body, extra, L): o.data.materials.clear(); o.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT")
for o in (body, extra, L): o.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); body.name = which; tb, _ = textured(mat, OUT, 2)
own = np.zeros((N, N), bool)
for r in (L_A, L_B): own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True
shade(body, mat, OUT, own, tb=tb, strength=.60, dist=.05); export(os.path.join(HERE, "glb", which + "_rigged.glb"), [body], arm)
print("LIMB", which, len(body.data.vertices), "points", sum(len(p.vertices) - 2 for p in body.data.polygons), "triangles")
light(); X_ = os.path.join(HERE, "work", which + "_%s.png"); tg, ds = {"hands": ((-.50, .08, 1.0), 1.15), "feet": ((0, 0, .23), 2.0), "legs": ((0, .03, .62), 2.9)}[which]
shoot([(X_ % "front", (0, -1, .15)), (X_ % "tq", (-.9, -1, .35)), (X_ % "side", (-1, .1, .05)), (X_ % "back", (.7, .5, -.5) if which == "hands" else (.4, 1, .4))], tg, ds, 700); print("LIMB done")
