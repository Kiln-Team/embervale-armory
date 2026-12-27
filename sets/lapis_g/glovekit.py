"""Blender: what the glove hands of the ten "_g" sets share. begin(folder, source) opens the source's gloves, keeps its cuff, takes the game's hand out of it and makes a leather glove's body of that; pieces are laid on it; end() lays the
body flat, weighs, mirrors, joins and exports <folder>/glb/hands_rigged.glb + work/geo.npz for the painter (glovepaint.py).
Everything is in the hand's own metres: x towards the thumb, t towards the elbow (the wrist is 0, finger tips -.21), o out of the back of the hand. Right hand; the left one is its mirror.
New picture: the source's own in the upper half, ours in the lower half. Places in it: BODY for the hand, A_ large, B[0]..B[7] small."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from types import SimpleNamespace as NS
from gloveplaces import BODY, A_, B  # noqa
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
W = np.array((-.521, .077, 1.044)); _u = unit(np.array((-.351, .116, 1.235)) - W); _o = np.array((-1, .15, .10)); _o = unit(_o - _u * _o.dot(_u)); M = np.array([np.cross(_u, _o), _u, _o])
TAU = 2 * np.pi; X_, T_, O_ = np.eye(3); UPTHUMB = np.array([.7, 0, -.7])
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
G = NS(); rng = np.random.default_rng(11); CH = [["j090", "j091", "j092", "j093"], ["j086", "j087", "j088", "j089"], ["j082", "j083", "j084", "j085"], ["j078", "j079", "j080", "j081"], ["j075", "j076", "j077"]]
loc = lambda P: (np.asarray(P, float) - W) @ M.T
wor = lambda Q: np.asarray(Q, float) @ M + W


# ---------------------------------------------------------------- opening
def begin(folder, src, drop=lambda c: c.t1 < .035 and math.hypot(c.x, c.o) < .075 and np.ptp(c.q[:, 0]) < .12, top=.13, fuller=.0011, less=.62, relax=6):
    """drop(c): which of the source's own pieces go: those on the hand, not what hangs from the sleeve or runs round its hem (c: t0, t1 its reach along the arm, x, o its middle, n its faces); top: the hand's glove ends there, under the cuff"""
    G.dir = os.path.abspath(folder); G.parts = []; G.lines = {}; G.extra = {}; [os.makedirs(os.path.join(G.dir, d), exist_ok=True) for d in ("glb", "work", "tex_src/hands")]
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(src)); G.arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); o = next(o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups); G.cuff = o
    G.names = [g.name for g in o.vertex_groups]; G.short = {n.split("_")[0]: n for n in G.names}; G.J = {b.name.split("_")[0]: loc(G.arm.matrix_world @ b.head_local) for b in G.arm.data.bones}
    b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); b.faces.ensure_lookup_table(); mw = o.matrix_world; P = np.array([mw @ v.co for v in b.verts]); up = np.arange(len(P)); seen = {}

    def f(x):
        while up[x] != x: up[x] = up[up[x]]; x = up[x]
        return x
    for i, p in enumerate(P): up[f(i)] = f(seen.setdefault(tuple(p.round(5)), i))
    for e in b.edges: up[f(e.verts[0].index)] = f(e.verts[1].index)
    R = np.array([f(i) for i in range(len(P))]); fr = np.array([R[q.verts[0].index] for q in b.faces]); dl = b.verts.layers.deform.verify(); tips = {G.names.index(G.short[n]) for c in CH for n in (c[-1], "j%03d" % (int(c[-1][1:]) - 30))}; gone = set(); body = None
    for r in np.unique(R):
        m = R == r; n = int((fr == r).sum()); right = P[m][:, 0].mean() < 0; q = loc(P[m] * ([1, 1, 1] if right else [-1, 1, 1])); c = NS(t0=q[:, 1].min(), t1=q[:, 1].max(), x=q[:, 0].mean(), o=q[:, 2].mean(), n=n, q=q)
        if n > 3000 and any(tips & set(b.verts[int(i)][dl].keys()) for i in np.flatnonzero(m)[::7]): gone.add(r); body = r if right else body; continue
        if drop(c):
            gone.add(r)
            if right: print("G drops %d faces at t %.3f..%.3f x %.3f o %.3f" % (n, c.t0, c.t1, c.x, c.o))
    ix = np.flatnonzero(R == body); BP = P[ix]; keep = {int(i): k for k, i in enumerate(ix)}; BF = [[keep[v.index] for v in q.verts] for q in b.faces if fr[q.index] == body]; BW = [{G.names[g].split("_")[0]: w for g, w in b.verts[int(i)][dl].items()} for i in ix]
    bmesh.ops.delete(b, geom=[q for q in b.faces if fr[q.index] in gone], context="FACES"); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS"); uv = b.loops.layers.uv.active
    for q in b.faces:
        for l in q.loops: l[uv].uv = (l[uv].uv[0], .5 + .5 * l[uv].uv[1])
    b.to_mesh(o.data); b.free(); print("G cuff keeps", sum(len(q.vertices) - 2 for q in o.data.polygons), "triangles for the pair")
    # the hand: points joined, the arm thinned, nails and tendons smoothed away
    me = bpy.data.meshes.new("body"); me.from_pydata(loc(BP).tolist(), [], BF); H = bpy.data.objects.new("body", me); bpy.context.collection.objects.link(H); [H.vertex_groups.new(name=n) for n in G.short]; G.gi = gi = {n: i for i, n in enumerate(G.short)}
    for i, w in enumerate(BW): [H.vertex_groups[gi[n]].add([i], x, "REPLACE") for n, x in w.items()]
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); bmesh.ops.delete(b, geom=[q for q in b.faces if min(v.co.y for v in q.verts) > top], context="FACES"); bmesh.ops.triangulate(b, faces=b.faces[:]); b.to_mesh(me); b.free()
    vg = H.vertex_groups.new(name="thin"); [vg.add([v.index], float(st(v.co.y, .015, .06)) * .9 + .1, "REPLACE") for v in me.vertices]; bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = H; H.select_set(True)
    if less < 1: k = H.modifiers.new("less", "DECIMATE"); k.ratio = less; k.vertex_group = "thin"; k.vertex_group_factor = 1; bpy.ops.object.modifier_apply(modifier="less")
    H.vertex_groups.remove(H.vertex_groups["thin"]); G.body = H; G.edges = np.array([e.vertices[:] for e in me.edges]); co = np.array([v.co for v in me.vertices]); cnt = np.maximum(np.bincount(G.edges.ravel(), minlength=len(co)), 1)
    G.avg = lambda a: np.stack([np.bincount(G.edges[:, 0], a[G.edges[:, 1], i], len(co)) + np.bincount(G.edges[:, 1], a[G.edges[:, 0], i], len(co)) for i in range(a.shape[1])], -1) / cnt[:, None]
    k = np.clip((.02 - co[:, 1]) / .03, 0, 1)[:, None]
    for i in range(relax): co = co + (G.avg(co) - co) * k * (.5 if i % 2 == 0 else -.46)
    _set(co); co = co + G.SN * fuller * k; _set(co); WM = np.zeros((len(co), len(G.short)))
    for v in me.vertices:
        for g in v.groups: WM[v.index, g.group] = g.weight
    G.WM = WM = WM / np.maximum(WM.sum(1, keepdims=True), 1e-9); G.FW = np.stack([WM[:, [gi[x] for x in c[1:]]].sum(1) for c in CH], -1); most = np.array(list(G.short))[WM.argmax(1)]; G.F = []
    for i, c in enumerate(CH):
        J = [G.J[x] for x in (c[1:] if i < 4 else c)]; a = unit(J[-1] - J[-2]); m = co[most == c[-1]]; far = np.percentile((m - J[-1]) @ a, 99.6); mid = m[((m - J[-1]) @ a) > far * .5].mean(0); J.append(J[-1] + (mid - J[-1]) * (far / max((mid - J[-1]) @ a, 1e-4)))
        J = np.array(J); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))]; pre = unit(J[0] - J[1]); s = np.linspace(-.03, L[-1], 80); C = np.where(s[:, None] < 0, J[0] + pre * np.abs(s)[:, None], np.stack([np.interp(s, L, J[:, k]) for k in range(3)], -1))
        for _ in range(6): C[1:-1] = .5 * C[1:-1] + .25 * (C[2:] + C[:-2])
        G.F.append(NS(J=J, L=L, s=s, C=C, T=unit(np.gradient(C, axis=0)), back=unit(np.array([.72, 0, .70])) if i == 4 else O_, bones=c, end=L[-1]))
    print("G body", len(me.vertices), "points", len(me.polygons), "faces; joints", [f_.L.round(4).tolist() for f_ in G.F])


def _set(co):
    me = G.body.data; me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel()); me.update(); G.co = co; b = bmesh.new(); b.from_mesh(me); b.normal_update(); G.N = np.array([v.normal for v in b.verts]); b.free(); G.tree = BVHTree.FromPolygons(co.tolist(), [q.vertices[:] for q in me.polygons]); n = G.N
    for _ in range(4): n = unit(.5 * n + .5 * G.avg(n))
    G.SN = n


def across(F, T):
    """the back of a finger and its side towards the thumb, square to its direction"""
    T = np.atleast_2d(T); b = unit(F.back - T * (T @ F.back)[:, None]); e = np.cross(b, T); w = e @ (X_ if F.back[0] == 0 else UPTHUMB); return b, e * np.where(w < 0, -1, 1)[:, None]


def along(F, Q):
    k = np.linalg.norm(Q[:, None] - F.C[None], axis=-1).argmin(1); v = Q - F.C[k]; T = F.T[k]; h = (v * T).sum(-1); v = v - T * h[:, None]; b, e = across(F, T); return F.s[k] + h, np.arctan2((v * e).sum(-1), (v * b).sum(-1)), np.linalg.norm(v, axis=-1)


def coords(P, FW):
    """per point: finger (or -1), metres from its knuckle along it, angle round it (0 = its back, + towards the thumb), distance from its bone"""
    f = np.where(FW.max(-1) > .5, FW.argmax(-1), -1); S, A, R = (np.zeros(f.shape) for _ in range(3))
    for i, F in enumerate(G.F):
        m = f == i
        if m.any(): S[m], A[m], R[m] = along(F, P[m])
    return f, S, A, R


def shape(fn):
    """moves the hand's skin: fn(c) -> metres outwards; c: x, t, o, n (normal), f, s, a, r, P"""
    f, s, a, r = coords(G.co, G.FW); h = np.asarray(fn(NS(x=G.co[:, 0], t=G.co[:, 1], o=G.co[:, 2], n=G.SN, f=f, s=s, a=a, r=r, P=G.co))); _set(G.co + G.SN * h[:, None])


# ---------------------------------------------------------------- places on the skin
def _near(p):
    h = G.tree.find_nearest(Vector(p)); f = list(G.body.data.polygons[h[2]].vertices); w = 1 / (np.linalg.norm(G.co[f] - np.array(h[0]), axis=1) + 1e-5); return f, w / w.sum()


def sn(p): f, w = _near(p); return unit((G.SN[f] * w[:, None]).sum(0))


def fin(i, s, a, off=0.0):
    """on finger i (0 the little one .. 3, 4 the thumb), s metres past its knuckle, at the angle a"""
    F = G.F[i]; k = float(np.interp(s, F.s, np.arange(len(F.s)))); j = min(int(k), len(F.s) - 2); c = F.C[j] + (F.C[j + 1] - F.C[j]) * (k - j); T = unit(F.T[j] + (F.T[j + 1] - F.T[j]) * (k - j)); b, e = across(F, T); d = b[0] * math.cos(a) + e[0] * math.sin(a); h = G.tree.ray_cast(Vector(c), Vector(d), .03); return c + d * ((h[3] if h[0] else .008) + off), d


def bk(x, t, off=0.0):
    """on the back of the hand"""
    h = G.tree.ray_cast(Vector((x, t, .09)), Vector((0, 0, -1)), .2); p = np.array(h[0]) if h[0] else np.array([x, t, 0.]); n = sn(p); return p + n * off, n


def rnd(t, a, off=0.0):
    """round the wrist or arm at t; a = 0 the back, + towards the thumb"""
    q = G.co[np.abs(G.co[:, 1] - t) < .008]; c = np.array([.5 * (q[:, 0].min() + q[:, 0].max()), t, .5 * (q[:, 2].min() + q[:, 2].max())]); d = np.array([math.sin(a), 0, math.cos(a)]); h = G.tree.ray_cast(Vector(c), Vector(d), .12); return c + d * ((h[3] if h[0] else .035) + off), d


def edge_(t, sg=-1):
    """the hand's outer edge (sg -1, the little finger's side)"""
    h = G.tree.ray_cast(Vector((sg * .12, t, -.010 + .25 * min(t + .02, 0))), Vector((-sg, 0, 0)), .2); return (np.array(h[0]) if h[0] else np.array([sg * .04, t, -.01])), np.array([sg, 0, 0.])


def many(fn, *A):
    """fn over arrays -> points, normals"""
    A = np.broadcast_arrays(*[np.asarray(x, float) for x in A]); q = [fn(*map(float, x)) for x in zip(*[a.ravel() for a in A])]; return np.array([p for p, _ in q]).reshape(A[0].shape + (3,)), np.array([n for _, n in q]).reshape(A[0].shape + (3,))


# ---------------------------------------------------------------- pieces
def add(name, V, F, uv, place, weight="skin", flat=False):
    """V points, F faces, uv in the place (0..1); weight: 'skin' goes with the skin under each point, 'whole' as one with the skin under its middle, ('at', p) with the skin at p, or {bone: share}"""
    V = np.asarray(V, float).reshape(-1, 3); uv = np.clip(np.asarray(uv, float).reshape(-1, 2), .004, .996); G.parts.append(NS(name=name, V=V, F=[list(map(int, f)) for f in F], uv=np.stack([place[0] + (place[2] - place[0]) * uv[:, 0], place[1] + (place[3] - place[1]) * uv[:, 1]], -1), weight=weight, flat=flat))


def gridfaces(r, c): return [[i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j] for i in range(r - 1) for j in range(c - 1)]


def outw(V, F, n):
    """turns the faces so that they look along n (one for all, or one a point)"""
    V = np.asarray(V, float).reshape(-1, 3); n = np.broadcast_to(np.asarray(n, float).reshape(-1, 3), V.shape); f = np.array([(q + q[-1:])[:4] for q in F]); a = np.cross(V[f[:, 2]] - V[f[:, 0]], V[f[:, 3]] - V[f[:, 1]]); return [q[::-1] for q in F] if (a * n[f].mean(1)).sum() < 0 else F


def sheet(name, fn, thick, place, nu=8, nv=8, edge=.0014, sink=.0010, weight="skin", uv=None, both=False, crown=0.0, us=None, vs=None, flat=False, record=None):
    """a piece of leather or plate: fn(u, v) -> point on what it lies on, normal, for u, v in 0..1 (v = 0 its upper end). Its rim is rolled over: edge = how broad, sink = how far it goes in; crown: how much its middle stands out; both: a back side too (free pieces); record: a name under which the painter finds where in space its picture lies (glovepaint.patch)"""
    ln = lambda g: np.linalg.norm(np.diff([g(x)[0] for x in np.linspace(0, 1, 6)], axis=0), axis=1).sum(); eu, ev = min(edge / max(ln(lambda x: fn(x, .5)), 1e-4), .2), min(edge / max(ln(lambda x: fn(.5, x)), 1e-4), .2); lay = lambda n, a, e: np.r_[0, e + (1 - 2 * e) * (np.linspace(0, 1, n) if a is None else np.asarray(a, float)), 1]
    uu, vv = np.meshgrid(lay(nu, us, eu), lay(nv, vs, ev)); P, N = many(fn, uu, vv); rim = (uu == 0) | (uu == 1) | (vv == 0) | (vv == 1); k = (1 - (2 * uu - 1) ** 2) * (1 - (2 * vv - 1) ** 2); H = np.where(rim, -sink, (thick(uu, vv) if callable(thick) else thick) * (.86 + .14 * st(k, 0, .3)) + crown * k ** .7); Q = P + N * H[..., None]
    if record: G.extra["S_" + record] = np.concatenate([uu[..., None], vv[..., None], Q, N], -1)
    F = outw(Q, gridfaces(*uu.shape), N); UV = np.stack([uu, 1 - vv], -1) if uv is None else uv(uu, vv); add(name, Q, F, UV, place, weight, flat)
    if both: add(name, P - N * .0002, [f[::-1] for f in F], UV, place, weight, flat)
    return Q, N


def tube(name, C, r, place, sides=6, weight="skin", vs=30.0, ends=True, squash=1.0, n=None):
    """a cord along the points C; vs: how often its picture repeats a metre; squash along n flattens it"""
    C = np.asarray(C, float); r = np.broadcast_to(r, len(C)); T = unit(np.gradient(C, axis=0))
    if n is None:
        ref = O_ if abs(T[0] @ O_) < .9 else X_; N = [unit(ref - T[0] * (T[0] @ ref))]
        for i in range(1, len(C)): N.append(unit(N[-1] - T[i] * (T[i] @ N[-1])))
        N = np.array(N)
    else: N = np.broadcast_to(np.asarray(n, float), C.shape); N = unit(N - T * (N * T).sum(-1, keepdims=True))
    S = np.cross(T, N); a = np.linspace(0, TAU, sides + 1) + np.pi / sides; D = S[:, None] * np.cos(a)[None, :, None] + N[:, None] * np.sin(a)[None, :, None] * squash; Q = C[:, None] + D * r[:, None, None]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] * vs; v = np.abs((v / 2) % 1 * 2 - 1)
    F = outw(Q, gridfaces(len(C), sides + 1), D); add(name, Q, F, np.stack(np.broadcast_arrays(np.linspace(0, 1, sides + 1)[None], v[:, None]), -1), place, weight)
    if ends:
        for k, s in ((0, -1), (-1, 1)): add(name, Q[k, :sides], outw(Q[k, :sides], [list(range(sides))], T[k] * s) if sides <= 4 else [list(range(sides))][:1] if np.cross(Q[k, 1] - Q[k, 0], Q[k, 2] - Q[k, 0]) @ (T[k] * s) > 0 else [list(range(sides))[::-1]], np.full((sides, 2), .5), place, weight)
    return Q


def loop(C): return np.concatenate([C, C[1:3]]) if np.allclose(C[0], C[-1]) else np.concatenate([C, C[:3]])


def lathe(name, prof, c, d, place, seg=12, weight="whole", up=None, sx=1.0):
    """turned: (radius, height) rows round c along d; sx: narrower across"""
    d = unit(d); e = np.cross(d, X_ if up is None else up); e = unit(e if np.linalg.norm(e) > 1e-3 else np.cross(d, T_)); g = np.cross(d, e); a = np.linspace(0, TAU, seg + 1); c = np.asarray(c, float); o = e * np.cos(a)[:, None] * sx + g * np.sin(a)[:, None]; Q = np.stack([c + d * h + o * r for r, h in prof]); add(name, Q, outw(Q, gridfaces(len(prof), seg + 1), (Q - (c - d * .002))), np.stack(np.broadcast_arrays((a / TAU)[None], np.linspace(.02, .98, len(prof))[:, None]), -1), place, weight)


def disc(name, c, n, r, thick, place, seg=14, dome=.4, weight="whole"): lathe(name, [(r, -.001), (r, thick * .55), (r * .9, thick * .9), (r * .55, thick * (1 + dome * .7)), (0, thick * (1 + dome))], c, n, place, seg, weight)


def cap(i, s0, place, off=.0013, rimplace=None, rows=9, seg=16, tip=0.0, arch=0.0, rim=.0010, name="cap", bend=0.0, sharp=1.7, slim=.0014):
    """a thimble on finger i from s0 to its tip; tip: how far it is drawn out past the finger (sharp: how pointed), bend: that point bends down; arch: its edge runs up in a point on the back"""
    F = G.F[i]; a = np.linspace(-np.pi, np.pi, seg + 1); k = np.linspace(0, 1, rows); Q, N = np.zeros((rows, seg + 1, 3)), np.zeros((rows, seg + 1, 3)); T = F.T[-1]; b = across(F, T)[0][0]; s1 = s0 + (F.end - s0) * .70; turn = .60; WT = {F.bones[-1]: 1.0}
    for u, x in enumerate(k):
        for j, y in enumerate(a):
            top = s0 - arch * max(math.cos(y), 0) ** 3; p, d = fin(i, top + (s1 - top) * min(x / turn, 1), y, off - slim * min(x / turn, 1))
            if x > turn:
                z = (x - turn) / (1 - turn); c = np.array([np.interp(s1, F.s, F.C[:, q]) for q in range(3)]); v = p - c; h = v.dot(T); v = v - T * h; ln = F.end - s1 + off + tip
                if tip < .003: q = z * np.pi / 2; w, y_ = math.cos(q) ** 1.15, math.sin(q)
                else: w, y_ = (1 - z ** sharp), z
                p = c + T * (h * (1 - z) + ln * y_) + v * w - b * bend * tip * z ** 2; d = unit(v * max(w, .05) + T * .012 * z)
            Q[u, j], N[u, j] = p, d
    Q[:, -1] = Q[:, 0]; Q[-1] = Q[-1].mean(0); UV = np.stack(np.broadcast_arrays((np.arange(seg + 1) / seg)[None], (.98 - .96 * k)[:, None]), -1); add(name, Q, outw(Q, gridfaces(rows, seg + 1), N), UV, place, WT)
    inner = np.stack([Q[0], Q[0] - N[0] * (off + .0015)]); add(name, inner, outw(inner, gridfaces(2, seg + 1), -T), np.stack([UV[:2, :, 0], np.full((2, seg + 1), .98)], -1), place, WT)
    G.capped = {**getattr(G, "capped", {}), i: s0}
    if rim: tube(name + " rim", loop(Q[0] + (Q[1] - Q[0]) * .06), rim, rimplace or place, 5, WT, ends=False)
    return Q


def bone_of(i, s):
    """the one bone a stiff piece on finger i at s goes with"""
    F = G.F[i]; c = F.bones[1:] if i < 4 else F.bones; return {c[int(np.clip(np.searchsorted(F.L, s) - 1, 0, len(c) - 1))]: 1.0}


def band(i, s0, s1, place, thick=.0014, a0=-np.pi, a1=np.pi, nv=3, nu=13, name="band", weight=None, crown=0.0, edge=.0011): return sheet(name, lambda u, v: fin(i, s0 + (s1 - s0) * v, a0 + (a1 - a0) * u, .0002), thick, place, nu, nv, edge, .0012, weight or bone_of(i, .5 * (s0 + s1)), crown=crown)


def strap(t, half, place, thick=.0022, off=.0006, a0=-np.pi, a1=np.pi, nu=30, tilt=0.0, name="strap", crown=0.0, wave=None, nv=3):
    q = lambda u: a0 + (a1 - a0) * u; return sheet(name, lambda u, v: rnd(t + tilt * math.cos(q(u)) + half * (1 - 2 * v) + (wave(q(u)) if wave else 0), q(u), off), thick, place, nu, nv, .0016, .0012, crown=crown)


def seam_lines(a_=1.62, start=.021, stop=None, thumb=True):
    """the lines where back and palm of a glove are sewn together: along both sides of each finger, down the outer edge of the hand. Kept for the painter"""
    stop = stop or (lambda i: G.F[i].end - .008)
    for i in range(5 if thumb else 4):
        for sg in (-1, 1): s0 = start if i < 4 else (.030 if sg < 0 else .014); s0 = -.004 if (i, sg) in ((0, -1), (3, 1)) else s0; G.lines["side%d%d" % (i, sg > 0)] = many(lambda x: fin(i, x, sg * a_), np.linspace(s0, stop(i), 11))
    G.lines["outer"] = many(edge_, np.linspace(-.100, -.004, 13)); return G.lines


def star(name, c, n, up, R, place, points=8, inner=.40, deep=.20, long=1.0, short=.62, weight="whole"):
    """a star with a ridge down each point"""
    n = unit(n); u = np.asarray(up, float); u = unit(u - n * u.dot(n)); s = np.cross(u, n); m = points * 2; a = np.arange(m + 1) * TAU / m; j = np.arange(m + 1); r = np.where(j % 2 == 1, inner * .62, np.where(j % 4 == 0, 1.0, short)) * R; r = np.where(j % m == 0, r * long, r); c = np.asarray(c, float); O = c + u * (r * np.cos(a))[:, None] + s * (r * np.sin(a))[:, None]; V, F, U = [], [], []; q = np.stack([.5 + .45 * np.sin(a) * r / R / long, .5 + .45 * np.cos(a) * r / R / long], -1)
    for i in range(m): k = len(V); V += [O[i], O[i + 1], c + n * R * deep]; U += [q[i], q[i + 1], (.5, .5)]; F.append([k, k + 1, k + 2])
    add(name, V, outw(V, F, n), U, place, weight, True)


def crystal(name, c, d, ln, r, place, sides=5, shoulder=.62, flat=1.0, up=None, seed=0, weight="whole", root=.8, lean=.12):
    """a faceted crystal or shard: c its root, d where it points; flat squashes it"""
    q = np.random.default_rng(seed); d = unit(d); c = np.asarray(c, float); e1 = np.cross(d, T_ if up is None else up); e1 = unit(e1 if np.linalg.norm(e1) > 1e-3 else np.cross(d, X_)); e2 = np.cross(d, e1); a = np.linspace(0, TAU, sides, False) + q.uniform(-.2, .2, sides); O = e1 * np.cos(a)[:, None] + e2 * (flat * np.sin(a))[:, None]; w = q.uniform(.85, 1.12, sides)
    R0, R1 = c + O * (r * root * w)[:, None], c + O * (r * w)[:, None] + d * (ln * (shoulder + q.uniform(-.08, .08, sides)))[:, None]; tip = c + d * ln + (e1 * q.normal() + e2 * flat * q.normal()) * r * lean; V, F, U = [], [], []; u0 = q.uniform(0, .5); m = c + d * ln * .4
    for i in range(sides): j = (i + 1) % sides; k = len(V); V += [R0[i], R0[j], R1[j], R1[i], R1[i], R1[j], tip]; x0 = (u0 + .16 * i) % .8; x1 = x0 + .16; U += [(x0, .98), (x1, .98), (x1, .45), (x0, .45), (x0, .45), (x1, .45), (.5 * (x0 + x1), .02)]; F += [[k, k + 1, k + 2, k + 3], [k + 4, k + 5, k + 6]]
    k = len(V); V += [*R0, c - d * r * .35]; U += [(u0 % .8 + .02 * i, .96) for i in range(sides)] + [(u0 % .8 + .05, .90)]; F += [[k + i, k + (i + 1) % sides, k + sides] for i in range(sides)]        # its root is closed
    V = np.array(V); F = [f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ (V[f].mean(0) - m) > 0 else f[::-1] for f in F]; add(name, V, F, U, place, weight, True)


def leaf(name, C, SD, N, place, cup=.12, cols=5, weight="whole", thick=.0008, wave=0.0, ridge=0.0, both=True):
    """a leaf, petal, scale or feather: C its middle line from the root, SD half its width across at each point, N outwards"""
    C, SD = np.asarray(C, float), np.asarray(SD, float); N = np.broadcast_to(np.asarray(N, float), C.shape); s = np.linspace(-1, 1, cols); k = np.linspace(0, 1, len(C)); w = np.linalg.norm(SD, axis=1)[:, None]; H = -cup * w * np.abs(s) ** 1.7 + wave * k[:, None] * np.sin(s * 7 + 6 * k[:, None]) + ridge * w * np.maximum(1 - np.abs(s) * 2.2, 0); Q = C[:, None] + SD[:, None] * s[None, :, None] + N[:, None] * H[..., None]
    UV = np.stack(np.broadcast_arrays(.5 + .48 * s[None], (1 - k)[:, None] * .97 + .015), -1); F = outw(Q, gridfaces(len(C), cols), np.repeat(N[:, None], cols, 1)); add(name, Q, F, UV, place, weight)
    if both: add(name, Q - N[:, None] * thick, [f[::-1] for f in F], UV, place, weight)
    return Q


# ---------------------------------------------------------------- closing
def _uvbody():
    """the hand laid flat: back and palm, the arm's two halves apart, all at one scale, fingers down"""
    me = G.body.data; f, s, a, r = coords(G.co, G.FW); k = st(G.co[:, 1], -.02, .02); arm = unit(np.stack([G.co[:, 0], G.co[:, 2] + .004], -1))[:, 1]; val = np.where(f >= 0, np.cos(a), G.SN[:, 2] * (1 - k) + arm * k)
    for _ in range(3): val = .5 * val + .5 * G.avg(val[:, None])[:, 0]
    polys = [list(q.vertices) for q in me.polygons]; cls = np.array([int(val[q].mean() > 0) + 2 * int(G.co[q][:, 1].mean() > .05) for q in polys]); E = {}
    for i, q in enumerate(polys):
        for j in range(len(q)): E.setdefault(tuple(sorted((q[j], q[j - 1]))), []).append(i)
    nb = [[] for _ in polys]
    for v in E.values():
        if len(v) == 2: nb[v[0]].append(v[1]); nb[v[1]].append(v[0])

    def islands():
        I = np.full(len(polys), -1); n = 0
        for i in range(len(polys)):
            if I[i] >= 0: continue
            I[i] = n; todo = [i]
            while todo:
                x = todo.pop()
                for y in nb[x]:
                    if I[y] < 0 and cls[y] == cls[x]: I[y] = n; todo.append(y)
            n += 1
        return I, n
    for _ in range(4):                                               # crumbs join their neighbours
        I, n = islands()
        for j in range(n):
            m = np.flatnonzero(I == j)
            if len(m) < 60:
                o = [cls[y] for x in m for y in nb[x] if I[y] != j]
                if o: cls[m] = max(set(o), key=o.count)
    I, n = islands()
    for e in me.edges: v = E.get(tuple(sorted(e.vertices)), []); e.use_seam = len({cls[x] for x in v}) > 1
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="UVMap"); bpy.ops.object.select_all(action="DESELECT"); G.body.select_set(True); bpy.context.view_layer.objects.active = G.body; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=.001); bpy.ops.object.mode_set(mode="OBJECT"); uv = np.array([l.uv for l in me.uv_layers[0].data], float); out = []; print("G flat pieces", [(int((I == j).sum()), int(cls[I == j][0])) for j in range(n)])
    LI = [list(q.loop_indices) for q in me.polygons]; ar = np.array([q.area for q in me.polygons])
    for j in range(n):
        fs = np.flatnonzero(I == j); c_ = int(cls[fs[0]]); li = np.array([l for i in fs for l in LI[i]]); X = uv[li]; Q = G.co[[me.loops[l].vertex_index for l in li]]; Y = np.stack([Q[:, 0] * (1 if c_ % 2 else -1), Q[:, 1]], -1); u_, _, v_ = np.linalg.svd(np.linalg.lstsq(X - X.mean(0), Y - Y.mean(0), rcond=None)[0]); X = (X - X.mean(0)) @ (u_ @ v_); full = np.zeros((len(uv), 2)); full[li] = X; a2 = 0
        for i in fs: q = full[LI[i]]; e1, e2 = q[1:-1] - q[0], q[2:] - q[0]; a2 += np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2
        X = X * math.sqrt(ar[fs].sum() / max(a2, 1e-12)); out.append((c_, li, X - X.min(0), np.ptp(X, axis=0)))
    big, armp = sorted([p for p in out if p[0] < 2], key=lambda p: -p[3].prod()), [p for p in out if p[0] >= 2]; gap = .003; at = []; x = x2 = 0
    for p in big: at.append((x, 0.)); x += p[3][0] + gap
    y = max(p[3][1] for p in big) + gap
    for p in armp: at.append((x2, y)); x2 += p[3][0] + gap
    G.pxm = min((BODY[2] - BODY[0]) * 2048 / max(x, x2), (BODY[3] - BODY[1]) * 2048 / (y + max([p[3][1] for p in armp] or [0]))) * .995; new = np.zeros_like(uv)
    for p, q in zip(big + armp, at): new[p[1]] = (p[2] + np.array(q)) * G.pxm / 2048 + np.array(BODY[:2])
    me.uv_layers[0].data.foreach_set("uv", new.astype(np.float32).ravel()); print("G body lies at %.2f mm a pixel" % (1000 / G.pxm))


def _weights(P, w):
    def at_(p): f, k = _near(p); return (G.WM[f] * k[:, None]).sum(0)
    if isinstance(w, dict):
        R = np.zeros((len(P), len(G.short)))
        for k, x in w.items(): R[:, G.gi[k]] = x
        return R
    if isinstance(w, tuple): return np.repeat(at_(w[1])[None], len(P), 0)
    if isinstance(w, str): return np.repeat(at_(P.mean(0))[None], len(P), 0) if w == "whole" else np.array([at_(p) for p in P])
    return np.asarray(w, float)


def end():
    if getattr(G, "capped", None): shape(lambda c: -.0034 * sum((c.f == i) * st(c.s, s0 + .0020, s0 + .0065) for i, s0 in G.capped.items()))      # under a cap the finger is drawn in: nothing of it may look through
    _uvbody(); me = G.body.data; uv = np.array([l.uv for l in me.uv_layers[0].data], float); V, F, U, WT, SM = [G.co], [], [], [G.WM], []; n = len(G.co)
    for q in me.polygons: F.append(list(q.vertices)); U += [uv[l] for l in q.loop_indices]; SM.append(True)
    nb = len(F); cnt = {"body": sum(len(q) - 2 for q in F)}
    for p in G.parts:
        _, k0, bk_ = np.unique(np.asarray(p.V).round(6), axis=0, return_index=True, return_inverse=True); bk_ = bk_.ravel(); V.append(p.V[k0]); WT.append(_weights(p.V, p.weight)[k0])      # points on one spot become one, so that light runs over the picture's seams
        for f in p.F:
            g = [i for j, i in enumerate(f) if bk_[i] != bk_[f[j - 1]]]
            if len(set(bk_[g])) >= 3: F.append([n + int(bk_[i]) for i in g]); U += [p.uv[i] for i in g]; SM.append(not p.flat)
        n += len(k0); cnt[p.name] = cnt.get(p.name, 0) + sum(len(f) - 2 for f in p.F)
    V, WT, U = np.concatenate(V), np.concatenate(WT), np.array(U) * [1, .5]; WT = np.where(WT >= np.sort(WT, 1)[:, -4][:, None], WT, 0); WT[WT < .004] = 0; WT /= WT.sum(1, keepdims=True); print("G triangles a hand:", sum(cnt.values()), cnt); objs = []; mat = G.cuff.data.materials[0]
    for side in (0, 1):
        f_ = F if side == 0 else [q[::-1] for q in F]; m = bpy.data.meshes.new("glove%d" % side); m.from_pydata((wor(V) * ([1, 1, 1] if side == 0 else [-1, 1, 1])).tolist(), [], f_); l = m.uv_layers.new(name=G.cuff.data.uv_layers[0].name); u = U.copy(); i = 0
        for q in F:
            if side: u[i:i + len(q)] = U[i:i + len(q)][::-1]
            i += len(q)
        l.data.foreach_set("uv", u.astype(np.float32).ravel()); m.polygons.foreach_set("use_smooth", np.array(SM)); m.set_sharp_from_angle(angle=math.radians(58)); m.materials.append(mat); o = bpy.data.objects.new("glove%d" % side, m); bpy.context.collection.objects.link(o); [o.vertex_groups.new(name=x) for x in G.names]
        for s_, j in G.gi.items():
            t_ = "j%03d" % (int(s_[1:]) - 30) if side and s_[1:].isdigit() and 72 <= int(s_[1:]) <= 101 else s_; g = o.vertex_groups[G.short[t_]]
            for x in np.flatnonzero(WT[:, j] > 0): g.add([int(x)], float(WT[x, j]), "REPLACE")
        objs.append(o)
    tri, ti, i = [], [], 0
    for q in F[:nb]: tri += [(q[0], q[a], q[a + 1]) for a in range(1, len(q) - 1)]; ti += [(i, i + a, i + a + 1) for a in range(1, len(q) - 1)]; i += len(q)
    tri, ti = np.array(tri), np.array(ti); np.savez(os.path.join(G.dir, "work", "geo.npz"), P=G.co[tri], SN=G.SN[tri], UV=uv[ti], FW=G.FW[tri], pxm=G.pxm, **{"F%d_%s" % (i, k): getattr(f_, k) for i, f_ in enumerate(G.F) for k in ("s", "C", "T", "back", "L")}, **{"L_" + k: np.stack(v) for k, v in G.lines.items()}, **G.extra)
    bpy.data.objects.remove(G.body, do_unlink=True); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs + [G.cuff]]; bpy.context.view_layer.objects.active = o = G.cuff; bpy.ops.object.join(); m = o.data; bad = sum(1 for v in m.vertices if not v.groups); off = max(abs(sum(g.weight for g in v.groups) - 1) for v in m.vertices)
    for im in list(bpy.data.images): bpy.data.images.remove(im)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); G.arm.select_set(True); bpy.context.view_layer.objects.active = G.arm; bpy.ops.export_scene.gltf(filepath=os.path.join(G.dir, "glb", "hands_rigged.glb"), export_format="GLB", use_selection=True); print("G done", sum(len(q.vertices) - 2 for q in m.polygons), "triangles for the pair, points without weight:", bad, "weights off by at most %.4f" % off)
