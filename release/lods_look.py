"""python lods_look.py <pack> <prop> <albedo picture> <out.png>: every level at the size where it takes over (below), beside the full model at that size (above), both enlarged to one height."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); BL = gear_paths.BLENDER
if "--" in sys.argv:
    import bpy; W, tex = sys.argv[sys.argv.index("--") + 1:]; S = bpy.context.scene; S.render.engine = "BLENDER_WORKBENCH"; S.display.shading.light = "STUDIO"; S.display.shading.color_type = "TEXTURE"; S.display.render_aa = "8"
    S.render.film_transparent = False; S.view_settings.view_transform = "Standard"; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    P = np.load(W + "/p.npy"); U = np.load(W + "/u.npy"); info = json.load(open(W + "/i.json")); lo, hi = P.min(0), P.max(0); mid = (lo + hi) / 2; size = float((hi - lo).max()) * 1.04
    mat = bpy.data.materials.new("m"); mat.use_nodes = True; n = mat.node_tree.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(tex); mat.node_tree.nodes.active = n
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = size; c = bpy.data.objects.new("c", cam); S.collection.objects.link(c); S.camera = c; c.location = (mid[0], -mid[2] - 5, mid[1]); c.rotation_euler = (1.5708, 0, 0); obs = []
    for L in range(info["levels"]):
        T = np.load(W + "/t%d.npy" % L); me = bpy.data.meshes.new("m%d" % L); me.from_pydata([(x, -z, y) for x, y, z in P.tolist()], [], T.tolist()); uv = me.uv_layers.new(); uv.data.foreach_set("uv", np.stack([U[T.ravel(), 0], 1 - U[T.ravel(), 1]], 1).ravel())
        me.materials.append(mat); o = bpy.data.objects.new("o%d" % L, me); S.collection.objects.link(o); [setattr(f, "use_smooth", True) for f in me.polygons]; obs.append(o)
    for L in range(1, info["levels"]):
        for full in (0, 1):
            for k, o in enumerate(obs): o.hide_render = k != (0 if full else L)
            S.render.resolution_x = S.render.resolution_y = max(8, round(size / info["pixels"][L])) if info["pixels"][L] >= .002 else 900; S.render.filepath = W + "/r%d_%d.png" % (L, full); bpy.ops.render.render(write_still=True)
    sys.exit()
import tempfile, lods; from PIL import Image, ImageDraw
pack, prop, tex, out = sys.argv[1:]; W = tempfile.mkdtemp(dir=gear_paths.WORK); t, b, _, blob, meshes, table, sc, of, sec = lods.read(pack, prop); o, c = table[0]; g = [k for k in range(c) if not lods.num(meshes[o + k], "clothMeshIndex")][0]
p, a = lods.points(blob, sec, meshes[o + g], sc, of); np.save(W + "/p.npy", p); np.save(W + "/u.npy", a[:, 3:]); tri = []
for L, (o, c) in enumerate(table): m = meshes[o + g]; i = np.frombuffer(blob, "<u2", lods.num(m, "indexCount"), sec["indexData"][0] + 2 * lods.num(m, "indexOffset")).reshape(-1, 3); np.save(W + "/t%d.npy" % L, i); tri.append(len(i))
px = [float(x) for x in re.findall(r"pixelSize = ([\d.e-]+)", t)]; json.dump({"levels": len(table), "pixels": px}, open(W + "/i.json", "w"))
subprocess.run([BL, "-b", "--factory-startup", "--python", os.path.abspath(__file__), "--", W, os.path.abspath(tex)], check=True, stdout=subprocess.DEVNULL); H = 420; sheet = Image.new("RGB", (H * (len(table) - 1), H * 2)); d = ImageDraw.Draw(sheet); diff = []
for L in range(1, len(table)):
    A, B = (Image.open(W + "/r%d_%d.png" % (L, f)).convert("RGB") for f in (1, 0)); diff.append(round(float(np.abs(np.asarray(A, float) - np.asarray(B, float)).mean()), 2))
    for y, im in ((0, A), (H, B)): sheet.paste(im.resize((H, H), Image.NEAREST if im.width < H else Image.LANCZOS), ((L - 1) * H, y))
    d.text(((L - 1) * H + 6, 6), "full %d, at %g m per pixel (%d px)" % (tri[0], px[L], A.width), fill=(255, 255, 0)); d.text(((L - 1) * H + 6, H + 6), "level %d: %d" % (L, tri[L]), fill=(255, 255, 0))
sheet.save(out); print("mean difference of 255 per level:", diff); import shutil; shutil.rmtree(W)
