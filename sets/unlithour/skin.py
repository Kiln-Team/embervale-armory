"""blender --python skin.py: how far the set lies outside the body's own skin at the neck (head model) and the legs, in millimetres, by height; below 6 is too near"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
from kit3 import *  # noqa
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True); A_ = os.path.join(ME, "..", "..", "flameguard", "armour")
def load(f):
    o = [x for x in new(f) if x.type == "MESH" and x.vertex_groups]; [setattr(a.data, "pose_position", "REST") for a in bpy.data.objects if a.type == "ARMATURE"]; bpy.context.view_layer.update(); V, F, n = [], [], 0
    for x in o: V += [x.matrix_world @ v.co for v in x.data.vertices]; F += [[i + n for i in p.vertices] for p in x.data.polygons]; n = len(V)
    print("SKIN", os.path.basename(f), [(x.name, len(x.data.vertices)) for x in o]); return BVHTree.FromPolygons(V, F)
def far(T, c, d):                                                    # the outermost hit along the ray
    q = T.ray_cast(c + d * .6, -d, .6)[0]; return (q - c).dot(d) if q else None
L = load(os.path.join(A_, "game_legs.glb"))
helm, legs, feet = (load(os.path.join(ME, "glb", p + "_rigged.glb")) for p in ("helm", "legs", "feet")); ch = [load(os.path.join(ME, *d, "glb", "chest_rigged.glb")) for d in ((), ("fem",))]
import body_kit; SH = body_kit.SH                                      # the neck of the body, as every set of the house measures it
for z in np.arange(1.54, 1.621, .01):
    q = [float(np.interp(z, SH[:, 0], SH[:, i])) for i in (1, 2, 3)]; r = []
    for g in range(0, 360, 10):
        a = math.radians(g); d = Vector((math.sin(a), math.cos(a), 0)); c = Vector((0, q[2], z)); R = ((d.x / q[0]) ** 2 + (d.y / q[1]) ** 2) ** -.5; h = helm.ray_cast(c, d, .4)[0]; r.append((((h - c).length - R) * 1000 if h else -99, g))
    print("SKIN neck z %.2f: least %.1f mm at %d degrees (0 behind)" % (z, *min(r)))
for z in np.arange(.40, 1.02, .05):
    r = []; k = (z - S.KNEE.z) / (S.HIP.z - S.KNEE.z) if hasattr(S, "KNEE") else 0; x0 = -.10 - .05 * (1 - min(max((z - .5) / .45, 0), 1))
    for g in range(0, 360, 15):
        d = Vector((math.sin(math.radians(g)), math.cos(math.radians(g)), 0)); c = Vector((x0, .02, z)); a, b = L.ray_cast(c, d, .3)[0], max((T.ray_cast(c, d, .3)[0] - c).length if T.ray_cast(c, d, .3)[0] else 0 for T in (legs, feet))
        if a: r.append(((b - (a - c).length) * 1000, g))
    if r: r.sort(); print("SKIN leg z %.2f: least %.1f at %d (0 behind), middle %.1f" % (z, *r[0], r[len(r) // 2][0]))
# the top of the trousers, along the skin's own normals: which spots of the leg model have less than 6 mm of trousers over them, and what of the chest (bodice, girdle, gown) lies over those
o = next(x for x in new(os.path.join(A_, "game_legs.glb")) if x.type == "MESH" and x.vertex_groups); bpy.context.view_layer.update(); m = o.matrix_world; nm = m.to_3x3()
for lo, hi in ((.45, .60), (.60, .75), (.75, .85), (.85, .92), (.92, .97), (.97, 1.02), (1.02, 1.12)):
    n = 0; bad = []
    for v in o.data.vertices:
        c = m @ v.co; d = (nm @ v.normal).normalized()
        if not lo <= c.z < hi: continue
        n += 1; h = legs.ray_cast(c + d * .0002, d, .05); t = h[3] * 1000 if h[0] else -1
        if t < 6: u = [T.ray_cast(c + d * .0002, d, .08) for T in ch]; bad.append((round(t, 1), [round(q[3] * 1000) if q[0] else None for q in u], [round(x, 2) for x in c], [round(x, 1) for x in d]))
    bad.sort(key=lambda b: b[0]); print("SKIN2 z %.2f-%.2f: %d of %d under 6 mm (%d with no trousers over them, %d of these with no chest either); in front %d; worst" % (lo, hi, len(bad), n, sum(b[0] < 0 for b in bad), sum(b[0] < 0 and None in b[1] for b in bad), sum(b[3][1] < -.3 for b in bad)), bad[:4])
