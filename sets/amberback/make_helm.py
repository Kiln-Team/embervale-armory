"""Blender (headless): the Amberback helm: a closed beetle's head: two wing-case halves over the skull, a keeled mask with a narrow eye slit, a
lump of amber on the brow between two stag-beetle jaws, lames down the neck. -> glb/helm_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K
from kit_mesh import *  # noqa
sys.path.insert(0, ME); from amber_shape import *  # noqa
HERE = ME; OUT = os.path.join(HERE, "tex_src", "helm"); K.use(ROPE=H_RIM, IRON=H_RIM, STRAND=H_RIM, WHEAT=H_RIM)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_head.glb")); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
for o in game:
    if o.type == "MESH": bpy.data.objects.remove(o, do_unlink=True)
ZC, TOP = 1.762, .142                                                 # the skull's middle and the height of its crown over it


def head(a, z, off=0.0, keel=0.0):
    """a point of the helm: a = 0 in front, + to the wearer's left; z in metres; keel = how far the middle of the face stands out"""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.clip((z - ZC) / TOP, 0, 1); s = np.sqrt(np.clip(1 - q ** 2.3, 0, 1)); d = np.clip((ZC - z) / .19, 0, 1.3)
    front = np.cos(a) > 0; rx = (.121 - .012 * d) * s; ry = np.where(front, .150 - .028 * d, .152 - .022 * d) * s
    m = keel * np.exp(-(a / .42) ** 2) * (1 - .5 * d); x, y = (rx + off) * np.sin(a), -(ry + off + m) * np.cos(a)
    return np.stack([x, y - .002, z + off * np.sqrt(1 - s ** 2 + 1e-9)], -1)


def nrm(P): n = P - np.array([0, 0, ZC - .02]); return n / np.linalg.norm(n, axis=-1, keepdims=True)


def edge(P, r=.0036, sides=5): tube(np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:], P[::-1, 0][1:]]), r, H_RIM, "rim", sides, 8)


# ---- a dark inside, so that nothing of the face shows through the slit
aa, zz = np.linspace(-np.pi, np.pi, 41), np.concatenate([np.linspace(1.600, ZC, 9), ZC + TOP * np.sin(np.linspace(0, 1.5, 9))[1:]])
P = head(aa[None], zz[:, None], -.010); grid(P, np.stack([np.stack([np.array(put(H_DARK, .05 + .9 * j / 40, .05 + .9 * i / 16)) for j in range(41)]) for i in range(17)]), "dark")
# ---- the skull: two halves that meet on the crown's seam, from the brow over to the nape
for sd in (1, -1):
    ph, kk = np.linspace(.035, 1.0, 21), np.linspace(0, 1, 25); G = []
    for k in kk:                                                     # rows: from the brow (k 0) over the crown to the nape (k 1)
        al = -1.0 * (1 - k) * .30 + k * (np.pi + .52); c, s = np.cos(al), np.sin(al)             # the angle in the middle plane, 0 = level in front
        ln = []
        for p in ph:
            t = p * np.pi / 2; y, z, x = -.158 * c * np.cos(t * .96) ** .9, s * np.cos(t * .96) ** .9, .129 * np.sin(t) ** .92
            z = z * (TOP + .010 if z > 0 else .19); ln.append([sd * (x + .002), y - .002, ZC + z])
        G.append(ln)
    G = np.array(G); low = np.linspace(0, 1, 21)[None]; G[..., 2] = np.maximum(G[..., 2], 1.742 - .034 * np.sin(np.clip(kk, 0, 1) * np.pi)[:, None] * 0 - .05 * kk[:, None]); G = G + nrm(G) * .004
    uv = np.stack(np.meshgrid(np.linspace(.02, .98, 21), np.linspace(.98, .02, 25)), -1); slab(G, .006, H_SHELL, "plate", uv, nrm(G)); edge(G, .0038)
# ---- the crest: a low ridge over the seam
al = np.linspace(-.10, np.pi + .35, 34); C = np.stack([0 * al, -.166 * np.cos(al) - .002, ZC + np.where(np.sin(al) > 0, (TOP + .020) * np.sin(al), .15 * np.sin(al))], -1); tube(C, .0085 * np.sin(np.linspace(.35, 2.9, 34)) ** .5 + .002, H_RIM, "rim", 8, 8)
# ---- the brow: a beaked visor over the slit
th = np.linspace(-1.75, 1.75, 45); rows = np.linspace(0, 1, 8)[:, None]; z = 1.800 - .040 * rows + .020 * (np.abs(th) / 1.75) ** 2 - .014 * np.exp(-(th / .22) ** 2) * rows
P = head(th[None], z, .013 + .015 * rows, .014 + .016 * rows); slab(P, .006, H_LAME, "plate", None, nrm(P)); edge(P, .0044, 6)
# ---- the mask: a keeled plate from under the eyes to the chin, breathing slits as grooves with rims
z = 1.728 - .146 * rows + .024 * (np.abs(th) / 1.75) ** 2 - .030 * np.exp(-(th / .55) ** 2) * rows ** 2
P = head(th[None], z, .008 + .006 * np.sin(np.pi * rows), .030 * (1 - .4 * rows)); slab(P, .006, H_SHELL, "plate", None, nrm(P)); edge(P, .0044, 6)
for sd in (1, -1):
    for i in range(4):
        a = np.linspace(.20 + .035 * i, .58 - .05 * i, 9); zs = 1.694 - .022 * i - .016 * np.linspace(0, 1, 9); Q = head(sd * a, zs, .0118, .024); tube(Q, .0030 * np.sin(np.linspace(.25, 2.9, 9)) + .0008, H_DARK, "slit", 6, 8); tube(Q + [0, 0, .0046], .0022, H_RIM, "rim", 5, 8)
# ---- neck lames behind and at the sides
for i in range(4):
    tb = np.linspace(np.pi - 1.72 + .07 * i, np.pi + 1.72 - .07 * i, 37); r = np.linspace(0, 1, 6)[:, None]; P = head(tb[None], 1.722 - i * .036 - .052 * r + 0 * tb[None], .010 + .006 * i + .016 * r); slab(P, .0055, H_LAME, "plate", None, nrm(P)); edge(P, .0038)
# ---- hinges: round bosses at the temples
for sd in (1, -1):
    p = head(np.array([sd * 1.50]), np.array([1.756]), .016)[0]; turned([(.021, 0), (.021, .006), (.014, .011), (.010, .009), (0, .014)], "rim", H_RIM, Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector((sd, -.05, .05))).to_matrix().to_4x4(), 18)
# ---- the amber on the brow, in a setting
c = head(np.array([0.0]), np.array([1.822]), .016, .010)[0]; f = Vector((0, -1, .55)).normalized(); m = Matrix.Translation(Vector(c)) @ Vector((0, 0, 1)).rotation_difference(f).to_matrix().to_4x4() @ Matrix.Diagonal((1, 1.35, 1, 1))
bb, aa = np.linspace(0, np.pi / 2, 9), np.linspace(0, 2 * np.pi, 25); G = np.stack([np.stack([np.array(m @ Vector((.0215 * math.sin(b) * math.cos(a), .0215 * math.sin(b) * math.sin(a), .019 * math.cos(b)))) for a in aa]) for b in bb])
grid(G, np.stack([np.stack([np.array(put(H_AMBER, .5 + .46 * math.sin(b) * math.cos(a), .5 + .46 * math.sin(b) * math.sin(a))) for a in aa]) for b in bb]), "amber", None)
tube(np.stack([np.array(m @ Vector((.0235 * math.cos(a), .0235 * math.sin(a), .001))) for a in aa]), .0052, H_RIM, "rim", 7, 10)
# ---- the jaws: two stag-beetle horns that rise from the brow and close in, each with a tooth
def horn(H, r0, n=14, pw=.62):
    H = np.asarray(H); k = np.linspace(0, 1, len(H)); T = np.gradient(H, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; e1 = np.cross(T, [0, 1, .3]); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(T, e1); q = np.linspace(0, 2 * np.pi, n)
    R = (r0 * (1 - k) ** pw + .0010) * (1 + .05 * np.sin(k * 34) * (1 - k)); G = np.stack([H[i] + (e1[i] * np.cos(q)[:, None] + .78 * e2[i] * np.sin(q)[:, None]) * R[i] for i in range(len(H))])
    grid(G, np.stack([np.stack([np.array(put(H_HORN, .03 + .94 * j / (n - 1), .98 - .96 * x)) for j in range(n)]) for x in k]), "horn")
for sd in (1, -1):
    k = np.linspace(0, 1, 22); b = head(np.array([sd * .62]), np.array([1.828]), .004)[0]
    H = b + np.stack([sd * (.072 * np.sin(k * 2.35) - .018 * k ** 2), -.040 * np.sin(k * 1.9) - .012 * k, .150 * k ** .92], -1); horn(H, .0185)
    t0 = H[12]; j = np.linspace(0, 1, 8)[:, None]; horn(t0 + j * np.array([-sd * .030, -.006, .016]) + j ** 2 * np.array([0, 0, .010]), .0085, 9)
    tube(np.stack([b + np.array([sd * .012, -.008, .010]) + .0205 * np.array([math.cos(a), .75 * math.sin(a), .35 * math.cos(a) * -sd]) for a in np.linspace(0, 2 * np.pi, 21)]), .0040, H_RIM, "rim", 6, 8)
# ---- rivets along the brow
for a in np.linspace(-1.5, 1.5, 11):
    if abs(a) < .2: continue
    p = head(np.array([a]), np.array([1.788 + .020 * (abs(a) / 1.75) ** 2]), .0165, .018)[0]; d = Vector((math.sin(a), -math.cos(a), .1)); turned([(.0040, 0), (.0034, .0024), (0, .0036)], "rim", H_RIM, Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4(), 8)

o = build("helm"); weigh(o, arm, lambda c: {"j017": 1.0} if c.z > 1.64 else {"j017": float(.55 + .45 * sm(c.z, 1.57, 1.64)), "j016": float(.45 * (1 - sm(c.z, 1.57, 1.64)))})
mat = bpy.data.materials.new("game_material_0"); o.data.materials.clear(); o.data.materials.append(mat); tb, _ = textured(mat, OUT, 2); own = np.zeros((N, N), bool)
r = H_SHELL; shade(o, mat, OUT, own, tb=tb, strength=.55, dist=.05); export(os.path.join(HERE, "glb", "helm_rigged.glb"), [o], arm); print("KIT helm", len(o.data.vertices), "points", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles")
light(); X = os.path.join(HERE, "work", "helm_%s.png"); shoot([(X % "front", (0, -1, .05)), (X % "tq", (.85, -1, .22)), (X % "side", (-1, -.05, .05)), (X % "back", (.35, 1, .35))], (0, 0, 1.775), 1.45); print("KIT done")
