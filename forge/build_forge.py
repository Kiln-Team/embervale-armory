"""blender -b --factory-startup --python build_forge.py -- <work folder>: the forge as two meshes, sparse (low) and dense (high), saved as forge_mesh.blend, and a clay picture.
Every point knows where it belongs in the finished forge (attribute "wp"), its part's own coordinates ("loc") and a number of its own ("rnd"); the parts of a cell stand apart from all others
for the baking (moved by OFFSET of the cell), so no part shows up on its neighbour."""
import os, sys, math
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as PT
from mathutils.geometry import delaunay_2d_cdt
PT.DEL = delaunay_2d_cdt; out = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
P = PT.parts(); names = sorted({p[1] for p in P}); mats = {n: bpy.data.materials.new(n) for n in names}; rng = np.random.default_rng(5); rnd = rng.random((len(P), 2))
REACH = {"crest": .010, "bellows skin": .024, "bellows board": .016, "bellows lid": .016}      # how far over the sparse face the baking looks, where the material's own reach is too little
offset = lambda c: np.array(((c % 18) * 3., (c // 18) * 3., 0.))


def build(which):
    o_, cells = [], []
    for i, p in enumerate(P):
        m = p[which]
        if m is None: continue
        me = bpy.data.meshes.new(p[0]); me.from_pydata(m.V.tolist(), [], m.F); L = me.attributes.new("loc", "FLOAT_VECTOR", "POINT"); L.data.foreach_set("vector", m.L.astype(np.float32).ravel()); q = me.attributes.new("reach", "FLOAT", "POINT"); q.data.foreach_set("value", np.full(len(m.V), REACH.get(p[0], 0.), np.float32)); c = me.attributes.new("cell", "INT", "POINT"); c.data.foreach_set("value", np.full(len(m.V), p[4], np.int32)); r = me.attributes.new("rnd", "FLOAT_VECTOR", "POINT"); r.data.foreach_set("vector", np.tile([*rnd[i], i / len(P)], len(m.V)).astype(np.float32))
        me.materials.append(mats[p[1]]); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(b, dist=1e-6, edges=b.edges)
        if p[0] not in ("coal bed", "hood", "hood inside", "bellows skin", "stone", "core", "wall core", "ash floor"): bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if which == 2: bmesh.ops.triangulate(b, faces=b.faces)
        for f in b.faces: f.smooth = True
        b.to_mesh(me); b.free(); ob = bpy.data.objects.new(p[0], me); sc.collection.objects.link(ob); o_.append(ob)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in o_]; bpy.context.view_layer.objects.active = o_[0]; bpy.ops.object.join(); ob = bpy.context.object; me = ob.data
    n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); a = me.attributes.new("wp", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", co); return ob


low = build(2); low.name = low.data.name = "low"; high = build(3); high.name = high.data.name = "high"
if which_bad := [p[0] for p in P if p[2] is not None and (not np.isfinite(p[2].V).all() or not np.isfinite(p[3].V).all())]: raise SystemExit("not finite: %s" % which_bad)
co = np.empty(len(low.data.vertices) * 3, np.float32); low.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
print("FORGE parts %d, low %d triangles %d points, high %d faces, box %s %s" % (len(P), len(low.data.polygons), len(co), len(high.data.polygons), co.min(0).round(3), co.max(0).round(3)))
from collections import Counter
t = Counter()
for p in P:
    if p[2] is not None: t[p[0]] += sum(len(f) - 2 for f in p[2].F)
print("FORGE triangles", dict(t.most_common(16)))
for o in (low, high):                                                  # corners stay sharp where a plate or a beam has one
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(48 if o is low else 40))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "forge_mesh.blend"), compress=True)
