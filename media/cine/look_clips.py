"""blender -b --factory-startup --python look_clips.py -- <glacierheart|eclipse|moonjelly|vukah> <out.png> <clip>[:turn] ...: contact sheet, one row a clip, eight frames"""
import bpy, sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as R, numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
if a[0] != "vukah": rg, ms, held = R.hero(a[0] if a[0] in R.SETS else "glacierheart")
else: rg, ms = R.vukah(); held = {}
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .55, .6, 1)
s = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.data.energy = 3; s.rotation_euler = (.7, .3, .4); sc.collection.objects.link(s)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 50
bpy.ops.mesh.primitive_plane_add(size=60); sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; sc.render.resolution_x = 300; sc.render.resolution_y = 260; n = 8; tiles = []; big = a[0] == "vukah"
for spec in a[2:]:
    name, *t = spec.split(":"); span = [int(v) for v in t[1].split("-")] if len(t) > 1 else None; turn = float(t[0]) if t else 60; z = R.clip(name); W = z["W"]; RM = z["R"]; F = len(W)
    for i in range(n):
        f = span[0] + (span[1] - span[0]) * i // (n - 1) if span else int(i * (F - 1) / (n - 1)) if W.shape[0] < 400 else i * 5; M = RM[f] @ W[f]
        for b, m in rg.basis(M).items(): rg.arm.pose.bones[b].matrix_basis = m
        for o, j in held.values(): o.matrix_world = R.hold(None, M[j])
        at = Vector((RM[f][0, 3], -RM[f][2, 3], 1.4 if big else .95)); d = 6.6 if big else 4.0; v = Vector((math.sin(math.radians(turn)), -math.cos(math.radians(turn)), .12)); c.location = at + v * d; c.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
        p = "%s.%s.%d.png" % (a[1], name, i); sc.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); px = np.empty(300 * 260 * 4, np.float32); im.pixels.foreach_get(px); tiles.append(px.reshape(260, 300, 4)); bpy.data.images.remove(im); os.remove(p)
rows = [np.concatenate(tiles[i:i + n], 1) for i in range(0, len(tiles), n)]; X = np.concatenate(rows[::-1], 0); im = bpy.data.images.new("x", X.shape[1], X.shape[0]); im.pixels.foreach_set(X.ravel()); im.filepath_raw = a[1]; im.file_format = "PNG"; im.save()
