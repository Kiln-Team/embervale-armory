"""blender -b <work>/forge_game.blend --python icon.py -- <folder>: the forge's item picture, albedo_mip00.png (256) to 1x1, clear ground."""
import bpy, sys, os
import numpy as np
from mathutils import Vector
out = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); os.makedirs(out, exist_ok=True); sc = bpy.context.scene; o = sc.objects["forge"]; SHOWN = .62      # the game's menus show a picture about 1.65 times as bright as it is stored
sc.render.engine = "CYCLES"; sc.cycles.samples = 128; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; v = Vector((.52, -1, .36)).normalized(); cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
q = np.array([x.co for x in o.data.vertices]) @ np.array(cam.matrix_world.to_3x3()); lo, hi = q.min(0), q.max(0); cam.location = cam.matrix_world.to_3x3() @ Vector((lo + hi) / 2) + v * 20; cam.data.ortho_scale = max(hi[0] - lo[0], hi[1] - lo[1]) / .95
for rot, power, colour in (((.80, .1, -.55), 5.5, (1, .93, .82)), ((1.15, 0, 1.15), 2.2, (.75, .85, 1)), ((-.9, 0, 2.4), 3., (1, .8, .6))): l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = power; l.data.color = colour; l.rotation_euler = rot; sc.collection.objects.link(l)
f = bpy.data.objects.new("f", bpy.data.lights.new("f", "POINT")); f.data.energy = 14; f.data.color = (1, .42, .12); f.data.shadow_soft_size = .12; f.location = (-.34, .1, 1.02); sc.collection.objects.link(f)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; k = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); k.inputs[0].default_value = (.75, .82, 1, 1); k.inputs[1].default_value = 1.1
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.filepath = out + "/big.exr"; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(out + "/big.exr"); a = np.empty(1024 * 1024 * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(1024, 1024, 4); a[..., :3] = a[..., :3] / (1 + a[..., :3] * .22) * 1.12                    # premultiplied
def srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, 1) ** (1 / 2.4) - .055)
half = lambda x: (x[0::2, 0::2] + x[1::2, 0::2] + x[0::2, 1::2] + x[1::2, 1::2]) / 4
def write(x, path, k): n = len(x); al = x[..., 3:]; c = np.where(al > 1e-4, x[..., :3] / np.maximum(al, 1e-4), 0); d = np.dstack([srgb(np.clip(c * k, 0, 1)), np.clip(al, 0, 1)]).astype(np.float32); i = bpy.data.images.new("o", n, n, alpha=True); i.pixels.foreach_set(d.ravel()); i.filepath_raw = path; i.file_format = "PNG"; i.save()
a = half(half(a)); i = 0
while True:
    write(a, out + "/albedo_mip%02d.png" % i, SHOWN)
    if len(a) == 1: break
    a = half(a); i += 1
os.remove(out + "/big.exr"); print("ICON", i + 1, "levels")
