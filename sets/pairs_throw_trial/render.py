"""blender --background --factory-startup --python render.py    -> work/<name>.png (single models, each pair in the hands,
the hatchet's flight). The hand places are the player skeleton's default pose, joints 94 (HandR) and 64 (HandL)."""
import bpy, json, math, os
import numpy as np
from mathutils import Matrix, Quaternion, Vector
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.dirname(os.path.dirname(H))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
try: sc.render.engine = "CYCLES"
except TypeError: pass
sc.cycles.samples = 24; sc.cycles.use_denoising = False
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.75, 0.77, 0.8, 1); bg.inputs[1].default_value = 0.8
for d, e in (((1, -1, 2), 2.5), ((-2, -1, 1), 1.2)):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; o = bpy.data.objects.new("s", l); sc.collection.objects.link(o)
    o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
S = Matrix.Diagonal((-1, 1, 1, 1))                                    # the game's space is the file's, x mirrored
Y = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))    # glTF -> Blender
SEED = G + "/sets/meshy_text/R4_strangler_seed/tex1/01a2a4ba-dd01-74ca-a612-b7e8a69ed7ff_tex0_base_color.png"
TEX = {"jaw": (G + "/sets/springjaw/tex_src/hatchet/base_color.png", G + "/sets/springjaw/tex_src/hatchet/emissive.png"), "jawtrap": (G + "/sets/springjaw/tex_src/trap/base_color.png", G + "/sets/springjaw/tex_src/trap/emissive.png"), "darner": (G + "/sets/glasswing/tex_src/knife/base_color.png", G + "/sets/glasswing/tex_src/knife/emissive.png"), "leaf": (G + "/sets/silverhart/tex_src/knife/base_color.png", G + "/sets/silverhart/tex_src/knife/emissive.png"), "fang": (G + "/sets/viper/tex_src/fang/base_color.png", G + "/sets/viper/tex_src/fang/emissive.png"), "kukri": (G + "/sets/dunewalker/tex_src/kukri/base_color.png", G + "/sets/dunewalker/tex_src/kukri/emissive.png"), "axe": (G + "/sets/axe_trial/tex_src/base_color.png", G + "/sets/axe_trial/tex_src/emissive.png"),
       "sickle": (G + "/sets/weapons_trial/tex_src/sickle/base_color.png", G + "/sets/weapons_trial/tex_src/sickle/emissive.png"),
       "hatchet": (G + "/sets/weapons_trial/tex_src/hatchet/base_color.png", G + "/sets/weapons_trial/tex_src/hatchet/emissive.png"),
       "seed": (SEED, H + "/tex_src/seed/emissive.png")}
def mat(key):
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.5; b.inputs["Metallic"].default_value = 0.2
    for p, s in zip(TEX[key], ("Base Color", "Emission Color")):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p); nt.links.new(t.outputs[0], b.inputs[s])
    b.inputs["Emission Strength"].default_value = 1.6
    return m
MAT = {k: mat(k) for k in TEX}
def load(path, key=None):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == "MESH"]
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        if key: o.data.materials.clear(); o.data.materials.append(MAT[key])
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o)
        elif o.name.startswith("Icosphere"): bpy.data.objects.remove(o); ms.remove(o)
    return ms
def shoot(name, centre, direction, height, res=(700, 900), up=(0, 1, 0)):
    d = (Y.to_3x3() @ Vector(direction)).normalized(); u = Y.to_3x3() @ Vector(up); r = u.cross(d).normalized(); u = d.cross(r)
    cam.matrix_world = Matrix.Translation(Y @ Vector(centre) + d * 5) @ Matrix((r, u, d)).transposed().to_4x4()
    cam.data.ortho_scale = height * max(1, res[0] / res[1]); sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(H, "work", name + ".png"); bpy.ops.render.render(write_still=True)
def clear():
    for o in [o for o in bpy.data.objects if o.type == "MESH"]: bpy.data.objects.remove(o)
for k in ("axe_r", "axe_l", "sickle_r", "sickle_l", "hatchet", "seed"):
    load(f"{H}/glb/{k}.glb", k.split("_")[0]); shoot(k + "_x", (0, 0.1 if "_" in k else 0, 0.05), (1, 0, 0), 0.75 if "_" in k else 0.6)
    shoot(k + "_q", (0, 0.1 if "_" in k else 0, 0.05), (0.7, 0.3, 0.7), 0.75 if "_" in k else 0.6); clear()
# in the hands
o = json.load(open(G + "/export_2026-12-23_armor/models/armor_w_ear_tank_01_hands.hierarchy.json")); P = o["defaultPoseJoints"]; par = o["jointParentIndices"]
def joint(i):
    j = P[i]; q = j["orientation"]; p = j["position"]
    m = Matrix.Translation((p["x"], p["y"], p["z"])) @ Quaternion((q["w"], q["x"], q["y"], q["z"])).to_matrix().to_4x4()
    return m if par[i] == 65535 else joint(par[i]) @ m
for k in ("axe", "sickle"):
    for part in ("head", "chest", "hands", "legs", "feet"): load(f"{G}/flameguard/armour/game_{part}.glb")
    for hand, j in (("r", 94), ("l", 64)):
        for ob in load(f"{H}/glb/{k}_{hand}.glb", k): ob.matrix_world = Y @ S @ joint(j) @ S @ Y.inverted() @ ob.matrix_world
    shoot(k + "_hands_front", (0, 0.95, 0), (0, 0, 1), 2.0, (900, 900)); shoot(k + "_hands_q", (0, 0.95, 0.2), (0.8, 0.35, 0.7), 2.0, (900, 900))
    shoot(k + "_hands_side", (0, 0.95, 0.2), (1, 0, 0), 2.0, (900, 900)); shoot(k + "_hands_top", (0, 1, 0.2), (0, 1, 0), 1.6, (900, 900), (0, 0, 1)); clear()
# the hatchet in flight along +z: Rot_y(spin) * Rot_z(90) in game space, from the effect's own shader
for i in range(6):
    m = Matrix.Translation((0, 0, i * 0.7)) @ Matrix.Rotation(i * math.pi / 3, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z")
    for ob in load(f"{H}/glb/hatchet.glb", "hatchet"): ob.matrix_world = Y @ S @ m @ S @ Y.inverted() @ ob.matrix_world
shoot("hatchet_flight_top", (0, 0, 1.75), (0, 1, 0), 1.0, (1500, 330), (1, 0, 0)); shoot("hatchet_flight_q", (0, 0, 1.75), (1, 0.7, 0), 1.0, (1500, 330))
