"""Blender (headless): the Amberback cuirass, plates like a beetle's wing cases over quilted linen, amber in the breast. -> glb/chest_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K, body_kit as B
from kit_mesh import *  # noqa
from body_kit import *  # noqa
sys.path.insert(0, ME); from amber_shape import *  # noqa
HERE = ME; OUT = os.path.join(HERE, "tex_src", "chest"); K.use(ROPE=STRAP, IRON=IRON, STRAND=STRAP, WHEAT=RIM)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_chest.glb")); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
for o in game:
    if o.type == "MESH": bpy.data.objects.remove(o, do_unlink=True)
shirt = suit(TORSO, SLEEVE_L, SLEEVE_R)
E_, W_ = Vector((.351, .116, 1.235)), Vector((.521, .077, 1.044)); UP_ = (E_ - W_).normalized()      # under the gauntlet the sleeve lies close to the arm
for v in shirt.data.vertices:
    q = shirt.matrix_world @ v.co; s = 1 if q.x > 0 else -1; q.x *= s; k = (q - W_).dot(UP_)
    if q.x > .30 and k < .235:
        ax = W_ + UP_ * k; d = q - ax; lim = .034 + .012 * float(sm(k, .02, .16)) + .030 * float(sm(k, .17, .235))
        if d.length > lim: q = ax + d * ((lim + .06 * (d.length - lim)) / d.length); q.x *= s; v.co = shirt.matrix_world.inverted() @ q
shirt.data.update()
legs = next(o for o in new(os.path.join(GEAR, "flameguard", "armour", "game_legs.glb")) if o.type == "MESH" and "legs" in o.name); legs_of(legs)


def plate(half, zs, off, r, mid=0.0, keel=0.0, thick=.006, cols=21, hang=False, drop=0.0, rim=.0042, sweep=None):
    """a plate over the body: half = its half angle per row, off = metres outside the cloth per row, keel = how far the middle line stands out,
    drop = how much lower the middle of the lower edge hangs; a rolled rim round it"""
    s = np.linspace(-1, 1, cols); zs = np.asarray(zs, float); TH = mid + np.asarray(half)[:, None] * s; P = skin(TH, zs, 0, hang); n = np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1)
    k = np.linspace(0, 1, len(zs))[:, None]; P = P + n * (np.asarray(off)[:, None] + keel * (1 - np.abs(s)) ** 1.6 * np.sin(np.pi * np.clip(k * .9 + .1, 0, 1)) - .006 * np.abs(s) ** 6)[..., None]
    P[..., 2] -= drop * (1 - s ** 2) * k ** 3
    if sweep is not None: P[..., 2] += sweep * (s ** 2) * (1 - k)
    uv = None
    if r is SHELL2:                                                # a narrow lame takes a narrow piece of the paint, so that the dents stay round
        span = min(np.linalg.norm(np.diff(P[len(P) // 2], axis=0), axis=1).sum() / .40, .96); u0 = rng.uniform(.02, .98 - span); uv = np.stack(np.meshgrid(np.linspace(u0, u0 + span, cols), np.linspace(.98, .02, len(zs))), -1)
    slab(P, thick, r, "plate", uv, nrm=n)
    if rim:
        edge = np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:], P[::-1, 0][1:]]); tube(edge, rim, RIM, "rim", 5, 8)
    return P, n


def smooth_row(a, b, n, p=1.0): return np.interp(np.linspace(0, 1, n) ** p, [0, 1], [a, b])


# ---- breast: two wing cases that meet on a seam, over a belly plate; the back the same
z = np.linspace(1.455, 1.185, 20); k = np.linspace(0, 1, 20); wing = .72 * np.sin(np.pi * np.clip(.20 + .62 * k, 0, 1)) ** .55
for sd in (1, -1):
    P, n = plate(wing, z, .016 + .034 * np.sin(np.pi * np.clip(.12 + .80 * k, 0, 1)), SHELL, mid=sd * .70, keel=.012, drop=.030, cols=23)
    plate(wing * 1.02, np.linspace(1.485, 1.150, 20), .016 + .040 * np.sin(np.pi * np.clip(.12 + .80 * k, 0, 1)), SHELL, mid=math.pi - sd * .70, keel=.014, drop=.040, cols=23)
for i in range(3):                                                                              # belly and loin lames
    a = 1.225 - i * .052; plate(np.full(9, 1.42), np.linspace(a, a - .070, 9), .010 + .004 * i + .010 * np.linspace(0, 1, 9), SHELL2, drop=.018); plate(np.full(9, 1.42), np.linspace(a, a - .070, 9), .010 + .004 * i + .010 * np.linspace(0, 1, 9), SHELL2, mid=math.pi, drop=.018)
for i in range(4):                                                                              # the skirt: broad overlapping lames in four parts
    a = 1.075 - i * .072
    for m, hf in ((0, .62), (math.pi, .72), (1.45, .62), (-1.45, .62)):
        if abs(m) == 1.45 and i == 3: continue
        plate(np.full(6, hf * (1 - .05 * i)), np.linspace(a, a - .094, 6), .020 + .007 * i + .012 * np.linspace(0, 1, 6), SHELL2, mid=m, drop=.026, cols=15, hang=True)
# ---- the amber in its claws
R0 = radius(0.0, 1.335); c = np.array([0, B.CY - R0 - .040, 1.330]); aa, bb = np.linspace(0, 2 * np.pi, 33), np.linspace(0, np.pi, 17)
G = np.stack([np.stack([c + np.array([.046 * math.sin(b) * math.cos(a) * (1 + .05 * math.sin(3 * a + b)), -.034 * math.cos(b) * (1 if b < 1.57 else .5), .058 * math.sin(b) * math.sin(a) * (1 + .04 * math.cos(2 * a))]) for a in aa]) for b in bb])
grid(G, np.stack([np.stack([np.array(put(AMBER, .5 + .47 * math.sin(min(b, 1.57)) * math.cos(a), .5 + .47 * math.sin(min(b, 1.57)) * math.sin(a))) for a in aa]) for b in bb]), "amber")
q = np.linspace(0, 2 * np.pi, 41); tube(np.stack([c + np.array([.051 * np.cos(x), .004, .063 * np.sin(x)]) for x in q]), .0075, RIM, "rim", 8, 10)
for x in np.linspace(0, 2 * np.pi, 7)[:-1] + .52:
    s = np.linspace(0, 1, 9); f = np.stack([c + np.array([(.062 - .024 * t) * np.cos(x), .010 - .046 * math.sin(t * 1.5), (.076 - .030 * t) * np.sin(x)]) for t in s])
    for t0 in range(8): tube(f[t0:t0 + 2], .0070 * (1 - t0 / 9), RIM, "rim", 6, 8)
b0 = c + np.array([0, -.0345, .002])                                                            # the beetle inside, close under the surface
for sc_, dz in ((.0040, .0115), (.0050, .0045), (.0068, -.0085)): turned([(0, -1), (.75, -.62), (1, 0), (.75, .62), (0, 1)], "bug", BUG, Matrix.Translation(Vector(b0 + [0, .004, dz])) @ Matrix.Diagonal((sc_, sc_ * .45, sc_ * (1.0 if dz > 0 else 1.75), 1)), 12)
for sd in (1, -1):
    for i in range(3): tube(np.array([b0 + [sd * .004, .002, .007 - i * .004], b0 + [sd * .011, .003, .011 - i * .009], b0 + [sd * .015, .005, .006 - i * .013]]), .0006, BUG, "bug", 5, 5)
# ---- gorget and shoulders
z = np.linspace(1.632, 1.455, 9); P = skin(np.broadcast_to(np.linspace(-np.pi, np.pi, 57), (9, 57)), z, 0, False); T = np.linspace(-np.pi, np.pi, 57); n = np.broadcast_to(np.stack([np.sin(T), -np.cos(T), 0 * T], -1), P.shape)
P = P + n * (.030 - .012 * np.sin(np.linspace(0, np.pi, 9)))[:, None, None]; slab(P, .006, SHELL2, "plate", nrm=n); tube(P[0], .0062, RIM, "rim", 7, 10)
d1 = (B.A1 - B.A0).normalized(); up0 = Vector((.42, -.05, 1)); up0 = (up0 - d1 * up0.dot(d1)).normalized(); fw = d1.cross(up0)
for sd in (1, -1):
    for i, (t0, t1, r0, r1, wd) in enumerate(((.205, .265, .098, .100, 1.75), (.135, .220, .106, .110, 1.85), (.045, .160, .112, .126, 1.95), (-.075, .085, .078, .140, 1.80))):
        ts, ph = np.linspace(t0, t1, 9), np.linspace(-wd, wd, 25); G = []
        for j, t in enumerate(ts):
            x = j / 8; r = r0 + (r1 - r0) * math.sin(x * math.pi / 2) ** .8
            G.append([np.array(B.A0 + d1 * (t + .020 * math.cos(p) * x) + (up0 * math.cos(p) + fw * math.sin(p)) * (r * (1 + .05 * math.exp(-(p / .25) ** 2) * x))) for p in ph])
        G = np.array(G); ax = np.array([np.array(B.A0 + d1 * t) for t in ts])[:, None]; nn = G - ax; nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
        G[..., 0] *= sd; nn = nn * [sd, 1, 1]; slab(G, .006, SHELL if i == 3 else SHELL2, "plate", nrm=nn); tube(np.concatenate([G[-1], G[::-1, -1][1:], G[0, ::-1][1:], G[1:, 0]]), .0046, RIM, "rim", 5, 8)
    hs = np.linspace(0, 1, 12); base = B.A0 + d1 * .05 + up0 * .130                              # a short horn on each shoulder
    H = np.stack([np.array(base + up0 * (.120 * h - .012) + d1 * (.012 * math.sin(3.0 * h) - .050 * h ** 2) - fw * (.018 * h)) for h in hs]) * [sd, 1, 1]; rad_ = .026 * (1 - hs) ** .62 + .0012
    T_ = np.gradient(H, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; e1 = np.cross(T_, [0, 1, 0]); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(T_, e1); G = np.stack([np.stack([H[i] + (e1[i] * math.cos(a) + e2[i] * math.sin(a)) * rad_[i] * (1 + .10 * math.sin(i * 2.6)) for a in np.linspace(0, 2 * np.pi, 13)]) for i in range(12)]); grid(G, np.stack([np.stack([np.array(put(SHELL2, j / 12, 1 - i / 11)) for j in range(13)]) for i in range(12)]), "horn")
th = np.linspace(-np.pi, np.pi, 81); P = skin(th[None], np.array([1.085]), .034, False)[0]; n = np.stack([np.sin(th), -np.cos(th), 0 * th], -1); cs = np.linspace(-1, 1, 5)      # the belt
slab(np.stack([P + np.array([0, 0, .021]) * x for x in cs]), .006, STRAP, "strap", np.stack(np.broadcast_arrays((np.linspace(0, 3, 81) % 1)[None] * .98 + .01, cs[:, None] * .45 + .5), -1)[..., ::-1], np.broadcast_to(n, (5, 81, 3)))
turned([(.034, 0), (.034, .006), (.026, .010), (.020, .008), (0, .012)], "rim", RIM, Matrix.Translation(Vector(P[40] + n[40] * .002)) @ Vector((0, 0, 1)).rotation_difference(Vector(n[40])).to_matrix().to_4x4(), 20)

extra = build("chest"); print("CHEST made", len(extra.data.vertices), "points; suit", len(shirt.data.vertices))
weigh_parts(extra, arm); weigh(shirt, arm, lambda c: w_of(c, True)); mat = bpy.data.materials.new("game_material_0")
for o in (shirt, extra): o.data.materials.clear(); o.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT"); shirt.select_set(True); extra.select_set(True); bpy.context.view_layer.objects.active = extra; bpy.ops.object.join(); body = extra; body.name = "chest"
tb, _ = textured(mat, OUT, 2); own = np.zeros((N, N), bool)
for r in (TORSO, SLEEVE_L, SLEEVE_R): own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True
shade(body, mat, OUT, own, tb=tb, strength=.60); export(os.path.join(HERE, "glb", "chest_rigged.glb"), [body], arm); print("CHEST", len(body.data.vertices), "points", sum(len(p.vertices) - 2 for p in body.data.polygons), "triangles")
light(); plain(legs, (.060, .045, .035)); X = os.path.join(HERE, "work", "chest_%s.png")
shoot([(X % "front", (0, -1, .08)), (X % "tq", (.85, -1, .20)), (X % "side", (-1, -.1, .10)), (X % "back", (.25, 1, .20))], (0, .02, 1.22), 2.9); print("CHEST done")
