"""blender -b --factory-startup --python occ.py -- <glb> <keep.npy | all> <soft.npz | none> <old bake.npz> <out bake.npz>: how much light reaches each point (fine/mesh.py's three measures), baked again without the old leaves of fur"""
import bpy, sys, numpy as np, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from glb import Glb
glb, keep, soft, old, out = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); g = Glb(glb); P = g.a["POSITION"]; P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); uv = g.a["TEXCOORD_0"].copy(); uv[:, 1] = 1 - uv[:, 1]; N = g.a["NORMAL"]; N = np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1); T = g.T if keep == "all" else g.T[np.load(keep)]
B0 = np.load(old); SIZE = B0["occ"].shape[0]; mat = bpy.data.materials.new("bake"); mat.use_nodes = True
def mesh(P, F, U, N=None):
    me = bpy.data.meshes.new("m"); me.from_pydata(P.tolist(), [], F.tolist()); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", U[F.ravel()].astype(np.float32).ravel()); me.materials.append(mat); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.update()
    if N is not None and len(me.vertices) == len(N): me.normals_split_custom_set_from_vertices(N.tolist())
    o = bpy.data.objects.new("o", me); bpy.context.collection.objects.link(o); o.select_set(True); return o
bpy.ops.object.select_all(action="DESELECT"); o = mesh(P, T, uv, N); bpy.context.view_layer.objects.active = o
if soft != "none":
    z = np.load(soft)
    for i in range(int(z["count"])): p = z["P%d" % i]; a, b = p.shape[:2]; n = np.arange(a * b).reshape(a, b); mesh(p.reshape(-1, 3), np.stack([n[:-1, :-1], n[:-1, 1:], n[1:, 1:], n[1:, :-1]], -1).reshape(-1, 4), z["U%d" % i].reshape(-1, 2))
    bpy.ops.object.join()
S = bpy.context.scene; S.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; S.cycles.device = "GPU"
except Exception as e: print("on the processor:", e)
S.cycles.samples = 48; S.cycles.use_denoising = False; S.render.bake.margin = 4; S.render.bake.use_selected_to_active = False; nt = mat.node_tree; nt.nodes.clear(); ou = nt.nodes.new("ShaderNodeOutputMaterial"); im = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = im
em = nt.nodes.new("ShaderNodeEmission"); cm = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(cm.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0])
for i, (dist, ins) in enumerate(((.16, False), (.014, False), (.0045, True))): x = nt.nodes.new("ShaderNodeAmbientOcclusion"); x.samples = 16; x.inside = ins; x.inputs["Distance"].default_value = dist; nt.links.new(x.outputs["AO"], cm.inputs[i])
im.image = bpy.data.images.new("e", SIZE, SIZE, alpha=False, float_buffer=True); im.image.colorspace_settings.name = "Non-Color"; bpy.ops.object.bake(type="EMIT", use_clear=True, margin=4); p = np.empty(SIZE * SIZE * 4, np.float32); im.image.pixels.foreach_get(p); occ = p.reshape(SIZE, SIZE, 4)[..., :3]; m = occ.max(-1) > 0
o0 = B0["occ"].astype(np.float32); d = np.abs(occ - o0)[m]; print("OCC against the old one: median %s, lighter by more than .2: %.3f, darker: %.3f" % (np.median(d, 0).round(3), (occ - o0 > .2)[m][:, 0].mean(), (o0 - occ > .2)[m][:, 0].mean()))
new = np.where(m[..., None], np.maximum(occ, o0), o0); new[..., 2] = o0[..., 2]; np.savez(out, occ=new.astype(np.float16), nrm=B0["nrm"])
