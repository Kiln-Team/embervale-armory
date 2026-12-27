"""The swinging charms of a finished weapon stay as they are, point by point: only their places in the picture move. join(mine, old glb, {new kind: old place}, folder, piece)"""
from shields import *  # noqa
import graft_places as gp


def join(folder, piece, old, src, turn=()):
    OUT = os.path.join(SETS, folder, "shape"); mine = build("extra"); have = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(SETS, old)); o = next(x for x in set(bpy.data.objects) - have if x.type == "MESH" and not x.name.startswith("Ico")); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; b = bmesh.new(); b.from_mesh(o.data); l = b.loops.layers.uv.active
    bmesh.ops.delete(b, geom=[f for f in b.faces if np.mean([x[l].uv.y for x in f.loops]) > gp.H], context="FACES")
    for f in b.faces:
        u, v = np.mean([x[l].uv[:] for x in f.loops], 0); nm = min(src, key=lambda q: max(src[q][0] - u, 0, u - src[q][2]) + max(src[q][1] - v, 0, v - src[q][3])); r0, r1 = src[nm], KIND[nm]
        if nm in turn: f.normal_flip()
        for x in f.loops: x[l].uv = [r1[i] + (r1[i + 2] - r1[i]) * min(max((x[l].uv[i] - r0[i]) / (r0[i + 2] - r0[i]), .01), .99) for i in (0, 1)]
    b.to_mesh(o.data)
    if turn: o.data.normals_split_custom_set([(0, 0, 0)] * len(o.data.loops))
    n = len(b.faces); b.free(); o.data.uv_layers[0].name = "UVMap"; mat = bpy.data.materials.new("game_material_0"); [(x.data.materials.clear(), x.data.materials.append(mat)) for x in (o, mine)]
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); mine.select_set(True); bpy.context.view_layer.objects.active = mine; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); mine.name = piece
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "glb", piece + ".glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True); Q = np.array([v.co[:] for v in mine.data.vertices]); print("FORGE", piece, sum(len(x.vertices) - 2 for x in mine.data.polygons), "triangles, charms", n, Q.min(0).round(4), Q.max(0).round(4))
