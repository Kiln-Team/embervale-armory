"""Blender (headless): the Indigo Fen Stalker's coat: reptile leather, rows of horn scales over the shoulders, split linen tails with a seam of glow
dust, a slanting strap with three vials. -> glb/chest_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K, body_kit as B
from kit_mesh import *  # noqa
from body_kit import *  # noqa
sys.path.insert(0, ME); from fen_shape import *  # noqa
HERE = ME; OUT = os.path.join(HERE, "tex_src", "chest"); K.use(ROPE=STRAP, IRON=BRASS, STRAND=STRAP, WHEAT=BRASS)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_chest.glb")); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
for o in game:
    if o.type == "MESH": bpy.data.objects.remove(o, do_unlink=True)
shirt = suit(TORSO, SLEEVE_L, SLEEVE_R); legs = next(o for o in new(os.path.join(GEAR, "flameguard", "armour", "game_legs.glb")) if o.type == "MESH" and "legs" in o.name)
E_, W_ = Vector((.351, .116, 1.235)), Vector((.521, .077, 1.044)); UP_ = (E_ - W_).normalized()      # the sleeve lies close under the bracers
for v in shirt.data.vertices:
    q = shirt.matrix_world @ v.co; s = 1 if q.x > 0 else -1; q.x *= s; k = (q - W_).dot(UP_)
    if q.x > .30 and k < .235:
        ax = W_ + UP_ * k; d = q - ax; lim = .034 + .012 * float(sm(k, .02, .16)) + .030 * float(sm(k, .17, .235))
        if d.length > lim: q = ax + d * ((lim + .06 * (d.length - lim)) / d.length); q.x *= s; v.co = shirt.matrix_world.inverted() @ q
shirt.data.update(); legs_of(legs)


def scale(p, n, down, ln, wd, lift):
    """one horn scale: its root at p, lying along down, standing off by lift at the tip"""
    n, down = np.array(n, float), np.array(down, float); n /= np.linalg.norm(n); down -= n * down.dot(n); down /= np.linalg.norm(down); side = np.cross(n, down); r, s = np.linspace(0, 1, 6), np.linspace(-1, 1, 7)
    w = wd * np.sqrt(np.clip(1 - ((r - .30) / .74) ** 2, 0, 1)) + .0012; G = np.stack([p + down * ln * a + side * b_ * w[i] + n * (.0025 + lift * a + .30 * wd * (1 - b_ ** 2) * (1 - .4 * a)) for i, a in enumerate(r) for b_ in s]).reshape(6, 7, 3); slab(G, .0022, SCALE, "scale", None, np.broadcast_to(n, G.shape))


# ---- the shoulders: scales in rows, largest at the top
d1 = (B.A1 - B.A0).normalized(); up0 = Vector((.42, -.05, 1)); up0 = (up0 - d1 * up0.dot(d1)).normalized(); fw = d1.cross(up0)
for sd in (1, -1):
    for i, t in enumerate(np.linspace(.170, -.070, 7)):
        n_ = 9 + (i % 2); wide = 1.85 - .05 * i
        for a in np.linspace(-wide, wide, n_):
            a = a + rng.normal(0, .02); out = up0 * math.cos(a) + fw * math.sin(a); r = .083 + .009 * math.exp(-((t - .02) / .06) ** 2); p = B.A0 + d1 * t + out * r; f = 1 + .14 * i / 6
            scale(np.array(p) * [sd, 1, 1], np.array(out + d1 * .10) * [sd, 1, 1], np.array(d1 - out * .02) * [sd, 1, 1], .058 * f, .0235 * f, .010 + .003 * math.cos(a))
# ---- a gorget of scales round the neck's root, over a leather band
for i, (z, off, n_) in enumerate(((1.468, .012, 25), (1.500, .013, 22), (1.530, .013, 19))):
    th = np.linspace(-np.pi, np.pi, n_, endpoint=False) + .12 * i; P = skin(th[None], np.array([z]), off, False)[0]
    for a, p in zip(th, P): scale(p, (math.sin(a), -math.cos(a), .75), (math.sin(a) * .45, -math.cos(a) * .45, -1), .050, .0200, .007)
th = np.linspace(-np.pi, np.pi, 61); z = np.linspace(1.612, 1.522, 6); P = skin(np.broadcast_to(th, (6, 61)), z, .010, False); n = np.broadcast_to(np.stack([np.sin(th), -np.cos(th), 0 * th], -1), P.shape); slab(P, .005, COAT, "collar", None, n)
tube(P[0], .0046, GLOW, "glow", 6, 3)
# ---- the tails: two in front, a wide one behind that is split up the middle
zs = np.linspace(1.085, .600, 26)
for m, hf, low in ((.62, .50, .02), (-.62, .50, .02), (2.42, .66, -.02), (-2.42, .66, -.02), (1.52, .36, .07), (-1.52, .36, .07)):
    s = np.linspace(-1, 1, 23); k = np.linspace(0, 1, 26)[:, None]; T = m + hf * s[None] * (1 + .10 * k); T = np.broadcast_to(T, (26, 23)); P = skin(T, zs, .012 + (.004 if abs(m) == 1.52 else 0)); n = np.stack([np.sin(T), -np.cos(T), 0 * T], -1)
    P = P + n * (k ** 1.2 * (.030 + .013 * np.sin(s * 7.5 + 2 * m + 1.5 * k)))[..., None]; hem = .030 * np.abs(s) ** 2 + .008 * np.sin(s * 11 + m); P[..., 2] += k * (low + hem)
    uv = np.stack(np.broadcast_arrays((.5 + .5 * s[None]) * .30 + (.02 if m > 0 else .52) + (.18 if abs(m) > 2 else .0), .98 - .96 * k), -1); slab(P, .0035, COAT, "tail", uv, n)
    edge = np.concatenate([P[4:, 0], P[-1, 1:], P[4:-1, -1][::-1]]) + np.concatenate([n[4:, 0], n[-1, 1:], n[4:-1, -1][::-1]]) * .001; tube(edge, .0030, GLOW, "glow", 5, 3)
# ---- the belt, a slanting strap with three vials
def band(P, n, hw, r=STRAP, part="strap", v=3):
    P, n = np.asarray(P), np.asarray(n); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; b_ = np.cross(n, t); b_ /= np.linalg.norm(b_, axis=1)[:, None]; cs = np.linspace(-1, 1, 5); m = (np.linspace(0, v, len(P)) % 2); m = np.where(m < 1, m, 2 - m)
    slab(np.stack([P + b_ * hw * x for x in cs]), .005, r, part, np.stack(np.broadcast_arrays(.02 + .96 * m[None], (cs[:, None] * .47 + .5)), -1)[..., ::-1], np.broadcast_to(n, (5,) + n.shape))
nr = lambda th: np.stack([np.sin(th), -np.cos(th), 0 * th], -1)
th = np.linspace(-np.pi, np.pi, 81)
for z, o_ in ((1.085, .026), (1.045, .030)): band(skin(th[None], np.array([z]), o_, False)[0], nr(th), .0165)
P = skin(th[None], np.array([1.085]), .026, False)[0]; turned([(.030, 0), (.030, .006), (.022, .010), (.016, .007), (0, .011)], "brass", BRASS, Matrix.Translation(Vector(P[40]) + Vector((0, -.003, 0))) @ Vector((0, 0, 1)).rotation_difference(Vector((0, -1, 0))).to_matrix().to_4x4(), 6)
s = np.linspace(-1, 1, 61); th2 = s * np.pi; zz = 1.300 + .150 * np.sin(th2 * 1.0 + 0) ; Q = np.concatenate([skin(np.array([[a]]), np.array([z_]), .016, False)[0] for a, z_ in zip(th2, zz)]); band(Q, nr(th2), .0190)
for a in (-.42, -.12, .18):
    z_ = 1.300 + .150 * math.sin(a); p = skin(np.array([[a]]), np.array([z_]), .030, False)[0, 0]; m = Matrix.Translation(Vector(p)) @ Matrix.Rotation(-a, 4, "Z") @ Matrix.Rotation(-.30, 4, "Y"); turned([(0, -.036), (.010, -.034), (.0125, -.026), (.0125, .012), (.008, .020)], "vial", VIAL, m, 12); turned([(.0085, .018), (.0100, .021), (.0095, .032), (0, .034)], "brass", BRASS, m, 10); turned([(.0136, -.006), (.0150, -.003), (.0150, .003), (.0136, .006)], "brass", BRASS, m, 12)
extra = build("chest"); print("CHEST made", len(extra.data.vertices), "points; suit", len(shirt.data.vertices))
weigh_parts(extra, arm); weigh(shirt, arm, lambda c: w_of(c, True)); mat = bpy.data.materials.new("game_material_0")
for o in (shirt, extra): o.data.materials.clear(); o.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT"); shirt.select_set(True); extra.select_set(True); bpy.context.view_layer.objects.active = extra; bpy.ops.object.join(); body = extra; body.name = "chest"
tb, _ = textured(mat, OUT, 2); own = np.zeros((N, N), bool)
for r in (TORSO, SLEEVE_L, SLEEVE_R): own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True
shade(body, mat, OUT, own, tb=tb, strength=.60); export(os.path.join(HERE, "glb", "chest_rigged.glb"), [body], arm); print("CHEST", len(body.data.vertices), "points", sum(len(p.vertices) - 2 for p in body.data.polygons), "triangles")
light(); plain(legs, (.050, .050, .055)); X = os.path.join(HERE, "work", "chest_%s.png")
shoot([(X % "front", (0, -1, .08)), (X % "tq", (.85, -1, .20)), (X % "side", (-1, -.1, .10)), (X % "back", (.25, 1, .20))], (0, .02, 1.12), 3.1); print("CHEST done")
