"""Blender (headless): the Fen Stalker's weapons: make_weapons.py -- bow|knife. The bow in the game bow's frame (glTF: y along it, the string at
z +.24), the knife with its grip at the origin, z up along the blade, the edge towards -y. -> glb/<weapon>.glb, work/<weapon>_*.png"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from fen_shape import *  # noqa
which = sys.argv[-1]; HERE = ME; OUT = os.path.join(HERE, "tex_src", which); K.use(ROPE=W_CORD, IRON=W_BRASS, STRAND=W_CORD, WHEAT=W_BRASS)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new("w")
bl = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)                               # glTF -> Blender


def scale(p, n, down, ln, wd, lift):
    n, down = np.array(n, float), np.array(down, float); n /= np.linalg.norm(n); down -= n * down.dot(n); down /= np.linalg.norm(down); side = np.cross(n, down); r, s = np.linspace(0, 1, 6), np.linspace(-1, 1, 7)
    w = wd * np.sqrt(np.clip(1 - ((r - .30) / .74) ** 2, 0, 1)) + .0008; G = np.stack([np.array(p) + down * ln * a + side * b_ * w[i] + n * (.0015 + lift * a + .30 * wd * (1 - b_ ** 2) * (1 - .4 * a)) for i, a in enumerate(r) for b_ in s]).reshape(6, 7, 3); slab(G, .0018, W_SCALE, "scale", None, np.broadcast_to(n, G.shape))


def loft(C, e1, e2, a, b, r, part, vs=1.0, n=16, pw=.8):
    """a rounded bar along the points C; a, b = its half sizes along e1, e2"""
    q = np.linspace(0, 2 * np.pi, n + 1); c, s = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** pw, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** pw; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] * vs; v = L % 2; v = np.where(v < 1, v, 2 - v)
    grid(np.stack([C[i] + e1[i] * (a[i] * c)[:, None] + e2[i] * (b[i] * s)[:, None] for i in range(len(C))]), np.stack([np.stack([np.array(put(r, .03 + .94 * j / n, .01 + .98 * x)) for j in range(n + 1)]) for x in v]), part)


if which == "bow":
    yk = [0, .06, .12, .20, .30, .40, .50, .58, .64, .69, .735, .775, .80]; zk = [.004, .000, -.004, .004, .020, .046, .100, .168, .226, .262, .268, .246, .218]
    y = np.concatenate([np.linspace(0, .60, 30), np.linspace(.615, .80, 18)]); from numpy import interp
    z = interp(y, yk, zk)
    for _ in range(6): z[1:-1] = .5 * z[1:-1] + .25 * (z[:-2] + z[2:])
    wd = interp(y, [0, .07, .10, .16, .45, .66, .76, .80], [.0135, .0145, .018, .0235, .0205, .0130, .0090, .0040]); th = interp(y, [0, .07, .10, .16, .45, .66, .76, .80], [.019, .019, .022, .0145, .0105, .0085, .0080, .0035])
    for sd in (1, -1):
        G = np.stack([0 * y, sd * y, z], -1); C = bl(G); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; e1 = np.broadcast_to([1.0, 0, 0], C.shape); e2 = np.cross(T, e1); e2 *= np.sign(e2[:, 1:2] + 1e-9); loft(C, e1, e2, wd, th, W_LIMB, "limb", 1.6)      # e2: away from the archer
        s0 = [i for i in range(len(y)) if .125 < y[i] < .56][::2]
        for i in s0[::-1]:                                                                    # scales on the back, from the grip outwards
            for m in ((0,) if (i // 2) % 2 else (-.0095, .0095)): scale(C[i] + e2[i] * th[i] * .93 + np.array([m, 0, 0]), e2[i] + np.array([m * 26, 0, 0]), T[i], .036, .0125, .0035)
        for x in (1, -1): i = np.arange(6, 40); tube(C[i] + e1[i] * (x * wd[i] * 1.0)[:, None], .0022, W_GLOW, "glow", 5, 5)
        for at, w_ in ((.098, .012), (.655, .008), (.705, .007)):                              # brass bands, cord under them
            j = np.linspace(at - w_, at + w_, 5); Cj = np.stack([interp(j, y, C[:, k]) for k in range(3)], -1); o = np.array([.8, 1.0, 1.0, 1.0, .8]); loft(Cj, e1[:5], np.stack([interp(j, y, e2[:, k]) for k in range(3)], -1), (interp(j, y, wd) + .0035) * o, (interp(j, y, th) + .0035) * o, W_BRASS, "brass", 9)
        for t in np.linspace(.60, .635, 5): i = int(np.argmin(abs(y - t))); a = np.linspace(0, 2 * np.pi, 13); tube(C[i] + e1[i] * ((wd[i] + .001) * np.cos(a))[:, None] + e2[i] * ((th[i] + .001) * np.sin(a))[:, None], .0028, W_CORD, "cord", 5, 9)
        for k, s_ in enumerate((-1, 1)):                                                      # a forked tip, like a lizard's crest
            g = np.linspace(0, 1, 9); b0 = C[-5]; H = b0 + T[-5] * (.045 * g)[:, None] + e2[-5] * (.030 * g ** 1.5 * (1 if s_ > 0 else .25))[:, None]; tube(H, np.interp(g, [0, 1], [.0075, .0008]) if False else .0036, W_LIMB, "tip", 6, 9)
    g = np.linspace(-.078, .078, 24); Cg = bl(np.stack([0 * g, g, interp(abs(g), y, z)], -1)); e1 = np.broadcast_to([1.0, 0, 0], Cg.shape); e2 = np.broadcast_to([0, 1.0, 0], Cg.shape); bump = 1 + .05 * np.cos(g / .078 * 4.7); loft(Cg, e1, e2, .0165 * bump, .0225 * bump, W_GRIP, "grip", 6.2)
    zs = .262; yn = .69; g = np.linspace(-yn, yn, 21); S_ = bl(np.stack([0 * g, g, np.full(21, zs - .012)], -1)); S_[0], S_[-1] = bl(np.array([0, -yn, interp(yn, y, z) + .004])), bl(np.array([0, yn, interp(yn, y, z) + .004])); tube(S_, .0021, W_CORD, "string", 6, 6)
    q = np.abs(g) < .07; tube(S_[q], .0036, W_CORD, "string", 6, 14)
    views, tg, ds = [("front", (1, .02, .02)), ("tq", (.8, .8, .15)), ("side", (.05, 1, .02)), ("back", (.6, -1, .15))], (0, -.10, 0), 3.4
else:
    k = np.linspace(0, 1, 34); zc = .075 + .335 * k; yc = -.010 - .015 * np.sin(k * np.pi * .9) + .085 * k ** 2.2; hw = np.interp(k, [0, .06, .30, .62, .85, 1], [.0165, .0180, .0225, .0280, .0170, .0004]); C = np.stack([0 * k, yc, zc], -1)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; E_ = np.cross(T, [1.0, 0, 0]); E_ *= -np.sign(E_[:, 1:2] + 1e-12); q = np.array([0, .16, .55, .86, 1.0]); t_ = np.array([.0004, .0020, .0036, .0034, .0016])          # E_: towards the edge
    for sx in (1, -1):
        G = np.stack([C + E_ * (hw * (1 - 2 * a))[:, None] + np.array([sx, 0, 0]) * (b * np.interp(k, [0, .8, 1], [1, .8, .15]))[:, None] for a, b in zip(q, t_)]); grid(G, np.stack([np.stack([np.array(put(W_BLADE, .01 + .98 * a, .02 + .96 * x)) for x in k]) for a in q]), "blade", sx > 0)
    G = np.stack([C - E_ * hw[:, None] + np.array([sx * .0016, 0, 0]) * np.interp(k, [0, .8, 1], [1, .8, .15])[:, None] for sx in (1, -1)]); grid(G, np.stack([np.stack([np.array(put(W_BLADE, .97, .02 + .96 * x)) for x in k])] * 2), "blade", True)
    for i in range(5, 24, 3): scale(C[i] - E_[i] * (hw[i] * .92), -E_[i], T[i] + -E_[i] * .4, .026, .0062, .007)                                   # a row of scales along the back
    for sx in (1, -1): i = np.arange(3, 25); tube(C[i] - E_[i] * (hw[i] * .30)[:, None] + np.array([sx * .0034, 0, 0]), .0016, W_GLOW, "glow", 5, 6)
    g = np.linspace(-.062, .062, 22); Cg = np.stack([0 * g, .006 * np.cos(g / .062 * 1.4) - .004, g], -1); bump = 1 + .07 * np.cos(g / .062 * 6.3); loft(Cg, np.broadcast_to([1.0, 0, 0], Cg.shape), np.broadcast_to([0, 1.0, 0], Cg.shape), .0118 * bump, .0165 * bump, W_GRIP, "grip", 7.5)
    g = np.linspace(.060, .082, 5); o = np.array([.86, 1, .92, 1, .8]); loft(np.stack([0 * g, 0 * g - .006, g], -1), np.broadcast_to([1.0, 0, 0], (5, 3)), np.broadcast_to([0, 1.0, 0], (5, 3)), .0150 * o, .0250 * o, W_BRASS, "brass", 9)
    a = np.linspace(0, 2 * np.pi, 25); rad_ = np.stack([0 * a, np.sin(a), np.cos(a)], -1); loft(np.array([0, .003, -.080]) + .021 * rad_, np.broadcast_to([1.0, 0, 0], rad_.shape), rad_, np.full(25, .0052), np.full(25, .0052), W_BRASS, "brass", 9, 10)    # a finger ring for a pommel
    views, tg, ds = [("front", (1, 0, .02)), ("tq", (.9, -.6, .2)), ("side", (0, -1, .02)), ("back", (.6, 1, .2))], (0, .01, .16), 1.55
o = build(which); mat = bpy.data.materials.new("game_material_0"); o.data.materials.clear(); o.data.materials.append(mat); tb, _ = textured(mat, OUT, 2)
shade(o, mat, OUT, np.zeros((N, N), bool), tb=tb, strength=.55, dist=.05); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", which + ".glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True)
print("KIT", which, len(o.data.vertices), "points", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles"); light(); X = os.path.join(HERE, "work", which + "_%s.png"); shoot([(X % n, d) for n, d in views], tg, ds, 900); print("KIT done")
