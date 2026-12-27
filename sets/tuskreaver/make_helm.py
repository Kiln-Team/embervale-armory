"""Blender (headless): the Tuskreaver's helm: a cap of boar hide with a mane of bristles from the brow down the back, a copper brow band, cheek
plates, and a jaw guard with two great corrupted tusks. The eyes stay free. -> glb/helm_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from tusk_shape import *  # noqa
from tusk_kit import *  # noqa
HERE = ME; OUT = os.path.join(HERE, "tex_src", "helm"); K.use(ROPE=H_STRAP, IRON=H_RIM, STRAND=H_BRISTLE, WHEAT=H_RIM)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_head.glb")); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
for o in game:
    if o.type == "MESH": bpy.data.objects.remove(o, do_unlink=True)
ZC, TOP = 1.762, .140


def head(a, z, off=0.0, keel=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.clip((z - ZC) / TOP, 0, 1); s = np.sqrt(np.clip(1 - q ** 2.3, 0, 1)); d = np.clip((ZC - z) / .19, 0, 1.3); front = np.cos(a) > 0
    rx = (.116 - .014 * d) * s; ry = np.where(front, .142 - .026 * d, .146 - .024 * d) * s; m = keel * np.exp(-(a / .42) ** 2)
    return np.stack([(rx + off) * np.sin(a), -(ry + off + m) * np.cos(a) - .002, z + off * np.sqrt(1 - s ** 2 + 1e-9)], -1)
def nrm(P): n = P - np.array([0, 0, ZC - .02]); return n / np.linalg.norm(n, axis=-1, keepdims=True)


# ---- the cap of hide: over the skull, down to the nape and the ears
aa, kk = np.linspace(-np.pi, np.pi, 65), np.linspace(0, 1, 26)[:, None]; low = 1.792 - (1.792 - 1.640) * sm(np.abs(aa), 1.05, 1.75)
z = (ZC + TOP) - (ZC + TOP - low[None]) * kk ** 1.35; z = np.minimum(z, ZC + TOP * .9995); P = head(aa[None], z, .010 + .003 * np.sin(aa * 9) * kk); slab(P, .006, H_HIDE, "cap", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(aa[None] / 2), .98 - .96 * kk), -1), nrm(P))
for i in range(120):                                                                        # a ragged hem of bristles behind and at the sides
    a = 1.98 + (2 * np.pi - 3.96) * (i + .5 * rng.random()) / 120; l_ = 1.792 - .152 * float(sm(np.array(abs(math.remainder(a, 2 * math.pi))), 1.05, 1.75)); p = head(np.array(a), np.array(l_ + .006 + .030 * (i % 3)), .015); tuft(p, (.25 * math.sin(a), -.25 * math.cos(a), -1), nrm(p), .070, .0062, H_BRISTLE, 700 + i, .25, .20)
# ---- the mane: five rows of long bristles from the brow over the crown to the nape
al = np.linspace(.62, np.pi + .42, 46)
for i, t in enumerate(al):
    c = np.array([0, -.150 * math.cos(t) - .002, ZC + (TOP + .012) * math.sin(t) if math.sin(t) > 0 else ZC + .16 * math.sin(t)]); n = np.array([0, -math.cos(t), math.sin(t)]); back = np.array([0, math.sin(t), math.cos(t)])
    for j, x in enumerate((-.018, -.009, 0, .009, .018)): tuft(c + [x, 0, 0] - n * abs(x) * .3, n * 1.0 + back * .75 + np.array([x * 14, 0, 0]), back, (.085 + .030 * math.sin((t - .62) * 1.1)) * (1 - 9 * abs(x)), .0068, H_BRISTLE, 900 + i * 5 + j, .16, -.12)
# ---- the copper brow band with a ridge over the nose, studs, and cheek plates
t = np.linspace(-1.95, 1.95, 49); r = np.linspace(0, 1, 7)[:, None]; z = 1.832 - .040 * r + .010 * np.cos(t[None] * 1.6) - .022 * np.exp(-(t[None] / .20) ** 2) * r; P = head(t[None], z, .017 + .004 * np.sin(np.pi * r), .010); slab(P, .005, H_COPPER, "plate", np.stack(np.broadcast_arrays(.5 + .48 * t[None] / 1.95, .97 - .9 * r), -1), nrm(P)); tube(hoop(P), .0040, H_RIM, "rim", 6, 8)
for a in np.linspace(-1.7, 1.7, 9):
    p = head(np.array(a), np.array(1.818), .0195, .010); turned([(.0080, 0), (.0070, .0045), (0, .0070)], "rim", H_RIM, Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector(nrm(p))).to_matrix().to_4x4(), 10)
for sd in (1, -1):
    u = np.linspace(0, 1, 12); r = np.linspace(0, 1, 10)[:, None]; a = .98 + .86 * u[None] - .20 * np.sin(np.pi * r) * (1 - u[None]); z = 1.796 - (.150 - .030 * u[None]) * r; P = head(sd * a, z, .016 + .006 * np.sin(np.pi * r)); slab(P, .005, H_COPPER, "plate", np.stack(np.broadcast_arrays(.1 + .4 * u[None], .97 - .94 * r), -1), nrm(P)); tube(hoop(P), .0036, H_RIM, "rim", 6, 8)
    for q_ in (.12, .88): p = head(np.array(sd * 1.62), np.array(1.796 - .125 * q_), .0178); turned([(.0075, 0), (.0065, .004), (0, .0062)], "rim", H_RIM, Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector(nrm(p))).to_matrix().to_4x4(), 10)
# ---- the jaw guard: a boar's snout of leather and copper from under the nose to the chin
t = np.linspace(-1.22, 1.22, 37); r = np.linspace(0, 1, 11)[:, None]; z = 1.722 - .118 * r + .016 * (np.abs(t[None]) / 1.22) ** 2 + .010 * np.exp(-(t[None] / .35) ** 2) * (1 - r); P = head(t[None], z, .016 + .010 * np.sin(np.pi * r), .024 * (1 - .35 * r)); slab(P, .006, H_STRAP, "jaw", np.stack(np.broadcast_arrays(.15 + .7 * (t[None] / 2.44 + .5), .97 - .94 * r), -1), nrm(P)); tube(hoop(P), .0044, H_RIM, "rim", 6, 8)
r = np.linspace(0, 1, 5)[:, None]; z = 1.640 - .040 * r; P = head(t[None] * 1.02, z + .012 * (np.abs(t[None]) / 1.22) ** 2, .029 + .004 * np.sin(np.pi * r), .020); slab(P, .005, H_COPPER, "plate", np.stack(np.broadcast_arrays(.5 + .4 * t[None], .6 - .5 * r), -1), nrm(P)); tube(hoop(P), .0036, H_RIM, "rim", 6, 8)
for i in range(3):
    for sd in (1, -1): a = np.linspace(.10, .34, 7) + .02 * i; Q = head(sd * a, 1.700 - .017 * i + .004 * np.linspace(0, 1, 7), .0295, .022); tube(Q, .0026 * np.sin(np.linspace(.3, 2.9, 7)) + .0006, H_DARK, "slit", 6, 8)
for sd in (1, -1):                                                                          # the tusks: from the corners of the jaw, out and up past the cheeks
    k = np.linspace(0, 1, 26); p0 = head(np.array(sd * .74), np.array(1.640), .024, .010); H = p0 + np.stack([sd * (.078 * np.sin(k * 2.0) - .016 * k ** 2), -(.070 * np.sin(k * 2.3)), -.020 * np.sin(k * 3.1) + .190 * k ** 1.7], -1); tusk(H, .0205, H_TUSK, H_RIM, 16)
    p0 = head(np.array(sd * 1.12), np.array(1.648), .024); k = np.linspace(0, 1, 16); H = p0 + np.stack([sd * .046 * np.sin(k * 2.0), -.022 * np.sin(k * 2.2), .088 * k ** 1.6], -1); tusk(H, .0125, H_TUSK, H_RIM, 12)
# ---- the neck: a flap of hide behind, a strap in front
t = np.linspace(-np.pi, np.pi, 57); r = np.linspace(0, 1, 9)[:, None]; R = .098 + .040 * r ** 1.4; P = np.stack(np.broadcast_arrays(R * np.sin(t[None]) * 1.04, .022 - R * np.cos(t[None]), 1.650 - .115 * r + 0 * t[None]), -1); n = np.broadcast_to(np.stack([np.sin(t), -np.cos(t), .2 + 0 * t], -1), P.shape); slab(P, .005, H_HIDE, "neck", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(t[None] / 2), .75 - .5 * r), -1), n)
o = build("helm")
def w(c): u = float(sm(c.z, 1.56, 1.665)); low = float(sm(c.z, 1.55, 1.48)); return {k_: v for k_, v in {"j017": u, "j016": (1 - u) * (1 - low), "j015": (1 - u) * low}.items() if v > 0}
weigh(o, arm, w); mat = bpy.data.materials.new("game_material_0"); o.data.materials.clear(); o.data.materials.append(mat); tb, _ = textured(mat, OUT, 2)
shade(o, mat, OUT, np.zeros((N, N), bool), tb=tb, strength=.55, dist=.05); export(os.path.join(HERE, "glb", "helm_rigged.glb"), [o], arm); print("KIT helm", len(o.data.vertices), "points", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles")
light(); X = os.path.join(HERE, "work", "helm_%s.png"); me = bpy.data.meshes.new("h"); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=16, radius=1); b.to_mesh(me); h_ = bpy.data.objects.new("h", me); bpy.context.collection.objects.link(h_); h_.scale = (.078, .100, .118); h_.location = (0, 0, 1.745); plain(h_, (.42, .26, .18))
shoot([(X % "front", (0, -1, .05)), (X % "tq", (.85, -1, .22)), (X % "side", (-1, -.05, .05)), (X % "back", (.35, 1, .35))], (0, 0, 1.74), 1.75); print("KIT done")
