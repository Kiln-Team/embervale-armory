"""blender -b <work>/forge_bake.blend --python finish_forge.py -- <work> <tex_src>: the game's mesh with its pictures ->
<work>/forge_game.blend (for shot.py and icon.py) and <work>/forge.glb (no tangents: make_mod.py makes them)."""
import bpy, sys, numpy as np
W, T = sys.argv[sys.argv.index("--") + 1:][:2]; sc = bpy.context.scene; o = sc.objects["low"]; [bpy.data.objects.remove(x) for x in list(sc.objects) if x != o]
me = o.data; o.name = me.name = "forge"; o.hide_render = False
for n in [a.name for a in me.attributes if a.name in ("loc", "wp", "rnd", "cell", "reach")]: me.attributes.remove(me.attributes[n])
m = me.materials[0]; t = m.node_tree; t.nodes.clear(); L = t.links; N = lambda k: t.nodes.new(k); b = N("ShaderNodeBsdfPrincipled"); L.new(b.outputs[0], N("ShaderNodeOutputMaterial").inputs[0])
def tex(f, data): n = N("ShaderNodeTexImage"); n.image = bpy.data.images.load(T + "/" + f); n.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; return n.outputs[0]
L.new(tex("base_color.png", False), b.inputs["Base Color"]); L.new(tex("metallic.png", True), b.inputs["Metallic"]); L.new(tex("roughness.png", True), b.inputs["Roughness"]); n = N("ShaderNodeNormalMap"); L.new(tex("normal.png", True), n.inputs["Color"]); L.new(n.outputs[0], b.inputs["Normal"])
g = np.load(T + "/emissive_linear.npy"); im = bpy.data.images.new("glow", g.shape[1], g.shape[0], float_buffer=True, is_data=True); im.pixels.foreach_set(np.dstack([g, np.ones(g.shape[:2], np.float32)]).ravel()); im.pack(); e = N("ShaderNodeTexImage"); e.image = im; L.new(e.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1
bpy.ops.wm.save_as_mainfile(filepath=W + "/forge_game.blend", compress=True)
bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.gltf(filepath=W + "/forge.glb", export_format="GLB", use_selection=True, export_normals=True, export_tangents=False, export_materials="PLACEHOLDER", export_animations=False, export_yup=True, export_apply=True)
print("FORGE GLB", len(me.vertices), "points", len(me.polygons), "faces")
