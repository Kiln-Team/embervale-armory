"""blender --background --factory-startup --python icons.py  -> icons/<key>/albedo_mip00.png .. 08 (256 down to 1)."""
import os, sys, subprocess
import bpy
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, "render.py")).read().split("for k in (\"axe_r\"")[0]   # its scene, materials and helpers
exec(compile(src, os.path.join(H, "render.py"), "exec"))
sc.render.film_transparent = True; sc.cycles.samples = 64; sc.render.image_settings.color_mode = "RGBA"
FINE = {"fenfang": "fenstalker_f/tex_src/knife", "kukri": "dunewalker_f/tex_src/kukri", "darner": "glasswing_f/tex_src/knife", "leaf": "silverhart_f/tex_src/knife", "fang": "viper_f/tex_src/fang", "jaw": "snapdec_f/tex_src/hatchet", "jawtrap": "springjaw_f/tex_src/trap"} if os.environ.get("FINE") else {}      # FINE=1: glb/<key>_f.glb (make_fine.py) with all its maps -> icons_f
if FINE:
    import numpy as np
    def full(key):
        T = os.path.join(G, "sets", FINE[key]); m = bpy.data.materials.new(key + "_f"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        def tex(f, c): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(T, f)); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; return t.outputs[0]
        nt.links.new(tex("base_color.png", 1), b.inputs["Base Color"]); nt.links.new(tex("metallic.png", 0), b.inputs["Metallic"]); nt.links.new(tex("roughness.png", 0), b.inputs["Roughness"]); n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("normal.png", 0), n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
        e = np.load(os.path.join(T, "emissive_linear.npy")); g = bpy.data.images.new("e", e.shape[1], e.shape[0], float_buffer=True); g.colorspace_settings.name = "Non-Color"; q = np.ones(e.shape[:2] + (4,), np.float32); q[..., :3] = e; g.pixels.foreach_set(q.ravel()); t = nt.nodes.new("ShaderNodeTexImage"); t.image = g; nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1; return m
    MAT.update({k: full(k) for k in FINE}); ONLY = ["pair_fenfang", "pair_kukri", "pair_darner", "pair_leaf", "pair_fang", "pair_jaw", "throw_jawtrap"]
R = lambda a: Matrix.Rotation(math.radians(a), 4, "X")
ONLY = (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) or (ONLY if FINE else [])        # -- <key ...>: only these
def icon(key, parts, centre, height):
    if ONLY and key not in ONLY: return
    for f, tex, m in parts:
        for ob in load(f"{H}/glb/{f}{'_f' if FINE else ''}.glb", tex): ob.matrix_world = Y @ m @ Y.inverted() @ ob.matrix_world
    d = os.path.join(H, "icons_f" if FINE else "icons", key); os.makedirs(d, exist_ok=True)
    shoot("icon_" + key, centre, (1, 0.12, 0.12), height, (512, 512)); clear()
    for i in range(9): subprocess.run(["magick", os.path.join(H, "work", "icon_" + key + ".png"), "-resize", "%dx%d" % (256 >> i, 256 >> i), "PNG32:" + os.path.join(d, "albedo_mip%02d.png" % i)], check=True)
T = Matrix.Translation; F = Matrix.Rotation(math.pi, 4, "Y")
icon("pair_axe", [("axe_r", "axe", T((0.05, 0, 0)) @ R(35) @ T((0, -.14, 0))), ("axe_l", "axe", T((-0.05, 0, 0)) @ F @ R(35) @ T((0, -.14, 0)))], (0, 0.02, 0), 0.72)
icon("pair_sickle", [("sickle_r", "sickle", T((0.05, 0, 0)) @ R(-8) @ T((0, -.10, -.05))), ("sickle_l", "sickle", T((-0.05, 0, 0)) @ F @ R(-8) @ T((0, -.10, -.05)))], (0, 0.02, 0), 0.86)
icon("throw_hatchet", [("hatchet", "hatchet", R(35))], (0, -0.04, 0), 0.52)
icon("throw_seed", [("seed", "seed", Matrix.Rotation(math.radians(70), 4, "Y"))], (0, 0.033, 0), 0.36)
icon("pair_kukri", [("kukri_r", "kukri", T((0.05, 0, 0)) @ R(35) @ T((0, -.12, 0))), ("kukri_l", "kukri", T((-0.05, 0, 0)) @ F @ R(35) @ T((0, -.12, 0)))], (0, 0.03, 0), 0.66)
icon("pair_fang", [("fang_r", "fang", T((0.05, 0, 0)) @ R(35) @ T((0, -.12, 0))), ("fang_l", "fang", T((-0.05, 0, 0)) @ F @ R(35) @ T((0, -.12, 0)))], (0, 0.03, 0), 0.66)
icon("pair_leaf", [("stagknife_r", "leaf", T((0.05, 0, 0)) @ R(35) @ T((0, -.12, 0))), ("stagknife_l", "leaf", T((-0.05, 0, 0)) @ F @ R(35) @ T((0, -.12, 0)))], (0, 0.03, 0), 0.66)
icon("pair_darner", [("darner_r", "darner", T((0.05, 0, 0)) @ R(35) @ T((0, -.12, 0))), ("darner_l", "darner", T((-0.05, 0, 0)) @ F @ R(35) @ T((0, -.12, 0)))], (0, 0.03, 0), 0.68)
icon("pair_jaw", [("snaphatchet_r", "jaw", T((0.05, 0, 0)) @ R(35) @ T((0, -.14, 0))), ("snaphatchet_l", "jaw", T((-0.05, 0, 0)) @ F @ R(35) @ T((0, -.14, 0)))], (0, 0.02, 0), 0.70)
icon("throw_jawtrap", [("jawtrap", "jawtrap", Matrix.Rotation(math.radians(-55), 4, "Z"))], (0, 0, 0), 0.40)

icon("pair_fenfang", [("fenfang_r", "fenfang", T((0.05, 0, 0)) @ R(35) @ T((0, -.12, 0))), ("fenfang_l", "fenfang", T((-0.05, 0, 0)) @ F @ R(35) @ T((0, -.12, 0)))], (0, 0.03, 0), 0.62)
