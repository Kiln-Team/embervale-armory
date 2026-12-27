import sys, bpy
from mathutils import Vector
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f)
    pts = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("armor"):
            pts += [o.matrix_world @ v.co for v in o.data.vertices]
    def box(p):
        if not p: return "none"
        return "x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f (%d)" % (min(v.x for v in p), max(v.x for v in p), min(v.y for v in p), max(v.y for v in p), min(v.z for v in p), max(v.z for v in p), len(p))
    print("PROBE", f, "all", box(pts))
    print("PROBE  right(x>0.02)", box([v for v in pts if v.x > 0.02]))
    zs = sorted(v.z for v in pts); lo, hi = zs[0], zs[-1]
    for k in range(6):
        a = lo + (hi - lo) * k / 6; b = lo + (hi - lo) * (k + 1) / 6
        print("PROBE   z %.2f-%.2f right" % (a, b), box([v for v in pts if a <= v.z < b and v.x > 0.02]))
    print("PROBE  mats", [m.name for m in bpy.data.materials], "objs", [o.name for o in bpy.data.objects if o.type == "MESH"])
