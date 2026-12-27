"""Blender (headless), after hat_tex.py: the Copper Warden's hat: tall slouched felt, the wide brim rolled up all round and bound in leather, a beaten copper band with autumn beech leaves behind it,
a copper leaf pinned to the brim, a lantern on one side, a hand bell on the other. The scarf, the neck cloth and the lantern are the present hat's own.
  blender -b --factory-startup --python copperwarden_n/hat.py  -> copperwarden_n/glb/hat_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(ME, ".."); sys.path[:0] = [os.path.join(SETS, "kit3"), os.path.join(SETS, "harvest_b"), ME]
from workboot import *  # noqa
from hat_places import *  # noqa
import bpy
from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True); O = new(os.path.join(SETS, "copperwarden_f", "work", "hat_before", "glb", "hat_rigged.glb")); arm = next(o for o in O if o.type == "ARMATURE"); old = next(o for o in O if o.type == "MESH" and o.vertex_groups); arm.data.pose_position = "REST"; [bpy.data.objects.remove(o, do_unlink=True) for o in O if o.type == "MESH" and o is not old]
# ---- the hat's outline: crown, brim, edge, and back underneath
C, TURN = np.array([0, .012, 1.803]), Matrix.Translation((0, .012, 1.803)) @ Matrix.Rotation(math.radians(-6), 4, "X") @ Matrix.Rotation(math.radians(3), 4, "Y"); PH = np.random.default_rng(11).random(16) * TAU
OUTER = np.array([(0, .238), (.018, .237), (.037, .230), (.053, .214), (.069, .186), (.086, .143), (.102, .094), (.112, .052), (.120, .022), (.127, .005), (.142, -.004), (.166, -.008), (.190, -.004), (.209, .009), (.223, .031), (.231, .057), (.234, .082)])
def smoothline(P, m=400, r=15):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = np.linspace(0, s[-1], m); w = np.hanning(r); w /= w.sum(); Q = np.stack([np.interp(f, s, P[:, i]) for i in (0, 1)], 1); k = r // 2; pad = np.concatenate([2 * Q[:1] - Q[k:0:-1], Q, 2 * Q[-1:] - Q[-2:-k - 2:-1]]); return np.stack([np.convolve(pad[:, i], w, "valid") for i in (0, 1)], 1)
L_ = smoothline(OUTER); L_[:, 0] = np.maximum(L_[:, 0], 0); L_[0, 0] = 0; T_ = unit(np.gradient(L_, axis=0)); NN = np.stack([-T_[:, 1], T_[:, 0]], 1)          # NN looks up and out of the crown
if NN[200, 0] < 0: NN = -NN
iB = int(np.argmin(np.abs(L_[:, 0] - .1320) + (L_[:, 1] > .1))); IN = L_[iB:] - NN[iB:] * np.interp(np.arange(400 - iB), [0, 12, 400 - iB - 1], [.0060, .0060, .0052])[:, None]
rise = lambda a: 1.06 - 1.18 * np.exp(-(np.abs(np.mod(a + np.pi, TAU) - np.pi) / .78) ** 2.6) + .16 * np.exp(-((a - 1.35) / .50) ** 2) - .10 * np.exp(-((np.abs(a) - np.pi) / .7) ** 2) + .035 * np.sin(3 * a + PH[0]) + .020 * np.sin(5 * a + PH[1])


def worn(a, r, z):
    """angle (0 = in front), radius, height on the plain outline -> the hat as it is worn"""
    a, r, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float), np.asarray(z, float)); b = sm(r, .150, .205); m = rise(a); r = r + (r - .15) * b * (1 - m) * .52 * (r > .15); z = z * (1 - b) + (z + .004) * m * b - .004 * b - .012 * (1 - m) * sm(r, .19, .27) + .0035 * b * np.sin(7 * a + PH[2])
    c = 1 - sm(r, .112, .135); h = np.clip((z - .070) / .168, 0, 1.05); back = -np.cos(a); fold = np.exp(-((z - .128 - .010 * np.sin(a * 2 + 1)) / .013) ** 2) * sm(back, -.3, .8); over = np.exp(-((z - .156) / .014) ** 2) * sm(back, -.2, .8)
    r = r + c * (-.0125 * fold + .0050 * over - .0100 * np.exp(-((np.abs(a) - .62) / .30) ** 2) * sm(z, .075, .125) * (1 - .4 * sm(z, .17, .21)) + .0028 * np.sin(3 * a + 30 * z + PH[3]) * sm(z, .05, .09) + .0018 * np.sin(5 * a - 48 * z + PH[4]) * sm(z, .05, .09)) * np.minimum(1, r / .04)
    x, y = r * np.sin(a), -r * np.cos(a) * 1.06; z = z - c * .030 * h ** 1.6 - c * .014 * h ** 2 * np.clip(back, -1, 1) * r / .08; return np.stack([x - c * .016 * h ** 1.7, y + c * .070 * h ** 1.7, z], -1)


def w_(p): p = np.asarray(p, float); return (np.c_[p.reshape(-1, 3), np.ones(p.size // 3)] @ np.array(TURN).T)[:, :3].reshape(p.shape)


def outline_at(x, inner=False):
    """x = share of the way from the top to the brim's edge (inner: from the head hole to the edge) -> radius, height"""
    Q = IN if inner else L_; i = np.clip(np.asarray(x, float), 0, 1) * (len(Q) - 1); return np.interp(i, range(len(Q)), Q[:, 0]), np.interp(i, range(len(Q)), Q[:, 1])
def skin(a, x, inner=False, off=0.0):
    """a point of the hat and the way out there"""
    f = lambda a, x: w_(worn(a, *outline_at(x, inner))); e = 1e-3; p = f(a, x); n = unit(np.cross(f(a, x + e) - f(a, x - e), f(a + e, x) - f(a - e, x))); q = f(a, x + 0) - w_(worn(a, *(np.asarray(outline_at(x, inner)) - np.array([NN[int(np.clip(x, 0, 1) * 399)] if not inner else NN[iB + int(np.clip(x, 0, 1) * (399 - iB))]]).T[:, 0] * .002))); n = n if n @ q > 0 else -n; n = -n if inner else n; return p + n * off, n


a = np.linspace(-np.pi, np.pi, 141); K1 = np.r_[np.linspace(0, .10, 7), np.linspace(.10, 1, 58)[1:]]; ro, zo = outline_at(K1); ri, zi = outline_at(np.linspace(1, 0, 24), True); mid = (np.array([ro[-1], zo[-1]]) + np.array([ri[0], zi[0]])) / 2 + np.array(T_[-1]) * .0022
R, Zz = np.r_[ro, mid[0], ri], np.r_[zo, mid[1], zi]; s = np.r_[0, np.cumsum(np.hypot(np.diff(R), np.diff(Zz)))]; s = 1 - s / s[-1]; P = w_(worn(a[None], R[:, None], Zz[:, None])); UVh = np.stack(np.broadcast_arrays(FELT[0] + (FELT[2] - FELT[0]) * (.001 + .998 * (a[None] + np.pi) / TAU), FELT[1] + (FELT[3] - FELT[1]) * (.002 + .996 * s[:, None])), -1); grid(P, UVh, "felt")
# ---- the brim's edge bound in leather, sewn over with thread
E = w_(worn(a, mid[0], mid[1])); tube(E, .0056, STRIP, "binding", 9, 1 / .55)
for inner in (False, True):
    Q = [skin(x, .962 if not inner else .935, inner, .0004) for x in np.linspace(-np.pi, np.pi, 181)]; stitches(np.array([q[0] for q in Q]), np.array([q[1] for q in Q]), THREAD, .0120, .0078, .0011)
# ---- the band: beaten copper round the crown, its ends lapped and riveted, both its edges rolled
iL = int(np.argmin(L_[:, 1]))
def xz(z): return float(np.interp(-z, -L_[20:iL, 1], np.arange(20, iL))) / 399
b0, b1 = .054, .0150; zz = np.linspace(b0, b1, 7); aa = np.linspace(-np.pi, np.pi, 121) + 1.62; lift = .0034 + np.interp(np.arange(121), [0, 1, 6, 9], [.0030, .0030, .0030, 0]); G, Nn = np.zeros((7, 121, 3)), np.zeros((7, 121, 3)); rr = np.array([np.interp(xz(z) * 399, range(400), L_[:, 0]) for z in zz])
G = w_(worn(aa[None], rr[:, None] + lift[None] + .0010 * np.cos(np.linspace(-1, 1, 7) * 1.5)[:, None], zz[:, None])); Nn = unit(G - np.array([0, 0, 0]) - np.stack([np.broadcast_to(C[i], G.shape[:2]) for i in range(3)], -1)); Nn[..., 2] = .10; slab(G, .0022, BAND, "band", np.stack(np.broadcast_arrays(np.linspace(.002, .998, 121)[None], .97 - .94 * np.linspace(0, 1, 7)[:, None]), -1), unit(Nn))
for i in (0, -1): tube(G[i] + unit(Nn[i]) * .0004, .0021, COPPER, "rim", 7, 9)
tube(G[:, 0] + unit(Nn[:, 0]) * .0003, .0017, COPPER, "rim", 6, 9)
for i in (1.4, 4.6): p, m = (G[int(i), 3] + G[int(i) + 1, 3]) / 2, unit(Nn[3, 3]); lathe([(.0050, 0), (.0046, .0018), (.0026, .0034), (0, .0038)], COPPER, p, m, 11, "rivet")


# ---- leaves
def leaf(p, d, n, ln, wd, place, bend=.25, cup=.25, wave=.0, thick=.0010, rows=29, cols=11, twist=0.0, stalk=.02, flat=False):
    """a beech leaf from p along d, its upper side towards n: puckered between its veins, the edge in small waves; bend = how far its tip turns away from n"""
    d = unit(d); n = np.asarray(n, float); n = unit(n - d * n.dot(d)); x = np.cross(d, n); k = np.linspace(0, 1, rows)[:, None]; q = np.linspace(-1, 1, cols)[None]; env = np.clip(np.sin(np.pi * np.clip(k, 0, 1) ** .80), 0, 1) ** .72 * (1 - .18 * k); z = (k - np.abs(q) * .30) * VEINS * 1.15; w = np.abs(np.sin(np.pi * z)); half = wd / 2 * np.maximum(env * (1 - .055 * (1 - w) * np.abs(q)), .012)
    out = ln * (-bend * k ** 2.0) - cup * half * np.abs(q) ** 1.6 * (1 - .5 * k) + wd * .030 * (w - .5) * np.minimum(np.abs(q) * 2.2, 1) * np.minimum(env * 1.5, 1) * (0 if flat else 1) + wd * wave * np.sin(q * 2.2 + 5 * k) * np.abs(q); tw = twist * k; X_a = x * np.cos(tw)[..., None] + n * np.sin(tw)[..., None]
    P = np.asarray(p, float) + d * (ln * (k - .35 * abs(bend) * k ** 3))[..., None] + X_a * (half * q)[..., None] + n * out[..., None]; uv = np.stack(np.broadcast_arrays(.5 + .49 * q, .985 - .97 * k), -1); slab(P, thick, place, "leaf", uv, np.broadcast_to(n, P.shape)); M = P[:, cols // 2] + n * thick * .2; tube(M[:-2], np.linspace(.0013, .0005, rows)[:-2] * (ln / .09), place, "midrib", 5, 9)
    if stalk: y = np.linspace(0, 1, 7)[:, None]; tube(np.asarray(p) - d * stalk * (1 - y) - n * (.10 * stalk * (1 - y) ** 2), .0012 * (ln / .09) ** .5, HUSK, "stalk", 6, 9)
    return P


def crown(a, z, off): return w_(worn(a, np.interp(xz(z) * 399, range(400), L_[:, 0]) + off, z))
Zp = np.array([0, .10, 1.0])
for a0, z0, out, side, up, ln, wd, i, bend, tw in ((-.70, .030, .0062, -.42, 1.0, .108, .068, 0, -.10, .30), (-.98, .026, .0070, .10, 1.0, .122, .074, 1, -.16, -.25), (-1.26, .028, .0062, .55, .95, .100, .064, 2, -.10, .20), (-.50, .024, .0085, -1.05, .62, .078, .050, 1, .05, .2), (-1.50, .022, .0088, 1.05, .55, .080, .052, 0, .06, -.2)):
    p = crown(a0, z0, out); o = unit(np.array([math.sin(a0), -math.cos(a0), 0])); t = np.array([math.cos(a0), math.sin(a0), 0]); leaf(p, Zp * up - t * side + o * .30, o * .55 - Y_ * .85 + Zp * .10 + t * .12 * (1 if i else -1), ln, wd, LEAVES[i], bend, .28, .05, .0010, twist=tw, stalk=.012)
for a0, z0, sz in ((-.86, .034, .0125), (-1.10, .019, .0115)):                                                                               # two husks of beech nuts, open in four
    p = crown(a0, z0, .0085); o = unit(np.array([math.sin(a0), -math.cos(a0), .35])); e1 = unit(np.cross(o, Z_)); e2 = np.cross(o, e1); lathe([(0, -.4 * sz), (.45 * sz, -.2 * sz), (.60 * sz, .25 * sz), (.42 * sz, .75 * sz), (0, 1.0 * sz)], COPPER, p, o, 9, "nut")
    for j in range(4): q = j * np.pi / 2 + .5; v = e1 * math.cos(q) + e2 * math.sin(q); y = np.linspace(0, 1, 7)[:, None]; mid_ = p + v * (sz * (.25 + 1.0 * np.sin(y * 1.9) * .85)) + o * (sz * (-.45 + 1.75 * y)); s_ = np.linspace(-1, 1, 5); g = np.cross(o, v); H_ = mid_[:, None] + g * (s_[None] * sz * .62 * np.sin(np.pi * np.clip(.18 + .78 * y, 0, 1)))[..., None] - v * (s_[None] ** 2 * sz * .22)[..., None]; slab(H_, .0014, HUSK, "husk", None, np.broadcast_to(v, H_.shape))
    for _ in range(20): q = rng.uniform(0, TAU); v = e1 * math.cos(q) + e2 * math.sin(q); y = rng.uniform(.1, .8); b = p + v * sz * (.25 + .85 * math.sin(y * 1.9)) + o * sz * (-.45 + 1.75 * y); tube(np.stack([b, b + (v + o * .4) * .0028, b + (v + o * .9) * .0050]), [.0008, .0006, .0004], HUSK, "bristle", 4, 9)
# ---- a leaf of copper pinned on the turned-up brim, the wearer's left
for x, turn_, ln in ((.98, .30, .088),):
    p, n = skin(x, .60, True, .0050); q1, _ = skin(x, .92, True, .0050); up = unit(q1 - p); t = unit(np.cross(n, up)); d = unit(up * math.cos(turn_) + t * math.sin(turn_)); leaf(p - up * .010, d, n, ln, ln * .66, COPPER_LEAF, -.16, .10, 0, .0018, stalk=.012); c, _ = skin(x, .74, True, .0072); lathe([(.0044, 0), (.0040, .0016), (.0022, .0030), (0, .0033)], COPPER, c, n, 10, "rivet")


# ---- what hangs from the brim
def eye(a0, x):
    """a riveted eye under the brim; returns where its ring hangs"""
    p, n = skin(a0, x, True, .0002); lathe([(.0066, 0), (.0062, .0016), (.0034, .0024), (0, .0026)], COPPER, p, n, 12, "rivet"); c = p + n * .0040 - Z_ * .0040; o = unit(np.array([math.sin(a0), -math.cos(a0), 0])); q = np.linspace(0, TAU, 15); tube(c + o * (.0052 * np.cos(q))[:, None] + Z_ * (.0052 * np.sin(q))[:, None], .0010, COPPER, "ring", 6, 9); return c - Z_ * .0052
HL, HB = eye(1.22, .66), eye(-1.30, .66)
y = np.linspace(0, 1, 9)[:, None]; tube(HB + Z_ * .001 - Z_ * (.016 * y) + X_ * (.0007 * np.sin(y * 9)), .0013, STRIP, "thong", 6, 9); B = HB - Z_ * .016      # the bell
q = np.linspace(0, TAU, 17); tube(B + X_ * (.0060 * np.cos(q))[:, None] + Z_ * (.0060 * np.sin(q) - .0052)[:, None], .0014, COPPER, "loop", 7, 9); B = B - Z_ * .0105
lathe([(0, 0), (.0050, -.0008), (.0086, -.0036), (.0104, -.0085), (.0112, -.0150), (.0126, -.0215), (.0152, -.0270), (.0176, -.0300), (.0180, -.0318), (.0168, -.0322)], COPPER, B, (0, 0, 1), 24, "bell"); n0 = len(F); lathe([(.0168, -.0322), (.0140, -.0275), (.0112, -.0215), (.0098, -.0150), (.0085, -.0070), (0, -.0040)], COPPER, B, (0, 0, 1), 24, "bell")
for i in range(n0, len(F)): F[i], U[i] = F[i][::-1], U[i][::-1]                                                             # its inside looks inwards
for z, r in ((-.0112, .0113), (-.0262, .0152)): q = np.linspace(0, TAU, 25); tube(B + np.stack([r * np.sin(q), r * np.cos(q), 0 * q + z], -1), .0008, COPPER, "ring", 5, 9)
tube(np.stack([B - Z_ * z for z in (.006, .018, .030)]), .0011, COPPER, "clapper", 6, 9); lathe([(0, -.0045), (.0032, -.0032), (.0044, 0), (.0032, .0032), (0, .0045)], COPPER, B - Z_ * .0335, (0, 0, 1), 10, "clapper")
print("PARTS", {x: PART.count(x) * 2 for x in sorted(set(PART))}); hat = build("hat")
# ---- the present hat: only the scarf, the neck cloth and one lantern stay; its picture is the left half
me = old.data; mw = old.matrix_world.copy(); b = bmesh.new(); b.from_mesh(me); W = np.array([mw @ v.co for v in b.verts]); key = np.unique(np.round(W, 5), axis=0, return_inverse=True)[1].ravel(); par = np.arange(key.max() + 1)
def root(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for e in b.edges: x, y = root(key[e.verts[0].index]), root(key[e.verts[1].index]); par[x] = y
comp = np.array([root(k) for k in key]); uvl = b.loops.layers.uv.active; keep = np.zeros(len(W), bool); cand = []; lamp = np.zeros(len(W), bool); u_ = np.zeros(len(W)); b.verts.ensure_lookup_table()
for f in b.faces:
    for l in f.loops: u_[l.vert.index] = l[uvl].uv.x
for c in np.unique(comp):
    m = comp == c; q = W[m]; lo, hi = q.min(0), q.max(0); r = np.hypot(q[:, 0], q[:, 1])
    if u_[m].min() > .78 or hi[2] < 1.64: keep[m] = True
    elif lo[0] > .17 and (hi - lo).max() < .075 and hi[2] < 1.785 and q[:, 1].mean() < 0 and lo[2] > 1.60: lamp[m] = True; cand.append((m.sum(), m))
big_ = max(cand, key=lambda x: x[0])[1]; ax_ = (W[big_].min(0) + W[big_].max(0)) / 2
for n_, m in cand:
    if np.hypot(*(W[m] - ax_)[:, :2].T).max() > .024: lamp[m] = False
print("KEPT", keep.sum(), "lamp", lamp.sum(), W[lamp].min(0).round(3), W[lamp].max(0).round(3)); top = W[lamp][W[lamp][:, 2].argmax()]
lc = np.array([(W[lamp][:, 0].min() + W[lamp][:, 0].max()) / 2, (W[lamp][:, 1].min() + W[lamp][:, 1].max()) / 2, 0]); mv = HL + Z_ * .0015 - np.array([top[0], top[1], W[lamp][:, 2].max()]); inv = mw.inverted()
for i in np.flatnonzero(lamp): b.verts[i].co = inv @ Vector(W[i] + mv)
bmesh.ops.delete(b, geom=[v for v in b.verts if not (keep[v.index] or lamp[v.index])], context="VERTS"); b.to_mesh(me); b.free(); me.update()
for o, k in ((old, 0), (hat, .5)): l = o.data.uv_layers[0]; l.name = "UVMap"; q = np.empty(len(l.data) * 2, np.float32); l.data.foreach_get("uv", q); q = q.reshape(-1, 2); q[:, 0] = np.clip(q[:, 0], .0005, .9995) * .5 + k; l.data.foreach_set("uv", q.ravel())
weigh(hat, arm, lambda c: {"j017": 1.0}); mat = bpy.data.materials.new("game_material_0"); [o.data.materials.clear() or o.data.materials.append(mat) for o in (old, hat)]; bpy.ops.object.select_all(action="DESELECT"); old.select_set(True); hat.select_set(True); bpy.context.view_layer.objects.active = old; bpy.ops.object.join()
for m in list(bpy.data.materials):
    if m is not mat: bpy.data.materials.remove(m)
mat.name = "game_material_0"; textured(mat, os.path.join(ME, "tex_src", "hat"), 2); os.makedirs(os.path.join(ME, "glb"), exist_ok=True); export(os.path.join(ME, "glb", "hat_rigged.glb"), [old], arm); print("KIT hat", len(old.data.vertices), "points", sum(len(p.vertices) - 2 for p in old.data.polygons), "triangles")
