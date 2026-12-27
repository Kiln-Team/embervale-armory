"""Blender (headless): the Oracle's bracers, boots or trousers: make_limbs.py -- hands|feet|legs. The game's plain piece underneath, finer, with
uvs and paint of its own; linen wraps, cords, brass and small moth wings laid over it. -> glb/<piece>_rigged.glb, work/<piece>_*.png"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from moth_shape import *  # noqa
from moth_kit import *  # noqa
from mathutils.bvhtree import BVHTree
which = sys.argv[-1]; HERE = ME; OUT = os.path.join(HERE, "tex_src", which); K.use(ROPE=L_BRASS, IRON=L_BRASS, STRAND=L_BRASS, WHEAT=L_BRASS)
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
            ax_ = W_ + UP * t; d = q - ax_; r = d.length; k = float(sm(t, .01, .06)); want = .046 + .024 * float(sm(t, .04, .22)) - (.005 if vn.dot(d) < -.3 * r else 0)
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
    if rimr: tube(np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]]), rimr, L_BRASS, "rim", 5, 8)
    return G


def coil(axis, d1, d2, a0, a1, k0, k1, hw, off, r, n=60, thick=.0035, wave=0.0, part="wrap"):
    """a band laid round a limb from the angle a0 to a1 while it goes from k0 to k1 along axis; hw = half its width"""
    ln = np.array(axis(1.0) - axis(0.0)); ln /= np.linalg.norm(ln); A_, KK = np.linspace(a0, a1, n), np.linspace(k0, k1, n); D = [d1 * math.cos(a) + d2 * math.sin(a) for a in A_]
    R = np.array([[reach(axis(k) + Vector(ln * hw * x), d) or np.nan for x in (-1, 0, 1)] for k, d in zip(KK, D)]); m = np.nanmedian(R); R = np.nanmax(np.where(np.isnan(R), m, np.clip(R, m * .7, m * 1.4)), axis=1)
    for _ in range(4): R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    P = np.array([np.array(axis(k) + d * (R[i] + off)) for i, (k, d) in enumerate(zip(KK, D))]); cs = np.linspace(-1, 1, 5); dd = np.array([list(d) for d in D]); L_ = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1)]) / .24; v = L_ % 2; v = np.where(v < 1, v, 2 - v)
    G = np.stack([P + ln * (hw * x + wave * np.sin(A_ * 3.1 + x)[:, None]) + dd * (.0016 * (1 - x * x)) for x in cs]); slab(G, thick, r, part, np.stack(np.broadcast_arrays(cs[:, None] * .47 + .5, .02 + .96 * v[None]), -1), np.broadcast_to(dd, G.shape))
    return P, D


def scale(p, n, down, ln, wd, lift):
    n, down = np.array(n, float), np.array(down, float); n /= np.linalg.norm(n); down -= n * down.dot(n); down /= np.linalg.norm(down); side = np.cross(n, down); r, s = np.linspace(0, 1, 6), np.linspace(-1, 1, 7)
    w = wd * np.sqrt(np.clip(1 - ((r - .30) / .74) ** 2, 0, 1)) + .0012; G = np.stack([np.array(p) + down * ln * a + side * b_ * w[i] + n * (.0025 + lift * a + .30 * wd * (1 - b_ ** 2) * (1 - .4 * a)) for i, a in enumerate(r) for b_ in s]).reshape(6, 7, 3); slab(G, .0022, L_WING, "scale", None, np.broadcast_to(n, G.shape))


def rows(axis, d1, d2, ks, mid, wide, n, ln, wd, off, lift=.007):
    """rows of scales, the lowest first, every second row moved by half a scale"""
    down = axis(1.0) - axis(0.0)
    for i, k in enumerate(ks):
        m = n + (i % 2)
        for a in np.linspace(-wide, wide, m) * (1 if i % 2 else (n - 1) / n):
            d = d1 * math.cos(mid + a) + d2 * math.sin(mid + a); R = [reach(axis(k + e), d) for e in (-.03, 0, .03)]; R = [x for x in R if x]
            if R: scale(axis(k) + d * (max(R) + off), d, down, ln, wd, lift)


def buckle(P, D, i, size=.012):
    d = Vector(D[i]); turned([(size, 0), (size, .004), (size * .65, .007), (0, .008)], "brass", L_BRASS, Matrix.Translation(Vector(P[i]) + d * .003) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4(), 6)


line = lambda a, b: (lambda k: a + (b - a) * k)
V3 = lambda v: np.array(v, float)
def fringe(axis, d1, d2, k, n, ln, seed, off=.004, lean=.35, a0=-math.pi, a1=math.pi):
    """a ring of moth fluff round a limb, pointing down the axis"""
    dn = V3(axis(1.0) - axis(0.0)); dn /= np.linalg.norm(dn); last = .06
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .4 * rng.random()) / n; d = d1 * math.cos(a) + d2 * math.sin(a); last = reach(axis(k), d) or last; tuft(V3(axis(k) + d * (last + off)), dn + V3(d) * lean, d, ln, .0078, L_FLUFF, seed + i, .28, .25)


def wing_on(c, D, Nw, ln, w0, off, lift, seed=0, rib=L_BRASS, cup=.30):
    """a folded wing from the point c along D, lying off a surface that looks along Nw"""
    D, Nw = V3(D), V3(Nw); D /= np.linalg.norm(D); Nw -= D * D.dot(Nw); Nw /= np.linalg.norm(Nw); S = np.cross(D, Nw); q = np.linspace(0, 1, 18); C = V3(c) + D * (ln * q)[:, None] + Nw * (off + lift * q ** 1.6)[:, None]; wing_leaf(C, S * leaf_w(q, w0, .30, .62)[:, None], np.broadcast_to(Nw, C.shape), L_WING, cup=cup, wave=.003, thick=.003, rib=rib)


def coils(axis, d1, d2, ks, off, r=.0032, slope=.02):
    for k in ks: P, D = coil(axis, d1, d2, -math.pi, math.pi, k, k + slope, r, off, L_CORD)


if which == "hands":
    ax = line(W_ + UP * .235, W_ + UP * .010); coil(ax, OUTW, SIDE, -math.pi, math.pi, .50, .50, .104, .011, L_WRAP, 60, .004, part="linen"); coils(ax, OUTW, SIDE, (.16, .24, .74, .81), .0165)
    wrap(line(ax(.90), ax(1.0)), OUTW, SIDE, 0, 3.0, .017, L_BRASS, 5, 41, belly=.002, rimr=.0030)
    c = ax(.62); r_ = (reach(c, OUTW) or .05); wing_on(c + OUTW * r_, UP * .97 + SIDE * .30, OUTW, .190, .056, .026, .030); wing_on(c + OUTW * r_ + SIDE * .004, UP * .92 - SIDE * .42, OUTW, .165, .048, .022, .026)
    c0 = V3(c + OUTW * (r_ + .034)); M = Matrix.Translation(Vector(c0)) @ Vector((0, 0, 1)).rotation_difference(OUTW).to_matrix().to_4x4(); turned([(.0165, -.006), (.0170, .001), (.0135, .004)], "rim", L_BRASS, M, 16); turned([(.0130, .002), (.0105, .009), (.0055, .0125), (0, .0135)], "lamp", L_GLOW, M, 16)
    fringe(ax, OUTW, SIDE, .02, 34, .040, 40, .008, .45)
elif which == "feet":
    ax = lambda k: Vector((-.153, .062, .455 + (.115 - .455) * k)); coil(ax, Y, X, -math.pi, math.pi, .52, .52, .150, .015, L_WRAP, 60, .005, part="linen"); fringe(ax, Y, X, .05, 60, .060, 60, .017, .40); fringe(ax, Y, X, .10, 54, .050, 160, .020, .50)
    for a0, k, dk in ((.3, .30, .14), (.3, .44, -.14), (2.4, .62, .12), (2.4, .74, -.12), (.9, .88, .03)): P, D = coil(ax, Y, X, a0 - math.pi, a0 + math.pi, k, k + dk, .0034, .0215, L_CORD)
    for a, tilt in ((1.35, .10), (1.75, .55)): d = Y * math.cos(a) + X * math.sin(a); c = ax(.86); wing_on(c + d * (reach(c, d) or .06), Z * (1 - tilt * .3) - Y * (.35 + tilt), d, .150 - .03 * tilt, .044, .027, .024)
    d = Y * math.cos(1.5) + X * math.sin(1.5); c = ax(.86); c0 = c + d * ((reach(c, d) or .06) + .034); M = Matrix.Translation(c0) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4(); turned([(.0135, -.005), (.0140, .001), (.0110, .0035)], "rim", L_BRASS, M, 14); turned([(.0108, .002), (.0085, .0075), (0, .0110)], "lamp", L_GLOW, M, 14)
    fx = lambda k: Vector((-.172, .012 - .165 * k, .022)); coil(fx, Z, X, -1.75, 1.75, .12, .12, .0120, .003, L_CORD, 30); wrap(line(fx(.62), fx(.96)), Z, X, 0, 1.35, .004, L_BRASS, 6, 17, belly=.002, rimr=.0025, thick=.003)
else:
    d = (HIP - KNEE).normalized(); f = (Y - d * Y.dot(d)).normalized(); s = d.cross(f); s = s if s.x < 0 else -s; ax = lambda k: HIP + (KNEE - HIP) * k; lo = lambda k: KNEE + (FOOT - KNEE) * k
    wrap(line(lo(.10), lo(.62)), f, s, 0, math.pi * .999, .016, L_WRAP, 14, 41, belly=.003, rimr=0, thick=.004, amount=.10); coils(lo, f, s, (.16, .24, .32, .40), .0225, .0030, .05); coils(ax, f, s, (.90, .955), .008, .0036, .0)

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
