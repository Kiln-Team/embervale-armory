"""Puts a Meshy model where a plain model of ours is: fit_prop.py -- <ours.glb> <meshy.glb> <out.glb> [--flip]
The Meshy model is turned so its thinnest, middle and longest sides lie along ours, scaled (one factor) to our longest
side and centred on our box. --flip turns it half a turn about our longest axis (when its face looks the wrong way).
Prints FIT {json}."""
import sys, json, bpy
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index("--") + 1:]
ours, theirs, out = argv[:3]

def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

def box(o):
    pts = [v.co for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi

bpy.ops.wm.read_factory_settings(use_empty=True)
a = load(ours)
b = load(theirs)
alo, ahi = box(a); blo, bhi = box(b)
asz, bsz = ahi - alo, bhi - blo
order_a = sorted(range(3), key=lambda i: asz[i])
order_b = sorted(range(3), key=lambda i: bsz[i])
m = Matrix(((0, 0, 0), (0, 0, 0), (0, 0, 0)))
for k in range(3):
    m[order_a[k]][order_b[k]] = 1.0
if m.determinant() < 0:  # keep it a turn, not a mirror
    m[order_a[0]][order_b[0]] = -1.0
if "--flip" in argv:
    flip = Matrix.Rotation(3.14159265, 3, "XYZ"[order_a[2]])
    m = flip @ m
scale = asz[order_a[2]] / bsz[order_b[2]]
for v in b.data.vertices:
    v.co = (m @ v.co) * scale
blo, bhi = box(b)
shift = (alo + ahi) / 2 - (blo + bhi) / 2
for v in b.data.vertices:
    v.co += shift
b.data.update()
bpy.data.objects.remove(a, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
b.select_set(True)
bpy.context.view_layer.objects.active = b
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True)
blo, bhi = box(b)
print("FIT", json.dumps({"scale": round(scale, 4), "ours": [round(x, 3) for x in asz], "fitted": [round(x, 3) for x in (bhi - blo)], "vertices": len(b.data.vertices)}))
