"""blender -b --factory-startup --python lapis_g/look_g.py -- <out stem> <set folder> [px] [views]: the right hand near: back, outer side, palm, thumb's side, a fist from the back and from the front, the whole glove"""
import bpy, os, sys, math
import numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; stem, d = os.path.abspath(A[0]), A[1]; PX = int(A[2]) if len(A) > 2 else 700; only = A[3].split(",") if len(A) > 3 else None
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(d + "/glb/hands_rigged.glb")); T = os.path.join(d, "tex_src", "hands")
mat = bpy.data.materials.new("m"); mat.use_nodes = True; nt = mat.node_tree; bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); TS = int(os.environ.get("TS", 0))
def tex(f, c):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(os.path.join(T, f))); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"
    if TS: t.image.scale(TS, TS * t.image.size[1] // t.image.size[0])
    return t.outputs["Color"]
bc = tex("base_color.png", 1); nt.links.new(bc, bs.inputs["Base Color"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("normal.png", 0), nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"]); nt.links.new(tex("metallic.png", 0), bs.inputs["Metallic"]); nt.links.new(tex("roughness.png", 0), bs.inputs["Roughness"])
e = np.load(os.path.join(T, "emissive_linear.npy")); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); t = nt.nodes.new("ShaderNodeTexImage"); t.image = g; nt.links.new(t.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1
second = bpy.data.materials.new("s"); second.use_nodes = True; next(x for x in second.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.08, .06, .045, 1)
clay = os.environ.get("CLAY")
if clay: [nt.links.remove(l) for l in list(nt.links) if l.to_node == bs and l.to_socket.name in ("Base Color", "Metallic", "Emission Color") or (l.to_node == bs and l.to_socket.name == "Normal" and clay == "2")]; bs.inputs["Base Color"].default_value = (.45, .42, .40, 1); bs.inputs["Metallic"].default_value = 0; bs.inputs["Emission Strength"].default_value = 0
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    if o.name.startswith("Ico"): o.hide_render = True; continue
    for i, m in enumerate(o.data.materials): o.data.materials[i] = second if m and m.name.startswith("game_material_1") else mat
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); W = Vector((-.521, .077, 1.044)); UP = (Vector((-.351, .116, 1.235)) - W).normalized(); o = Vector((-1, .15, .10)); OUT = (o - UP * o.dot(UP)).normalized(); SIDE = UP.cross(OUT)      # SIDE points to the little finger or the thumb, see below
sh = {b.name.split("_")[0]: b.name for b in arm.data.bones}; hd = {k: arm.matrix_world @ arm.data.bones[n].head_local for k, n in sh.items()}; kids = {}
for b in arm.data.bones:
    if b.parent: kids.setdefault(b.parent.name.split("_")[0], []).append(b.name.split("_")[0])
C = []
for k in kids["j074"]:
    c = [k]
    while kids.get(c[-1]): c.append(kids[c[-1]][0])
    if len(c) >= 3: C.append(c)
s = lambda c: np.mean([(hd[x] - W).dot(SIDE) for x in c[-2:]]); C.sort(key=s); thumb = C[-1] if abs(hd[C[-1][-1]].z - hd[C[1][-1]].z) > .03 else C[0]; THS = 1 if thumb is C[-1] else -1; print("LOOK chains", C, "thumb", thumb, "side", THS)
def fist(on):
    for p in arm.pose.bones: p.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    if not on: return
    for c in C:
        J = c[-3:]
        for i, b in enumerate(J):
            p = arm.pose.bones[sh[b]]; h = arm.matrix_world @ p.head; th = c is thumb; ax = SIDE if not th else (OUT * .55 + SIDE * -THS * .1 + UP * -.6).normalized(); a = [(-62, -84, -58), (-12, -38, -42)][th][i]
            if th: ax = (hd[c[-1]] - hd[c[-2]]).cross(-SIDE * THS - OUT * .75).normalized(); a = (12, 30, 34)[i]
            else: a = a if (Matrix.Rotation(math.radians(a), 3, ax) @ (hd[c[-1]] - hd[c[-2]])).dot(OUT) < 0 else -a
            M = Matrix.Translation(h) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Translation(-h); p.matrix = arm.matrix_world.inverted() @ M @ arm.matrix_world @ p.matrix; bpy.context.view_layer.update()
sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; wn = w.node_tree; bg = next(x for x in wn.nodes if x.type == "BACKGROUND"); a1, a2, a3 = wn.nodes.new("ShaderNodeTexCoord"), wn.nodes.new("ShaderNodeSeparateXYZ"), wn.nodes.new("ShaderNodeValToRGB"); wn.links.new(a1.outputs["Generated"], a2.inputs[0]); wn.links.new(a2.outputs[2], a3.inputs[0]); wn.links.new(a3.outputs[0], bg.inputs[0]); a3.color_ramp.elements[0].color, a3.color_ramp.elements[1].color = (.12, .13, .10, 1), (.95, 1, 1.1, 1); a3.color_ramp.elements[0].position, a3.color_ramp.elements[1].position = .35, .75; bg.inputs[1].default_value = .7
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3; sun.data.angle = .05; sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = False; sc.render.resolution_x = sc.render.resolution_y = PX; sc.view_settings.view_transform = "Standard"
pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]; sc.cycles.device = "GPU"
except Exception: pass
T_ = SIDE * THS; hand = W - UP * .085; V = {"back": (OUT + UP * .05, hand, .27, 0), "outer": (-T_ * .85 + OUT * .55, hand, .27, 0), "palm": (-OUT, hand, .27, 0), "thumb": (T_ * .8 + OUT * .6, hand, .27, 0), "fist": (OUT + UP * .25 , W - UP * .045, .23, 1), "fist2": (OUT * .5 - UP * .8 - T_ * .3, W - UP * .05, .23, 1), "fist3": (OUT * .55 + T_ * .9 , W - UP * .045, .23, 1), "whole": (OUT * 1 + T_ * .35 + UP * .15, W + UP * .02, .50, 0)}; was = None
for k, (v, at, size, f) in V.items():
    if only and k not in only: continue
    if f != was: fist(f); was = f
    v = v.normalized(); z = v; y = (UP - v * UP.dot(v)).normalized(); x = y.cross(z); R = Matrix((x, y, z)).transposed(); cam.matrix_world = Matrix.Translation(at + v * 2) @ R.to_4x4(); cam.data.ortho_scale = size; L = (z * .75 + y * .55 - x * .75).normalized(); sun.matrix_world = L.to_track_quat("Z", "Y").to_matrix().to_4x4(); sc.render.filepath = "%s_%s.png" % (stem, k); bpy.ops.render.render(write_still=True)
