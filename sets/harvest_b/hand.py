"""Blender: a sewn glove out of the game's glove, for the farmer sets: the hand is cut along its own sides into a back, a palm of tougher leather and dark worn finger tips, each laid flat like a
pattern of real leather, with a raised seam and stitches where they meet; pieces on the fingers go with the fingers. Used after workglove.ready()."""
from workboot import *  # noqa
import workboot as WB
from mathutils.kdtree import KDTree
HAND = NS(seams=[])


def _fingers():
    """the right hand's fingers: (bone names, head of each joint), thumb last"""
    A = S.arm; hd = {b.name.split("_")[0]: A.matrix_world @ b.head_local for b in A.data.bones}; kids = {}
    for b in A.data.bones:
        if b.parent: kids.setdefault(b.parent.name.split("_")[0], []).append(b.name.split("_")[0])
    C = []
    for k in kids["j074"]:
        c = [k]
        while kids.get(c[-1]): c.append(kids[c[-1]][0])
        if len(c) >= 3: C.append(c)
    s = lambda c: np.mean([(hd[x] - S.W).dot(S.SIDE) for x in c[-2:]]); C.sort(key=s); print("PARTS hand fingers", [(c, round(s(c), 3)) for c in C]); return [(c, [np.array(hd[x]) for x in c]) for c in C]


def _split(b, val):
    """cuts the mesh along val = 0; val: one number per vertex, by index"""
    lay = b.verts.layers.float.new("f_"); b.verts.ensure_lookup_table()
    for v, x in zip(b.verts, val): v[lay] = x
    for e in list(b.edges):
        x, y = e.verts[0][lay], e.verts[1][lay]
        if x * y < 0:
            k = x / (x - y)
            if k < .12: e.verts[0][lay] = 0.0
            elif k > .88: e.verts[1][lay] = 0.0
    for e in list(b.edges):
        x, y = e.verts[0][lay], e.verts[1][lay]
        if x * y < 0: _, v = bmesh.utils.edge_split(e, e.verts[0], x / (x - y)); v[lay] = 0.0
    for f in list(b.faces):
        z = [v for v in f.verts if v[lay] == 0.0]
        if len(z) == 2 and not any(set(e.verts) == set(z) for e in f.edges): bmesh.utils.face_split(f, z[0], z[1])
    out = {f: sum(v[lay] for v in f.verts) > 0 for f in b.faces}; return out, lay


def _chain(E):
    """edges (pairs of points' keys) -> lines"""
    nb = {}
    for x, y in E: nb.setdefault(x, []).append(y); nb.setdefault(y, []).append(x)
    used = set(); L = []
    for s in sorted(nb, key=lambda k: len(nb[k]) == 2):
        for n in nb[s]:
            if frozenset((s, n)) in used: continue
            c = [s]; p = n; used.add(frozenset((s, n))); c.append(p)
            while len(nb[p]) == 2:
                q = [x for x in nb[p] if frozenset((p, x)) not in used]
                if not q: break
                used.add(frozenset((p, q[0]))); p = q[0]; c.append(p)
            L.append(c)
    return L


def body(back, palm, tip, fuller=.0014, tips=(.024, .022), side=0.0, soft=4, relax=6, less=.5):
    """cuts and lays out the glove. back, palm, tip = places; fuller = metres of leather over the hand; tips = length of a finger's, the thumb's tip"""
    m_ = S.body.modifiers.new("less", "DECIMATE"); m_.ratio = less; S.body.modifiers.move(len(S.body.modifiers) - 1, 0); bpy.ops.object.select_all(action="DESELECT"); S.body.select_set(True); bpy.context.view_layer.objects.active = S.body; bpy.ops.object.modifier_apply(modifier="less")
    me = S.body.data; mw = S.body.matrix_world; inv = mw.inverted(); b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces[:]); b.verts.ensure_lookup_table(); b.normal_update(); W, U, O, D = (np.array(x) for x in (S.W, S.UP, S.OUT, S.SIDE)); names = {g.index: g.name.split("_")[0] for g in S.body.vertex_groups}; dl = b.verts.layers.deform.verify()
    R3 = np.array(mw.to_3x3()); sg = np.array([-1.0 if (mw @ v.co).x > 0 else 1.0 for v in b.verts]); P = np.array([mw @ v.co for v in b.verts]); n = np.array([v.normal for v in b.verts]) @ R3.T; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; P[:, 0] *= sg; n[:, 0] *= sg; t = (P - W) @ U
    e = np.array([[v.index for v in x.verts] for x in b.edges]); cnt = np.maximum(np.bincount(e.ravel(), minlength=len(P)), 1).astype(float); avg = lambda a: np.stack([np.bincount(e[:, 0], a[e[:, 1], i], len(P)) + np.bincount(e[:, 1], a[e[:, 0], i], len(P)) for i in range(a.shape[1])], -1) / cnt[:, None]
    k = np.clip((.02 - t) / .03, 0, 1)[:, None]                             # the leather is thicker than skin: tendons, nails and creases go, the fingers get fuller
    for i in range(relax): P = P + (avg(P) - P) * k * (.5 if i % 2 == 0 else -.46)
    P = P + n * fuller * k; f = n @ O; rad = P - W - t[:, None] * U; r_ = rad / np.maximum(np.linalg.norm(rad, axis=1), 1e-6)[:, None] @ O; f = np.where(t > .02, r_, np.where(t > -.02, f + (r_ - f) * np.clip((t + .02) / .04, 0, 1), f)) + side
    for _ in range(soft): f = .5 * f + .5 * avg(f[:, None])[:, 0]
    G = [max(((names[i], w) for i, w in v[dl].items()), key=lambda x: x[1])[0] if len(v[dl]) else "" for v in b.verts]; chains = _fingers(); mirror = {}
    for c, _ in chains: 
        for x in c: mirror[x] = x; mirror["j%03d" % (int(x[1:]) - 30)] = x                       # the left hand's bones are 30 before the right hand's
    g = np.full(len(P), -.02); own = np.array([mirror.get(x, "") for x in G]); HAND.F = []
    for c, H in chains:
        m = np.isin(own, c) & (t < -.02); a = unit(H[-1] - H[-2]); far = np.percentile(((P[m] - H[-1]) @ a), 99.7); g[m] = (P[m] - H[-1]) @ a - (far - (tips[1] if c is chains[-1][0] else tips[0])); HAND.F.append(NS(bones=c, heads=H, axis=a, end=H[-1] + a * far, pts=P[m & (sg > 0)]))
    for v, p, s in zip(b.verts, P, sg): v.co = inv @ Vector((p[0] * s, p[1], p[2]))
    g0 = b.verts.layers.float.new("g_")
    for v, x in zip(b.verts, g): v[g0] = x
    b.faces.layers.int.new("cls"); A_, l1 = _split(b, f); isb = b.faces.layers.int["cls"]
    for q, x in A_.items(): q[isb] = 1 if x else 0
    b.verts.index_update(); b.verts.ensure_lookup_table(); B_, l2 = _split(b, [v[b.verts.layers.float["g_"]] for v in b.verts])      # new points carry the mean of their edge
    for q, x in B_.items():
        if x: q[isb] = 2
    for _ in range(3):                                                       # crumbs join their neighbours
        seen = set()
        for q in b.faces:
            if q in seen: continue
            isl, st_ = {q}, [q]
            while st_:
                x = st_.pop()
                for ed in x.edges:
                    for y in ed.link_faces:
                        if y not in isl and y[isb] == q[isb]: isl.add(y); st_.append(y)
            seen |= isl
            if sum(x.calc_area() for x in isl) < 6e-4:
                o = [y[isb] for x in isl for ed in x.edges for y in ed.link_faces if y not in isl]
                if o: k_ = max(set(o), key=o.count); [x.__setitem__(isb, k_) for x in isl]
    key = lambda v: tuple(round(x, 5) for x in v); E = {0: [], 2: []}; nn = {}
    for ed in b.edges:
        c = {x[isb] for x in ed.link_faces}; ed.seam = len(c) > 1
        if len(c) > 1 and (mw @ ed.verts[0].co).x < 0:
            q = [np.array(mw @ v.co) for v in ed.verts]; E[2 if 2 in c else 0].append([key(x) for x in q])
            for x, v in zip(q, ed.verts): nn[key(x)] = np.array(mw.to_3x3() @ v.normal)
    long_ = {q for q in b.faces if max(ed.calc_length() for ed in q.edges) > .040 or (((np.array(mw @ q.calc_center_median()) * (1 if (mw @ q.calc_center_median()).x < 0 else np.array((-1, 1, 1))) - W) @ U) > .10 and abs(((np.array(mw.to_3x3() @ q.normal)) * (1 if (mw @ q.calc_center_median()).x < 0 else np.array((-1, 1, 1)))) @ U) > .8)}
    for ed in b.edges:                                                       # the closed end up in the sleeve is a piece of its own: squeezed in with the rest it would spoil the scale of the whole hand
        if len({x in long_ for x in ed.link_faces}) > 1: ed.seam = True
    HAND.seams = []
    for kind, ee in E.items():
        for c in _chain(ee):
            q, m = np.array(c, float), np.array([nn[x] for x in c]); ln = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
            if ln < .02: continue
            shut = np.allclose(q[0], q[-1])
            for _ in range(5):
                q[1:-1] = .5 * q[1:-1] + .25 * (q[2:] + q[:-2]); m[1:-1] = .5 * m[1:-1] + .25 * (m[2:] + m[:-2])
                if shut: q[0] = q[-1] = .5 * q[0] + .25 * (q[1] + q[-2])
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; z = np.linspace(0, L[-1], max(int(L[-1] / .0042), 6)); at_ = lambda a: np.stack([np.interp(z, L, a[:, i]) for i in range(3)], -1); m = at_(m); HAND.seams.append((kind, at_(q), m / np.linalg.norm(m, axis=1)[:, None]))
    b.to_mesh(me); cls = [q[isb] for q in b.faces]; b.free(); me.update()
    # each piece laid flat
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="UVMap"); bpy.ops.object.select_all(action="DESELECT"); S.body.select_set(True); bpy.context.view_layer.objects.active = S.body; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=.001); bpy.ops.object.mode_set(mode="OBJECT"); uv = me.uv_layers[0].data; b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); seen = set(); rnd = np.random.default_rng(4); num = 0
    for q in b.faces:
        if q.index in seen: continue
        isl, st_ = {q.index}, [q]
        while st_:
            x = st_.pop()
            for ed in x.edges:
                if ed.seam: continue
                for y in ed.link_faces:
                    if y.index not in isl: isl.add(y.index); st_.append(y)
        seen |= isl; li = [l for i in isl for l in me.polygons[i].loop_indices]; X = np.array([uv[l].uv for l in li]); Q = np.array([right(mw @ me.vertices[me.loops[l].vertex_index].co) for l in li]); k_ = cls[q.index]; c = Q.mean(0); num += 1
        Y = np.stack([(Q - c) @ (D if k_ != 2 else unit(np.cross(U, c - W) + 1e-6)), (Q - c) @ U], -1); xm = X.mean(0); M = np.linalg.lstsq(X - xm, Y, rcond=None)[0]; u_, s_, v_ = np.linalg.svd(M); rot = u_ @ v_; X = (X - xm) @ rot
        ar3 = sum(me.polygons[i].area for i in isl); T = [me.polygons[i].loop_indices for i in isl]; pos_ = {l: i for i, l in enumerate(li)}; ar2 = sum(abs(np.cross(X[pos_[t_[1]]] - X[pos_[t_[0]]], X[pos_[t_[j + 1]]] - X[pos_[t_[0]]])) / 2 for t_ in T for j in range(1, len(t_) - 1)); X *= math.sqrt(ar3 / max(ar2, 1e-12))
        place = (palm, back, tip)[k_]; w_, h_ = place[2] - place[0], place[3] - place[1]; sc = 1.0 if k_ != 2 else 2.0; lo, hi = X.min(0), X.max(0); sc = min(sc, .96 * w_ / (hi[0] - lo[0]), .97 * h_ / (hi[1] - lo[1])); X = (X - (lo + hi) / 2) * sc; ext = (hi - lo) * sc; mid = np.array([place[0] + w_ / 2, place[1] + h_ / 2])
        if k_ == 2: mid = mid + (rnd.random(2) - .5) * (np.array([w_, h_]) - ext) * .9
        for l, x in zip(li, X + mid): uv[l].uv = x
    b.free()
    S.half = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(q.vertices) for q in me.polygons if (mw @ me.vertices[q.vertices[0]].co).x < .002]); print("PARTS hand cut into", num, "pieces,", len(me.polygons), "faces, seams", [(k, len(q), round(float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum()), 3)) for k, q, _ in HAND.seams])


def sew(piping, thread, r=.0011, gap=.0082, both=True, tiprim=None):
    """the seams: a cord of leather, stitches on the back's side; round the tips a rolled edge"""
    for kind, q, n in HAND.seams:
        t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; s = np.cross(n, t); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9
        if kind == 2: tube(q + n * .0002, .0013, tiprim or piping, "tiprim", 5, 14); continue
        keep = (q - np.array(S.W)) @ np.array(S.UP) < .12; q, n, s = q[keep], n[keep], s[keep]
        if len(q) < 5: continue
        s = s * np.where((s @ np.array(S.OUT)) >= 0, 1, -1)[:, None]; tube(q + n * .0001, r, piping, "seam", 5, 14); stitches(q + s * .0042 - n * .0002, n, thread, gap, .0044, .00068)


def pad(i, along0, along1, half, place, thick=.0024, off=.0042, rows=8, cols=9, stud_=None, nose=.35):
    """a small piece of leather on the back of finger i (0 = the little one .. 3), between two shares of its first joint .. its tip; its lower edge pointed"""
    F_ = HAND.F[i]; H = F_.heads; J = np.array(H[1:] + [F_.end]) if len(H) > 3 else np.array(H + [F_.end]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))]; G, D_ = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 3))
    for a, k in enumerate(np.linspace(0, 1, rows)):
        for b_, x in enumerate(np.linspace(-1, 1, cols)):
            z = L[-1] * (along0 + (along1 - along0) * k * (1 - nose * abs(x) ** 2)); c = np.array([np.interp(z, L, J[:, j]) for j in range(3)]); ax = unit(np.array([np.interp(z + .004, L, J[:, j]) - np.interp(z - .004, L, J[:, j]) for j in range(3)])); o = np.array(S.OUT); o = unit(o - ax * o.dot(ax)); s = np.cross(ax, o); d = o * math.cos(x * half) + s * math.sin(x * half); q = reach(Vector(c), Vector(d), .03); G[a, b_] = c + d * ((q or .009) + off * (1 - .55 * max(abs(x), abs(2 * k - 1)) ** 8)); D_[a, b_] = d
    slab(G, thick, place, "pad", None, D_); return G, D_


def _follow(o, arm, f):
    """what lies on the hand goes with the skin under it, finger by finger"""
    if S.kind != "limb" or S.piece != "hands" or not HAND.seams: return _weigh0(o, arm, f)
    mw = S.body.matrix_world; names = {g.index: g.name.split("_")[0] for g in S.body.vertex_groups}; vs = S.body.data.vertices; kd = KDTree(len(vs)); [kd.insert(mw @ v.co, v.index) for v in vs]; kd.balance()
    def g(c):
        t = (right(c) - S.W).dot(S.UP); k = float(sm(t, -.012, .012)); w = {j: x * k for j, x in f(c).items()} if k > 0 else {}
        if k < 1:
            N_ = kd.find_n(c, 4); tot = sum(1 / (d + 1e-4) for _, _, d in N_)
            for _, i, d in N_:
                s = sum(x.weight for x in vs[i].groups) or 1
                for x in vs[i].groups: j = names[x.group]; w[j] = w.get(j, 0) + (1 - k) * x.weight / s / (d + 1e-4) / tot
        w = dict(sorted(w.items(), key=lambda x: -x[1])[:4]); return w
    return _weigh0(o, arm, g)


_weigh0 = K3.weigh; K3.weigh = _follow


def mitten(place, off=.0055, t0=.004, rows=30, cols=41, thick=.0040, blunt=.030):
    """a mitten's bag over the four fingers, the thumb left out: u once round it (.5 = the middle of the back), v = 1 at the wrist. The fingers in it go; it bends as they do"""
    W, U, O, D = (np.array(x) for x in (S.W, S.UP, S.OUT, S.SIDE)); mw = S.body.matrix_world; names = {g.index: g.name.split("_")[0] for g in S.body.vertex_groups}; vs = S.body.data.vertices; P = []; thumb = set(HAND.F[-1].bones[1:]); four = {x for F_ in HAND.F[:-1] for x in F_.bones}; own = {}
    for v in vs:
        c = mw @ v.co; b_ = names[max(v.groups, key=lambda g: g.weight).group] if v.groups else ""; own[v.index] = b_
        if c.x < 0 and b_ not in thumb: P.append(np.array(c))
    P = np.array(P); t = (P - W) @ U; end_ = np.mean(sorted(t)[:12]) - off; T = t0 + (end_ - t0) * np.linspace(0, 1, rows) ** .92; A_ = np.linspace(-np.pi, np.pi, cols); C, R = np.zeros((rows, 3)), np.zeros((rows, cols))
    for i, x in enumerate(T):
        y = max(x, end_ + blunt); q = P[np.abs(t - y) < .007] - W; o, d = q @ O, q @ D; mo, md = .5 * (o.min() + o.max()), .5 * (d.min() + d.max()); C[i] = W + U * x + O * mo + D * md; o, d = o - mo, d - md; a, b = (o.max() - o.min()) / 2 + .002, (d.max() - d.min()) / 2; R[i] = 1 / (np.abs(np.cos(A_) / a) ** 2.5 + np.abs(np.sin(A_) / b) ** 2.5) ** (1 / 2.5)
    for _ in range(5): C[1:-1] = .5 * C[1:-1] + .25 * (C[2:] + C[:-2]); R[1:-1] = .5 * R[1:-1] + .25 * (R[2:] + R[:-2])
    k = np.clip((T - end_) / blunt, 0, 1); s = np.sqrt(np.clip(1 - (1 - k) ** 2.2, 0, 1)); s[-1] = .02; N_ = np.cos(A_)[:, None] * O + np.sin(A_)[:, None] * D; G = C[:, None] + N_[None] * ((R + off) * s[:, None])[..., None]; nn = N_[None] * np.maximum(s, .05)[:, None, None] - U * ((1 - k) ** 2)[:, None, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, cols // 2], axis=0), axis=1))]; slab(G, thick, place, "mitten", np.stack(np.broadcast_arrays(np.linspace(.01, .99, cols)[None], .99 - .98 * (L / L[-1])[:, None]), -1), nn); nn = nn / np.linalg.norm(nn, axis=-1, keepdims=True); HAND.seams = HAND.seams or [None]
    b = bmesh.new(); b.from_mesh(S.body.data); lay = {x: (x if x in four else "j%03d" % (int(x[1:]) + 30)) for x in set(own.values()) if x}; dead = [f for f in b.faces if all(lay.get(own[v.index]) in four and (right(mw @ v.co) - S.W).dot(S.UP) < -.105 for v in f.verts)]; bmesh.ops.delete(b, geom=dead, context="FACES_ONLY"); b.to_mesh(S.body.data); b.free(); print("PARTS hand mitten", G.shape, "fingers out", len(dead), "round", round(float(np.linalg.norm(np.diff(G[8], axis=0), axis=1).sum()), 3), "long", round(float(L[-1]), 3)); return G, nn
