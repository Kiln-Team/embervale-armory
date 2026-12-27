"""Blender (headless): the Copper Warden's linen shirt, leather apron, belt and tools. The shirt is the game shirt's fit, made slimmer, with
folds, uvs and cloth of its own; all else is modelled here. -> glb/chest_rigged.glb, work/chest_*.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_mesh as K
from kit_mesh import *  # noqa
from chest_shape import *  # noqa
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", "chest"); K.use(**PLACES)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_chest.glb")); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
shirt = next(o for o in game if o.type == "MESH" and o.name.endswith("mesh0"))
for o in game:
    if o.type == "MESH" and o is not shirt: bpy.data.objects.remove(o, do_unlink=True)
bpy.data.objects.remove(shirt, do_unlink=True)

# ---- the shirt: a body and two sleeves made as closed shapes, fused into one skin, then folded
A0, A1, A2 = Vector((.183, .074, 1.437)), Vector((.351, .116, 1.235)), Vector((.521, .077, 1.044)); CY = .024
SH = np.array([(1.030, .186, .150, .016), (1.075, .176, .143, .016), (1.12, .170, .139, .018), (1.20, .174, .141, .022), (1.30, .190, .147, .028), (1.38, .196, .140, .036), (1.44, .188, .122, .044), (1.475, .170, .108, .048), (1.50, .138, .096, .048), (1.53, .108, .086, .044), (1.565, .086, .078, .036), (1.60, .078, .076, .030)])
L1, L2 = (A1 - A0).length, (A2 - A1).length


def on_arm(c):
    """-> (metres from the shoulder along the arm's two bones, the bones' nearest point, the direction)"""
    q = Vector((abs(c.x), c.y, c.z)); d1, d2 = (A1 - A0).normalized(), (A2 - A1).normalized(); t = (q - A0).dot(d1)
    if t > L1: t2 = (q - A1).dot(d2); return L1 + max(t2, 0), A1 + d2 * max(t2, 0), d2
    return t, A0 + d1 * t, d1


def closed(rings, name):
    n = len(rings[0]); vs = [tuple(p) for x in rings for p in x]; m = len(rings); fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


aa = np.linspace(0, 2 * np.pi, 48, endpoint=False); zz = np.linspace(SH[0, 0], SH[-1, 0], 50); sh = [np.interp(zz, SH[:, 0], SH[:, k]) for k in (1, 2, 3)]
sup = lambda x: np.sign(x) * np.abs(x) ** .88                                  # a body is a little squarer than an ellipse
parts = [closed([[(w * sup(math.sin(a)), c - d * sup(math.cos(a)), z) for a in aa] for z, w, d, c in zip(zz, *sh)], "trunk")]
for s in (1, -1):
    rr = []
    for q in np.linspace(-.045, L1 + L2 + .004, 40):
        d = ((A1 - A0) if q < L1 else (A2 - A1)).normalized(); c = A0 + (A1 - A0).normalized() * q if q < L1 else A1 + (A2 - A1).normalized() * (q - L1)
        k = float(sm(q, L1 - .05, L1 + .05)); d = ((A1 - A0).normalized() * (1 - k) + (A2 - A1).normalized() * k).normalized(); e1 = d.cross(Vector((0, 1, 0))).normalized(); e2 = d.cross(e1)
        R = float(np.interp(q, [-.045, 0, .06, .16, .28, .42, .49, .505, .54], [.050, .062, .076, .075, .068, .066, .060, .047, .045])); rr.append([tuple(Vector((s * p.x, p.y, p.z))) for p in (c + e1 * R * math.cos(a) + e2 * R * math.sin(a) for a in aa)][::s])
    parts.append(closed(rr, "sleeve"))
bpy.ops.object.select_all(action="DESELECT")
for o in parts: o.select_set(True)
shirt = parts[0]; bpy.context.view_layer.objects.active = shirt; bpy.ops.object.join()
m = shirt.modifiers.new("skin", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .0085; m = shirt.modifiers.new("soft", "SMOOTH"); m.factor, m.iterations = .5, 7
for m in list(shirt.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
b = bmesh.new(); b.from_mesh(shirt.data); b.normal_update()                    # open at the neck, the hem and the wrists
END = (A2 - A1).normalized()
bmesh.ops.delete(b, geom=[f for f in b.faces if (lambda c: c.z < 1.040 and abs(c.x) < .24 or c.z > 1.588 or on_arm(c)[0] > L1 + L2 - .004)(f.calc_center_median())], context="FACES"); b.to_mesh(shirt.data); b.free()
me = shirt.data; is_arm = lambda c: on_arm(c)[0] > .045 and abs(c.x) > .205
no = [v.normal.copy() for v in me.vertices]
for v in me.vertices:
    c = v.co; t, foot, d = on_arm(c); k = float(sm(t, .02, .09) * sm(abs(c.x), .19, .24)); a = math.atan2(c.x, -(c.y - CY)); r = Vector((abs(c.x), c.y, c.z)) - foot; tw = math.atan2(r.y, r.z)
    g = math.exp(-((c.z - 1.125) / .045) ** 2)
    body_ = .012 * g + (.0070 * math.sin(13 * a + 2 * math.sin(3 * a)) + .0035 * math.sin(24 * a)) * math.exp(-((c.z - 1.10) / .08) ** 2) + .0030 * math.sin(5 * a + c.z * 34 + 1.5 * math.sin(2 * a)) + .0050 * math.sin(60 * (c.z - .55 * abs(c.x)) + 2 * a) * float(sm(abs(c.x), .09, .17)) * float(sm(c.z, 1.24, 1.32))
    sl = .0060 * math.sin(t * 88 + 2.2 * math.sin(tw) + 1.3 * math.sin(2 * tw)) * float(sm(t, .06, .16)) * (1 - float(sm(t, .46, .50))) + .0035 * math.sin(7 * tw + t * 20) * float(sm(t, .36, .47)) * (1 - float(sm(t, .485, .50)))
    v.co = c + no[v.index] * (body_ * (1 - k) + sl * k)
me.update()
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
uvl = me.uv_layers.new(name="UVMap"); W = [v.co.copy() for v in me.vertices]; torso = []
for p in me.polygons:
    c = sum((W[i] for i in p.vertices), Vector()) / len(p.vertices); ar = is_arm(c); p.use_smooth = True
    if not ar: torso.append(tuple(p.vertices))
    def ang(q):
        if not ar: return math.atan2(q.x, -(q.y - CY)) / (2 * math.pi) + .5
        foot = on_arm(q)[1]; r = Vector((abs(q.x), q.y, q.z)) - foot; return math.atan2(r.y, r.z) / (2 * math.pi) + .5
    m = ang(c)
    for li in p.loop_indices:
        q = W[me.loops[li].vertex_index]; x = ang(q); x += round(m - x); x = min(max(.04 + .92 * x, 0), 1)
        y = .25 + .75 * (q.z - 1.035) / .57 if not ar else on_arm(q)[0] / .545
        uvl.data[li].uv = put(TORSO if not ar else SLEEVE_L if c.x > 0 else SLEEVE_R, x, min(max(y, .003), .997))
trunk = BVHTree.FromPolygons(W, torso)
legs = next(o for o in new(os.path.join(GEAR, "flameguard", "armour", "game_legs.glb")) if o.type == "MESH" and "legs" in o.name)
LW = [legs.matrix_world @ v.co for v in legs.data.vertices]; hips = BVHTree.FromPolygons(LW, [tuple(p.vertices) for p in legs.data.polygons])


def radius(th, z):
    """how far the clothed body reaches from the middle, in the direction th (0 = front) at the height z"""
    d = Vector((math.sin(th), -math.cos(th), 0)); best = 0
    for tree, ok in ((trunk, z > 1.0), (hips, z < 1.06)):
        if not ok: continue
        hit = tree.ray_cast(Vector((0, CY, z)) + d * .6, -d)
        if hit[0]: best = max(best, .6 - hit[3])
    return best


def skin(ths, zs, off, hang=True):
    """points just outside the body; hang: below the hip cloth never comes back in"""
    R = np.array([[max(radius(float(t), float(max(z, .80)) + e) for e in (-.014, 0, .014)) for t in row] for row, z in zip(ths, zs)])
    for _ in range(2): R = (np.pad(R, ((1, 1), (0, 0)), "edge")[:-2] + 2 * R + np.pad(R, ((1, 1), (0, 0)), "edge")[2:]) / 4; R = (np.pad(R, ((0, 0), (1, 1)), "edge")[:, :-2] + 2 * R + np.pad(R, ((0, 0), (1, 1)), "edge")[:, 2:]) / 4
    if hang:
        lo = zs < 1.0
        for i in range(1, len(zs)):
            if lo[i]: R[i] = np.maximum(R[i], R[i - 1] * (1 + .10 * (zs[i - 1] - zs[i])))
    R = R + off
    return np.stack([R * np.sin(ths), CY - R * np.cos(ths), np.broadcast_to(zs[:, None], ths.shape)], -1)


# ---- the shirt's tails below the belt
zs = np.linspace(1.075, .800, 18); th = np.linspace(.80, 2 * np.pi - .80, 97); TH = np.broadcast_to(th, (18, 97))
fo = (.004 + .012 * sm(-zs, -1.0, -.80))[:, None] * (.12 + .88 * sm(np.pi - np.abs(th - np.pi), .95, 1.35)); P = skin(TH, zs, .004 + .020 * sm(np.pi - np.abs(th - np.pi), .95, 1.35) * sm(-zs, -1.06, -.95)[:, None] + fo * np.sin(11 * th + 1.4 * np.sin(3 * th)) + fo)
P[..., 2] += (.022 * np.cos(2 * th) + .010 * np.sin(5 * th)) * sm(-zs, -.98, -.80)[:, None]
face(P, np.stack(put(TORSO, .04 + .92 * (TH / (2 * np.pi)), np.broadcast_to(np.linspace(.24, .055, 18)[:, None], TH.shape)), -1), np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1), "tails")
In = P - np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1) * .004; face(In, np.stack(put(TORSO, .04 + .92 * (TH / (2 * np.pi)), np.broadcast_to(np.linspace(.045, .004, 18)[:, None], TH.shape)), -1), -np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1), "tails")

# ---- the apron: bib, waist, a skirt that wraps the hips
zs = np.linspace(1.425, .610, 52); s = np.linspace(-1, 1, 33)
half = np.interp(zs, [.61, .64, .72, 1.00, 1.09, 1.16, 1.26, 1.40, 1.425], [.80, .98, 1.08, 1.12, 1.06, .78, .66, .58, .52])
TH = half[:, None] * s; P = skin(TH, zs, .014)
P += np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1) * (.010 * np.sin(4.2 * TH + .8 + 2 * zs[:, None]) * sm(-zs, -.98, -.66)[:, None] + .004 * np.sin(zs * 40)[:, None] * np.cos(3 * TH) * sm(zs, 1.10, 1.2)[:, None])[..., None]
P[..., 2] -= .018 * (s ** 4) * sm(zs, 1.36, 1.425)[:, None]
apron_grid = P.copy(); slab(P, .005, APRON, "apron", back=(.46, 0, .59, .49), nrm=np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1))


def on_apron(x, z, out=0.0):
    """a point of the apron's face at x to the side, and its normal"""
    i = np.interp(-z, -zs, np.arange(len(zs))); i0 = int(min(i, len(zs) - 2)); row = apron_grid[i0] * (1 - (i - i0)) + apron_grid[i0 + 1] * (i - i0)
    p = np.array([np.interp(x, row[:, 0], row[:, k]) for k in range(3)]); q = np.array([np.interp(x + .01, row[:, 0], row[:, k]) for k in range(3)]) - np.array([np.interp(x - .01, row[:, 0], row[:, k]) for k in range(3)])
    n = np.array([q[1], -q[0], 0]); n /= np.linalg.norm(n); n = n if n[1] < 0 else -n
    return p + n * out, n


def patch(x0, x1, z0, z1, out, r, thick=.005, bulge=0.0, nx=9, nz=9, taper=0.0):
    P = np.zeros((nz, nx, 3)); n = np.zeros_like(P)
    for i, z in enumerate(np.linspace(z0, z1, nz)):
        for j, x in enumerate(np.linspace(x0, x1, nx)):
            u, w = j / (nx - 1), i / (nz - 1); x_ = (x0 + x1) / 2 + (x - (x0 + x1) / 2) * (1 - taper * w)
            P[i, j], n[i, j] = on_apron(x_, z, out + bulge * (math.sin(math.pi * u) * math.sin(math.pi * min(1, w * 1.0 + .12))) ** .7)
    slab(P, thick, r, "small", nrm=n); return P


# the big pocket with a flap edge, a smaller one with the seeds' tally on the bib
patch(-.085, .085, .945, .800, .009, STRAP, .006, .014, 13, 11, .10)
patch(-.092, .092, .958, .930, .021, STRAP, .005, .004, 13, 4)
patch(-.030, .070, 1.335, 1.235, .008, STRAP, .005, .007, 9, 8, .12)


# ---- straps: from the bib over the shoulders, crossed on the back, down to the belt
def ribbon(path, normal, width, r=STRAP, thick=.0055, v0=0.0, scale=2.2):
    path, normal = np.asarray(path), np.asarray(normal); t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; side = np.cross(normal, t); side /= np.linalg.norm(side, axis=1)[:, None]
    cs = np.linspace(-1, 1, 5); P = np.stack([path + side * x * width / 2 + normal * (.0012 * (1 - x * x)) for x in cs], 1)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))] * scale + v0; m = L % 2; m = np.where(m > 1, 2 - m, m)
    slab(P, thick, r, "strap", np.stack(np.broadcast_arrays((cs * .5 + .5)[None], np.clip(m, .01, .99)[:, None]), -1), np.repeat(normal[:, None], 5, 1))


def drape(pts, n, out):
    """a smooth line through pts, laid on the shirt from outside"""
    pts = np.array(pts, float); s0 = np.linspace(0, 1, len(pts)); q = np.linspace(0, 1, n); p = np.stack([np.interp(q, s0, pts[:, k]) for k in range(3)], 1)
    ker = np.hanning(9); ker /= ker.sum(); p = np.stack([np.convolve(np.pad(p[:, k], 4, "edge"), ker, "valid") for k in range(3)], 1); P, NN = [], []
    for x in p:
        hit = trunk.find_nearest(Vector(x)); nn = (Vector(x) - Vector((x[0] * .55, CY, min(x[2], 1.36)))).normalized(); base_ = hit[0]
        ray = trunk.ray_cast(Vector(x) + nn * .15, -nn); base_ = ray[0] if ray[0] else base_; P.append(np.array(base_ + nn * out)); NN.append(np.array(nn))
    P, NN = np.array(P), np.array(NN)
    for _ in range(3): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; NN[1:-1] = (NN[:-2] + 2 * NN[1:-1] + NN[2:]) / 4
    return P, NN / np.linalg.norm(NN, axis=1)[:, None]


for sx in (1, -1):
    p, n = drape([(sx * .078, -.12, 1.385), (sx * .092, -.09, 1.47), (sx * .100, -.01, 1.535), (sx * .098, .07, 1.545), (sx * .080, .15, 1.47), (sx * .035, .17, 1.36), (-sx * .030, .17, 1.24), (-sx * .085, .16, 1.12), (-sx * .100, .16, 1.03)], 44, .010 + .004 * (sx > 0))
    ribbon(p, n, .036, v0=.3 * (sx > 0))
    q, nn = on_apron(sx * .078, 1.392, .012); qs = np.linspace(0, 2 * np.pi, 21)         # an iron ring holds the bib
    e1 = np.array([1.0, 0, 0]) - nn * nn[0]; e1 /= np.linalg.norm(e1); e2 = np.cross(nn, e1); tube([q + e1 * .0165 * np.cos(x) + e2 * .0165 * np.sin(x) for x in qs], .0026, IRON, "iron", 6)
    m = Matrix.Translation(Vector(on_apron(sx * .078, 1.352, .006)[0])) @ Vector((0, 0, 1)).rotation_difference(Vector(nn)).to_matrix().to_4x4(); turned([(.0062, -.002), (.0060, .002), (.0035, .0040), (0, .0045)], "iron", IRON, m, 8)

# ---- the belt over apron and shirt, its buckle to the left, a rope end
th = np.linspace(-np.pi, np.pi, 81); P = skin(th[None], np.array([1.078]), .024, False)[0]; n = np.stack([np.sin(th), -np.cos(th), 0 * th], -1); P[:, 2] += .006 * np.cos(th); ribbon(P, n, .046, scale=1.5)
bk = .52; j = int(np.argmin(abs(th - bk))); c0, nn = P[j] + n[j] * .006, n[j]; e1 = np.array([nn[1] * -1, nn[0], 0]); e2 = np.array([0, 0, 1.0]); sq = [(-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]
pts = np.concatenate([np.linspace(np.array(sq[i]) * [.024, .031], np.array(sq[i + 1]) * [.024, .031], 6)[:-1] for i in range(4)] + [np.array([sq[0]]) * [.024, .031]]); tube([c0 + e1 * a + e2 * b for a, b in pts], .0042, IRON, "iron", 6); tube([c0 - e1 * .024, c0 + nn * .005, c0 + e1 * .026], .0030, IRON, "iron", 6)
for q0, dz in ((.80, 0), (.86, .0)):
    i0 = int(np.argmin(abs(th - q0))); lp = P[i0] + n[i0] * .004; s_ = np.linspace(-.029, .029, 7); ribbon(np.stack([lp + e2 * z for z in s_]), np.repeat(n[i0][None], 7, 0), .012, scale=6)

for s in (1, -1):                                                                          # rolled hems at the wrists
    c = A2 - END * .004; e1 = END.cross(Vector((0, 1, 0))).normalized(); e2 = END.cross(e1); g = SLEEVE_L if s > 0 else SLEEVE_R
    tube([np.array((s * p.x, p.y, p.z)) for p in (c + e1 * .0470 * math.cos(x) + e2 * .0470 * math.sin(x) for x in np.linspace(0, 2 * np.pi, 33))], .0050, (g[0], g[3] - .02, g[2], g[3] - .004), "hem", 6)

# ---- on the belt: a seed pouch at the right hip, a trowel and a coil of rope at the left
def at_belt(q0, out, z): p = skin(np.array([[q0]]), np.array([z]), out)[0, 0]; return p, np.array([np.sin(q0), -np.cos(q0), 0]), np.array([np.cos(q0), np.sin(q0), 0])


pc, pn, pt = at_belt(-1.32, .050, .985); aa, bb = np.linspace(0, 2 * np.pi, 25), np.linspace(0, 1, 18); rows = []
for b in bb:                                                                                # the bag, its drawn neck and the ruffle above it
    r = np.interp(b, [0, .08, .30, .55, .72, .80, .86, 1], [.004, .036, .054, .050, .030, .0165, .020, .030]); z = np.interp(b, [0, .08, .30, .55, .72, .80, .86, 1], [-.082, -.076, -.040, .006, .036, .050, .058, .076])
    rows.append([pc + pt * np.sin(x) * r * 1.05 * (1 + .05 * math.sin(9 * x) * (b > .5) + .16 * math.sin(7 * x) * (b > .84)) - pn * np.cos(x) * r * -.80 + np.array([0, 0, z - .010 * math.sin(x) * (b < .5)]) for x in aa])
grid(np.array(rows), np.stack([np.stack([np.array(put(POUCH, .02 + .96 * k / 24, .02 + .96 * b)) for k in range(25)]) for b in bb]), "pouch")
q = np.linspace(0, 4 * np.pi, 50); rope(np.stack([pc + pt * np.sin(x) * .0185 + pn * np.cos(x) * .0155 + np.array([0, 0, .046 + .007 * x / 12.6]) for x in q]), .0036, turns=40)
for k, (dx, ln) in enumerate(((-.010, .11), (.004, .135), (.016, .10), (.010, .12))):
    s_ = np.linspace(0, 1, 13); ear(pc + np.array([0, 0, .055]) + (np.array([0, 0, 1]) * ln)[None] * s_[:, None] + pt * (dx * (1 + 2.2 * s_ ** 1.5))[:, None] + pn * (.004 + .030 * s_ ** 2 * (1 + k % 2))[:, None], .85)
s_ = np.linspace(0, 1, 9); ribbon(np.stack([pc + pn * -.012 + np.array([0, 0, .040 + .062 * x]) for x in s_]), np.repeat(pn[None], 9, 0), .018, scale=5)

tc, tn, tt = at_belt(1.30, .046, .985); lean = Matrix.Rotation(math.radians(9), 4, Vector(tn)); fr = Matrix((tuple(tt) + (0,), tuple(-tn) + (0,), (0, 0, 1, 0), (0, 0, 0, 1))).transposed()
m = Matrix.Translation(Vector(tc)) @ lean @ fr
turned([(0, .128), (.009, .126), (.0135, .116), (.0125, .100), (.0100, .080), (.0118, .055), (.0130, .030), (.0105, .012), (.0105, .006)], "wood", WOOD, m, 12); turned([(.0118, .012), (.0122, .004), (.0110, -.004), (.0062, -.010), (.0050, -.034), (.0045, -.046)], "iron", IRON, m, 10)
s_, cs = np.linspace(0, 1, 12), np.linspace(-1, 1, 9); wd = np.interp(s_, [0, .12, .35, .75, .92, 1], [.012, .027, .031, .023, .010, .002]); B = np.stack([np.stack([[x * w_, .010 * (1 - x * x) - .004, -.040 - .118 * a_] for x in cs]) for a_, w_ in zip(s_, wd)])
B = (np.c_[B.reshape(-1, 3), np.ones(B.size // 3)] @ np.array(m).T)[:, :3].reshape(B.shape); slab(B, .0022, IRON, "iron", nrm=np.broadcast_to(tn, B.shape))
P2 = np.stack([np.array(m @ Vector((x * .021, -.017 * math.cos(x * 1.4), z))) for z in (.020,) for x in np.linspace(-1.25, 1.25, 11)]); ribbon(P2, np.stack([(m.to_3x3() @ Vector((math.sin(x * 1.1), -math.cos(x * 1.1), 0))) for x in np.linspace(-1.25, 1.25, 11)]), .024, scale=5)
rc, rn, rt = at_belt(1.92, .032, .955)
for k in range(4):
    q = np.linspace(0, 2 * np.pi, 41); rr = .062 + .004 * math.sin(k * 2.1); rope(np.stack([rc + rn * (.006 * k - .008 + .003 * math.sin(2 * x + k)) + rt * (np.sin(x) * rr * .80 + .003 * k) + np.array([0, 0, 1]) * (np.cos(x) * rr * 1.10 - .012) for x in q]), .0050, turns=26)
ribbon(np.stack([rc + rn * (.020 * math.sin(math.pi * x) + .002) + np.array([0, 0, .038 + .050 * x]) for x in s_]), np.repeat(rn[None], 12, 0), .022, scale=5)

# ---- copper rivets down the bib, a hammered plate on the big pocket, an indigo sash from the belt
def rivet(p, n, r=.0062): turned([(r, 0), (r * .9, r * .40), (r * .5, r * .72), (0, r * .80)], "iron", IRON, Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector(n)).to_matrix().to_4x4(), 10)
for z_ in np.linspace(1.395, 1.13, 7):
    for s_x in (1, -1): x_ = s_x * (float(np.interp(z_, [1.09, 1.16, 1.26, 1.425], [.150, .112, .098, .078]))); rivet(*on_apron(x_, z_, .0065))
patch(-.034, .034, .955, .912, .0275, IRON, .004, .004, 9, 5)
for s_x in (.024, -.024): rivet(*on_apron(s_x, .934, .0335), r=.0045)
for x_ in np.linspace(-.20, .20, 9): rivet(*on_apron(x_, .640, .0065), r=.0055)
zs_ = np.linspace(1.066, .735, 26); s_g = np.linspace(-1, 1, 13); kz = np.linspace(0, 1, 26)[:, None]; TH = .84 + .040 * kz + (.150 + .10 * kz) * s_g[None]; P = skin(TH, zs_, .034); P += np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1) * (.0055 * np.sin(s_g[None] * 8 + 2 * kz) * (.4 + .6 * kz))[..., None]; P[..., 2] -= .030 * kz * s_g[None]
slab(P, .0045, POUCH, "small", nrm=np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1))

extra = build("chest"); print("CHEST made", len(extra.data.vertices), "points", sum(len(p.vertices) - 2 for p in extra.data.polygons), "triangles; shirt", len(me.vertices), sum(len(p.vertices) - 2 for p in me.polygons))

# ---- weights: chest and back, sleeves along the arm's joints, hips and thighs below the belt
AT = [0, (Vector((.267, .095, 1.336)) - A0).length, L1, L1 + (Vector((.436, .096, 1.139)) - A1).length, L1 + L2]


def w_of(c, sleeve=False):
    t = on_arm(c)[0]; up = float(sm(c.z, 1.15, 1.32)); low = 1 - float(sm(c.z, 1.02, 1.12)); w = {"j015": up, "j013": (1 - up) * (1 - low)}
    th_ = (.80 - .40 * float(sm(c.y, -.02, .10))) * (1 - float(sm(c.z, .66, 1.0))) * low; s = float(sm(c.x, -.06, .06)); w.update({"j001": low - th_, "j002": th_ * s, "j006": th_ * (1 - s)})
    k = float(sm(t, -.055, .055) * sm(abs(c.x), .13, .215)) if c.z > 1.0 and (sleeve or c.z > 1.30 or abs(c.x) > .36) else 0
    if k:
        n = ("j040", "j041", "j042", "j043", "j044") if c.x > 0 else ("j070", "j071", "j072", "j073", "j074"); w = {j: x * (1 - k) for j, x in w.items()}
        a = [float(sm(t, AT[i] - .045, AT[i] + .045)) for i in range(1, 5)]; a = [1] + a + [0]
        for i in range(5): w[n[i]] = k * max(a[i] - a[i + 1], 0)
    return {j: x for j, x in w.items() if x > 0}


weigh(extra, arm, w_of); weigh(shirt, arm, lambda c: w_of(c, True))
mat = bpy.data.materials.new("game_material_0")
for o in (shirt, extra): o.data.materials.clear(); o.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT"); shirt.select_set(True); extra.select_set(True); bpy.context.view_layer.objects.active = extra; bpy.ops.object.join(); body = extra; body.name = "chest"
tb, _ = textured(mat, OUT, 2)
own = np.zeros((N, N), bool)
for r in (TORSO, SLEEVE_L, SLEEVE_R, APRON, POUCH): own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True
own[int(.09 * N):int(.45 * N), int(.02 * N):int(.42 * N)] &= True
shade(body, mat, OUT, own, tb=tb, strength=.60); export(os.path.join(HERE, "glb", "chest_rigged.glb"), [body], arm)

# ---- pictures with the hat on
light(); plain(legs, (.085, .060, .040))
hat = next(o for o in new(os.path.join(HERE, "glb", "hat_rigged.glb")) if o.type == "MESH" and o.name.startswith("hat")); hm = bpy.data.materials.new("hatm"); hat.data.materials.clear(); hat.data.materials.append(hm); textured(hm, os.path.join(HERE, "tex_src", "hat"), 2)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, -.002, 1.715)); f = bpy.context.object; f.scale = (.078, .098, .120); plain(f, (.42, .24, .16), .55)
for p in f.data.polygons: p.use_smooth = True
X = os.path.join(HERE, "work", "chest_%s.png"); print("CHEST loops", len(body.data.vertices)); shoot([(X % "front", (0, -1, .08)), (X % "tq", (.85, -1, .20)), (X % "tq2", (-.9, -.8, .15)), (X % "back", (.25, 1, .20))], (0, .02, 1.22), 3.1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "work", "chest.blend")); print("CHEST done")
