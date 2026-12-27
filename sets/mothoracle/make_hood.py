"""Blender (headless): the Oracle's hood: a deep linen hood with a peak, a brass circlet with a lantern stone, two feathered antennae that sweep
back, small folded wings at the temples, a veil below the eyes. -> glb/hood_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from moth_shape import *  # noqa
from moth_kit import *  # noqa
HERE = ME; OUT = os.path.join(HERE, "tex_src", "hood"); K.use(ROPE=H_FEATH, IRON=H_BRASS, STRAND=H_FLUFF, WHEAT=H_BRASS)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_head.glb")); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
for o in game:
    if o.type == "MESH": bpy.data.objects.remove(o, do_unlink=True)
ZC, TOP = 1.762, .148


def head(a, z, off=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.clip((z - ZC) / TOP, 0, 1); s = np.sqrt(np.clip(1 - q ** 2.2, 0, 1)); d = np.clip((ZC - z) / .19, 0, 1.3); front = np.cos(a) > 0
    rx = (.120 - .024 * d * (1 - .5 * d)) * s; ry = np.where(front, .140 - .022 * d, .150 - .030 * d * (1 - .4 * d)) * s
    return np.stack([(rx + off) * np.sin(a), -(ry + off) * np.cos(a) - .002, z + off * np.sqrt(1 - s ** 2 + 1e-9)], -1)
def nrm(P): n = P - np.array([0, 0, ZC - .02]); return n / np.linalg.norm(n, axis=-1, keepdims=True)


# ---- the hood: rows from the crown down; its front edge leaves the face open and stands forward to a soft peak
aa = np.linspace(-np.pi, np.pi, 81); kk = np.linspace(0, 1, 34)[:, None]; face_ = np.exp(-(np.abs(aa) / .80) ** 4)[None]; low = 1.835 * face_ + 1.590 * (1 - face_); z = (ZC + TOP) - (ZC + TOP - low) * kk ** 1.25; z = np.minimum(z, ZC + TOP * .9995)
P = head(aa[None], z, .012); n = nrm(P); fold = np.sin(aa[None] * 5 + 4 * kk) * .0045 * kk + np.sin(aa[None] * 11 - 3 * kk) * .0016 * kk; P = P + n * fold[..., None]; peak = np.exp(-(aa[None] / .85) ** 2) * kk ** 3; P[..., 1] -= .034 * peak; P[..., 2] += .004 * peak
tail = np.exp(-((np.pi - np.abs(aa[None])) / .55) ** 2) * np.exp(-((kk - .55) / .22) ** 2); P[..., 1] += .042 * tail; P[..., 2] -= .020 * tail                                   # the hood falls into a soft bag behind
P[0] = P[0].mean(0) + [0, 0, .001]; slab(P, .006, H_CLOTH, "hood", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(aa[None] / 2), .985 - .97 * kk), -1), n); tube(P[-1], .0055, H_BRASS, "rim", 7, 9)
# ---- the circlet, lying on the hood, with a lantern stone and small folded wings
t = np.linspace(-np.pi, np.pi, 81); zc = lambda x: 1.850 + .012 * np.cos(x) - .010 * np.exp(-(x / .16) ** 2); C = head(t, zc(t), .0165 + .0045 * np.exp(-(t / 1.0) ** 2)); C[:, 1] -= .030 * np.exp(-(t / .85) ** 2) * .55
for dz, r_ in ((0, .0058), (.012, .0034)): tube(C + [0, 0, dz], r_, H_BRASS, "rim", 8, 9)
c = C[40] + np.array([0, -.004, .004]); a = np.linspace(0, 2 * np.pi, 29); drop = np.stack([.021 * np.sin(a) * (1 - .28 * np.cos(a)), 0 * a, .029 * np.cos(a)], -1); tube(c + drop, .0044, H_BRASS, "rim", 8, 9)
bb = np.linspace(0, np.pi / 2, 9); G = np.stack([c + np.stack([drop[:, 0] * .94 * np.sin(b_), -.016 * np.cos(b_) + 0 * a, drop[:, 2] * .94 * np.sin(b_)], -1) for b_ in bb]); face(G, np.stack([np.stack([np.array(put(H_GLOW, .5 + .45 * math.sin(b_) * math.sin(x), .5 + .45 * math.sin(b_) * math.cos(x))) for x in a]) for b_ in bb]), np.broadcast_to(np.array([0, -1.0, 0]), G.shape), "lamp")
for sd in (1, -1):
    for i, (el, ln, w0) in enumerate(((-.55, .125, .036), (.10, .150, .042))):                    # wings at the temples, swept back
        q = np.linspace(0, 1, 18); p0 = head(np.array(sd * .74), np.array(1.848), .026); D = np.array([sd * .50, .86, el]); D /= np.linalg.norm(D); Nw = np.array([sd * .86, -.50, .10]); Nw -= D * D.dot(Nw); Nw /= np.linalg.norm(Nw); S = np.cross(D, Nw); Cw = p0 + D * (ln * q)[:, None] + Nw * (.018 * np.sin(q * 2.6) + .006 * (1 - i))[:, None]; wing_leaf(Cw, S * leaf_w(q, w0, .22, .60)[:, None], np.broadcast_to(Nw, Cw.shape), H_WING, cup=.25, wave=.003, thick=.003, rib=H_BRASS)
    q = np.linspace(0, 1, 40); p0 = head(np.array(sd * .30), np.array(1.862), .020) + np.array([0, -.016, 0]); H = p0 + np.stack([sd * (.150 * np.sin(q * 1.35) + .012 * q), -.045 * np.sin(q * 2.6) + .165 * q ** 2.1, .165 * np.sin(q * 1.75)], -1); antenna(H, (sd * .55, .84, 0), .040, H_FEATH, 34, .0046); turned([(0, -.004), (.0085, 0), (.0070, .008), (0, .012)], "rim", H_BRASS, Matrix.Translation(Vector(p0)), 10)
# ---- the veil: from the bridge of the nose down, in soft pleats, a row of small brass drops
t = np.linspace(-1.22, 1.22, 49); r = np.linspace(0, 1, 16)[:, None]; z = 1.744 + .012 * np.exp(-(t[None] / .30) ** 2) * (1 - r) - .150 * r - .030 * r * np.exp(-(t[None] / .5) ** 2); P = head(t[None], np.maximum(z, 1.60), .006 + .008 * r - .016 * (np.abs(t[None]) / 1.22) ** 3); P[..., 2] = z; n = nrm(P); P = P + n * ((.0035 * np.sin(t[None] * 13)) * r + .016 * r * np.exp(-(t[None] / .7) ** 2))[..., None]; slab(P, .0035, H_VEIL, "veil", np.stack(np.broadcast_arrays(.5 + .47 * t[None] / 1.22, .985 - .97 * r), -1), n); tube(P[0], .0030, H_BRASS, "rim", 6, 9)
for i in range(4, 45, 5): turned([(0, 0), (.0035, -.004), (.0042, -.011), (0, -.018)], "rim", H_BRASS, Matrix.Translation(Vector(P[-1, i])), 8)
# ---- the neck: linen, and a last row of fluff
t = np.linspace(-np.pi, np.pi, 57); r = np.linspace(0, 1, 9)[:, None]; R = .100 + .042 * r ** 1.4; P = np.stack(np.broadcast_arrays(R * np.sin(t[None]) * 1.05, .022 - R * np.cos(t[None]), 1.640 - .105 * r + 0 * t[None]), -1); n = np.broadcast_to(np.stack([np.sin(t), -np.cos(t), .2 + 0 * t], -1), P.shape); slab(P, .005, H_CLOTH, "neck", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(t[None] / 2), .75 - .5 * r), -1), n)
for i in range(64): x = -np.pi + 2 * np.pi * (i + .5 * rng.random()) / 64; nn = np.array([math.sin(x), -math.cos(x), 0]); tuft(np.array([0, .022, 1.560]) + nn * .132 * np.array([1.05, 1, 1]), nn * .7 + np.array([0, 0, -1.0]), nn, .055, .0080, H_FLUFF, 900 + i, .3, .3)
o = build("hood")
def w(c): u = float(sm(c.z, 1.56, 1.665)); low_ = float(sm(c.z, 1.55, 1.48)); return {k_: v for k_, v in {"j017": u, "j016": (1 - u) * (1 - low_), "j015": (1 - u) * low_}.items() if v > 0}
weigh(o, arm, w); mat = bpy.data.materials.new("game_material_0"); o.data.materials.clear(); o.data.materials.append(mat); tb, _ = textured(mat, OUT, 2)
shade(o, mat, OUT, np.zeros((N, N), bool), tb=tb, strength=.55, dist=.05); export(os.path.join(HERE, "glb", "hood_rigged.glb"), [o], arm); print("KIT hood", len(o.data.vertices), "points", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles")
light(); X = os.path.join(HERE, "work", "hood_%s.png"); me = bpy.data.meshes.new("h"); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=16, radius=1); b.to_mesh(me); h_ = bpy.data.objects.new("h", me); bpy.context.collection.objects.link(h_); h_.scale = (.078, .100, .118); h_.location = (0, 0, 1.745); plain(h_, (.42, .26, .18))
shoot([(X % "front", (0, -1, .05)), (X % "tq", (.85, -1, .22)), (X % "side", (-1, -.05, .05)), (X % "back", (.35, 1, .35))], (0, 0, 1.78), 2.1); print("KIT done")
