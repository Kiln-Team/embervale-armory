"""Blender (headless): the Amberback weapons: make_weapons.py -- shield|hammer. In Blender: the grip at the origin, z up along the weapon, the
striking side towards -y; the shield's face looks along +x with its hand behind it. -> glb/<weapon>.glb, work/<weapon>_*.png"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from amber_shape import *  # noqa
which = sys.argv[-1]; HERE = ME; OUT = os.path.join(HERE, "tex_src", which); K.use(ROPE=W_GRIP, IRON=W_RIM, STRAND=W_RIM, WHEAT=W_RIM)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new("w")
hoop = lambda G: np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]])


def stone(c, f, size, up, tall=1.25, deep=.8):
    f = Vector(f).normalized(); e1 = Vector(up).cross(f).normalized(); e2 = f.cross(e1); aa, bb = np.linspace(0, 2 * np.pi, 33), np.linspace(0, np.pi / 2, 12)
    pt = lambda a, b, s=1.0: np.array(Vector(c) + (e1 * math.cos(a) + e2 * math.sin(a) * tall) * (size * s * math.sin(b) * (1 + .03 * math.sin(3 * a + 2 * b))) + f * (size * deep * math.cos(b)))
    grid(np.stack([np.stack([pt(a, b) for a in aa]) for b in bb]), np.stack([np.stack([np.array(put(W_AMBER, .5 + .46 * math.sin(b) * math.cos(a), .5 + .46 * math.sin(b) * math.sin(a))) for a in aa]) for b in bb]), "amber")
    return np.stack([pt(a, np.pi / 2, 1.08) for a in aa]), pt


def horn(H, r0, n=14, pw=.62, flat=.78):
    H = np.asarray(H); k = np.linspace(0, 1, len(H)); T = np.gradient(H, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; e1 = np.cross(T, [1, 0, 0]); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(T, e1); q = np.linspace(0, 2 * np.pi, n)
    R = (r0 * (1 - k) ** pw + .0010) * (1 + .05 * np.sin(k * 34) * (1 - k)); G = np.stack([H[i] + (e1[i] * np.cos(q)[:, None] + flat * e2[i] * np.sin(q)[:, None]) * R[i] for i in range(len(H))])
    grid(G, np.stack([np.stack([np.array(put(W_HORN, .03 + .94 * j / (n - 1), .98 - .96 * x)) for j in range(n)]) for x in k]), "horn")


def lathe(prof, r, seg=20, m=Matrix(), part="turned"): turned(prof, part, r, m, seg)


if which == "shield":
    CY, CZ, HW, TOPZ, LOW = .165, -.10, .335, .47, -.62                                     # middle, half width, top and tip over the middle
    half = lambda t: HW * np.where(t < .30, .80 + .20 * np.sin(np.clip(t / .30, 0, 1) * np.pi / 2), np.sqrt(np.clip(1 - ((t - .30) / .72) ** 2.5, 0, 1)))      # t 0 at the top, 1 at the tip
    def pt(y, z, off=0.0): return np.stack(np.broadcast_arrays(.150 - .95 * (np.asarray(y) ** 2) - .13 * np.asarray(z) ** 2 + off, CY + y, CZ + z), -1)
    nrm = lambda P: (lambda n: n / np.linalg.norm(n, axis=-1, keepdims=True))(np.stack([np.ones(P.shape[:2]), 1.9 * (P[..., 1] - CY), .26 * (P[..., 2] - CZ)], -1))
    t = np.linspace(0, 1, 34); z = TOPZ + (LOW - TOPZ) * t
    # the wooden board behind
    s = np.linspace(-1, 1, 27); Y = (half(t) * .97)[:, None] * s; P = pt(Y, z[:, None] - .03 * (1 - s ** 2) * (1 - t[:, None]) * -1, -.012); slab(P, .014, W_WOOD, "board", None, nrm(P))
    for sd in (1, -1):                                                                      # the two wing cases
        q = np.linspace(0, 1, 19); gap = .006 + .085 * np.clip((t - .62) / .38, 0, 1) ** 1.7; w = np.maximum(half(t), gap + .004); Y = sd * (gap[:, None] + (w - gap)[:, None] * q)
        P = pt(Y, z[:, None] + .035 * np.sin(np.pi * q) * (1 - t[:, None]) ** 3, 0.0) + np.stack([.030 * np.sin(np.pi * np.clip(q * .92 + .06, 0, 1)) ** .7 * np.sin(np.pi * np.clip(t * .9 + .07, 0, 1))[:, None] ** .6, 0 * Y, 0 * Y], -1)
        uv = np.stack(np.broadcast_arrays(.02 + .96 * q[None], .98 - .96 * t[:, None]), -1); slab(P, .008, W_SHELL, "plate", uv, nrm(P)); tube(hoop(P)[::1], .0075, W_RIM, "rim", 7, 7)
    # the breast shield: a broad plate over the top, with the horns
    q = np.linspace(-1, 1, 31); tt = np.linspace(0, 1, 9); Y = (HW * (.84 + .13 * tt))[:, None] * q; P = pt(Y, TOPZ + .035 * (1 - q ** 2) - (.150 * (1 - .45 * q ** 2)) * tt[:, None], .030 + .020 * np.sin(np.pi * tt * .9 + .2)[:, None] * (1 - .5 * q ** 2)); slab(P, .008, W_LAME, "plate", None, nrm(P)); tube(hoop(P), .0080, W_RIM, "rim", 7, 7)
    for i in (-3, -2, -1, 1, 2, 3):
        p = pt(np.array(i * .085), np.array(TOPZ - .012 + .03 * (1 - (i * .27) ** 2)), .052); lathe([(.0105, 0), (.0090, .0055), (0, .0085)], W_RIM, 12, Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector((1, i * .1, .05))).to_matrix().to_4x4())
    for sd in (1, -1):
        k = np.linspace(0, 1, 22); b0 = pt(np.array(sd * .135), np.array(TOPZ + .005), .030); H = b0 + np.stack([.030 * np.sin(k * 2), sd * (.105 * np.sin(k * 2.3) - .035 * k ** 2), .210 * k ** .95], -1); horn(H, .026)
        j = np.linspace(0, 1, 8)[:, None]; horn(H[12] + j * np.array([.004, -sd * .042, .022]) + j ** 2 * np.array([0, 0, .014]), .012, 9)
        a = np.linspace(0, 2 * np.pi, 21); tube(b0 + np.stack([.027 * np.sin(a), .029 * np.cos(a), .022 + .012 * np.cos(a) * sd], -1), .0055, W_RIM, "rim", 6, 8)
    c = pt(np.array(0.0), np.array(.105), .012); ring, _ = stone(c, (1, 0, 0), .070, (0, 0, 1), 1.3, .85); tube(ring, .0115, W_RIM, "rim", 9, 6)               # the amber heart in six claws
    for a in np.linspace(0, 2 * np.pi, 7)[:-1] + .52:
        g = np.linspace(0, 1, 10); r_ = .092 - .040 * g; F_ = np.stack([c[0] + .012 + .050 * np.sin(g * 1.6), c[1] + r_ * np.cos(a), c[2] + 1.3 * r_ * np.sin(a)], -1); horn(F_, .0125, 9, .5)
    # the back: one bar for the hand on two iron feet
    lathe([(.0115, -.062), (.0140, -.050), (.0128, 0), (.0140, .050), (.0115, .062)], W_GRIP, 14)
    for sd in (1, -1):
        g = np.linspace(0, 1, 9); tube(np.stack([.118 * g ** 1.3, 0 * g, sd * (.058 + .030 * np.sin(g * 1.5))], -1), .0105, W_RIM, "grip", 9, 8)
        m = Matrix.Translation(Vector((.106, 0, sd * .088))) @ Matrix.Rotation(math.radians(-90), 4, "Y"); lathe([(.030, -.012), (.030, .006), (.022, .012), (0, .014)], W_RIM, 16, m)
    views, tg, ds = [("front", (1, 0, .04)), ("tq", (1, -.75, .18)), ("side", (.05, -1, .02)), ("back", (-1, .3, .10))], (.06, CY, -.03), 3.1
else:
    L0, L1 = -.16, .60                                                                         # butt and the head's middle
    k = np.linspace(0, 1, 26); r_ = .0165 + .0025 * np.sin(k * 9) * (k > .4); z = L0 + (L1 - L0 + .05) * k; lathe([(float(a), float(b)) for a, b in zip(r_, z)], W_WOOD, 16)
    gz = np.linspace(L0 + .025, .115, 30); lathe([(.0205 + .0016 * abs(math.sin(i * 1.571)), float(q)) for i, q in enumerate(gz)], W_GRIP, 18)
    for q in (L0 + .022, .118, .30, .318): lathe([(.018, q - .007), (.0255, q - .004), (.0255, q + .004), (.018, q + .007)], W_RIM, 20)
    lathe([(0, L0 - .040), (.012, L0 - .036), (.024, L0 - .020), (.026, L0 - .004), (.018, L0 + .016)], W_LAME, 18)
    C_ = np.array([0, 0, L1 + .02])                                                            # the head: a lump of amber lying along y between two copper caps
    aa, bb = np.linspace(0, 2 * np.pi, 37), np.linspace(0, np.pi, 25); G = np.stack([np.stack([C_ + np.array([.056 * math.sin(b) ** .8 * math.cos(a) * (1 + .05 * math.sin(3 * a + 2 * b)), -.125 * math.cos(b), .064 * math.sin(b) ** .8 * math.sin(a) * (1 + .04 * math.cos(2 * a + b))]) for a in aa]) for b in bb])
    grid(G, np.stack([np.stack([np.array(put(W_AMBER, .5 + .30 * math.cos(a) * math.sin(b), .10 + .80 * b / math.pi)) for a in aa]) for b in bb]), "amber")
    for sd, prof in ((-1, [(.030, .040), (.062, .046), (.072, .066), (.074, .100), (.080, .130), (.076, .146), (.050, .152), (0, .154)]), (1, [(.030, .040), (.060, .046), (.069, .064), (.066, .090), (.052, .112), (.030, .124), (0, .128)])):
        m = Matrix.Translation(Vector(C_)) @ Matrix.Rotation(math.radians(90 if sd < 0 else -90), 4, "X"); lathe([(a * .96, b) for a, b in prof], W_SHELL, 8, m, "cap")        # eight-sided, the striking face flat
        for rr, hh in ((.072, .064), (.080, .130)) if sd < 0 else ((.069, .062),): a = np.linspace(0, 2 * np.pi, 9); tube(C_ + np.stack([rr * .97 * np.sin(a), 0 * a + sd * hh, sd * rr * .97 * np.cos(a)], -1), .0052, W_RIM, "rim", 6, 8)
    for a in (.79, 2.36, 3.93, 5.50):                                                          # four ribs hold the amber
        g = np.linspace(-1, 1, 15); tube(np.stack([C_[0] + .068 * np.cos(a) * (1 - .10 * g ** 2) * np.ones(15), .062 * g, C_[2] + .076 * np.sin(a) * (1 - .10 * g ** 2)], -1), .0062, W_RIM, "rim", 7, 8)
    lathe([(.020, L1 - .115), (.034, L1 - .100), (.030, L1 - .078), (.044, L1 - .056), (.040, L1 - .040)], W_LAME, 14); lathe([(.034, L1 + .086), (.030, L1 + .100), (.016, L1 + .112), (.010, L1 + .135), (0, L1 + .150)], W_LAME, 14)
    for sx in (1, -1):                                                                         # the stag beetle's jaws, behind the head
        g = np.linspace(0, 1, 20); H = C_ + np.stack([sx * (.030 + .040 * np.sin(g * 2.6)), .105 + .115 * g ** .9, .012 + .050 * g ** 1.6], -1); horn(H, .0165, 12); j = np.linspace(0, 1, 7)[:, None]; horn(H[11] + j * np.array([-sx * .026, .012, .004]), .0075, 8)
    views, tg, ds = [("front", (1, 0, .05)), ("tq", (.8, -.8, .30)), ("side", (0, -1, .05)), ("back", (.7, .9, .25))], (0, 0, .28), 2.5
o = build(which); mat = bpy.data.materials.new("game_material_0"); o.data.materials.clear(); o.data.materials.append(mat); tb, _ = textured(mat, OUT, 2)
shade(o, mat, OUT, np.zeros((N, N), bool), tb=tb, strength=.55, dist=.06); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", which + ".glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True)
print("KIT", which, len(o.data.vertices), "points", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles"); light(); X = os.path.join(HERE, "work", which + "_%s.png"); shoot([(X % n, d) for n, d in views], tg, ds, 900); print("KIT done")
