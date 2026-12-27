"""Blender (headless): the Fen Stalker's hood: a deep pointed linen hood with a seam of glow dust, a crest of horn scales, a veil over mouth and
nose, a folded cowl. The eyes stay free. -> glb/hood_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from fen_shape import *  # noqa
HERE = ME; OUT = os.path.join(HERE, "tex_src", "hood"); K.use(ROPE=H_BRASS, IRON=H_BRASS, STRAND=H_BRASS, WHEAT=H_BRASS)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_head.glb")); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
for o in game:
    if o.type == "MESH": bpy.data.objects.remove(o, do_unlink=True)
ZC = 1.755
kk, ph = np.linspace(0, 1, 27), np.linspace(-2.62, 2.62, 57)


def hood(k, p, off=0.0):
    """k 0 = the front edge, 1 = the back; p = the angle round, 0 = the crown, + to the wearer's left"""
    k, p = np.broadcast_arrays(np.asarray(k, float), np.asarray(p, float)); p = p * (1 + (np.pi / 2.62 - 1) * np.clip((k - .15) / .45, 0, 1) * (np.abs(p) > 1.2) * np.clip((np.abs(p) - 1.2) / 1.42, 0, 1)); up = np.clip(np.cos(p), 0, 1); e = np.sqrt(np.clip(1 - np.clip((k - .38) / .62, 0, 1) ** 2.2, 0, 1)); rx = (.128 + .006 * np.sin(np.pi * k)) * (.012 + .988 * e) + off * np.clip(e * 4, 0, 1); rz = np.where(np.cos(p) > 0, (.140 + .016 * up ** 3) * (.12 + .88 * e), .140 * (.58 + .42 * e)) + off
    y = -.150 - .040 * up ** 2 + .022 * (1 - up) + .320 * k + off * k; fold = .0050 * np.sin(p * 6 + 5 * k) * np.sin(np.pi * np.clip(k * 1.2, 0, 1)) + .0040 * np.sin(p * 11 - 9 * k) * k
    z = ZC + (rz + fold) * np.cos(p) - .035 * k ** 2 * (np.cos(p) > 0) * np.cos(p) + .020 * np.exp(-(p / .30) ** 2) * (1 - k) ** 2; drop = np.clip(-np.cos(p), 0, 1)
    return np.stack([(rx + fold * np.clip(e * 3, 0, 1)) * np.sin(p), y, z - .020 * drop], -1)


P = hood(kk[:, None], ph[None]); C0 = np.array([0, .01, ZC]); n = P - C0; n /= np.linalg.norm(n, axis=-1, keepdims=True); uv = np.stack(np.broadcast_arrays(.02 + .96 * (ph[None] / 5.24 + .5), .98 - .96 * kk[:, None]), -1); slab(P, .005, HOOD, "hood", uv, n, back=None)
F_ = hood(np.zeros(57), ph); tube(F_, .0058, HOOD, "hem", 7, 3); tube(hood(np.full(57, .075), ph, .0012), .0026, H_GLOW, "glow", 5, 3); q = np.linspace(.10, .92, 24); tube(hood(q, 0 * q, .002), .0024, H_GLOW, "glow", 5, 3)
# ---- the cowl: folds of cloth from the jaw down over the shoulders' root
th, r = np.linspace(-np.pi, np.pi, 73), np.linspace(0, 1, 22)[:, None]
R = np.interp(r, [0, .22, .5, .8, 1], [.104, .124, .134, .168, .206]); z = np.interp(r, [0, .22, .5, .8, 1], [1.668, 1.640, 1.585, 1.525, 1.492]) + .014 * np.cos(th[None]) * -r - .016 * np.exp(-(th[None] / .5) ** 2) * r
f = .010 * np.sin(r * 17 + .9 * np.cos(th[None]) + .5 * np.sin(2 * th[None])) + .004 * np.sin(7 * th[None] + 6 * r) * r; P = np.stack(np.broadcast_arrays((R + f) * np.sin(th[None]) * (1 + .16 * r), .030 - (R + f) * np.cos(th[None]) * (.98 - .12 * r), z), -1)
n = np.broadcast_to(np.stack([np.sin(th), -np.cos(th), .4 + 0 * th], -1)[None], P.shape); slab(P, .005, COWL, "cowl", None, n); tube(P[-1] + [0, 0, .004], .0026, H_GLOW, "glow", 5, 3)
# ---- the veil: from under the eyes, over the nose, into the cowl
s, r = np.linspace(-1.72, 1.72, 41), np.linspace(0, 1, 17)[:, None]; zt = 1.722 + .010 * np.cos(s) ** 2 + .016 * np.exp(-(s / .20) ** 2) - .006 * np.abs(s); z = zt[None] * (1 - r) + 1.622 * r
rx, ry = .092 - .004 * r, .112 - .010 * r; nose = .024 * np.exp(-(s[None] / .24) ** 2) * np.exp(-((r - .18) / .30) ** 2) + .010 * np.exp(-(s[None] / .45) ** 2) * np.exp(-((r - .78) / .2) ** 2); f = .0030 * np.sin(r * 21 + 2.5 * np.cos(s[None])) * np.clip(np.abs(s[None]), .15, 1)
P = np.stack(np.broadcast_arrays((rx + f) * np.sin(s[None]), -.004 - (ry + nose + f) * np.cos(s[None]), z), -1); n = np.broadcast_to(np.stack([np.sin(s), -np.cos(s), 0 * s], -1)[None], P.shape); slab(P, .0035, VEIL, "veil", None, n); tube(P[0], .0034, VEIL, "hem", 6, 4)
# ---- a crest of horn scales from the brow over the crown
def scale(p, n, down, ln, wd, lift):
    n, down = np.array(n, float), np.array(down, float); n /= np.linalg.norm(n); down -= n * down.dot(n); down /= np.linalg.norm(down); side = np.cross(n, down); r, s = np.linspace(0, 1, 6), np.linspace(-1, 1, 7)
    w = wd * np.sqrt(np.clip(1 - ((r - .30) / .74) ** 2, 0, 1)) + .0012; G = np.stack([p + down * ln * a + side * b_ * w[i] + n * (.0025 + lift * a + .34 * wd * (1 - b_ ** 2) * (1 - .4 * a)) for i, a in enumerate(r) for b_ in s]).reshape(6, 7, 3); slab(G, .0024, H_SCALE, "scale", None, np.broadcast_to(n, G.shape))
for i, k in enumerate(np.linspace(.60, -.01, 8)):
    for a in ((0,) if i % 2 else (-.17, .17)):
        p, q_ = hood(k, a, .001), hood(k + .03, a, .001); t_ = q_ - p; m = np.cross(np.cross(t_, [0, 0, 1.0]), t_); scale(p, m, t_, .066 - .002 * i, .024 - .0004 * i, .009)
for sd in (1, -1):                                                                          # a brass clasp on each side holds the veil
    p = hood(.10, sd * 1.78, .004); turned([(.015, 0), (.015, .004), (.010, .008), (0, .010)], "brass", H_BRASS, Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector((sd, -.25, 0))).to_matrix().to_4x4(), 6)
o = build("hood")
def w(c):
    u = float(sm(c.z, 1.56, 1.665)); low = float(sm(c.z, 1.55, 1.48)); return {k_: v for k_, v in {"j017": u, "j016": (1 - u) * (1 - low), "j015": (1 - u) * low}.items() if v > 0}
weigh(o, arm, w); mat = bpy.data.materials.new("game_material_0"); o.data.materials.clear(); o.data.materials.append(mat); tb, _ = textured(mat, OUT, 2); own = np.zeros((N, N), bool)
shade(o, mat, OUT, own, tb=tb, strength=.55, dist=.05); export(os.path.join(HERE, "glb", "hood_rigged.glb"), [o], arm); print("KIT hood", len(o.data.vertices), "points", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles")
light(); X = os.path.join(HERE, "work", "hood_%s.png"); skin_ = bpy.data.meshes.new("h"); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=16, radius=1); b.to_mesh(skin_); h_ = bpy.data.objects.new("h", skin_); bpy.context.collection.objects.link(h_); h_.scale = (.078, .100, .118); h_.location = (0, 0, 1.745); plain(h_, (.42, .26, .18))
shoot([(X % "front", (0, -1, .05)), (X % "tq", (.85, -1, .22)), (X % "side", (-1, -.05, .05)), (X % "back", (.35, 1, .35))], (0, 0, 1.70), 1.75); print("KIT done")
