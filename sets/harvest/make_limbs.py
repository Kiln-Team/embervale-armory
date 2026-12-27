"""Blender (headless): the Harvest Warden's gloves or boots: make_limbs.py -- hands|feet. The game's plain glove and boot as the last, finer,
with uvs and leather of their own; twine, hems, wraps and straw modelled on them. -> glb/<piece>_rigged.glb, work/<piece>_*.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_mesh as K
from kit_mesh import *  # noqa
from limb_shape import *  # noqa
from mathutils.bvhtree import BVHTree
which = sys.argv[-1]; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", which); K.use(ROPE=ROPE, IRON=IRON, STRAND=STRAND, WHEAT=STRAND)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_%s.glb" % which)); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
body = next(o for o in game if o.type == "MESH" and o.name.startswith("armor"))
for o in game:
    if o.type == "MESH" and o is not body: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); bpy.context.view_layer.objects.active = body
b = bmesh.new(); b.from_mesh(body.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(body.data); b.free()
m = body.modifiers.new("fine", "SUBSURF"); m.levels = 1; body.modifiers.move(len(body.modifiers) - 1, 0); bpy.ops.object.modifier_apply(modifier="fine")
me = body.data; mw = body.matrix_world.copy(); inv = mw.inverted(); right = lambda c: Vector((-abs(c.x), c.y, c.z))
E, W_ = Vector((-.351, .116, 1.235)), Vector((-.521, .077, 1.044)); UP = (E - W_).normalized(); OUTW = Vector((-1, .15, .10)); OUTW = (OUTW - UP * OUTW.dot(UP)).normalized(); SIDE = UP.cross(OUTW)
if which == "hands":                                        # the gauntlet's cuff: a little closer, a wavy edge
    nn = [(mw.to_3x3() @ v.normal) for v in me.vertices]
    for v in me.vertices:
        c = mw @ v.co; q = right(c); t = (q - W_).dot(UP); vn = nn[v.index]; vn = Vector((vn.x if c.x < 0 else -vn.x, vn.y, vn.z))
        if t > .01:
            ax = W_ + UP * t; d = q - ax; a = math.atan2(d.dot(OUTW), d.dot(SIDE)); r = d.length; k = float(sm(t, .01, .06)); want = .046 + .034 * float(sm(t, .04, .22)) + .0025 * math.sin(5 * a + t * 60) - (.005 if vn.dot(d) < -.3 * r else 0)
            q = ax + d * ((r * (1 - k) + want * k) / r) + UP * (.006 * math.sin(3 * a) * float(sm(t, .15, .2))); v.co = inv @ Vector((q.x if c.x < 0 else -q.x, q.y, q.z))
else:
    for v in me.vertices:
        c = mw @ v.co; k = 1 + .04 * math.sin(c.z * 70 + 2 * math.sin(math.atan2(c.y - .06, abs(c.x) - .153))) * float(sm(c.z, .10, .16) * (1 - sm(c.z, .30, .36))); s = 1 if c.x > 0 else -1
        v.co = inv @ Vector((s * .153 + (c.x - s * .153) * k, .062 + (c.y - .062) * k, c.z))
me.update()
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
uvl = me.uv_layers.new(name="UVMap"); P0 = [mw @ v.co for v in me.vertices]
for p in me.polygons:
    p.use_smooth = True; Q = [right(P0[me.loops[li].vertex_index]) for li in p.loop_indices]; c = sum(Q, Vector()) / len(Q); n = (Q[1] - Q[0]).cross(Q[2] - Q[0]); n = n if P0[p.vertices[0]].x < 0 else -n; n = n.normalized() if n.length else n
    if which == "hands":
        t = (c - W_).dot(UP); rad = c - W_ - UP * t
        if t > .04 and n.dot(rad) < 0:                           # the cuff's lining
            for li, q in zip(p.loop_indices, Q): uvl.data[li].uv = put(SOLE, min(max(.5 + (q - W_).dot(SIDE) / .20, .02), .98), min(max((q - W_).dot(UP) / .25, .02), .98))
            continue
        back = (rad if t > .02 else n).dot(OUTW) > 0
        for li, q in zip(p.loop_indices, Q): uvl.data[li].uv = put(A_ if back else B_, min(max(.5 + (q - W_).dot(SIDE) / .20, .01), .99), min(max(((q - W_).dot(UP) + .235) / .47, .005), .995))
    elif n.z < -.8 and c.z < .02:
        for li, q in zip(p.loop_indices, Q): uvl.data[li].uv = put(SOLE, min(max((q.x + .265) / .18, .02), .98), min(max((q.y + .195) / .37, .02), .98))
    else:
        shaft = c.z > .125; f = (lambda q: math.atan2(q.x + .153, -(q.y - .062))) if shaft else (lambda q: math.atan2(q.z - .030, q.x + .172)); a0 = f(c)
        for li, q in zip(p.loop_indices, Q):
            a = f(q); a += 2 * math.pi * round((a0 - a) / (2 * math.pi)); x = min(max(.04 + .92 * (a / (2 * math.pi) + .5), 0), 1)
            uvl.data[li].uv = put(A_, x, min(max((q.z - .10) / .37, .005), .995)) if shaft else put(B_, x, min(max((q.y + .195) / .37, .01), .99))
half = BVHTree.FromPolygons(P0, [tuple(p.vertices) for p in me.polygons if P0[p.vertices[0]].x < 0])


def ring(c, d1, d2, a, out, reach=.16):
    d = d1 * math.cos(a) + d2 * math.sin(a); h = half.ray_cast(c + d * reach, -d); return np.array((h[0] if h[0] else c + d * .05) + d * out), np.array(d)


def around(c, d1, d2, turns, rise, out, n=40, a0=0.0):
    p = np.array([ring(c + rise * x, d1, d2, a0 + 2 * math.pi * turns * x, out)[0] for x in np.linspace(0, 1, int(n * turns) + 1)]); p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4; return p


def tail(p, d, ln, rad, drop):
    x = np.linspace(0, 1, 12)[:, None]; rope(p + d * ln * .5 * x + drop * (ln * x ** 1.4) + d * .010 * np.sin(x * 5), rad, turns=10)


def straws(centre, d1, d2, up, n, ln, out, spread=.5, arc=(0, 2 * math.pi)):
    for _ in range(n):
        a = rng.uniform(*arc); p, d = ring(centre, d1, d2, a, out); g = np.array(up) + d * rng.normal(.25, spread * .5) + rng.normal(size=3) * spread * .35; g /= np.linalg.norm(g); L = ln * rng.uniform(.5, 1.15); x = np.linspace(0, 1, 5)[:, None]
        tube(p - g * .02 + g * (L + .02) * x + d * (rng.normal(.012, .012) * x ** 2), rng.uniform(.0011, .0019), STRAND, 'straw', 4)


if which == "hands":
    c = W_ + UP * .030; rope(around(c, OUTW, SIDE, 4, UP * .022, .0035), .0030, turns=70)                         # twine round the wrist
    p, d = ring(c + UP * .012, OUTW, SIDE, .5, .008); rope(np.array([p + np.array(UP) * .012 * math.sin(x) + np.cross(d, UP) * .011 * math.sin(2 * x) + d * .004 for x in np.linspace(0, 2 * math.pi, 30)]), .0026, turns=14)
    for k in (1, -1): tail(p, d * .4 + np.cross(d, UP) * k * .5, .045, .0024, -np.array(UP))
    top = around(W_ + UP * .196, OUTW, SIDE, 1, UP * 0, .001, 48); tube(np.concatenate([top[:-1], top[:1]]), .0040, (A_[0] + .02, A_[1] + .30, A_[2] - .02, A_[1] + .33), "hem", 6)
    straws(W_ + UP * .205, OUTW, SIDE, UP, 12, .045, -.006)
else:
    X, Y, Z = Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)); ax = lambda z: Vector((-.153, .062, z))
    for z, tn in ((.150, 3), (.265, 3)): rope(around(ax(z), Y, X, tn, Z * .024, .0045), .0038, turns=80)               # twine at ankle and calf
    for s in (0, 1): rope(np.array([ring(ax(.175 + .092 * x), Y, X, 2 * math.pi * (.5 * x + .5 * s), .0045)[0] for x in np.linspace(0, 1, 30)]), .0034, turns=24)
    p, d = ring(ax(.285), Y, X, .9, .010)
    rope(np.array([p + np.array(Z) * .016 * math.sin(x) + np.cross(d, Z) * .015 * math.sin(2 * x) + d * .005 for x in np.linspace(0, 2 * math.pi, 30)]), .0032, turns=16)
    for k in (1, -1): tail(p, d * .3 + np.cross(d, Z) * k * .4, .060, .0030, -np.array(Z))
    aa, zz = np.linspace(0, 2 * math.pi, 49), np.linspace(0, 1, 9)                                                     # a sackcloth cuff turned down over the top
    R = np.array([max(np.linalg.norm((Vector(ring(ax(z), Y, X, a, 0)[0]) - ax(z))[:]) for z in (.365, .39, .41, .425, .44)) for a in aa]); R = np.maximum(R[:-1], (np.roll(R[:-1], 1) + np.roll(R[:-1], -1)) / 2); R = np.r_[R, R[:1]]
    G = np.stack([[np.array(ax(.452 - .088 * f - .008 * math.sin(4 * a + 1) * f)) + np.array(Y * math.cos(a) + X * math.sin(a)) * (r + .007 + .009 * math.sin(f * 2.6) + .0025 * math.sin(9 * a + 5 * f)) for a, r in zip(aa, R)] for f in zz])
    uv = np.stack([np.stack([np.array(put(WRAP, .02 + .96 * a / 6.2832, .97 - .94 * f)) for a in aa]) for f in zz]); grid(G, uv, "cuff")
    In = G - (np.stack([[np.array(Y * math.cos(a) + X * math.sin(a)) for a in aa]] * 9)) * .004; grid(np.concatenate([In[:1] - [0, 0, .03], In[:1], G[:1]]), uv[:3], "cuff"); grid(np.concatenate([G[-1:], In[-1:], In[-3:-2]]), uv[-3:], "cuff")
    straws(ax(.44), Y, X, Z, 46, .060, -.004, .55)
extra = build("extra"); L = extra.copy(); L.data = extra.data.copy(); bpy.context.collection.objects.link(L); L.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); L.data.flip_normals()
if which == "hands":
    def w(s):
        def f(c):
            u = float(sm((right(c) - W_).dot(UP), .02, .16)); return {("j072" if s else "j042"): u, ("j073" if s else "j043"): 1 - u}
        return f
else:
    def w(s): return lambda c: {("j007" if s else "j003"): float(sm(c.z, .09, .20)), ("j008" if s else "j004"): 1 - float(sm(c.z, .09, .20))}
weigh(extra, arm, w(True)); weigh(L, arm, w(False)); mat = bpy.data.materials.new("game_material_0")
for o in (body, extra, L): o.data.materials.clear(); o.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT")
for o in (body, extra, L): o.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); body.name = which; tb, _ = textured(mat, OUT, 2)
own = np.zeros((N, N), bool)
for r in (A_, B_) + ((WRAP,) if which == "feet" else ()): own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True
shade(body, mat, OUT, own, tb=tb, strength=.60, dist=.05); export(os.path.join(HERE, "glb", which + "_rigged.glb"), [body], arm)
print("LIMB", which, len(body.data.vertices), "points", sum(len(p.vertices) - 2 for p in body.data.polygons), "triangles")
light(); X_ = os.path.join(HERE, "work", which + "_%s.png"); tg, ds = ((-.50, .08, 1.0), 1.15) if which == "hands" else ((0, 0, .23), 2.0)
shoot([(X_ % "front", (0, -1, .15)), (X_ % "tq", (-.9, -1, .35)), (X_ % "side", (-1, .1, .05)), (X_ % "back", (.7, .5, -.5) if which == "hands" else (.4, 1, .4))], tg, ds, 700); print("LIMB done")
