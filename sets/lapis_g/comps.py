"""blender -b --factory-startup --python lapis_g/comps.py -- <folder ...>: the loose pieces of the right hand, in the hand's own metres, without what lies up on the bracer"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glovekit as k, numpy as np
for d in sys.argv[sys.argv.index("--") + 1:]:
    L = []; k.begin("x", d + "/glb/hands_rigged.glb", drop=lambda c: (L.append(c), False)[1]) if 0 else None
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(d + "/glb/hands_rigged.glb")); o = next(o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups); me = o.data; P = np.array([o.matrix_world @ v.co for v in me.vertices]); up = np.arange(len(P)); seen = {}
    def f(x):
        while up[x] != x: up[x] = up[up[x]]; x = up[x]
        return x
    for i, p in enumerate(P): up[f(i)] = f(seen.setdefault(tuple(p.round(5)), i))
    for e in me.edges: up[f(e.vertices[0])] = f(e.vertices[1])
    R = np.array([f(i) for i in range(len(P))]); T = {}
    for q in me.polygons: r = R[q.vertices[0]]; T[r] = T.get(r, 0) + len(q.vertices) - 2
    print("COMP", d, sum(T.values()), len(T))
    for r in sorted(T, key=lambda r: k.loc(P[R == r])[:, 1].min()):
        m = R == r
        if P[m][:, 0].mean() > 0: continue
        q = k.loc(P[m]); a, b = q.min(0), q.max(0)
        if b[1] < -.02: T["fingers"] = T.get("fingers", 0) + T[r]; continue
        print("COMP   %5d  x %.3f..%.3f  t %.3f..%.3f  o %.3f..%.3f" % (T[r], a[0], b[0], a[1], b[1], a[2], b[2]))
    print("COMP   below the wrist", T.get("fingers"))
