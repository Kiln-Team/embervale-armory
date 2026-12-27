"""Shapes for the reworked weapons (sets/<set>_x, built by run.sh): forged blades with true bevels, wound grips, a bird's skull, and the way back into a finished weapon."""
import os, sys
SETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); sys.path.insert(0, os.path.join(SETS, "kit3"))
from kit3 import *  # noqa
import graft_places as G_, places
ip = np.interp
grid_ = lambda P: np.round(P / 2e-5) * 2e-5                     # points that round alike to 4 and to 5 places, so that a crisp seam (two copies 1.3e-6 apart) stays one surface for the finishing pass


def squeezed(piece):
    """the places of a weapon whose picture was squeezed to make room for the charms' strip"""
    f = lambda y: G_.H + .001 + (1 - G_.H - .001) * y
    return NS(**{k: (r[0], f(r[1]), r[2], f(r[3])) for k, r in places.of(piece).items()})


def forge(E, B, strips, place, tp, fade=None, part="blade", back=True, E2=None, B2=None):
    """a blade between its edge line E and its back line B. strips: lists of (a, t, t0): how far from edge to back, half the thickness, and the half thickness where the
    hollow has run out (fade 0). Strips meet in a crisp line; tp: thickness along the blade; E2, B2: the outline where it leaves the smooth lines E and B (steps, teeth, a heel):
    only the bevel and the chamfer follow it, the ribs and the hollow run on smoothly"""
    E, B = np.asarray(E, float), np.asarray(B, float); E2 = E if E2 is None else E2; B2 = B if B2 is None else B2; ab, ae = strips[0][-1][0], strips[-1][0][0]; pt = lambda a: E + (B - E) * a + (E2 - E) * np.clip((ab - a) / ab, 0, 1) + (B2 - B) * np.clip((a - ae) / (1 - ae), 0, 1); n = len(E); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff((E + B) / 2, axis=0), axis=1))]; k = k / k[-1]; fade = np.ones(n) if fade is None else fade
    for x in (1, -1):
        for i, st in enumerate(strips):
            P = np.stack([pt(a) + X_ * (x * (t * fade + t0 * (1 - fade)) * tp)[:, None] for a, t, t0 in st]); P = grid_(P) + 1.3e-6 * (i % 2)
            face(P, np.stack([np.stack([np.array(put(place, .01 + .98 * a * (.95 if i == 0 else 1), .02 + .96 * v)) for v in k]) for a, _, _ in st]), np.broadcast_to(X_ * x, P.shape), part)
    if back:
        t = strips[-1][-1][2]; P = np.stack([pt(1.0) + X_ * (x * t * tp)[:, None] for x in (1, -1)]); P = grid_(P) + 2.6e-6; face(P, np.stack([np.stack([np.array(put(place, .97, .02 + .96 * v)) for v in k])] * 2), np.broadcast_to(B - E, P.shape), part)
    t = [(a, t0 * tp[0]) for st in strips for a, _, t0 in st]; P = np.stack([np.stack([pt(a)[0] + X_ * x * w for a, w in t]) for x in (1, -1)]); face(P, np.stack([np.stack([np.array(put(place, .3 + .4 * a, .03)) for a, _ in t])] * 2), np.broadcast_to(-unit(E[1] - E[0]), P.shape), part)


def wound(z0, z1, r, flat, place, wire=None, pitch=.0135, th=.0016, sway=0.0, seg=16):
    """a leather strap wound round the grip, each turn over the edge of the last; a wire may lie in the step. It is wound one turn past both ends and cut flat there, so that no gap shows the hollow inside"""
    turns = (z1 - z0) / pitch - 1; prof = ((-.10, -.0012), (.04, 0), (.45, th * .75), (.90, th), (1.02, th * .55), (1.04, -.0010))
    c = lambda z_: np.stack([0 * z_, sway * np.sin(z_ * 3.1), z_], -1); ring_ = lambda z_, R, a: c(z_) + np.stack([R * np.cos(a), R * flat * np.sin(a), 0 * a], -1)
    a = np.linspace(-TAU, TAU * (turns + 1), int(seg * (turns + 2)) + 1)[1:-1]; z = z0 + pitch * a / TAU; P = np.stack([ring_(np.clip(z + pitch * v, z0, z1), r + h, a) for v, h in prof], 1); L = (a / TAU + 1) * .55; v = L % 2; v = np.where(v < 1, v, 2 - v)
    face(P, np.stack([np.stack([np.array(put(place, .05 + .9 * ip(u, [-.1, 1.04], [0, 1]), .03 + .94 * y)) for u, _ in prof]) for y in v]), P - c(np.clip(z, z0, z1))[:, None], "grip")
    a = np.linspace(0, TAU * turns, int(seg * turns) + 1); z = z0 + pitch * a / TAU
    if wire: tube(ring_(np.clip(z + pitch * 1.06, z0, z1), r + th * .35, a), .0010, wire, "wire", 5, 9)


def collar_(rows, place, flat=1.0, c=(0, 0, 0), seg=28):
    """a turned collar with hard steps, oval if flat is not 1"""
    a = np.linspace(0, TAU, seg + 1); rows = np.asarray(rows, float); rows = rows[::-1] if rows[-1, 1] < rows[0, 1] else rows; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rows, axis=0), axis=1))]; L = L / L[-1]
    for i in range(len(rows) - 1):
        P = np.stack([np.stack([r * np.cos(a), r * flat * np.sin(a), 0 * a + z], -1) for r, z in rows[i:i + 2]]) + np.array(c, float) + 2e-6 * (i % 2); q = rows[i + 1] - rows[i]; n = np.stack([np.cos(a) * q[1], np.sin(a) * q[1], 0 * a - q[0]], -1)
        face(P, np.stack([np.stack([np.array(put(place, .02 + .96 * j / seg, .04 + .92 * L[i + m])) for j in range(seg + 1)]) for m in (0, 1)]), np.broadcast_to(n, P.shape), "turned")


def vane(b, d, x, ln, wd, place, rib, h=.0, thick=.0022, bow=.0, hook=0.0, rows=15):
    """a metal feather lying on the side x of a blade: b = its root (y, z), d = along it (y, z); h = how far its root stands out"""
    k = np.linspace(0, 1, rows); d = unit(np.array([0, d[0], d[1]], float)); s = np.cross(d, X_); C = np.array([0, b[0], b[1]], float) + d * (ln * k)[:, None] + s * (hook * ln * k ** 2)[:, None] + X_ * (x * (h - bow * k ** 1.5))[:, None]
    w = wd * ip(k, [0, .12, .45, .75, .92, 1], [.55, .80, 1, .86, .45, .04]); T = unit(np.gradient(C, axis=0)); S_ = unit(np.cross(T, X_)); leafy(C, S_ * w[:, None], X_ * x, place, "vane", cup=.16, thick=thick, cols=7, rib=rib, ribr=.0017)


def skull_(c, d, up, L, bone_, dark, rim):
    """a carrion bird's skull: a round brow, deep eyes, a hooked beak along d"""
    d, up = unit(d), np.asarray(up, float); up = unit(up - d * up.dot(d)); s = np.cross(d, up); k = np.linspace(0, 1, 34); keys = [0, .05, .16, .30, .42, .54, .66, .80, .92, 1]
    w = L * ip(k, keys, [.03, .13, .215, .225, .185, .120, .088, .072, .045, .004]); h = L * ip(k, keys, [.03, .12, .195, .205, .180, .130, .105, .090, .055, .004]); drop = L * ip(k, [0, .45, .70, .85, .94, 1], [0, .0, .015, .060, .135, .235])
    for _ in range(2): w[1:-1] = .5 * w[1:-1] + .25 * (w[:-2] + w[2:]); h[1:-1] = .5 * h[1:-1] + .25 * (h[:-2] + h[2:])
    C = np.asarray(c, float) + d * (L * (k - .25))[:, None] - up * drop[:, None]; T = unit(np.gradient(C, axis=0)); e2 = np.cross(s, T); e2 = e2 * np.sign((e2 * up).sum(1))[:, None]; loft(C, s, e2, w, h, bone_, "skull", 3, 22, .9)
    for sg in (1, -1):
        i = 13; o = unit(s * sg + up * .22 + d * .22); q = C[i] + s * sg * w[i] * .93 + e2[i] * h[i] * .30; lathe([(.092 * L, -.030 * L), (.088 * L, .018 * L), (.060 * L, .026 * L), (0, .030 * L)], dark, q, o, 18, "eye"); ring(q + o * .018 * L, o, .094 * L, .024 * L, bone_, n=21, sides=6)      # the hollow eye and its bone edge
        g = np.linspace(0, 1, 12); j = 8 + 14 * g; f = lambda A_: np.stack([ip(j, range(34), A_[:, m]) for m in range(3)], -1); tube(f(C) + s * sg * (ip(j, range(34), w) * (.80 - .15 * g))[:, None] + f(e2) * (ip(j, range(34), h) * .72)[:, None], .028 * L * np.sin(np.linspace(.25, 2.9, 12)) + .0004, bone_, "brow", 7, 8)
        i = 21; tube(C[i] + s * sg * w[i] * .93 + e2[i] * h[i] * .35 + T[i] * (L * .055 * np.linspace(-1, 1, 7))[:, None], .016 * L * (1 - np.linspace(-1, 1, 7) ** 2) + .0003, dark, "nostril", 6, 8)
        g = np.linspace(0, 1, 14); j = 17 + 14 * g; tube(f(C) + s * sg * (ip(j, range(34), w) * .96)[:, None] - f(e2) * (ip(j, range(34), h) * .30)[:, None], .0011 * (1 - .5 * g), dark, "beak line", 5, 8)
    g = np.linspace(0, 1, 16)[:, None]; tusk(C[7] - up * L * .16 + d * (L * .56 * g) - up * (L * .06 * np.sin(g * 3)), .062 * L, bone_, None, 10, .8, .5)         # the lower jaw


def save(folder, piece, old=None, drop=None):
    """the new shapes as glb/<piece>.glb in folder; old: a finished glb whose parts stay unless drop(uv lo, uv hi, co lo, co hi) says otherwise"""
    n = build("extra"); mat = bpy.data.materials.new("game_material_0"); n.data.materials.clear(); n.data.materials.append(mat); print("FORGE new", sum(len(q.vertices) - 2 for q in n.data.polygons), "triangles")
    if old:
        have = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=old); o = next(x for x in set(bpy.data.objects) - have if x.type == "MESH" and not x.name.startswith("Ico")); m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; me = o.data
        nl = np.array([m.to_3x3() @ l.vector for l in me.corner_normals]); co = np.array([m @ v.co for v in me.vertices]); uv = np.zeros((len(co), 2)); [uv.__setitem__(l.vertex_index, me.uv_layers[0].data[l.index].uv) for l in me.loops]; _, w = np.unique(np.round(co, 5), axis=0, return_inverse=True); w = w.ravel(); par = list(range(w.max() + 1))
        def find(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for q in me.polygons: a = find(w[q.vertices[0]]); [par.__setitem__(find(w[v]), a) for v in q.vertices[1:]]
        r = np.array([find(x) for x in w]); go = np.zeros(len(co), bool); parts = np.unique(r)
        for c in parts:
            i = r == c
            if drop(uv[i].min(0), uv[i].max(0), co[i].min(0), co[i].max(0)): go |= i
        b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[int(i)] for i in np.flatnonzero(go)], context="VERTS"); b.to_mesh(me); b.free(); print("FORGE of %d old parts %d stay" % (len(parts), len({x for x, g in zip(r, go) if not g})))
        me.uv_layers[0].name = "UVMap"; o.data.materials.clear(); o.data.materials.append(mat); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); n.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); n = o
    os.makedirs(os.path.join(folder, "glb"), exist_ok=True); n.name = piece; bpy.ops.object.select_all(action="DESELECT"); n.select_set(True); bpy.context.view_layer.objects.active = n
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, "glb", piece + ".glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True); q = np.array([v.co[:] for v in n.data.vertices]); print("FORGE", piece, sum(len(x.vertices) - 2 for x in n.data.polygons), "triangles", np.round(q.min(0), 4), np.round(q.max(0), 4))


def smithed(keep_bone=False):
    """the section of a blade: sharp bevel, a flat, a raised rib, the hollow with the light in it, a second rib, a chamfered back"""
    return [[(0, .0003, .0003), (.10, .0024, .0024), (.24, .0056, .0056)], [(.24, .0056, .0056), (.40, .0052, .0054), (.555, .0052, .0056)], [(.555, .0052, .0056), (.575, .0078, .0060)], [(.575, .0078, .0060), (.61, .0082, .0064), (.645, .0078, .0066)], [(.645, .0078, .0066), (.665, .0036, .0070), (.795, .0036, .0074), (.815, .0080, .0076)],
            [(.815, .0080, .0076), (.88, .0084, .0082), (.945, .0082, .0080)], [(.945, .0082, .0080), (1, .0055, .0055)]]


def outline(E, B, k, steps=(), notches=(), back=True):
    """B (or E) stepped or cut along k: steps = (from, to, height): it swells to the height and falls back at once, like the tips of long feathers; notches = (from, to, depth): a round bite. The line moves away from the other one"""
    A, O = (B, E) if back else (E, B); d = np.zeros(len(k))
    for a, b, h in steps: t = np.clip((k - a) / (b - a), 0, 1); d += np.where((k >= a) & (k < b), h * t ** 1.6, 0)
    for a, b, h in notches: t = (k - a) / (b - a); d -= np.where((t > 0) & (t < 1), h * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)), 0)
    return A + unit(A - O) * d[:, None]


def hawk_(c, d, up, L, body, beak, eye, ruff=None):
    """a hawk's head cast in metal: a flat crown, a brow that hangs over the eye, a hooked beak along d; ruff: rows of small feathers down its neck, in that place"""
    d, up = unit(d), np.asarray(up, float); up = unit(up - d * up.dot(d)); s = np.cross(d, up); k = np.linspace(0, 1, 30); f = lambda A_, j: np.stack([ip(j, range(len(A_)), A_[:, m]) for m in range(3)], -1)
    w = L * ip(k, [0, .08, .30, .55, .78, 1], [.05, .21, .27, .24, .175, .105]); h = L * ip(k, [0, .08, .30, .55, .78, 1], [.05, .20, .255, .235, .185, .125]); C = np.asarray(c, float) + d * (L * (.72 * k - .36))[:, None] - up * (L * .045 * k ** 2)[:, None]
    for _ in range(2): w[1:-1] = .5 * w[1:-1] + .25 * (w[:-2] + w[2:]); h[1:-1] = .5 * h[1:-1] + .25 * (h[:-2] + h[2:])
    loft(C, s, np.broadcast_to(up, C.shape), w, h, body, "head", 3, 20, .85); g = np.linspace(0, 1, 20)
    P = C[-1] - d * L * .06 + d * (L * .43 * np.sin(g * 1.45))[:, None] - up * (L * (.02 + .42 * g ** 2.3))[:, None]; T = unit(np.gradient(P, axis=0)); e = np.cross(s, T); e *= np.sign((e * (up + d)).sum(1))[:, None]; loft(P, s, e, L * ip(g, [0, .15, .6, 1], [.110, .118, .070, .003]), L * ip(g, [0, .15, .6, 1], [.128, .140, .088, .004]), beak, "beak", 3, 16, .9); ring(P[2], T[2], L * .132, L * .022, body, L * .148, up=up, n=25, sides=7)      # the beak and the soft skin at its root
    g = np.linspace(0, 1, 9)[:, None]; tusk(C[-1] - up * L * .135 - d * L * .05 + d * L * .20 * g - up * L * .05 * g ** 2, L * .060, beak, None, 9, .9, .5)
    for sg in (1, -1):
        i = 17; o = unit(s * sg + d * .25 + up * .10); q = C[i] + s * sg * w[i] * .90 + up * h[i] * .22; lathe([(.085 * L, -.03 * L), (.080 * L, .025 * L), (.052 * L, .050 * L), (0, .060 * L)], eye, q, o, 16, "eye"); ring(q + o * .018 * L, o, .090 * L, .020 * L, beak, n=21, sides=6)
        g = np.linspace(0, 1, 14); j = 6 + 21 * g; tube(f(C, j) + s * sg * (ip(j, range(30), w) * (.92 - .10 * g))[:, None] + up * (ip(j, range(30), h) * (.62 - .12 * np.sin(g * 3)))[:, None], .046 * L * np.sin(np.linspace(.3, 2.8, 14)) + .0004, body, "brow", 7, 8)
        if ruff:
            for r_ in range(3):
                for a in np.linspace(-.9, 1.1, 5 - r_ % 2): i = 9 - 3 * r_; o = unit(s * sg * math.cos(a) + up * math.sin(a)); b = C[i] + s * sg * w[i] * math.cos(a) * .97 + up * h[i] * math.sin(a) * .97; petal(b, -d + o * .16, o, L * .30, L * .062, ruff, curl=.10, cup=.25, thick=.0011, rows=7, cols=5)


def borrow(set_, *names):
    """shapes a set's own make.py defines (one def each) and what it sets at its top, for use here"""
    import ast
    s = open(os.path.join(SETS, set_, "make.py"), encoding="utf8").read(); return "\n\n".join(ast.get_source_segment(s, x) for x in ast.parse(s).body if isinstance(x, ast.FunctionDef) and x.name in names or isinstance(x, ast.Assign) and any(getattr(t, "id", "") in names for y in x.targets for t in ast.walk(y)))


BOW_SEC = np.array([(0, 1.00), (.55, .98), (.86, .80), (1.0, .46), (1.0, .28), (.86, .16), (.86, -.16), (1.0, -.28), (1.0, -.50), (.80, -.84), (.45, -1.0), (0, -1.02)])


class Recurve:
    """the bows' common body, on the line both first bows had (the game's joints bend it): .parts(places) lays both limbs with a groove for the light between two metal lips, bands, grip,
    collars and the string; .limbs = for each limb its line C, directions T (to the tip) and e2 (away from the string); at(M, y) reads one of them at y metres from the grip"""

    def __init__(s):
        s.bl = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); yk = [0, .06, .12, .20, .30, .40, .50, .58, .64, .69, .735, .775, .80]; zk = [.004, .000, -.006, .000, .018, .050, .108, .174, .228, .262, .268, .246, .218]; s.y0 = np.concatenate([np.linspace(0, .60, 30), np.linspace(.615, .80, 18)]); z = ip(s.y0, yk, zk)
        for _ in range(6): z[1:-1] = .5 * z[1:-1] + .25 * (z[:-2] + z[2:])
        s.z0 = z; s.y = np.linspace(0, .80, 71); s.z = ip(s.y, s.y0, z)
        for _ in range(4): s.z[1:-1] = .5 * s.z[1:-1] + .25 * (s.z[:-2] + s.z[2:])
        s.wd = ip(s.y, [0, .07, .10, .16, .45, .66, .76, .80], [.0140, .0150, .0205, .0255, .0215, .0130, .0095, .0060]); s.th = ip(s.y, [0, .07, .10, .16, .45, .66, .76, .80], [.0185, .0190, .0225, .0150, .0120, .0095, .0085, .0060]); s.limbs = []
        for sd in (1, -1): C = s.bl(np.stack([0 * s.y, sd * s.y, s.z], -1)); T = unit(np.gradient(C, axis=0)); e2 = np.cross(T, X_); e2 *= np.sign(e2[:, 1:2] + 1e-9); s.limbs.append((sd, C, T, e2))

    def at(s, M, yy): return np.array([ip(yy, s.y, M[:, m]) for m in range(3)])

    def parts(s, limb, metal_, glow_, hide_, cord, end=.776):
        y, wd, th = s.y, s.wd, s.th; ring_ = np.concatenate([BOW_SEC, (BOW_SEC * [-1, 1])[::-1][1:]]); i0 = np.flatnonzero((y > .080) & (y < end)); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring_, axis=0), axis=1))]; L_ /= L_[-1]; pv = lambda i: abs((y[i] * 2.4) % 2 - 1)
        for sd, C, T, e2 in s.limbs:
            grid(np.stack([C[i] + X_ * (ring_[:, :1] * wd[i]) + e2[i] * (ring_[:, 1:] * th[i]) for i in i0]), np.stack([np.stack([np.array(put(limb, .03 + .94 * u, .03 + .94 * pv(i))) for u in L_]) for i in i0]), "limb")
            for x in (1, -1):
                i = np.flatnonzero((y > .125) & (y < .665)); tube(C[i] + X_ * (x * wd[i] * .90)[:, None], .0022 * ip(np.linspace(0, 1, len(i)), [0, .1, .85, 1], [.5, 1, .8, .3]), glow_, "glow", 5, 8); i = i[::2]
                for sg in (1, -1): tube(C[i] + X_ * (x * wd[i])[:, None] + e2[i] * (sg * th[i] * .37)[:, None], .0016, metal_, "lip", 5, 8)
            for yy, w_ in ((.098, .013), (.625, .010), (.700, .007)):
                for off, big in ((-w_ * .55, .0052), (w_ * .55, .0052)): g = np.linspace(-.12, TAU + .12, 23); c, e = s.at(C, yy + off), s.at(e2, yy + off); tube(c + X_ * (np.cos(g) * (ip(yy + off, y, wd) + .0015))[:, None] + e * (np.sin(g) * (ip(yy + off, y, th) + .0015))[:, None], big * .80, metal_, "band", 6, 9)
        wound(-.078, .078, .0166, 1.30, hide_, metal_, .0130, .0016, 0, 12)
        for sg in (1, -1): collar_([(r, sg * h) for r, h in ((.0170, .070), (.0205, .072), (.0215, .076), (.0215, .080), (.0190, .083), (.0190, .088), (.0225, .091), (.0225, .096), (.0170, .100))], metal_, 1.16, seg=20)
        yn = .69; g = np.linspace(-yn, yn, 21); S_ = s.bl(np.stack([0 * g, g, np.full(21, .250)], -1)); S_[0], S_[-1] = (s.bl(np.array([0, q * yn, ip(yn, s.y0, s.z0) + .004])) for q in (-1, 1)); tube(S_, .0021, cord, "string", 6, 6); q = np.abs(g) < .07; tube(S_[q], .0036, cord, "string", 6, 14)
