"""Blender (headless): the Tuskreaver's jerkin: boar hide with a bristling mantle, copper bands round the waist, three corrupted tusks on the left
shoulder and one on the right, a cord of small tusks, ragged flaps of hide. -> glb/chest_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K, body_kit as B
from kit_mesh import *  # noqa
from body_kit import *  # noqa
sys.path.insert(0, ME); from tusk_shape import *  # noqa
from tusk_kit import *  # noqa
HERE = ME; OUT = os.path.join(HERE, "tex_src", "chest"); K.use(ROPE=STRAP, IRON=RIM, STRAND=BRISTLE, WHEAT=RIM)
bpy.ops.wm.read_factory_settings(use_empty=True)
game = new(os.path.join(GEAR, "flameguard", "armour", "game_chest.glb")); arm = next(o for o in game if o.type == "ARMATURE"); arm.data.pose_position = "REST"
for o in game:
    if o.type == "MESH": bpy.data.objects.remove(o, do_unlink=True)
shirt = suit(TORSO, SLEEVE_L, SLEEVE_R); legs = next(o for o in new(os.path.join(GEAR, "flameguard", "armour", "game_legs.glb")) if o.type == "MESH" and "legs" in o.name)
W_ = Vector((.521, .077, 1.044)); UP_ = (Vector((.351, .116, 1.235)) - W_).normalized(); inv = shirt.matrix_world.inverted()       # the sleeve lies close under the bracers
for v in shirt.data.vertices:
    q = shirt.matrix_world @ v.co; s = 1 if q.x > 0 else -1; q.x *= s; k = (q - W_).dot(UP_)
    if q.x > .30 and k < .235:
        ax = W_ + UP_ * k; d = q - ax; lim = .034 + .012 * float(sm(k, .02, .16)) + .030 * float(sm(k, .17, .235))
        if d.length > lim: q = ax + d * ((lim + .06 * (d.length - lim)) / d.length); q.x *= s; v.co = inv @ q
shirt.data.update(); legs_of(legs); nr = lambda th: np.stack([np.sin(th), -np.cos(th), 0 * th], -1); d1 = (B.A1 - B.A0).normalized(); up0 = Vector((.42, -.05, 1)); up0 = (up0 - d1 * up0.dot(d1)).normalized(); fw = d1.cross(up0)


def on(sd, t, a, r): return np.array(B.A0 + d1 * t + (up0 * math.cos(a) + fw * math.sin(a)) * r) * [sd, 1, 1]
def out(sd, a, k=0.0): return np.array(up0 * math.cos(a) + fw * math.sin(a) + d1 * k) * [sd, 1, 1]


# ---- the shoulders: two copper lames each, tusks on top, bristles pushing out below
for sd in (1, -1):
    for i, (t0, t1, r0, r1, wide) in enumerate(((.075, .165, .088, .097, 1.45), (-.045, .095, .092, .108, 1.60))):
        tt, aa = np.linspace(0, 1, 9), np.linspace(-wide, wide, 25); G = np.stack([np.stack([on(sd, t0 + (t1 - t0) * k + .018 * k * (1 - (a / wide) ** 2), a, r0 + (r1 - r0) * k ** 1.4 - .030 * (1 - k) ** 3 * (i == 1)) for a in aa]) for k in tt]); n = np.stack([np.stack([out(sd, a) for a in aa])] * 9)
        slab(G, .005, COPPER, "plate", np.stack(np.meshgrid(np.linspace(.04, .96, 25), np.linspace(.60 if i else .98, .02, 9)), -1), n); tube(hoop(G), .0042, RIM, "rim", 6, 8)
    for i in range(46):
        a = -1.45 + 2.9 * i / 45; tuft(on(sd, .140, a, .088), out(sd, a, 0) * .25 + np.array(d1) * [sd, 1, 1], out(sd, a), .075, .0065, BRISTLE, 100 + i + (sd > 0) * 60, .25, .25)
    for a, t, ln, r in (((-.62, .045, .15, .021), (.02, .020, .20, .026), (.66, .045, .15, .021)) if sd > 0 else ((.05, .030, .13, .021),)):
        k = np.linspace(0, 1, 22); base, o_, dn = on(sd, t, a, .098), out(sd, a), np.array(d1) * [sd, 1, 1]; up = np.array([0, 0, 1.0]); H = base + (o_ * .55 + dn * .65) * (ln * .95 * np.sin(k * 1.5))[:, None] + up * (ln * .85 * k ** 1.9)[:, None]; tusk(H, r, TUSK, RIM)
# ---- the mantle: shaggy hide round the neck's root, on a rolled collar
th = np.linspace(-np.pi, np.pi, 61)
for z0, z1, o0, o1, hem in ((1.560, 1.415, .010, .030, .030), (1.600, 1.505, .014, .030, .018)):
    z = np.linspace(z0, z1, 9); P = skin(np.broadcast_to(th, (9, 61)), z, .010, False); k = np.linspace(0, 1, 9)[:, None]; n = np.broadcast_to(nr(th), P.shape); P = P + n * (o0 + (o1 - o0) * k)[..., None]; P[..., 2] -= k * hem * (np.abs(np.sin(th * 6.5 + z0 * 50)) - .4 + .4 * np.cos(th)); slab(P, .006, FLAP, "mantle", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(th[None] * 1.5), .97 - .45 * k), -1), n)
    for i in range(110):
        a = -np.pi + 2 * np.pi * (i + .5 * rng.random()) / 110; x = (a + np.pi) / (2 * np.pi) * 60; j = min(int(x), 59); row = 7 if i % 2 else 4; p = P[row, j] * (1 - x + j) + P[row, j + 1] * (x - j); tuft(p, (.35 * math.sin(a), -.35 * math.cos(a), -1), nr(np.array(a)), .062, .0062, BRISTLE, 300 + i, .30, .22)
P = skin(th[None], np.array([1.600]), .022, False)[0]; tube(P, .013, FLAP, "roll", 9, 3)
# ---- the flaps of hide
zs = np.linspace(1.085, .690, 20)
for m, hf, low in ((.0, .46, -.05), (.95, .50, .03), (-.95, .50, .03), (1.95, .52, .01), (-1.95, .52, .01), (np.pi, .66, -.03)):
    s = np.linspace(-1, 1, 23); k = np.linspace(0, 1, 20)[:, None]; T = np.broadcast_to(m + hf * s[None] * (1 + .06 * k), (20, 23)); P = skin(T, zs, .012 + .006 * (abs(m) in (.95, 1.95) and m > 0 or m == 0)); n = np.stack([np.sin(T), -np.cos(T), 0 * T], -1)
    P = P + n * (k ** 1.2 * (.022 + .010 * np.sin(s * 6 + 2 * m)))[..., None]; P[..., 2] += k * (low + .050 * np.abs(s) ** 2.5 + .022 * np.abs(((s * 3.2 + m) % 1) - .5) * 2 - .012); slab(P, .005, FLAP, "flap", np.stack(np.broadcast_arrays(.5 + .47 * s[None], .97 - .94 * k), -1), n)
    for i in range(18): j = min(int((i + rng.random()) / 18 * 22), 21); tuft(P[-2, j], (0, 0, -1), n[-1, j], .045, .0055, BRISTLE, 500 + i + int(40 * m), .25, .15)
# ---- copper bands round the waist, the belt with a boar's ring
for i, (z0, z1, o_) in enumerate(((1.120, 1.075, .024), (1.165, 1.115, .019), (1.210, 1.160, .014))):
    t_ = np.linspace(-np.pi * .97, np.pi * .97, 73); z = np.linspace(z0, z1, 6)[:, None] - .016 * np.exp(-(t_[None] / .55) ** 2); P = np.stack([skin(t_[None], np.array([zz]), o_ + .004 * math.sin(math.pi * k), False)[0] for zz, k in zip(np.linspace(z0, z1, 6), np.linspace(0, 1, 6))]); P[..., 2] = z; slab(P, .0045, COPPER, "plate", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(t_[None] * 1.5 + i), np.linspace(.75, .50, 6)[:, None]), -1), np.broadcast_to(nr(t_), P.shape)); tube(hoop(P), .0034, RIM, "rim", 5, 8)
P = skin(th[None], np.array([1.052]), .030, False)[0]; band(P, nr(th), .0215, STRAP, v=7); c = P[30] + [0, -.010, 0]; a = np.linspace(0, 2 * np.pi, 25); tube(c + np.stack([.034 * np.sin(a), 0 * a, .034 * np.cos(a)], -1), .0062, RIM, "rim", 8, 8)
for sd in (1, -1): k = np.linspace(0, 1, 16); tusk(c + np.stack([sd * (.012 + .050 * np.sin(k * 2.2)), -.010 - .012 * np.sin(k * 3), -.026 + .085 * k ** 1.3], -1), .0115, TUSK, RIM, 10)
# ---- a slanting strap, and a cord of small tusks over the breast
s = np.linspace(-1, 1, 61); t2 = s * np.pi; zz = 1.315 + .130 * np.sin(t2); Q = np.concatenate([skin(np.array([[a_]]), np.array([z_]), .014, False)[0] for a_, z_ in zip(t2, zz)]); band(Q, nr(t2), .0200, STRAP, v=7)
t3 = np.linspace(-.86, .86, 25); z3 = 1.440 - .085 * np.cos(t3 / .86 * np.pi / 2); Q = np.concatenate([skin(np.array([[a_]]), np.array([z_]), .030, False)[0] for a_, z_ in zip(t3, z3)]); tube(Q, .0040, STRAP, "cord", 6, 9)
for i in range(2, 23, 3): k = np.linspace(0, 1, 9); ln = .046 + .020 * math.cos(t3[i] * 1.6); n_ = nr(t3[i:i + 1])[0]; tusk(Q[i] + n_ * .003 + np.stack([.006 * np.sin(k * 3) * (1 if i > 12 else -1), 0 * k, -ln * k], -1) + n_ * (.012 * np.sin(k * 2.5))[:, None], .0075, TUSK, RIM, 8)
extra = build("chest"); print("CHEST made", len(extra.data.vertices), "points; suit", len(shirt.data.vertices))
weigh_parts(extra, arm); weigh(shirt, arm, lambda c: w_of(c, True)); mat = bpy.data.materials.new("game_material_0")
for o in (shirt, extra): o.data.materials.clear(); o.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT"); shirt.select_set(True); extra.select_set(True); bpy.context.view_layer.objects.active = extra; bpy.ops.object.join(); body = extra; body.name = "chest"
tb, _ = textured(mat, OUT, 2); own = np.zeros((N, N), bool)
for r in (TORSO, SLEEVE_L, SLEEVE_R): own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True
shade(body, mat, OUT, own, tb=tb, strength=.60); export(os.path.join(HERE, "glb", "chest_rigged.glb"), [body], arm); print("CHEST", len(body.data.vertices), "points", sum(len(p.vertices) - 2 for p in body.data.polygons), "triangles")
light(); plain(legs, (.050, .045, .042)); X = os.path.join(HERE, "work", "chest_%s.png")
shoot([(X % "front", (0, -1, .08)), (X % "tq", (.85, -1, .20)), (X % "side", (-1, -.1, .10)), (X % "back", (.25, 1, .20))], (0, .02, 1.16), 3.1); print("CHEST done")
