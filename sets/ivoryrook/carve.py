"""Carving: plates with cut relief, a ground of dark old ivory in every cut, a gilt line let into the edge and a real thickness; stepped rings, dressed stones, pointed arches."""
from shapes import *  # noqa
import kit3 as k3
HARD = {"carved": .60, "stone": .60, "ring": .60, "ridge": .20}; POST = [None]                     # parts whose edges stay sharp, from which angle on (radians); a last move of the finished points (the female cut)


def cells(P, place, mask=None, dark=None, n=None, part="carved", flip=None, uv=None):
    """a grid; the cells named in mask take their colour from another place"""
    P = np.asarray(P, float); a, b = P.shape[:2]; d0, d1 = P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]; m = np.cross(d1, d0)
    if flip is None: flip = float((m * np.broadcast_to(n, P.shape)[:-1, :-1]).sum()) < 0
    L = lambda x: (lambda q: q / max(q[-1], 1e-9))(np.r_[0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]); u, v = uv if uv is not None else (np.broadcast_to(.03 + .94 * L(P[a // 2]), (a, b)), np.broadcast_to((.97 - .94 * L(P[:, b // 2]))[:, None], (a, b)))
    if uv is None:                                                    # a narrow strip takes a narrow piece of its place, or the finishing step gives it many times its share of the picture
        la, lb = (float(np.linalg.norm(np.diff(x, axis=0), axis=1).sum()) for x in (P[a // 2], P[:, b // 2])); u, v = .5 + (u - .5) * min(1, max(.04, 4 * la / max(lb, 1e-9))), .5 + (v - .5) * min(1, max(.04, 4 * lb / max(la, 1e-9)))
    A_ = np.stack(put(place, u, v), -1); B_ = np.stack(put(dark, u, v), -1) if dark is not None else A_; n0 = sum(len(x) for x in kit_mesh.V); kit_mesh.V.append(P.reshape(-1, 3).copy()); lean.TALLY[part] += a * b
    for i in range(a - 1):
        for j in range(b - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q[::-1] if flip else q; W = B_ if mask is not None and mask[i, j] else A_; kit_mesh.F.append([n0 + x * b + y for x, y in q]); kit_mesh.U.append([tuple(W[x, y]) for x, y in q]); kit_mesh.PART.append(part)
    return flip


def hard_build(name):
    """kit_mesh.build() with sharp edges where a carved part turns; both bodies get the same points, faces and edges, only then the female cut"""
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(kit_mesh.V).tolist(), [], kit_mesh.F); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.array([c for f in kit_mesh.U for c in f], dtype=np.float32).ravel()); b = bmesh.new(); b.from_mesh(me); l = b.faces.layers.float.new("hard"); b.faces.ensure_lookup_table()
    for f, q in zip(b.faces, kit_mesh.PART): f[l] = HARD.get(q, 0.)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-7)
    for f in b.faces: f.smooth = True
    for e in b.edges: e.smooth = not (len(e.link_faces) == 2 and any(f[l] for f in e.link_faces) and e.calc_face_angle(0) > max(f[l] for f in e.link_faces))
    b.to_mesh(me); b.free()
    if POST[0]: q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", q); me.vertices.foreach_set("co", POST[0](q.reshape(-1, 3)).astype(np.float32).ravel()); me.update()
    return o


k3.build = hard_build


def tailor(fem):
    """the female cut (or the small one for everybody): the points move after the faces are settled"""
    POST[0] = lambda P: cut(P, fem); MARKS[:] = [(cut(g, fem), w) for g, w in MARKS]
    mw = S.shirt.matrix_world; inv = mw.inverted(); Q = cut(np.array([mw @ v.co for v in S.shirt.data.vertices]), fem); [setattr(v, "co", inv @ Vector(q)) for v, q in zip(S.shirt.data.vertices, Q)]; S.shirt.data.update()


# ---------------------------------------------------------------- lines, cuts, edges
def flat(m): return [float(x) for q in m for x in (flat(q) if isinstance(q, (list, tuple, np.ndarray)) else [q])]
def ticks(a, b, n, *marks): x = L01(a, b, n); m = np.unique(np.round(np.r_[a, b, flat(marks)], 6)); m = m[(m >= a) & (m <= b)]; x = x[np.min(np.abs(x[:, None] - m[None]), 1) > (b - a) / n * .45]; return np.unique(np.r_[x, m])
def cut_at(c, w): return [c - w, c - w * .45, c + w * .45, c + w]
def groove(x, c, w): return np.clip((w - np.abs(np.asarray(x) - c)) / (w * .55), 0, 1)      # 0 .. 1, flat ground


def G_(p=None, th=.007, k=1., ivory=None):
    """the section of an edge, from the plate outwards: a fine groove, a gilt line, a rounded ivory lip, the thick side, the back: (outwards, up, place)"""
    p = p or S.p; I = ivory or p.M1
    return [(0, 0, p.M2), (.0010 * k, -.0014, p.M2), (.0016 * k, .0010, p.S1), (.0042 * k, .0010, p.S1), (.0048 * k, -.0012, p.M2), (.0058 * k, .0002, I), (.0088 * k, -.0004, I), (.0108 * k, -.0024, I), (.0112 * k, -th * .55, I), (.0104 * k, -th, I), (.0030, -th, p.S2)]
def E_(p=None, th=.007, k=1.): p = p or S.p; return [(0, 0, p.M1), (.0030 * k, -.0004, p.M1), (.0050 * k, -.0022, p.M1), (.0054 * k, -th * .6, p.M1), (.0046 * k, -th, p.M1), (0, -th, p.S2)]


def runs(sec):
    """pieces of a section that share a place: the place of a point holds for the stretch before it"""
    i = 0
    while i < len(sec) - 1:
        j = i + 1
        while j + 1 < len(sec) and sec[j + 1][2] is sec[i + 1][2]: j += 1
        yield i, j, sec[i + 1][2]; i = j


def edge(C, O, N, sec, part="carved"):
    """the section sec led along the line C; O = outwards in the plate, N = up from it"""
    P = np.stack([C + O * s + N * h for s, h, _ in sec]); f = None
    d0, d1 = P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]; k = min(4, len(P) - 1); flip = float((np.cross(d1, d0)[:k] * N[None, :-1]).sum()) < 0
    for i, j, pl in runs(sec): cells(P[i:j + 1], pl, part=part, flip=flip)
    return P


def carved(f, u, v, H=None, off=.01, sec=None, mask=None, place=None, dark=None, sides="tblr", back=True, th=.007, eps=.003, part="carved"):
    """a plate on the surface f(U, V, O): the lines u, v, the relief H (metres, rows by columns) and an edge of the section sec on the named sides"""
    p = S.p; u, v = np.asarray(u, float), np.asarray(v, float); U, V = np.meshgrid(u, v); H = np.zeros(U.shape) if H is None else np.broadcast_to(H, U.shape); of = np.broadcast_to(off, U.shape); P = f(U, V, of + H); n = unit(f(U, V, of + eps) - f(U, V, of)); cells(P, place or p.M1, mask, dark or p.M2, n, part)
    B_ = f(U, V, of) if H.any() else P; sec = sec or G_(th=th); pad = lambda a, b: unit(a - b)
    if set(sides) == set("tblr"):
        O = np.zeros(P.shape); O[0] += pad(B_[0], B_[1]); O[-1] += pad(B_[-1], B_[-2]); O[:, 0] += pad(B_[:, 0], B_[:, 1]); O[:, -1] += pad(B_[:, -1], B_[:, -2]); edge(hoop(P), hoop(O), hoop(n), sec)
    else:
        for s in sides: C, D, m = {"t": (P[0], P[1], n[0]), "b": (P[-1], P[-2], n[-1]), "l": (P[:, 0], P[:, 1], n[:, 0]), "r": (P[:, -1], P[:, -2], n[:, -1])}[s]; edge(C, pad(C, D), m, sec)
    if back: i, j = (np.unique(np.r_[0:len(x):max(1, len(x) // 9), len(x) - 1]) for x in (v, u)); Q = (f(U, V, of) - n * th)[np.ix_(i, j)]; cells(Q, p.S2, n=-n[np.ix_(i, j)])
    return P, n


def bead(s0, s1, h0, h, place, n=6): a = L01(0, pi, n); m, r = (s0 + s1) / 2, (s1 - s0) / 2; return [(m - r * math.cos(x), h0 + h * math.sin(x), place) for x in a]


def rings(g, x, sec):
    """turned work: the section (along, up, place) led along g(x, along, up)"""
    x = np.asarray(x, float); P = np.stack([g(x, np.full(len(x), s), np.full(len(x), float(h))) for s, h, _ in sec]); up = np.stack([g(x, np.full(len(x), s), np.full(len(x), h + .004)) for s, h, _ in sec]) - P; d0, d1 = P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]; flip = float((np.cross(d1, d0) * up[:-1, :-1]).sum()) < 0
    for i, j, pl in runs(sec): cells(P[i:j + 1], pl, part="ring", flip=flip)
    return P


def brick(g, nx=3, c=(.08, .14, .10), place=None, cap=None, floor=False, inner=None):
    """a dressed stone: g(x, y, z) maps the unit cube (x along, y outwards, z up); c = its chamfers as parts of the sides; cap = the place of the chamfers round its top"""
    p = S.p; place = place or p.M1; cap = cap or place; cx, cy, cz = c; X = L01(cx, 1 - cx, nx); Y = np.array([cy, 1 - cy]); Z = np.array([0. if not floor else cz, 1 - cz]); Q = lambda x, y, z: g(*np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, z)))); m = Q(.5, .5, .5)
    def lay(P, pl): cells(P, pl, n=P - m, part="stone")
    for y, pl in ((1, place), (0, inner or place)): lay(Q(X[None], y, Z[:, None]), pl)
    for x in (0, 1): lay(Q(x, Y[None], Z[:, None]), place)
    lay(Q(X[None], Y[:, None], 1), place)
    for y, e in ((1, 1 - cy), (0, cy)): lay(np.stack([Q(X, y, 1 - cz), Q(X, e, 1)]), cap); [lay(np.stack([Q(q, y, Z), Q(x, e, Z)]), place) for x, q in ((0, cx), (1, 1 - cx))]
    for x, q in ((0, cx), (1, 1 - cx)):
        lay(np.stack([Q(x, Y, 1 - cz), Q(q, Y, 1)]), cap)
        for y, e in ((1, 1 - cy), (0, cy)): a, b, d = Q(x, e, 1 - cz), Q(q, y, 1 - cz), Q(q, e, 1); lay(np.stack([np.stack([a, b]), np.stack([d, d])]), cap)
    if floor: lay(Q(X[None], Y[:, None], cz), place)


def arch(w, z0, zs, zt, n=9):
    """a pointed arch, from the foot on one side over the point to the other foot: places, and the way out of it"""
    H = zt - zs; R = (H * H + w * w) / (2 * w); f = L01(0, math.asin(min(H / R, 1)), n); r = np.stack([w - R + R * np.cos(f), zs + R * np.sin(f)], -1); r[-1, 0] = 0; r = np.concatenate([[[w, z0]], r]); N_ = np.concatenate([[[1, 0]], np.stack([np.cos(f), np.sin(f)], -1)]); N_[-1] = (0, 1.25); l = r[::-1][1:] * [-1, 1]; return np.concatenate([r, l]), np.concatenate([N_, N_[::-1][1:] * [-1, 1]])


def archway(g, A_, sec, fill=None, h=0., cols=5):
    """a moulding round an arch on g(x, z, up), and a panel in it"""
    C, N_ = A_; P = np.stack([g(C[:, 0] + N_[:, 0] * s, C[:, 1] + N_[:, 1] * s, np.full(len(C), float(q))) for s, q, _ in sec]); up = np.stack([g(C[:, 0], C[:, 1], np.full(len(C), .01)) - g(C[:, 0], C[:, 1], np.zeros(len(C)))] * len(sec)); d0, d1 = P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]; flip = float((np.cross(d1, d0) * up[:-1, :-1]).sum()) < 0
    for i, j, pl in runs(sec): cells(P[i:j + 1], pl, part="ring", flip=flip)
    if fill is not None: m = len(C) // 2; r, l = C[:m + 1], C[::-1][:m + 1]; k = L01(0, 1, cols)[None]; X, Z = l[:, :1] * (1 - k) + r[:, :1] * k, np.broadcast_to(r[:, 1:], (m + 1, cols)); G = g(X, Z, np.full(X.shape, h)); cells(G, fill, n=np.broadcast_to(up[0, 0], G.shape))


def inside(A_, x): C = A_[0]; m = len(C) // 2; return np.interp(abs(x), C[:m + 1, 0][::-1], C[:m + 1, 1][::-1])      # how high the arch is at x
