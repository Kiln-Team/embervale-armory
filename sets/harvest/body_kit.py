"""Blender: a clothed body to build armour on: suit() makes a shirt (trunk and sleeves in one skin) with folds and uvs; radius() and skin() say how
far the clothed body reaches, for plates and cloth laid over it; w_of() is the weight of a point: chest, waist, sleeves, hips and thighs."""
import math
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit_mesh import *  # noqa
trunk = hips = None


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


def suit(TORSO, SLEEVE_L, SLEEVE_R):
    """-> the shirt object; radius() works after it"""
    global trunk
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
    near = lambda t: (lambda g: g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}))([f for f in b.faces if t(f.calc_center_median())]); d1 = (A1 - A0).normalized()
    def cut(co, n, t): bmesh.ops.bisect_plane(b, geom=near(t), dist=.0012, plane_co=co, plane_no=n)             # a clean edge instead of whole faces taken or left
    cut((0, 0, 1.040), (0, 0, 1), lambda c: abs(c.x) < .26 and c.z < 1.07); cut((0, 0, 1.588), (0, 0, 1), lambda c: c.z > 1.56)
    for s in (1, -1):
        m = lambda v: Vector((s * v.x, v.y, v.z)); cut(m(A1 + END * (L2 - .004)), m(END), lambda c: c.x * s > .44); cut((s * .205, 0, 0), (1, 0, 0), lambda c: .17 < c.x * s < .24 and c.z > 1.24); cut(m(A0 + d1 * .045), m(d1), lambda c: c.x * s > .19 and on_arm(c)[0] < .08)
    bmesh.ops.delete(b, geom=[f for f in b.faces if (lambda c: c.z < 1.040 and abs(c.x) < .24 or c.z > 1.588 or on_arm(c)[0] > L1 + L2 - .004)(f.calc_center_median())], context="FACES"); arm_ = [on_arm(c)[0] > .045 and abs(c.x) > .205 for c in (f.calc_center_median() for f in b.faces)]; b.to_mesh(shirt.data); b.free()          # which faces are sleeve is settled before the folds move them
    me = shirt.data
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
        c = sum((W[i] for i in p.vertices), Vector()) / len(p.vertices); ar = arm_[p.index]; p.use_smooth = True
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
    return shirt


def legs_of(o):
    """the trousers' mesh the hips are measured on"""
    global hips
    hips = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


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


AT = [0, (Vector((.267, .095, 1.336)) - A0).length, L1, L1 + (Vector((.436, .096, 1.139)) - A1).length, L1 + L2]


def w_of(c, sleeve=False, body=False):
    t = on_arm(c)[0]; up = float(sm(c.z, 1.15, 1.32)); low = 1 - float(sm(c.z, 1.02, 1.12)); w = {"j015": up, "j013": (1 - up) * (1 - low)}
    th_ = (.80 - .40 * float(sm(c.y, -.02, .10))) * (1 - float(sm(c.z, .66, 1.0))) * low; s = float(sm(c.x, -.06, .06)); w.update({"j001": low - th_, "j002": th_ * s, "j006": th_ * (1 - s)})
    k = float(sm(t, -.055, .055) * sm(abs(c.x), .13, .215)) if c.z > 1.0 and (sleeve or c.z > 1.30 or abs(c.x) > .36) else 0
    if body: k *= float(sm(c.z, 1.34, 1.47))                       # a plate or a mantle of the body: only its top gives way to the shoulder
    if k:
        n = ("j040", "j041", "j042", "j043", "j044") if c.x > 0 else ("j070", "j071", "j072", "j073", "j074"); w = {j: x * (1 - k) for j, x in w.items()}
        a = [float(sm(t, AT[i] - .045, AT[i] + .045)) for i in range(1, 5)]; a = [1] + a + [0]
        for i in range(5): w[n[i]] = k * max(a[i] - a[i + 1], 0)
    return {j: x for j, x in w.items() if x > 0}


STIFF = None                                                        # (mean x, y, z) of a part -> True: it rides on the chest as one piece (wings, a banner)


def weigh_parts(o, arm):
    """weights for what lies over the shirt: each connected part goes with the arm or with the body as a whole, so that no plate is torn between them"""
    up = list(range(len(o.data.vertices)))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for e in o.data.edges:
        a, b = root(e.vertices[0]), root(e.vertices[1])
        if a != b: up[a] = b
    s = {}
    for v in o.data.vertices: q = s.setdefault(root(v.index), [0, 0.0, 0.0, 0.0]); q[0] += 1; q[1] += abs(v.co.x); q[2] += v.co.z; q[3] += v.co.y
    on = {i: q[1] / q[0] > .185 and q[2] / q[0] > 1.20 for i, q in s.items()}; it = iter(range(len(up))); stiff = {i: bool(STIFF and STIFF(q[1] / q[0], q[3] / q[0], q[2] / q[0])) for i, q in s.items()}
    weigh(o, arm, lambda c: (lambda r: {"j015": 1.0} if stiff[r] else w_of(c, on[r], not on[r]))(root(next(it)))); print("PARTS", len(s), "of them on the arms", sum(on.values()))
