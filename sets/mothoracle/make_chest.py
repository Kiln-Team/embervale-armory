"""Blender (headless): the Oracle's robe: ivory linen, a ruff of moth fluff, folded wings over the shoulders and down the skirt, a sash with a
little lantern. -> glb/chest_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "harvest")]
import kit_mesh as K, body_kit as B
from kit_mesh import *  # noqa
from body_kit import *  # noqa
sys.path.insert(0, ME); from moth_shape import *  # noqa
from moth_kit import *  # noqa
HERE = ME; OUT = os.path.join(HERE, "tex_src", "chest"); K.use(ROPE=CORD, IRON=BRASS, STRAND=FLUFF, WHEAT=BRASS)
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
shirt.data.update(); legs_of(legs); nr = lambda th: np.stack([np.sin(th), -np.cos(th), 0 * th], -1); d1 = (B.A1 - B.A0).normalized(); up0 = Vector((.42, -.05, 1)); up0 = (up0 - d1 * up0.dot(d1)).normalized(); fw = d1.cross(up0); th = np.linspace(-np.pi, np.pi, 73)


def on(sd, t, a, r): return np.array(B.A0 + d1 * t + (up0 * math.cos(a) + fw * math.sin(a)) * r) * [sd, 1, 1]
def out(sd, a, k=0.0): return np.array(up0 * math.cos(a) + fw * math.sin(a) + d1 * k) * [sd, 1, 1]


# ---- the skirt: a pleated underskirt, slit in front, and wings folded over it
zs = np.linspace(1.075, .430, 24); k = np.linspace(0, 1, 24)[:, None]
for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)):
    s = np.linspace(-1, 1, 25); T = np.broadcast_to(m + hf * s[None], (24, 25)); P = skin(T, zs, .010); n = np.stack([np.sin(T), -np.cos(T), 0 * T], -1); P = P + n * (k ** 1.1 * (.030 + .013 * np.sin(T * 9)) + .004 * (abs(m) > 2))[..., None]; slab(P, .004, DARKW, "skirt", np.stack(np.broadcast_arrays(.5 + .48 * s[None], .985 - .97 * k), -1), n)
for m, hf, z1, o_, lift in ((np.pi - .60, .43, .47, .020, .070), (-np.pi + .60, .43, .47, .024, .070), (1.50, .41, .58, .030, .060), (-1.50, .41, .58, .030, .060), (.44, .29, .53, .030, .045), (-.44, .29, .53, .034, .045)):
    zz = np.linspace(1.080, z1, 26); kk = np.linspace(0, 1, 26); C = skin(np.full((26, 1), m), zz, o_)[:, 0]; n = np.broadcast_to(nr(np.array(m)), C.shape); C = C + n * (lift * kk ** 1.3)[:, None]; w = leaf_w(kk, .27 * hf / .60, .46, .62); wing_leaf(C, np.array([math.cos(m), math.sin(m), 0]) * w[:, None], n, WING, cup=.34, wave=.007, rib=CORD)
# ---- the shoulders: three wings on each, folded over one another
for sd in (1, -1):
    for i, (a, ln, w0, r0) in enumerate(((-.95, .235, .088, .086), (.95, .235, .088, .086), (0, .290, .100, .100))):
        kk = np.linspace(0, 1, 22); t = -.055 + (ln + .055) * kk; r = r0 - .034 * (1 - kk) ** 3 + .060 * kk ** 2.2; C = np.stack([on(sd, t_, a, r_) for t_, r_ in zip(t, r)]); Nw = np.stack([out(sd, a, -.25 * x) for x in kk]); Nw /= np.linalg.norm(Nw, axis=1)[:, None]; T = np.gradient(C, axis=0); S = np.cross(T, Nw); S /= np.linalg.norm(S, axis=1)[:, None]
        wing_leaf(C, S * leaf_w(kk, w0, .42, .66)[:, None], Nw, WING, cup=.42, wave=.006, rib=CORD)
# ---- the ruff: moth fluff in three rows round the neck's root
for row, (z, o_, ln, cnt) in enumerate(((1.475, .012, .072, 120), (1.515, .012, .066, 110), (1.560, .010, .058, 90))):
    P = skin(th[None], np.array([z]), o_, False)[0]
    for i in range(cnt): a = -np.pi + 2 * np.pi * (i + .5 * rng.random()) / cnt; j = min(int((a + np.pi) / (2 * np.pi) * 72), 71); n = nr(np.array(a)); tuft(P[j] + (P[j + 1] - P[j]) * rng.random(), n * .55 + np.array([0, 0, -1.0]), n, ln, .0085, FLUFF, 200 + 150 * row + i, .30, .35)
zc = np.linspace(1.500, 1.612, 8); P = skin(np.broadcast_to(th, (8, 73)), zc, .008, False); n = np.broadcast_to(nr(th), P.shape); slab(P, .005, SASH, "collar", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(th[None] * 1.5), np.linspace(.05, .95, 8)[:, None]), -1), n); tube(P[-1], .0052, BRASS, "rim", 7, 10)
# ---- the front: a broad crossed lapel in jade, brass clasps shaped like cocoons
for sd in (1, -1):
    kk = np.linspace(0, 1, 26); a = sd * (.62 - .86 * kk); z = 1.520 - .430 * kk; C = np.concatenate([skin(np.array([[x]]), np.array([y]), .012 + .003 * (sd > 0), False)[0] for x, y in zip(a, z)]); n = nr(a); band(C, n, .036, SASH, "sash", thick=.004, v=1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; b = np.cross(n, T)
    for e in (-1, 1): tube(C + b * (.036 * e) + n * .001, .0026, BRASS, "rim", 5, 9)
P = np.stack([skin(th[None], np.array([z]), .019 + .004 * math.sin(math.pi * q), False)[0] for z, q in zip(np.linspace(1.165, 1.062, 9), np.linspace(0, 1, 9))]); P[..., 2] += .006 * np.sin(th * 2 + np.linspace(0, 5, 9)[:, None]); n = np.broadcast_to(nr(th), P.shape); slab(P, .005, SASH, "sash", np.stack(np.broadcast_arrays(.5 + .47 * np.sin(th[None] * 2.5), np.linspace(.95, .05, 9)[:, None]), -1), n)
for z, o_ in ((1.145, .027), (1.112, .029), (1.079, .027)): P = skin(th[None], np.array([z]), o_, False)[0]; P[:, 2] += .004 * np.sin(th * 3 + z * 90); tube(P, .0050, CORD, "cord", 7, 9)
# ---- the lantern at the hip, on two cords, and a moth brooch at the sash
c0 = skin(np.array([[.72]]), np.array([1.082]), .034, False)[0, 0]; n0 = nr(np.array(.72)); L = c0 + n0 * .066 + np.array([0, 0, -.165])
for e in (-1, 1): q = np.linspace(0, 1, 9)[:, None]; tube(c0 * (1 - q) + (L + [0, 0, .050]) * q + np.array([.007 * e, 0, 0]) * np.sin(np.pi * q), .0026, CORD, "cord", 5, 9)
turned([(0, .058), (.010, .055), (.012, .046), (.030, .038), (.032, .032), (0, .031)], "brass", BRASS, Matrix.Translation(Vector(L)), 14); turned([(0, -.044), (.012, -.043), (.031, -.036), (.032, -.030), (0, -.029)], "brass", BRASS, Matrix.Translation(Vector(L)), 14); turned([(0, -.028), (.016, -.024), (.023, -.006), (.022, .012), (.012, .028), (0, .030)], "lamp", GLOW, Matrix.Translation(Vector(L)), 14)
for i in range(6): a = i * math.pi / 3; q = np.linspace(-1, 1, 7); tube(L + np.stack([(.028 + .006 * (1 - q ** 2)) * math.cos(a), (.028 + .006 * (1 - q ** 2)) * math.sin(a), .034 * q], -1), .0024, BRASS, "brass", 5, 9)
c0 = skin(np.array([[0.0]]), np.array([1.112]), .036, False)[0, 0]; Y_ = np.array([0, -1.0, 0]); turned([(.0001, -.004), (.013, 0), (.011, .008), (0, .012)], "lamp", GLOW, Matrix.Translation(Vector(c0)) @ Vector((0, 0, 1)).rotation_difference(Vector(Y_)).to_matrix().to_4x4(), 16); a = np.linspace(0, 2 * np.pi, 21); tube(c0 + np.stack([.0145 * np.cos(a), 0 * a, .0145 * np.sin(a)], -1), .0030, BRASS, "rim", 6, 9)
for sd in (1, -1):
    for ang, ln in ((.42, .066), (-.35, .050)): q = np.linspace(0, 1, 8); D = np.array([sd * math.cos(ang), 0, math.sin(ang)]); S = np.cross(D, Y_); C = c0 + D * (.012 + ln * q)[:, None] + Y_ * (.004 - .010 * q ** 2)[:, None]; G = C[:, None] + S * (np.linspace(-1, 1, 7)[None] * (.006 + .017 * np.sin(q * 2.4))[:, None])[..., None]; slab(G, .003, BRASS, "brass", None, np.broadcast_to(Y_, G.shape))
extra = build("chest"); print("CHEST made", len(extra.data.vertices), "points; suit", len(shirt.data.vertices))
weigh_parts(extra, arm); weigh(shirt, arm, lambda c: w_of(c, True)); mat = bpy.data.materials.new("game_material_0")
for o in (shirt, extra): o.data.materials.clear(); o.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT"); shirt.select_set(True); extra.select_set(True); bpy.context.view_layer.objects.active = extra; bpy.ops.object.join(); body = extra; body.name = "chest"
tb, _ = textured(mat, OUT, 2); own = np.zeros((N, N), bool)
for r in (TORSO, SLEEVE_L, SLEEVE_R): own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True
shade(body, mat, OUT, own, tb=tb, strength=.55); export(os.path.join(HERE, "glb", "chest_rigged.glb"), [body], arm); print("CHEST", len(body.data.vertices), "points", sum(len(p.vertices) - 2 for p in body.data.polygons), "triangles")
light(); plain(legs, (.050, .045, .042)); X = os.path.join(HERE, "work", "chest_%s.png")
shoot([(X % "front", (0, -1, .08)), (X % "tq", (.85, -1, .20)), (X % "side", (-1, -.1, .10)), (X % "back", (.25, 1, .20))], (0, .02, 1.02), 3.3); print("CHEST done")
