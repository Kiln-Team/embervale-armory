"""Blender (headless): a whole set in one picture: whole.py -- <set folder> <out.png> <glb> <glb> ... (rest pose, four views)."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME]
from kit_mesh import *  # noqa
a = sys.argv[sys.argv.index("--") + 1:]; S, out, names = os.path.abspath(a[0]), os.path.abspath(a[1]), a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("w")
for n in names:
    for o in new(os.path.join(S, "glb", n + "_rigged.glb")):
        if o.type != "MESH": o.hide_render = True
        elif o.name.startswith("Icosphere"): bpy.data.objects.remove(o, do_unlink=True)
        else:
            for m in list(o.modifiers): o.modifiers.remove(m)
            mat = bpy.data.materials.new(n); o.data.materials.clear(); o.data.materials.append(mat); T = os.path.join(S, "tex_src", n); T = T if os.path.isdir(T) else os.path.join(S, "tex_src", "cloak"); textured(mat, T, 2)
light(); b = out[:-4] + "_%d.png"
shoot([(b % 0, (0, -1, .06)), (b % 1, (.8, -1, .15)), (b % 2, (-1, -.1, .08)), (b % 3, (.3, 1, .18))], (0, .02, 1.0), 4.6, 1000); print("KIT whole done")
