"""legs_l/bl.sh --python legs_l/hit.py -- <glb> <picture> z0 z1: dark texels seen from the front on the right leg between two heights: where they lie, how big their island is"""
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
g, pic, z0, z1 = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.import_scene.gltf(filepath=g); o = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices)); me = o.data; im = bpy.data.images.load(pic); W, H = im.size; px = np.array(im.pixels[:]).reshape(H, W, 4)[..., :3]
co = [o.matrix_world @ v.co for v in me.vertices]; T = BVHTree.FromPolygons(co, [tuple(p.vertices) for p in me.polygons]); uv = me.uv_layers[0].data
for z in np.arange(float(z0), float(z1), .0015):
    r = []
    for x in np.arange(-.215, -.06, .0015):
        h = T.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
        if h[0] is None: r.append("  "); continue
        p = me.polygons[h[2]]; c = np.mean([uv[l].uv[:] for l in p.loop_indices], 0); v = px[int(c[1] * H) % H, int(c[0] * W) % W].mean(); r.append("%02d" % min(99, v * 100))
        if -.13 < x < -.10 and v < .20: print("DARK z %.4f x %.3f y %.4f poly %d uv %s n %s area %.1f mm2" % (z, x, h[0].y, h[2], np.round(c, 3), np.round(h[1][:], 2), p.area * 1e6))
    print("ROW %.4f " % z, "".join(r))

for x in (-.129, -.126, -.123, -.118):
    y = -.5
    for i in range(12):
        h = T.ray_cast(Vector((x, y, .5760)), Vector((0, 1, 0)))
        if h[0] is None or h[0].y > .0: break
        p = me.polygons[h[2]]; print("HIT x %.3f y %.4f poly %d n %s area %.1f uv %s" % (x, h[0].y, h[2], np.round(h[1][:], 2), p.area * 1e6, np.round(np.mean([uv[l].uv[:] for l in p.loop_indices], 0), 3))); y = h[0].y + 1e-5
