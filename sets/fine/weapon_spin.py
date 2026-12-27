"""blender -b --factory-startup -t 3 --python fine/weapon_spin.py -- <out folder> <frames> <key ...>: finished weapons turning on a clear background, <out>/<key>/0001.png .. (600 x 960, EEVEE), for the film's weapon part.
With -- <list.json> <out folder>: one still of every weapon in the list that beta/weapon_sheets.py writes"""
import json, math, os, sys
import bpy
from mathutils import Euler, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.dirname(HERE); J = json.load(open(os.path.join(HERE, "icons.json"))); A = sys.argv[sys.argv.index("--") + 1:]; LIST = {w[0]: w for w in json.load(open(A[0]))} if A[0].endswith(".json") else None; OUT, N, KEYS = (A[1], 1, list(LIST)) if LIST else (A[0], int(A[1]), A[2:])
S = open(os.path.join(HERE, "weapon_icon.py"), encoding="utf8").read(); exec(S[S.index("def dress(M):"):S.index("def shine(sc):")].replace("os.path.join(T, f)", "found(f)"), globals())      # the weapon in its full materials, as in the bag pictures
import numpy as np
def found(f):
    """the first weapons have no maps of metal and gloss of their own: half metal, half gloss"""
    q = os.path.join(T, f)
    if os.path.exists(q): return q
    n = os.path.join(SETS, d, "tex", piece, "normal_mip00.png")
    if f == "normal.png" and os.path.exists(n): return n
    q = os.path.join(bpy.app.tempdir, f); im = bpy.data.images.new("flat", 4, 4); im.colorspace_settings.name = "Non-Color"; v = (.5, .5, 1) if f == "normal.png" else (.35,) * 3 if f == "metallic.png" else (.5,) * 3; im.pixels = [*v, 1] * 16; im.filepath_raw = q; im.file_format = "PNG"; im.save(); return q
for k in KEYS:
    if os.path.exists("%s/%s/%04d.png" % (OUT, k, N)): print("SPIN", k, "is there"); continue
    d, piece = LIST[k][1:3] if LIST else J[k][:2]; T = os.path.join(SETS, d, "tex_src", piece); glb = next(f for f in (os.path.join(SETS, d, "glb", piece + x) for x in ("_rigged.glb", ".glb")) if os.path.exists(f)); shield = piece == "shield"
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); sc = bpy.context.scene; M = dress([o for o in sc.objects if o.type == "MESH"]); dep = bpy.context.evaluated_depsgraph_get()
    pts = np.concatenate([np.array([o.matrix_world @ v.co for v in o.evaluated_get(dep).to_mesh().vertices]) for o in M]); c = (pts.min(0) + pts.max(0)) / 2; p = pts - c; high = np.ptp(p[:, 2]); wide = 2 * np.hypot(p[:, 0], p[:, 1]).max()
    piv = bpy.data.objects.new("piv", None); piv.location = c; sc.collection.objects.link(piv); bpy.context.view_layer.update()
    for o in M: w = o.matrix_world.copy(); r = o; (r.parent, r.matrix_parent_inverse) = (piv, piv.matrix_world.inverted()); r.matrix_world = w
    tilt = 0 if shield else 14
    for i in range(N):
        a = (20 if shield else 25) if N == 1 else (-50 + 100 * i / (N - 1)) if shield else (-35 + 150 * i / (N - 1)); piv.rotation_euler = (Euler((math.radians(-tilt), 0, 0)).to_matrix() @ Euler((0, 0, math.radians(a))).to_matrix()).to_euler(); piv.keyframe_insert("rotation_euler", frame=i + 1)
    cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; tall = high * math.cos(math.radians(tilt)) + wide * math.sin(math.radians(tilt)); cd.ortho_scale = max(tall, (wide * .9 + high * math.sin(math.radians(tilt))) * 1.6) / .92; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam)
    cam.location = Vector(c) + Vector((6, 0, 0)); cam.rotation_euler = (math.radians(90), 0, math.radians(90)); sc.camera = cam
    for rot, e, col in (((50, 0, 120), 3.6, (1, .93, .82)), ((75, 0, 30), 1.0, (.7, .8, 1)), ((110, 0, -70), 4.0, (1, .62, .34))):
        l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = col; l.angle = .1; o = bpy.data.objects.new("l", l); o.rotation_euler = [math.radians(x) for x in rot]; sc.collection.objects.link(o)
    w = bpy.data.worlds.new("w"); w.use_nodes = True; sc.world = w; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); g = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(g.outputs["Generated"], s.inputs[0]); nt.links.new(s.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = .3, (.05, .05, .06, 1); e[1].position, e[1].color = .85, (.35, .38, .45, 1); x = e.new(.6); x.color = (.9, .85, .78, 1)
    for en in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try: sc.render.engine = en; break
        except TypeError: pass
    sc.eevee.taa_render_samples = 24; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = 600, 960; sc.render.fps = 60; sc.frame_start, sc.frame_end = 1, N
    f = sc.render.image_settings; f.file_format, f.color_mode, f.compression = "PNG", "RGBA", 20; sc.view_settings.view_transform = "Standard"; sc.render.filepath = "%s/%s/" % (OUT, k); bpy.ops.render.render(animation=True); print("SPIN", k, flush=True)
