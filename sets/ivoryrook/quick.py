"""blender --python quick.py -- <glb> <tex_src folder> <out.jpg> <size> <x,y,z,dist,dx,dy,dz> ...: near pictures of one piece, side by side"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
from kit3 import *  # noqa
import tempfile
A = sys.argv[sys.argv.index("--") + 1:]; glb, tex, out, size_ = A[:4]; glb, tex = os.path.join(ME, glb), os.path.join(ME, tex); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.world = bpy.data.worlds.new("w"); S.out = tex; N_ = new(glb); mat = bpy.data.materials.new("m"); textured(mat, tex, 2)
import kit3; kit3._light_up(mat)
for o in N_:
    if o.type == "ARMATURE": o.data.pose_position = "REST"
    if o.type == "MESH": (o.data.materials.clear(), o.data.materials.append(mat)) if (o.vertex_groups or ("sword" in glb or "shield" in glb)) else bpy.data.objects.remove(o)
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; light(); n = int(size_); F_ = []
for i, a in enumerate(A[4:]): v = [float(x) for x in a.split(",")]; f = os.path.join(ME, "work", "_q%d.png" % i); shoot([(f, v[4:])], v[:3], v[3], n); im = bpy.data.images.load(f); q = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(q); F_.append(q.reshape(n, n, 4)); os.remove(f)
G = np.concatenate(F_, 1); im = bpy.data.images.new("o", G.shape[1], n); im.pixels.foreach_set(G.ravel()); im.filepath_raw = out; im.file_format = "JPEG"; im.save()
