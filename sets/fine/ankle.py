"""blender -b --factory-startup --python fine/ankle.py -- <set>: finished boots get a leg's shape: the shaft comes in to the ankle behind and at the sides, the calf stays, a sole with a heel goes under the foot.
The picture does not change (the sole wears a dark leather spot of it). <set>_f/glb/feet_rigged.glb; the straight one is kept in <set>_f/work/feet_straight.glb and is always the start."""
import bpy, bmesh, math, os, shutil, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import convex_hull_2d
name = sys.argv[-1]; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "harvest")]; from kit_mesh import export  # noqa
D = os.path.join(H, "..", name + "_f"); out = os.path.join(D, "glb", "feet_rigged.glb"); src = os.path.join(D, "work", "feet_straight.glb")
if not os.path.exists(src): shutil.copy(out, src)
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(f):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); N = [o for o in bpy.data.objects if o not in old]; return next(o for o in N if o.type == "ARMATURE"), [o for o in N if o.type == "MESH" and o.vertex_groups], N
def soup(L):
    P, F = [], []
    for o in L: k = len(P); P += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(k + i for i in f.vertices) for f in o.data.polygons]
    return BVHTree.FromPolygons(P, F)
_, L, N = load(os.path.join(H, "..", "..", "flameguard", "armour", "game_legs.glb")); leg = soup(L); [bpy.data.objects.remove(o, do_unlink=True) for o in N]
arm, A, _ = load(src); own = soup(A)
Z = [0, .045, .09, .125, .165, .22, .28, .34, .42]; DZ = [-.004, -.006, -.020, -.031, -.032, -.022, -.008, .002, 0]      # how far the back comes in, by height
AN, ZS = np.linspace(-math.pi, math.pi, 73), np.linspace(0, .44, 45); G = np.zeros((2, 45, 73))
turn = np.interp(np.abs(AN), np.radians([0, 55, 85, 130, 180]), [0, 0, .62, 1, 1])
for k, sg in enumerate((-1, 1)):
    for i, z in enumerate(ZS):
        for j, a in enumerate(AN):
            q = Vector((sg * .153, .062, z)); d = Vector((math.sin(a), -math.cos(a), 0)); want = np.interp(z, Z, DZ) * turn[j]; h = own.ray_cast(q + d * .012, d, .19)          # the innermost layer in this direction
            if not h[0]: G[k, i, j] = want; continue
            l = leg.ray_cast(q + d * .2, -d, .19); room = h[3] + .012 - ((.2 - l[3]) if l[0] else .040) - .006; G[k, i, j] = max(want, -max(room, 0))
    for _ in range(3): G[k, :, 1:-1] = .5 * G[k, :, 1:-1] + .25 * (G[k, :, 2:] + G[k, :, :-2]); G[k, 1:-1] = .5 * G[k, 1:-1] + .25 * (G[k, 2:] + G[k, :-2])
def field(c):
    i = min(max(c.z / .01, 0), 43.999); a = math.atan2(c.x - (.153 if c.x > 0 else -.153), -(c.y - .062)); j = (a + math.pi) / (2 * math.pi) * 72; i0, j0 = int(i), min(int(j), 71); g = G[1 if c.x > 0 else 0]
    return (g[i0, j0] * (1 - j + j0) + g[i0, j0 + 1] * (j - j0)) * (1 - i + i0) + (g[i0 + 1, j0] * (1 - j + j0) + g[i0 + 1, j0 + 1] * (j - j0)) * (i - i0)
P = []
for o in A:
    mw = o.matrix_world; inv = mw.inverted()
    for v in o.data.vertices:
        c = mw @ v.co; ax = Vector((.153 if c.x > 0 else -.153, .062, c.z)); d = c - ax
        if c.z < .44 and d.length > 1e-6:
            x = field(c) * min(1, d.length / .06); c = c + d.normalized() * max(x, -d.length * .6); v.co = inv @ c
        P.append((c, o, v.index))
# the sole: under the foot's outline, a heel behind; dark leather from the set's own picture
if "SOLE" not in os.environ or os.environ["SOLE"] != "0":
    img = bpy.data.images.load(os.path.join(D, "tex_src", "feet", "base_color.png")); w, h = img.size; px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)[..., :3]
    rg = bpy.data.images.load(os.path.join(D, "tex_src", "feet", "metallic.png")); rg.scale(w, h); mt = np.empty(w * h * 4, np.float32); rg.pixels.foreach_get(mt); mt = mt.reshape(h, w, 4)[..., 0]
    n = 24; b = px[:h // n * n, :w // n * n].reshape(h // n, n, w // n, n, 3); m = b.mean((1, 3)); s = b.std((1, 3)).mean(-1); me = mt[:h // n * n, :w // n * n].reshape(h // n, n, w // n, n).mean((1, 3)); lum = m.mean(-1); score = np.abs(lum - .13) + 1.2 * s + .8 * me + (lum < .04) * 2
    r, c_ = np.unravel_index(score.argmin(), score.shape); u0, v0, du = c_ * n / w, r * n / h, n / w; print("ANKLE sole colour", m[r, c_].round(2), "metal %.2f" % me[r, c_])
    base = min(c.z for c, _, _ in P); names = {g.name: g for g in arm.data.bones}; mesh = bpy.data.meshes.new("sole"); bm = bmesh.new(); W = []; uv = bm.loops.layers.uv.new("UVMap")
    for sg in (-1, 1):
        q = [(c, o, i) for c, o, i in P if c.x * sg > 0 and c.z < base + .035 and c.y > -.222]; pts = [Vector((c.x, c.y)) for c, _, _ in q]; hull = [pts[i] for i in convex_hull_2d(pts)]; mid = sum(hull, Vector((0, 0))) / len(hull)
        ang = np.linspace(-math.pi, math.pi, 56, False); ring = []                      # the outline, evenly walked, drawn in to the plates
        for a in ang:
            d = Vector((math.cos(a), math.sin(a))); t = 0
            for i in range(len(hull)):
                p0, p1 = hull[i], hull[(i + 1) % len(hull)]; e = p1 - p0; den = d.x * e.y - d.y * e.x
                if abs(den) > 1e-9:
                    w0 = p0 - mid; k = (w0.x * e.y - w0.y * e.x) / den; f = (w0.x * d.y - w0.y * d.x) / den
                    if k > 0 and -1e-6 <= f <= 1 + 1e-6: t = max(t, k)
            ring.append(t)
        ring = np.array(ring)
        for _ in range(2): ring = .5 * ring + .25 * (np.roll(ring, 1) + np.roll(ring, -1))
        rows = []
        for z, ex in ((base - .001, -.004), (base + .0015, .0035), (base + .013, .0040), (base + .0155, .0015), (base + .0155, -.012)):
            row = []
            for a, t in zip(ang, ring):
                p = mid + Vector((math.cos(a), math.sin(a))) * (t + ex); up = (.011 if p.y > .070 else 0) if z > base + .005 else 0; row.append(bm.verts.new((p.x, p.y, z + up)))
            rows.append(row)
        # the arch: the sole narrows and lifts between heel and ball
        for row in rows[:2]:
            for v_ in row: v_.co.z += .006 * max(0, 1 - abs(v_.co.y - .035) / .028)
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(56): f = bm.faces.new((r0[i], r0[(i + 1) % 56], r1[(i + 1) % 56], r1[i])); f.smooth = True
        f = bm.faces.new(rows[0][::-1])
        for f in bm.faces:
            for l in f.loops: l[uv].uv = (u0 + du * (.2 + .6 * ((l.vert.co.x * 9) % 1)), v0 + du * (.2 + .6 * ((l.vert.co.y * 9) % 1)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free(); so = bpy.data.objects.new("sole", mesh); bpy.context.collection.objects.link(so)
    import mathutils
    kd = mathutils.kdtree.KDTree(len(P)); [kd.insert(c, i) for i, (c, _, _) in enumerate(P)]; kd.balance()
    for v in mesh.vertices:
        _, i, _ = kd.find(v.co); _, o, vi = P[i]
        for g in o.data.vertices[vi].groups:
            nm = o.vertex_groups[g.group].name; (so.vertex_groups.get(nm) or so.vertex_groups.new(name=nm)).add([v.index], g.weight, "REPLACE")
    A.append(so)
[setattr(o.data.uv_layers[0], "name", "UVMap") for o in A]; mat = A[0].data.materials[0]
for o in A:
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data.materials.clear(); o.data.materials.append(mat); [o.modifiers.remove(m) for m in list(o.modifiers)]
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in A]; bpy.context.view_layer.objects.active = A[0]; bpy.ops.object.join(); o = A[0]; o.name = "feet"; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
o.parent = arm; o.modifiers.new("Armature", "ARMATURE").object = arm; mat.name = "game_material_0"; export(out, [o], arm)
print("ANKLE %s: in by up to %.0f mm, %d points, %d triangles" % (name, -G.min() * 1000, len(o.data.vertices), sum(len(q.vertices) - 2 for q in o.data.polygons)))
