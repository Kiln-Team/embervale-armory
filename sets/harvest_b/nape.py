"""The back of the head under a farmer's hat: a cloth sewn into the finished hat, for the five sets whose hat showed a bald scalp. The hat itself stays as it is: its picture is
squeezed into the left .78, the cloth has the strip to the right. In two steps:
  python harvest_b/nape.py <set>                                          (paints <set>_b/tex_src/hat)
  blender -b --factory-startup --python harvest_b/nape.py -- <set>        (-> <set>_b/glb/hat_rigged.glb, work/hat_*.png)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(HERE, ".."); sys.path[:0] = [os.path.join(SETS, "kit3"), HERE]; name = sys.argv[-1]; CUT = .78
SRC = next(d for d in (os.path.join(SETS, name + "_f"), os.path.join(SETS, name)) if os.path.exists(os.path.join(d, "glb", "hat_rigged.glb"))); DST = os.path.join(SETS, name + "_b"); T0, T1 = os.path.join(SRC, "tex_src", "hat"), os.path.join(DST, "tex_src", "hat")
CLOTH, TRIM, SMALL = (.785, .005, .995, .62), (.785, .63, .995, .80), (.785, .81, .995, .995)
STYLE = dict(harvest="coif", copperwarden="flap", steppewarden="flap", snowdrift="wool", lilypad="kerchief")[name]
if "bpy" not in sys.modules and not any("blender" in x.lower() for x in sys.argv[:1]):
    import numpy as np
    from PIL import Image
    from paint3 import *  # noqa
    for d in ("glb", "work", "tex_src/hat"): os.makedirs(os.path.join(DST, d), exist_ok=True)
    A = Atlas(); E = np.zeros((1024, 1024, 3), np.float32); LINEN = [(142, 122, 90), (182, 162, 126), (210, 193, 158), (230, 217, 188)]
    if name == "harvest": cloth(A, CLOTH, LINEN, 11, 6, .10, .05); cloth(A, TRIM, [(130, 108, 76), (168, 146, 108), (196, 176, 138), (216, 200, 166)], 12, 5, 0); cloth(A, SMALL, LINEN, 13, 5, 0)
    if name == "copperwarden": c = [(66, 32, 20), (112, 58, 34), (150, 84, 50), (184, 116, 76)]; cloth(A, CLOTH, c, 21, 6, .10, .05, stripes=[((206, 172, 122), .070, .085), ((206, 172, 122), .105, .150), ((206, 172, 122), .170, .185)]); cloth(A, TRIM, [(44, 52, 84), (62, 74, 112), (84, 98, 138), (112, 128, 166)], 22, 5, 0); cloth(A, SMALL, c, 23, 5, 0)
    if name == "steppewarden": cloth(A, CLOTH, [(150, 138, 114), (190, 178, 152), (216, 206, 180), (234, 226, 206)], 31, 6, .10, .05, stripes=[((150, 58, 36), .060, .075), ((150, 58, 36), .095, .165), ((150, 58, 36), .185, .200)]); cloth(A, TRIM, [(80, 26, 16), (124, 46, 28), (160, 68, 42), (190, 98, 62)], 32, 5, 0); cloth(A, SMALL, [(80, 26, 16), (124, 46, 28), (160, 68, 42), (190, 98, 62)], 33, 5, 0)
    if name == "lilypad":
        c = [(24, 38, 72), (40, 62, 106), (62, 90, 138), (100, 128, 168)]; cloth(A, CLOTH, c, 41, 6, .08, .05); cloth(A, SMALL, c, 43, 5, 0); cloth(A, TRIM, [(176, 172, 158), (204, 200, 186), (224, 220, 206), (238, 234, 222)], 42, 5, 0)
        h, W, yy, xx, u, v = size(CLOTH); ys, xs = box(CLOTH); q = np.zeros((h, W)); st_x, st_y = 40., 52.                                              # waves printed in white, one scale over the other
        for dj in (1, 0):
            j = np.floor(xx / st_x * 2) - dj + 1; a = yy / st_y + .5 * (j % 2); f = (a - np.floor(a) - .5) * st_y; g = (j * st_x / 2 - xx) * -1; r_ = np.hypot(f, (st_x / 2 * 1.0 - (xx - j * st_x / 2)) * 1.0) / (st_y / 2); m = r_ < 1; w = np.max([np.exp(-((r_ - k) / .055) ** 2) for k in (.93, .62, .31)], 0); q = np.where(m, w, q)
        q *= np.clip(.75 + .2 * noise(h, W, 20, 20, 44), .3, 1) * .8; A.base[ys, xs] = A.base[ys, xs] * (1 - q)[..., None] + np.array([.82, .82, .77]) * q[..., None]
    if name == "snowdrift":                                               # ribbed wool: the ribs run down the head, across the strip
        for r, (n1, n2), Y in ((CLOTH, (40, 78), (158, 44, 38)), (TRIM, (40, 26), (226, 216, 194)), (SMALL, (40, 26), (226, 216, 194))):
            h, W, yy, xx, u, v = size(r); a, b = v * n2, u * n1; f = a - np.floor(a); arm = np.abs(f - .5) * 2; b2 = b + .55 * (1 - arm); g = b2 - np.floor(b2); leg = np.exp(-((f - np.where(f < .5, .27, .73)) / .17) ** 2); rib = np.where(np.floor(a) % 3 == 2, .45, 1); ht = leg * (.55 + .45 * np.sin(np.pi * g)) * rib; Yc = np.broadcast_to(np.array(Y) / 255., (h, W, 3)).copy()
            if r is CLOTH:
                for u0, u1, col in ((.10, .13, (232, 222, 200)), (.16, .24, (58, 92, 128)), (.27, .30, (232, 222, 200))): Yc[(u > u0) & (u < u1)] = np.array(col) / 255.
            A.set(r, Yc * ((.34 + .66 * ht) * (1 + .07 * noise(h, W, 50, 50, 51)))[..., None], 2.4 * ht, .93)
    A.save(T1, 1.9); X = int(CUT * 2048)
    for n in ("base_color", "normal", "roughness", "metallic"):
        o = Image.open(os.path.join(T0, n + ".png")).convert("RGB"); q = Image.open(os.path.join(T1, n + ".png")).convert("RGB"); q.paste(o.resize((X, 2048), Image.LANCZOS), (0, 0)); q.save(os.path.join(T1, n + ".png"))
    Image.open(os.path.join(T1, "base_color.png")).save(os.path.join(T1, "base_painted.png")); e = np.load(os.path.join(T0, "emissive_linear.npy")); m = e.shape[0]; k = np.clip(((np.arange(m) + .5) / CUT).astype(int), 0, m - 1); e2 = e[:, k].copy(); e2[:, int(CUT * m):] = 0; np.save(os.path.join(T1, "emissive_linear.npy"), e2); Image.fromarray((np.clip(e2[::-1], 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)).save(os.path.join(T1, "emissive.png")); print("TEX nape", name, "from", SRC); sys.exit()

from workboot import *  # noqa
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); O = new(os.path.join(SRC, "glb", "hat_rigged.glb")); arm = next(o for o in O if o.type == "ARMATURE"); hat = next(o for o in O if o.type == "MESH" and o.vertex_groups); arm.data.pose_position = "REST"; [bpy.data.objects.remove(o, do_unlink=True) for o in O if o.type == "MESH" and o is not hat]
uv = hat.data.uv_layers[0]; uv.name = "UVMap"; q = np.empty(len(uv.data) * 2, np.float32); uv.data.foreach_get("uv", q); q = q.reshape(-1, 2); q[:, 0] = np.clip(q[:, 0], .0005, .9995) * CUT; uv.data.foreach_set("uv", q.ravel()); n0 = len(hat.data.polygons)


EAR = lambda a, z: .0125 * np.exp(-((np.abs(a - np.pi) - 1.22) / .26) ** 2 - ((z - 1.705) / .036) ** 2)          # room for the ears


def sheet(a, zs, bulge, thick=.0030, part="cloth", place=CLOTH):
    """cloth round the head: a = angles (columns), zs(a) = its heights per row, bulge(a, k) = metres outside the head's shell"""
    k = np.linspace(0, 1, zs.shape[0])[:, None]; P = head(np.broadcast_to(a, zs.shape), np.minimum(zs, ZC + .10), bulge(a[None], k) + EAR(a[None], zs)); n = unit(np.stack([np.sin(a), -np.cos(a), 0 * a + .05], -1)); lay = np.stack(np.broadcast_arrays(.985 - .97 * k, .01 + .98 * np.linspace(0, 1, len(a))[None]), -1); slab(P, thick, place, part, lay, np.broadcast_to(n, P.shape)); return P, np.broadcast_to(n, P.shape)


rng = np.random.default_rng(5); TAU2 = 2 * np.pi
if STYLE in ("coif", "wool", "kerchief"):
    z = np.array([1.835, 1.800, 1.760, 1.720, 1.685, 1.655, 1.625, 1.590]); af = {"coif": [1.02, 1.12, 1.27, 1.38, 1.47, 1.50, 1.44, 1.36], "wool": [1.10, 1.14, 1.20, 1.27, 1.34, 1.40, 1.40, 1.40], "kerchief": [1.00, 1.22, 1.52, 1.70, 1.86, 2.00, 2.12, 2.2]}[STYLE]
    if STYLE == "kerchief": z = np.r_[1.868, 1.842, z[1:]]; af = [.0, .16, .62, 1.22] + af[3:]                                   # a bandana: closed over the forehead under the pad of the hat
    rows, cols = 26, 97; zz = np.linspace(1.868 if STYLE == "kerchief" else 1.838, {"coif": 1.590, "wool": 1.585, "kerchief": 1.628}[STYLE], rows); f = np.interp(zz, z[::-1], af[::-1]); s = np.linspace(0, 1, cols); AA = f[:, None] + (TAU2 - 2 * f[:, None]) * s[None]; k = np.linspace(0, 1, rows)[:, None]; back = np.exp(-((AA - np.pi) / .75) ** 2); side = np.minimum(s, 1 - s) * 2
    off = {"coif": -.004, "wool": -.001, "kerchief": -.004}[STYLE]; amp = {"coif": .0042, "wool": .0022, "kerchief": .0030}[STYLE]
    pull = sm(k, .45, 1.0); wr = amp * pull * (np.sin(AA * 11 + 4 * k + 1.1 * np.sin(AA * 3)) + .5 * np.sin(AA * 23 + 7 * k)) + amp * .7 * np.sin(k * 16 + 3 * np.cos(AA * 2)) * back * sm(k, .3, .7) + .0018 * np.sin(k * 21 + AA * 5) * (1 - pull)
    nape = (-.014 * np.exp(-((zz[:, None] - 1.655) / .022) ** 2) - .010 * sm(k, .70, 1)) * back if STYLE == "coif" else (-.012 * sm(k, .6, 1) * back if STYLE == "kerchief" else -.020 * sm(k, .55, 1) * back - .008 * sm(k, .7, 1))
    ZZ = zz[:, None] * np.ones_like(AA) if STYLE != "wool" else 1.838 + (1.592 + .070 * np.abs(2 * s - 1)[None] ** 2.2 - 1.838) * k
    if STYLE == "coif": wr = wr + .011 * np.exp(-((zz[:, None] - 1.690) / .024) ** 2) * back                                             # the cloth is drawn together in the nape and stands over it a little
    P = head(AA, ZZ, off + wr * np.minimum(1, side * 9) + nape + EAR(AA, ZZ) - .017 * sm(side, .30, .04) * sm(zz[:, None], 1.86, 1.80) * (STYLE != "kerchief" or sm(zz[:, None], 1.80, 1.74))); n = unit(np.stack([np.sin(AA), -np.cos(AA), 0 * AA + .05], -1)); slab(P, .0050 if STYLE == "wool" else .0030, CLOTH, "cloth", np.stack(np.broadcast_arrays(.985 - .97 * k, .01 + .98 * s[None]), -1), n)
    for e in (0, -1):                                                                                                                         # the edge by the face: rolled and sewn
        j = 0 if e == 0 else cols - 1; j2 = 3 if e == 0 else cols - 4
        if STYLE == "wool":
            for d_, r_ in ((0, .0058), (2, .0046)): jj = j + (d_ if e == 0 else -d_); tube(P[2:, jj] + n[2:, jj] * .0010, r_, TRIM, "hem", 8, 9)
            if e == 0: [tube(P[-1 - i_] + n[-1 - i_] * .0012 - Z_ * .002, q_, TRIM, "hem", 8, 9) for i_, q_ in ((0, .0062), (1, .0050))]
        else: tube(P[1:, j] - n[1:, j] * .0012, .0034, TRIM, "hem", 7, 9); stitches(P[2:, j2], n[2:, j2], TRIM, .0105, .0062, .0010)
    if STYLE == "coif":
        q = np.linspace(0, 1, 40); i = np.interp(np.full(40, 1.655), zz[::-1], np.arange(rows)[::-1])[0]; R_ = P[int(i)] + n[int(i)] * .0012; band(R_[6:-6], n[int(i)][6:-6], .0050, TRIM, "draw", 0, .0020, 4); c = R_[cols // 2]; o = n[int(i), cols // 2]                    # a drawstring in the nape, its bow
        lathe([(0, -.0065), (.0058, -.004), (.0068, 0), (.0058, .004), (0, .0065)], TRIM, c + o * .005, X_, 10, "knot")
        for sg in (1, -1): w = np.linspace(0, 1, 13); tube(c + o * .006 + X_ * sg * (.034 * np.sin(np.pi * w) ** .8)[:, None] + Z_ * (-.013 * np.sin(2 * np.pi * w) - .010 * np.sin(np.pi * w))[:, None] + o * (.006 * np.sin(np.pi * w))[:, None], .0026, TRIM, "bow", 6, 9); w = np.linspace(0, 1, 8); tube(c + o * .006 + X_ * sg * (.020 * w)[:, None] - Z_ * (.040 * w)[:, None] + o * (.010 * np.sin(w * 2))[:, None], .0024, TRIM, "bow", 6, 9)
        q = np.linspace(-1, 1, 3); C_ = P[1:-2, cols // 2 + 3]; stitches(C_[: int(i) - 2], n[1:-2, cols // 2 + 3][: int(i) - 2], TRIM, .0105, .0062, .0009)
    if STYLE == "kerchief":
        i = rows - 5; tube(P[-1] + n[-1] * .0006, .0050, SMALL, "roll", 7, 9); c = P[i, cols // 2] + n[i, cols // 2] * .010; o = n[i, cols // 2]; b_ = [P[rows - 7, j] + n[rows - 7, j] * .0035 for j in range(8, cols - 8, 4)]
        for dz in (0, .010): G = np.array(b_); G[:, 2] += dz + .006 * np.cos(np.linspace(-np.pi, np.pi, len(G))); tube(np.concatenate([G[: len(G) // 2], [c - o * .004], G[len(G) // 2 + 1:]]), .0068, SMALL, "roll", 8, 9)
        lathe([(0, -.014), (.012, -.010), (.016, 0), (.012, .010), (0, .014)], SMALL, c, unit(X_ + Z_ * .3), 12, "knot")
        for sg, ln in ((1, .085), (-1, .068)):
            w = np.linspace(0, 1, 13); C = c + o * (.004 + .016 * np.sin(w * 2.6))[:, None] + X_ * sg * (.052 * w ** .8)[:, None] - Z_ * (ln * w ** 1.3 - .012 * np.sin(np.pi * w))[:, None]; wd = .006 + .017 * w ** .8; s_ = np.linspace(-1, 1, 7); G = C[:, None] + (X_ * .9 + Z_ * sg * .45) * (s_[None] * wd[:, None])[..., None] + o * (.0050 * np.sin(s_[None] * 4 + 5 * w[:, None]))[..., None]; slab(G, .0025, CLOTH, "tail", np.stack(np.broadcast_arrays(.10 + .30 * w[:, None], .5 + .05 * s_[None] + .12 * sg), -1), np.broadcast_to(o, G.shape))
else:                                                                                                                                         # a loose cloth from under the brim down over the collar, against the sun
    lo = 1.575 if name == "copperwarden" else 1.612; a0 = 1.52; rows, cols = 24, 101; a = np.linspace(a0, TAU2 - a0, cols); s = np.linspace(-1, 1, cols); k = np.linspace(0, 1, rows)[:, None]; low = lo + (.070 * np.abs(s) ** 3 if name == "copperwarden" else .075 * np.abs(s) ** 2) + .006 * np.sin(a * 6); zz = 1.838 + (low[None] - 1.838) * k
    fold = lambda a, k: sm(k, .25, 1) * (.0080 * np.sin(a * 9 + .8 * np.sin(a * 2)) + .0040 * np.sin(a * 17 + 2 * k)) * np.minimum(1, (1 - np.abs(a - np.pi) / (np.pi - a0)) * 6 + .15) + .0016 * np.sin(k * 14 + a * 4)
    stand = (lambda a, k: np.interp(k, [0, .35, .55, .72, 1], [-.004, .000, .010, .040, .066]) * (.40 + .60 * np.exp(-((a - np.pi) / .95) ** 4))); more = 0 if name == "copperwarden" else .012; P, n = sheet(a, zz, lambda a, k: stand(a, k) + fold(a, k) + more * sm(k, .5, 1), .0030)
    tube(P[-1] - n[-1] * .0010, .0032, TRIM, "hem", 7, 9); [tube(P[1:, j] - n[1:, j] * .0010, .0032, TRIM, "hem", 7, 9) for j in (0, -1)]; stitches(P[-3], n[-3], TRIM, .0110, .0066, .0011); [stitches(P[2:-2, j], n[2:-2, j], TRIM, .0110, .0066, .0010) for j in (3, -4)]
    if name == "steppewarden":                                                                                                                # a fringe of knotted thread
        for j in np.linspace(1, cols - 2, 46): i = int(j); f_ = j - i; b = P[-1, i] * (1 - f_) + P[-1, i + 1] * f_; o = n[-1, i]; ln = rng.uniform(.020, .028); lathe([(0, -.0030), (.0030, 0), (0, .0030)], TRIM, b - Z_ * .004, seg=5, part="knot"); [tube(np.stack([b - Z_ * .005, b - Z_ * (.005 + ln * .5) + o * .001 + X_ * x * .5, b - Z_ * (.005 + ln) + X_ * x + o * rng.uniform(-.002, .003)]), [.0012, .0012, .0008], TRIM, "fringe", 4, 6) for x in (-.0018, .0018)]
    else: c0 = n; q = [P[-2, j] + n[-2, j] * .0005 for j in (14, 32, 50, 68, 86)]; [lathe([(0, -.0018), (.0062, -.0014), (.0068, .0006), (.0050, .0016), (0, .0010)], SMALL, x + Z_ * .010, n[-2, 50 if i == 2 else 14 + 18 * i], 12, "button") for i, x in enumerate(q)]
print("PARTS", {x: PART.count(x) * 2 for x in sorted(set(PART))}); new_ = build("nape")


def w(c): hd = float(sm(c.z, 1.59, 1.66)) if STYLE != "flap" else max(float(sm(c.z, 1.54, 1.66)), .35); ch = (1 - hd) * (1 - float(sm(c.z, 1.50, 1.60))) * (STYLE != "flap"); return {j: x for j, x in (("j017", hd), ("j016", 1 - hd - ch), ("j015", ch)) if x > .003}


for g in hat.vertex_groups: pass
weigh(new_, arm, w); mat = bpy.data.materials.new("m"); [o.data.materials.clear() or o.data.materials.append(mat) for o in (hat, new_)]; bpy.ops.object.select_all(action="DESELECT"); hat.select_set(True); new_.select_set(True); bpy.context.view_layer.objects.active = hat; bpy.ops.object.join()
for m in list(bpy.data.materials):
    if m is not mat: bpy.data.materials.remove(m)
mat.name = "game_material_0"; tb, _ = textured(mat, T1, 2); own = np.zeros((N, N), bool); own[: int(CLOTH[3] * N), int(CUT * N):] = True; S.out = T1; K3._light_up(mat); shade(hat, mat, T1, own, tb=tb, strength=.60, dist=.05)
a_, b_ = load(os.path.join(T1, "base_painted.png")), load(os.path.join(T1, "base_color.png")); b_ = np.where(own[..., None], b_, a_); save(b_.astype(np.float32), os.path.join(T1, "base_color.png")); tb.image.reload(); export(os.path.join(DST, "glb", "hat_rigged.glb"), [hat], arm); print("KIT hat", name, len(hat.data.vertices), "points", sum(len(p.vertices) - 2 for p in hat.data.polygons), "triangles, new", len(hat.data.polygons) - n0, "faces")
# ---- pictures, on a head of the size measured in the game's pictures (half width .098, back of the skull at y = .137)
light(); skin = []
def ball(c, r): bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=c); o = bpy.context.object; o.scale = r; [setattr(p, "use_smooth", True) for p in o.data.polygons]; skin.append(o); return o
ball((0, .012, 1.750), (.096, .125, .120)); ball((0, -.040, 1.680), (.072, .074, .080)); ball((0, -.118, 1.705), (.012, .016, .020)); [ball((sg * .100, .040, 1.705), (.010, .018, .032)) for sg in (1, -1)]; bpy.ops.mesh.primitive_cylinder_add(radius=.064, depth=.22, location=(0, .045, 1.58)); skin.append(bpy.context.object); [plain(o, (.42, .26, .18)) for o in skin]
chest = [o for o in new(os.path.join(GEAR, "flameguard", "armour", "game_chest.glb")) if o.type == "MESH"]; [setattr(o, "hide_render", True) if o.name.startswith("Ico") else plain(o, (.20, .17, .13)) for o in chest]
X = os.path.join(DST, "work", "hat_%s.png"); shoot([(X % m, d) for m, d in (("front", (.25, -1, .03)), ("tq", (.85, -.55, .06)), ("side", (-1, .15, .05)), ("back", (.35, 1, .10)))], (0, .01, 1.72), 2.0, 900); print("KIT done")
