"""blender -b --factory-startup --python lapis_g/join_g.py -- <set> hands: a copy of fine/join.py for the "_g" gloves: the new glove (<set>_g_f, as the finishing pass left it; kept in work/glove) goes under the
sculpted bracer that <set>_f/work/hands_alone keeps (only read). -> <set>_g_f"""
import bpy, math, os, shutil, subprocess, sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
name, piece = sys.argv[-2:]; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "harvest"), os.path.join(H, "..", "fine")]; from kit_mesh import export  # noqa
D = os.path.join(H, "..", name + "_g_f"); alone = os.path.join(H, "..", name + "_f", "work", piece + "_alone"); own = os.path.join(D, "work", "glove"); assert os.path.exists(alone)
os.makedirs(own, exist_ok=True); shutil.copy(os.path.join(D, "glb", piece + "_rigged.glb"), own + "/a.glb"); shutil.copytree(os.path.join(D, "tex_src", piece), own + "/tex", dirs_exist_ok=True)
def load(f):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); N = [o for o in bpy.data.objects if o not in old]; arm = next(o for o in N if o.type == "ARMATURE"); return arm, [o for o in N if o.type == "MESH" and o.vertex_groups]
bpy.ops.wm.read_factory_settings(use_empty=True); arm, A = load(os.path.join(alone, "a.glb")); arm2, B = load(own + "/a.glb")
import bmesh
for o in A:                                                          # the game's own boot or glove goes
    bad = [i for i, m in enumerate(o.data.materials) if m and m.name.startswith("game_material_1")]; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in bad], context="FACES"); b.to_mesh(o.data); b.free()
A = [o for o in A if len(o.data.polygons)]; pts, tri = [], []
def soup(L):
    P, F = [], []
    for o in L: k = len(P); P += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(k + i for i in f.vertices) for f in o.data.polygons]
    return BVHTree.FromPolygons(P, F)
if piece == "feet" and name != "noon_lion":                          # a greave the calf would come through is let out there: the game's boot no longer hides it (the lion's back plate stands off)
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(H, "..", "..", "flameguard", "armour", "game_legs.glb")); N = [o for o in bpy.data.objects if o not in old]; leg = soup([o for o in N if o.type == "MESH" and o.vertex_groups]); own = soup(A); [bpy.data.objects.remove(o, do_unlink=True) for o in N]
    AN, ZS = np.linspace(-math.pi, math.pi, 73), np.linspace(.14, .52, 39); R = np.full((2, 2, 39, 73), np.nan)
    for k, sg in enumerate((-1, 1)):
        for i, z in enumerate(ZS):
            for j, a in enumerate(AN):
                q = Vector((sg * .153, .062, z)); d = Vector((math.sin(a), -math.cos(a), 0))
                for w_, t_ in enumerate((leg, own)):
                    h = t_.ray_cast(q + d * .2, -d, .19)
                    if h[0]: R[w_, k, i, j] = .2 - h[3]
    near_ = np.min([np.nan_to_num(np.roll(np.roll(R[1], di, 1), dj, 2), nan=9) for di in (-1, 0, 1) for dj in (-2, -1, 0, 1, 2)], 0); G = np.nan_to_num(np.clip(R[0] + .007 - near_, 0, .035)); G[near_ > 1] = 0
    G = np.max([np.roll(np.roll(G, di, 1), dj, 2) for di in (-1, 0, 1) for dj in (-2, -1, 0, 1, 2)], 0); G *= np.interp(ZS, [.14, .19, .46, .52], [.3, 1, 1, 0])[None, :, None]
    for _ in range(4): G = .5 * G + .25 * (np.roll(G, 1, 2) + np.roll(G, -1, 2)); G[:, 1:-1] = .5 * G[:, 1:-1] + .25 * (G[:, 2:] + G[:, :-2])
    print("JOIN calf let out by up to %.0f mm" % (G.max() * 1000))
    for o in A:
        mw = o.matrix_world; inv = mw.inverted()
        for v in o.data.vertices:
            c = mw @ v.co
            if not .10 < c.z < .52: continue
            ax = Vector(((1 if c.x > 0 else -1) * .153, .062, c.z)); d = c - ax; j = (math.atan2(d.x, -d.y) + math.pi) / (2 * math.pi) * 72; i = min(max((c.z - .14) / .01, 0), 37.999); i0, j0 = int(i), min(int(j), 71); g = G[0 if c.x < 0 else 1]
            x = (g[i0, j0] * (1 - j + j0) + g[i0, j0 + 1] * (j - j0)) * (1 - i + i0) + (g[i0 + 1, j0] * (1 - j + j0) + g[i0 + 1, j0 + 1] * (j - j0)) * (i - i0)
            if d.length > 1e-6: v.co = inv @ (c + d.normalized() * x * min(1, max(0, (c.z - .10) / .04)))
for o in A: k = len(pts); pts += [o.matrix_world @ v.co for v in o.data.vertices]; tri += [tuple(k + i for i in f.vertices) for f in o.data.polygons]
T = BVHTree.FromPolygons(pts, tri); gone = 0
W, E_ = Vector((.521, .077, 1.044)), Vector((.351, .116, 1.235)); UP = (E_ - W).normalized()
def limb(c):
    """-> the point of the limb's middle line beside c, how far along the limb"""
    sg = 1 if c.x > 0 else -1
    if piece == "feet": return Vector((sg * .153, .062, c.z)), c.z
    t = (Vector((abs(c.x), c.y, c.z)) - W).dot(UP); q = W + UP * t; return Vector((sg * q.x, q.y, q.z)), t
low = {"greenwood": .023, "sporecap": .028, "noon_lion": -.010}[name]; long_ = .030 if name == "noon_lion" else .013                                  # the vines and the linen lie round the wrist up to here
def cover(c, turn=0.0, up=0.0):
    """how far out the greave lies in this direction, None where there is none"""
    o, t = limb(c); d = c - o; ax = Vector((0, 0, 1)) if piece == "feet" else Vector((UP.x * (1 if c.x > 0 else -1), UP.y, UP.z)); d = (d - ax * d.dot(ax)).normalized()
    if turn: d = Matrix.Rotation(turn, 3, ax) @ d
    h = T.ray_cast(o + ax * up + d * .012, d, .15); return h[3] + .012 if h[0] else None
for o in B:                                                          # the plain boot or glove below: drawn in behind the greave, left out where it is well covered
    b = bmesh.new(); b.from_mesh(o.data); mw = o.matrix_world; inv = mw.inverted(); b.verts.ensure_lookup_table(); up, seen = list(range(len(b.verts))), {}
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for v in b.verts: up[root(v.index)] = root(seen.setdefault(tuple(round(x, 5) for x in v.co), v.index))
    for e in b.edges: up[root(e.verts[0].index)] = root(e.verts[1].index)
    span = {}
    for v in b.verts: t = limb(mw @ v.co)[1]; r = root(v.index); lo, hi = span.get(r, (9, -9)); span[r] = (min(lo, t), max(hi, t))
    body = {r for r, (lo, hi) in span.items() if hi - lo > .30}; print("JOIN body parts", len(body), "of", len(span)); far = {}
    if piece == "feet":                                              # the shoe was built round a thick boot: its ankle comes in to where the greave is, all parts alike
        b.faces.ensure_lookup_table(); TB = BVHTree.FromPolygons([mw @ v.co for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces if root(f.verts[0].index) in body]); AN, ZS = np.linspace(-math.pi, math.pi, 49), np.linspace(.165, .300, 10); G = np.zeros((2, 10, 49))
        for k, sg in enumerate((-1, 1)):
            for i, z in enumerate(ZS):
                for j, a in enumerate(AN):
                    q = Vector((sg * .153, .062, z)); d = Vector((math.sin(a), -math.cos(a), 0)); h, g = (t_.ray_cast(q + d * .012, d, .15) for t_ in (TB, T)); G[k, i, j] = max(h[3] - g[3] - .004, 0) if h[0] and g[0] else 0
            for _ in range(3): G[k, :, 1:-1] = .5 * G[k, :, 1:-1] + .25 * (G[k, :, 2:] + G[k, :, :-2]); G[k, 1:-1] = .5 * G[k, 1:-1] + .25 * (G[k, 2:] + G[k, :-2])
        G[:, 0] = G[:, 1:4].mean(1); print("JOIN ankle drawn in by up to %.0f mm" % (G.max() * 1000))
        for v in b.verts:
            c = mw @ v.co; ax, z = limb(c)
            if z < .06: continue
            d = c - ax; r = d.length; a = math.atan2(d.x, -d.y); i = min(max((z - .165) / .015, 0), 8.999); j = (a + math.pi) / (2 * math.pi) * 48; i0, j0 = int(i), min(int(j), 47); g = G[0 if c.x < 0 else 1]; x = (g[i0, j0] * (1 - j + j0) + g[i0, j0 + 1] * (j - j0)) * (1 - i + i0) + (g[i0 + 1, j0] * (1 - j + j0) + g[i0 + 1, j0 + 1] * (j - j0)) * (i - i0); w = min(max((z - .06) / .085, 0), 1); w = w * w * (3 - 2 * w); near = min(max((.150 - r) / .05, 0), 1) if z < .13 else 1
            if r > 1e-6: v.co = inv @ (ax + d * (max(r - x * w * near, .012) / r))
    for v in b.verts:
        if root(v.index) not in body: continue
        c = mw @ v.co; ax, t = limb(c)
        if t < low: continue
        r = cover(c)
        k = min((t - low) / long_, 1); k = k * k * (3 - 2 * k)                # the glove's end comes in to the bracer over a centimetre
        if r:
            if k > .999: far[v.index] = 1
            d = c - ax; v.co = inv @ (ax + d * (1 - k * (1 - min(1, max(r - .003 - .003 * k, .02) / max(d.length, 1e-6)))))
    dead = [f for f in b.faces if all(v.index in far for v in f.verts) and all(cover(mw @ f.calc_center_median(), a, u) for a, u in ((.16, 0), (-.16, 0), (0, .014), (0, -.014)))]
    gone += len(dead); bmesh.ops.delete(b, geom=dead, context="FACES"); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS"); b.to_mesh(o.data); b.free()
for L, x0 in ((A, 0), (B, .5)):
    for o in L:
        u = o.data.uv_layers[0]; u.name = "UVMap"
        for d in u.data: d.uv[0] = x0 + .5 * min(max(d.uv[0], .0005), .9995)
names = {g.split("_")[0]: g for g in (x.name for x in arm.data.bones)}
for o in B:
    for g in o.vertex_groups: g.name = names.get(g.name.split("_")[0], g.name)
    assert all(g.name in arm.data.bones for g in o.vertex_groups), [g.name for g in o.vertex_groups]
mat = bpy.data.materials.new("m"); objs = A + B
for o in objs:
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data.materials.clear(); o.data.materials.append(mat)
    for m in list(o.modifiers): o.modifiers.remove(m)
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = objs[0]; o.name = piece; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
w = o.matrix_world.copy(); o.parent = arm; o.matrix_world = w; m = o.modifiers.new("Armature", "ARMATURE"); m.object = arm; bpy.data.objects.remove(arm2, do_unlink=True)
for q in list(bpy.data.materials):
    if q is not mat: bpy.data.materials.remove(q)
mat.name = "game_material_0"; out = os.path.join(D, "glb", piece + "_rigged.glb"); os.makedirs(os.path.dirname(out), exist_ok=True); export(out, [o], arm)
print("JOIN %s %s: %d points, %d triangles, %d hidden faces left out" % (name, piece, len(o.data.vertices), sum(len(q.vertices) - 2 for q in o.data.polygons), gone))
subprocess.run(["python", os.path.join(H, "..", "fine", "join_tex.py"), os.path.join(alone, "tex"), own + "/tex", os.path.join(D, "tex_src", piece)], check=True)
