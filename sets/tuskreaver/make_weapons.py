"""Blender (headless): the Tuskreaver's weapons: make_weapons.py -- greataxe|cleaver. Grip at the origin, z up along the weapon, the edge towards -y.
The great axe's two bits are corrupted tusks, held in copper; the cleaver is black iron with a tusk for a back. -> glb/<weapon>.glb, work/<weapon>_*.png"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from tusk_shape import *  # noqa
from tusk_kit import *  # noqa
which = sys.argv[-1]; HERE = ME; OUT = os.path.join(HERE, "tex_src", which); K.use(ROPE=W_GRIP, IRON=W_RIM, STRAND=W_BRISTLE, WHEAT=W_RIM)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new("w"); X_, Y_ = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])


def up(z, y=0.0): z = np.asarray(z, float); return np.stack([0 * z, 0 * z + y, z], -1)
def ring(c, a, b, r, place, part="rim", tilt=0.0): q = np.linspace(0, 2 * np.pi, 21); tube(np.array(c) + np.stack([a * np.cos(q), b * np.sin(q), tilt * np.sin(q)], -1), r, place, part, 7, 8)
def collar(z0, z1, a, b, y=0.0): z = np.linspace(z0, z1, 7); o = np.array([.90, 1.02, 1, .97, 1, 1.02, .90]); loft(up(z, y), X_, Y_, a * o, b * o, W_COPPER, "copper", 5); ring((0, y, z0 + .004), a, b, .0042, W_RIM); ring((0, y, z1 - .004), a, b, .0042, W_RIM)
def lashing(p, a, b, n, step, r=.0052, lean=.012):
    for i in range(n): ring((0, p[0], p[1] + step * i), a, b, r, W_GRIP, "strap", lean * (-1) ** i)


if which == "greataxe":
    z = np.linspace(-.33, 1.17, 60); bend = .010 * np.sin(z * 3.1); w_ = .0165 + .0016 * np.sin(z * 17) + .0035 * np.exp(-((z + .31) / .05) ** 2); C = np.stack([.3 * bend, bend, z], -1); loft(C, X_, Y_, w_, w_ * 1.18, W_WOOD, "wood", 1.4)
    for z0, z1 in ((-.10, .12), (.34, .52)):                                                   # leather where the hands go
        z = np.linspace(z0, z1, 36); C = np.stack([.003 * np.sin(z * 3.1), .010 * np.sin(z * 3.1), z], -1); b = 1 + .05 * np.abs(np.sin(np.linspace(0, 9 * np.pi, 36))); loft(C, X_, Y_, .0205 * b, .0240 * b, W_GRIP, "grip", 5)
        for e in (z0, z1): ring((.003 * math.sin(e * 3.1), .010 * math.sin(e * 3.1), e), .021, .0245, .0040, W_RIM)
    collar(.735, .800, .0245, .0290, .007); collar(1.085, 1.180, .0270, .0330, -.004); collar(-.345, -.285, .0240, .0280, -.008)
    k = np.linspace(0, 1, 14); tusk(np.stack([0 * k, -.008 + .030 * k ** 2, -.335 - .085 * k], -1), .019, W_TUSK, W_RIM, 12)      # below: a short spike
    for sd, R, ln in ((-1, .262, 1.0), (1, .205, .84)):                                        # the bits: a tusk bent to a crescent, thick below, its tip above the head
        k = np.linspace(0, 1, 40); a = np.radians(-101 + 181 * k); zc = .985 if sd < 0 else .975; H = np.stack([0 * k, sd * (.055 + R * np.cos(a) * (1 + .10 * k)), zc + R * 1.02 * np.sin(a) + .03 * k ** 3], -1); tusk(H, .056 * ln, W_TUSK, None, 20, .36, .55)
        for x in (.16, .21): i = x * 39; c = np.array([np.interp(i, range(40), H[:, q]) for q in range(3)]); q = np.linspace(0, 2 * np.pi, 17); T = H[int(i) + 1] - H[int(i)]; T /= np.linalg.norm(T); e = np.cross(T, X_); tube(c + (e * np.cos(q)[:, None] + .36 * X_ * np.sin(q)[:, None]) * .056 * ln * 1.03 * (1 - x) ** .55, .0052, W_RIM, "rim", 7, 9)
        i0, i1 = 10, 31; J = H[i0:i1]; n_ = len(J); base = np.stack([0 * J[:, 0], np.full(n_, sd * .012), np.linspace(.905, 1.075, n_)], -1); r = np.linspace(0, 1, 11)[:, None, None]; sag = np.sin(np.pi * r[..., 0]) * .0  # the copper web between the shaft and the tusk
        P = base[None] * (1 - r) + J[None] * r; P[..., 2] = base[None, :, 2] + (J[None, :, 2] - base[None, :, 2]) * r[..., 0] ** 2.1; P[..., 0] += (.0125 - .004 * r[..., 0])
        for s in (1, -1): Q = P * [s, 1, 1]; slab(Q, .006, W_COPPER, "copper", np.stack(np.broadcast_arrays(.04 + .92 * r[..., 0], np.linspace(.04, .96, n_)[None]), -1), np.broadcast_to(X_ * s, P.shape))
        for e in (0, -1): Q = P[:, e] * [0, 1, 1]; tube(Q, .0085, W_RIM, "rim", 8, 8)
        for m in (.70,):                                                                    # studs through the web
            for j in (3, 10, 17):
                for s in (1, -1): p = P[int(m * 10), j] * [s, 1, 1]; turned([(.0105, 0), (.0090, .0050), (0, .0078)], "rim", W_RIM, Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector((s, 0, 0))).to_matrix().to_4x4(), 10)
        lashing((.004, .815 if sd < 0 else .860), .0255, .0310, 4, .0105); collar(.895, .925, .0250, .0300, 0); collar(1.050, 1.080, .0250, .0300, 0)
    k = np.linspace(0, 1, 16); tusk(np.stack([0 * k, -.004 - .020 * np.sin(k * 2.4), 1.165 + .135 * k], -1), .0225, W_TUSK, W_RIM, 12)
    for i in range(46): a = 2 * math.pi * i / 46; d = np.array([math.cos(a), math.sin(a), 0]); tuft(np.array([0, .007, .738]) + d * [.022, .027, 0], np.array([0, 0, -1]) + d * .28, d, .085, .0060, W_BRISTLE, 40 + i, .2, .15)
    views, tg, ds = [("front", (1, 0, .02)), ("tq", (.8, -.8, .15)), ("side", (.12, -1, .02)), ("back", (.7, .9, .3))], (0, 0, .47), 3.6
else:
    k = np.linspace(0, 1, 40); zc = .085 + .400 * k; edge = -.050 - .062 * np.sin(np.clip(k * 1.15 + .02, 0, 1) * np.pi * .62) - .018 * k + .050 * sm(k, .90, 1.0); kz = (zc - .070) / .525; back = .022 + .020 * np.sin(kz * 3.0) - .115 * kz ** 4; nick = .006 * (np.exp(-((k - .37) / .018) ** 2) + .8 * np.exp(-((k - .66) / .014) ** 2)); edge = edge + nick      # iron: a belly that grows towards the tip
    q = np.array([0, .10, .30, .75, 1.0]); t_ = np.array([.0004, .0026, .0046, .0056, .0056])
    for sx in (1, -1): G = np.stack([np.stack([0 * k + sx * b, edge + (back - edge) * a, zc + .030 * a * k ** 3], -1) for a, b in zip(q, t_)]); grid(G, np.stack([np.stack([np.array(put(W_BLADE, .01 + .98 * a, .02 + .96 * x)) for x in k]) for a in q]), "blade", sx > 0)
    for e in (0, -1): G = np.stack([np.stack([np.array([sx * b, edge[e] + (back[e] - edge[e]) * a, zc[e] + .030 * a * k[e] ** 3]) for a, b in zip(q, t_)]) for sx in (1, -1)]); face(G, np.stack([np.stack([np.array(put(W_BLADE, .3 + .6 * a, .5)) for a in q])] * 2), np.broadcast_to(np.array([0, 0, -1.0 if e == 0 else 1.0]), G.shape), "blade")
    kk = np.linspace(0, 1, 34); H = np.stack([0 * kk, .030 + .020 * np.sin(kk * 3.0) - .115 * kk ** 4, .070 + .525 * kk], -1); tusk(H, .0235, W_TUSK, W_RIM, 16, .80, .50)      # the tusk along the back, its tip hooked forward over the iron
    for at in (.24, .52, .76):                                                                # copper clamps from the tusk over the iron
        j = at * 33; c = np.array([np.interp(j, range(34), H[:, a]) for a in range(3)]); r_ = .0235 * (1 - at) ** .5; z = np.linspace(c[2] - .012, c[2] + .012, 5); loft(up(z, c[1] - .014), X_, Y_, (r_ * .80 + .0045) * np.array([.92, 1, 1, 1, .92]), (r_ + .0230) * np.array([.96, 1, 1, 1, .96]), W_COPPER, "copper", 9)
        for s in (1, -1): turned([(.0065, 0), (.0055, .0035), (0, .0050)], "rim", W_RIM, Matrix.Translation(Vector((s * (r_ * .8 + .003), c[1] - .018, c[2]))) @ Vector((0, 0, 1)).rotation_difference(Vector((s, 0, 0))).to_matrix().to_4x4(), 10)
    z = np.linspace(-.095, .072, 40); C = np.stack([0 * z, .010 * np.sin((z + .095) * 14) - .006, z], -1); b = 1 + .05 * np.abs(np.sin(np.linspace(0, 10 * np.pi, 40))); loft(C, X_, Y_, .0140 * b, .0185 * b, W_GRIP, "grip", 7); collar(.062, .092, .0190, .0420, -.004)
    k = np.linspace(0, 1, 14); tusk(np.stack([0 * k, -.006 - .040 * k ** 1.6, -.090 - .062 * k], -1), .0165, W_TUSK, W_RIM, 12)
    for i in range(16): a = 2 * math.pi * i / 16; d = np.array([math.cos(a), math.sin(a), 0]); tuft(np.array([0, -.004, .064]) + d * [.017, .034, 0], np.array([0, 0, -1]) + d * .8, d, .030, .0040, W_BRISTLE, 80 + i, .2, .15)
    views, tg, ds = [("front", (1, 0, .02)), ("tq", (.8, -.8, .2)), ("side", (.1, -1, .02)), ("back", (.6, 1, .2))], (0, -.01, .21), 1.75
o = build(which); mat = bpy.data.materials.new("game_material_0"); o.data.materials.clear(); o.data.materials.append(mat); tb, _ = textured(mat, OUT, 2)
shade(o, mat, OUT, np.zeros((N, N), bool), tb=tb, strength=.55, dist=.05); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", which + ".glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True)
print("KIT", which, len(o.data.vertices), "points", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles"); light(); X = os.path.join(HERE, "work", which + "_%s.png"); shoot([(X % n, d) for n, d in views], tg, ds, 900); print("KIT done")
