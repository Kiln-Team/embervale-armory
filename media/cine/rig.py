"""rig.py (in Blender): the hero in her armour and the creature, posed by the clips of clips.py. All in Blender's axes (glTF's x, -z, y)."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import bpy, glob, os, math
import numpy as np
from mathutils import Matrix, Vector
A = (gear_paths.DUMPS + "/"); S = gear_paths.ROOT + "/sets/"; CL = (gear_paths.WORK + "/beta/cine/clips/")
G = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); GI = np.linalg.inv(G)
PRINC = lambda m: next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")


def img(p, colour): i = bpy.data.images.load(p, check_existing=True); i.colorspace_settings.name = "sRGB" if colour else "Non-Color"; return i


def armour(T, glow=1.0, alpha=True):
    """the mod's own maps on a material: base colour, normal, metal, roughness, glow"""
    m = bpy.data.materials.new(os.path.basename(T)); m.use_nodes = True; nt = m.node_tree; b = PRINC(m); t = {}
    for f in ("base_color", "normal", "metallic", "roughness", "emissive"):
        p = os.path.join(T, f + ".png")
        if os.path.exists(p): t[f] = nt.nodes.new("ShaderNodeTexImage"); t[f].image = img(p, f in ("base_color", "emissive"))
    nt.links.new(t["base_color"].outputs[0], b.inputs["Base Color"]); nt.links.new(t["metallic"].outputs[0], b.inputs["Metallic"]); nt.links.new(t["roughness"].outputs[0], b.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t["normal"].outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    if "emissive" in t and glow: nt.links.new(t["emissive"].outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    if alpha: nt.links.new(t["base_color"].outputs[1], b.inputs["Alpha"])
    return m


def game_material(prefix, n):
    """a game creature's maps: the normal's blue channel is rebuilt; the material map holds roughness in green"""
    f = lambda k: (glob.glob("%s.material%d.*%s*.png" % (prefix, n, k)) or [None])[0]
    m = bpy.data.materials.new("game%d" % n); m.use_nodes = True; nt = m.node_tree; b = PRINC(m); N, L = nt.nodes.new, nt.links.new
    a = N("ShaderNodeTexImage"); a.image = img(f("albedo_map"), True); L(a.outputs[0], b.inputs["Base Color"])
    if os.path.basename(f("albedo_map")).find("fur") >= 0: r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .06; r.inputs[2].default_value = .42; L(a.outputs[1], r.inputs[0]); L(r.outputs[0], b.inputs["Alpha"])       # hair cards: the game cuts them by the map's alpha
    t = N("ShaderNodeTexImage"); t.image = img(f("normal_map"), False); s = N("ShaderNodeSeparateColor"); L(t.outputs[0], s.inputs[0]); c = N("ShaderNodeCombineColor"); c.inputs[2].default_value = 1; L(s.outputs[0], c.inputs[0]); L(s.outputs[1], c.inputs[1]); q = N("ShaderNodeNormalMap"); L(c.outputs[0], q.inputs["Color"]); L(q.outputs[0], b.inputs["Normal"])
    t = N("ShaderNodeTexImage"); t.image = img(f("material_map"), False); s = N("ShaderNodeSeparateColor"); L(t.outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs["Roughness"])
    return m


def bring(path):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in old]
    for o in [o for o in new if o.name.startswith("Ico")]: bpy.data.objects.remove(o); new.remove(o)
    return [o for o in new if o.type == "MESH"], next((o for o in new if o.type == "ARMATURE"), None)


def num(name): return int(name[1:4])


class Rig:
    def __init__(self, arm):
        self.arm = arm; arm.animation_data_clear(); self.rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}; self.up = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}; self.order = []
        def walk(b): self.order.append(b.name); [walk(c) for c in b.children]
        [walk(b) for b in arm.data.bones if not b.parent]
        for p in arm.pose.bones: p.rotation_mode = "QUATERNION"

    def bind(self, B): self.B = {n: np.linalg.inv(G @ B[num(n)] @ GI) if n[1:4].isdigit() else np.eye(4) for n in self.order}       # rest, world

    def basis(self, W):
        """W: joints' world matrices (glTF space) -> each bone's own matrix_basis"""
        P = {}; out = {}
        for n in self.order:
            T = G @ W[num(n)] @ GI @ self.B[n] if n[1:4].isdigit() else np.eye(4); P[n] = T @ self.rest[n]; u = self.up[n]
            loc = np.linalg.inv(self.rest[u]) @ self.rest[n] if u else self.rest[n]; par = np.linalg.inv(P[u]) @ P[n] if u else P[n]; out[n] = Matrix(np.linalg.inv(loc) @ par)
        return out

    def key(self, frames):
        """frames: [(scene frame, W)]"""
        keep = {}
        for f, W in frames:
            for n, M in self.basis(W).items(): l, q, s = M.decompose(); keep.setdefault(n, []).append((f, l, q))
        act = bpy.data.actions.new(self.arm.name); self.arm.animation_data_create(); self.arm.animation_data.action = act
        slot = act.slots.new("OBJECT", self.arm.name); self.arm.animation_data.action_slot = slot; bag = act.layers.new("l").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
        for n, K in keep.items():
            last = None; Q = []
            for _, _, q in K:
                if last and q.dot(last) < 0: q = -q
                last = q; Q.append(q)
            for path, get, c in (("location", lambda i, k: K[i][1][k], 3), ("rotation_quaternion", lambda i, k: Q[i][k], 4)):
                for k in range(c):
                    fc = bag.fcurves.new('pose.bones["%s"].%s' % (n, path), index=k); fc.keyframe_points.add(len(K)); fc.keyframe_points.foreach_set("co", [v for i in range(len(K)) for v in (K[i][0], get(i, k))])
                    for p in fc.keyframe_points: p.interpolation = "LINEAR"
                    fc.update()


def hold(o, W):
    """a held thing (its own space is the socket's) at a joint: matrices for Blender"""
    return Matrix(G @ W @ GI)


def clip(name): z = np.load(CL + name + ".npz"); return z


SETS = {       # piece: folder; held: (name, folder, glb, joint)
    "glacierheart": ({"chest": "glacierheart_n_f", "feet": "glacierheart_f", "hands": "glacierheart_f", "legs": "glacierheart_f", "helm": "glacierheart"}, (("mace", "icemace_n", "mace_rigged", 94), ("shield", "icewall_n", "shield", 64)), "glacierheart/cloak", "glacierheart_n_f"),
    "eclipse": ({"chest": "eclipse_r_f", "feet": "eclipse_f", "hands": "eclipse_f", "legs": "eclipse_f", "helm": "eclipse_m"}, (("sword", "fourmin_f", "sword_rigged", 94), ("wand", "eclipse_f", "wand_rigged", 64)), "eclipse/cloak", "eclipse_f"),
    "moonjelly": ({"chest": "moonjelly_r_f", **{p: "moonjelly_f" for p in ("feet", "hands", "legs", "helm")}}, (("staff", "moonjelly_f", "staff_rigged", 94),), "moonjelly/cloak", "moonjelly_f")}


def hero(who="glacierheart", glow=.7, held_glow=1.0):
    """a set's newest finished pieces on one skeleton -> rig, meshes, {held thing: (object, joint)}"""
    parts, arms, _, _ = SETS[who]; keep = None; out = []
    for p, d in parts.items():
        ms, arm = bring(S + d + "/glb/%s_rigged.glb" % p); mat = armour(S + d.replace("_r_f", "_f") + "/tex_src/" + p, glow)      # the _r_f chests (mended ribs) wear the _f maps
        mat.name = who + "_" + p
        for o in ms:
            o.name = who + "_" + p; o["part"] = p
            for i in range(len(o.data.materials)): o.data.materials[i] = mat
            out.append(o)
            if keep and arm:
                o.parent = keep
                for m in o.modifiers:
                    if m.type == "ARMATURE": m.object = keep
        if keep and arm: bpy.data.objects.remove(arm)
        elif arm: keep = arm
    rig = Rig(keep); rig.bind(clip("h_idle")["B"]); held = {}
    for k, d, f, j in arms:
        ms, arm = bring(S + d + "/glb/%s.glb" % f); o = ms[0]
        W = o.matrix_world.copy(); o.modifiers.clear(); o.parent = None; o.data.transform(W); o.matrix_world = Matrix(); o.name = who + "_" + k; m = armour(S + d + "/tex_src/" + k, held_glow); m.name = who + "_" + k
        for i in range(len(o.data.materials)): o.data.materials[i] = m
        if arm: bpy.data.objects.remove(arm)
        held[k] = (o, j)
    return rig, out, held


def vukah():
    ms, arm = bring(A + "models/game_skeleton_vukah.glb"); pre = A + "model_survey/textures/char_enemy_vukah_elite_01"; mats = {}
    for o in ms:
        print("VUKAH", o.name, len(o.data.vertices), [m.name for m in o.data.materials], [tuple(round(x, 2) for x in c) for c in (o.bound_box[0], o.bound_box[6])])
        for i, m in enumerate(o.data.materials):
            k = int(m.name.split("game_material_")[1].split(".")[0].split("_")[0]) + 1
            if not glob.glob(pre + ".material%d.*" % k): print("no maps", k); continue
            mats[k] = mats.get(k) or game_material(pre, k); o.data.materials[i] = mats[k]
    rig = Rig(arm); rig.bind(clip("v_idle")["B"]); return rig, ms
