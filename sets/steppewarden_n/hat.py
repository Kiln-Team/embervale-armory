"""Blender (headless), after hat_tex.py: the Steppe Warden's rider's hat: a tall pointed crown of four panels of white felt with ram's horns sewn on, a dark fur brim turned up, low over the face and high at the
sides, a woven band, a braided cord, a bronze button with a red horsehair tassel, a hawk's feather, one lantern on the cord's end. The scarf, the neck cloth and the lantern are the present hat's own.
  blender -b --factory-startup --python steppewarden_n/hat.py  -> steppewarden_n/glb/hat_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(ME, ".."); sys.path[:0] = [ME, os.path.join(SETS, "kit3"), os.path.join(SETS, "harvest_b")]
from workboot import *  # noqa
import hat_places
from hat_places import *  # noqa
import bpy
from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True); KEPT = os.path.join(SETS, "steppewarden_f", "work", "hat_before", "glb", "hat_rigged.glb"); O = new(KEPT if os.path.exists(KEPT) else os.path.join(SETS, "steppewarden_f", "glb", "hat_rigged.glb")); arm = next(o for o in O if o.type == "ARMATURE"); old = next(o for o in O if o.type == "MESH" and o.vertex_groups); arm.data.pose_position = "REST"; [bpy.data.objects.remove(o, do_unlink=True) for o in O if o.type == "MESH" and o is not old]
C0 = np.array([0, .012, 1.803]); TURN = Matrix.Translation(Vector(C0)) @ Matrix.Rotation(math.radians(-6), 4, "X"); M4 = np.array(TURN); PH = np.random.default_rng(21).random(12) * TAU; Zp = Z_
def w_(p): p = np.asarray(p, float); return (np.c_[p.reshape(-1, 3), np.ones(p.size // 3)] @ M4.T)[:, :3].reshape(p.shape)
def smoothline(P, m=300, r=15):
    P = np.array(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = np.linspace(0, s[-1], m); w = np.hanning(r); w /= w.sum(); Q = np.stack([np.interp(f, s, P[:, i]) for i in (0, 1)], 1); k = r // 2; pad = np.concatenate([2 * Q[:1] - Q[k:0:-1], Q, 2 * Q[-1:] - Q[-2:-k - 2:-1]]); return np.stack([np.convolve(pad[:, i], w, "valid") for i in (0, 1)], 1)
L_ = smoothline(hat_places.CROWN); L_[:, 0] = np.maximum(L_[:, 0], 0); L_[0, 0] = 0
r_at = lambda z: np.interp(-np.asarray(z, float), -L_[:, 1], L_[:, 0])


def crown(a, z, off=0.0):
    """a point of the crown: angle (0 = in front, + to the wearer's left), height on the plain outline, how far out"""
    a, z, off = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float), np.asarray(off, float)); h = np.clip(z / .262, 0, 1); k4 = np.mod(a + np.pi / 4, np.pi / 2) - np.pi / 4; r = r_at(z); seam_ = np.exp(-((np.pi / 4 - np.abs(k4)) * np.maximum(r, .01) / .0085) ** 2); soft_ = np.minimum(1, r / .05)
    r = r * (1 + .030 * np.cos(2 * k4) * sm(h, .10, .45) * soft_) - .0024 * seam_ * soft_ + (.0022 * np.sin(3 * a + 22 * z + PH[0]) + .0016 * np.sin(5 * a - 40 * z + PH[1]) - .0042 * np.exp(-((z - .155) / .020) ** 2) * np.exp(-((np.mod(a - 2.3 + np.pi, TAU) - np.pi) / .8) ** 2)) * soft_ * sm(z, .095, .125) + off
    return w_(np.stack([r * np.sin(a) - .006 * h ** 2, -r * np.cos(a) * 1.06 + .020 * h ** 2.2, z], -1))
def out_(a, z): e = 1e-3; n = unit(np.cross(crown(a + e, z) - crown(a - e, z), crown(a, z + e) - crown(a, z - e))); return n if n @ np.array([math.sin(a), -math.cos(a), .2]) > 0 else -n


# ---- the crown, felt, with its lining inside the lower edge
a = np.linspace(-np.pi, np.pi, 89); zz = L_[np.linspace(0, 299, 27).astype(int), 1]; P = crown(a[None], zz[:, None]); inner = np.stack([crown(a, z, -t) for z, t in ((-.0140, .0028), (.004, .0040), (.050, .0042), (.090, .0042))])
vv = np.r_[(zz + .014) / .276, .004, .03, .16, .28]; grid(np.concatenate([P, inner]), np.stack(np.broadcast_arrays(FELT[0] + (FELT[2] - FELT[0]) * (.001 + .998 * (a[None] + np.pi) / TAU), FELT[1] + (FELT[3] - FELT[1]) * (.002 + .996 * vv[:, None])), -1), "felt")


def braid(C, N_, r, places, pitch=.020, sides=6, ends=1.0):
    """three strands laid over one another along C; N_ = outwards"""
    C = np.asarray(C, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; m = max(int(s[-1] / pitch * 5), 8); x = np.linspace(0, s[-1], m); Q = np.stack([np.interp(x, s, C[:, i]) for i in range(3)], 1); n = np.broadcast_to(np.asarray(N_, float), C.shape); n = unit(np.stack([np.interp(x, s, n[:, i]) for i in range(3)], 1)); b = unit(np.cross(n, unit(np.gradient(Q, axis=0))))
    for k, pl in enumerate(places): ph = x / pitch * TAU / 1.0 + k * TAU / 3; tube(Q + b * (r * 1.05 * np.sin(ph))[:, None] + n * (r * .50 * np.sin(2 * ph))[:, None], r * .72, pl, "braid", sides, 9)


# ---- a dark braid over each seam, from the band to the button
for k in range(4): q = np.pi / 4 + k * np.pi / 2; z = np.linspace(.094, .2555, 26); braid(crown(np.full(26, q), z, .0012), np.array([out_(q, x) for x in z]), .0028, (DARK_, DARK_, RED_), .024, 4)
# ---- the woven band
b0, b1 = .0950, .0560; aa = np.linspace(-np.pi, np.pi, 91) + 1.75; z = np.linspace(b0, b1, 5); lift = .0030 + np.interp(np.arange(91), [0, 1, 4, 6], [.0026, .0026, .0026, 0]); G = crown(aa[None], z[:, None], lift[None] + .0010 * np.sin(np.linspace(0, np.pi, 5))[:, None]); Nn = np.broadcast_to(np.stack([np.sin(aa), -np.cos(aa), .35 + 0 * aa], -1), G.shape)
slab(G, .0024, BAND, "band", np.stack(np.broadcast_arrays(np.linspace(.002, .998, 91)[None], .985 - .97 * np.linspace(0, 1, 5)[:, None]), -1), Nn)
for i, pl in ((-1, DARK_),): tube(G[i] + unit(Nn[i]) * .0003, .0018, pl, "piping", 4, 9)


# ---- the brim: turned up all round, low in front, high at the sides; leather-stiff inside, fur outside
W_ = lambda x: np.mod(x + np.pi, TAU) - np.pi
def high(a): x = np.abs(W_(a)); return .034 + .052 * sm(x, .52, 1.12) - .026 * sm(x, 1.55, 2.7) + .002 * np.sin(4 * a + PH[2])
SEC = np.array([(.0, .0), (.35, .10), (.75, .30), (.96, .58), (1.0, .82), (.90, .97), (.68, 1.0), (.46, .90), (.34, .62), (.20, .30)])   # its section: how far out, how high (share of the brim's own)
def brim(a, i_or_s):
    """section: 0 the crown's edge, up the outer side, over the top, down inside"""
    s = np.asarray(i_or_s, float) * (len(SEC) - 1); o, u = np.interp(s, range(len(SEC)), SEC[:, 0]), np.interp(s, range(len(SEC)), SEC[:, 1]); a, o, u = np.broadcast_arrays(np.asarray(a, float), o, u); H = high(a); wide = .027 + .080 * H; r = .1290 + o * wide + .0016 * np.sin(6 * a + PH[3]) * o; zz = -.016 + u * (H + .016) + .0; return w_(np.stack([r * np.sin(a), -r * np.cos(a) * 1.06, zz], -1))
ab, sb = np.linspace(-np.pi, np.pi, 73), np.linspace(0, 1, 15); G = brim(ab[None], sb[:, None]); u = (np.linspace(0, 1, 73) * 3) % 2; u = np.where(u < 1, u, 2 - u); vq = (sb * 1.4) % 2; vq = np.where(vq < 1, vq, 2 - vq); grid(G, np.stack(np.broadcast_arrays(FUR[0] + (FUR[2] - FUR[0]) * (.02 + .96 * u[None]), FUR[1] + (FUR[3] - FUR[1]) * (.97 - .94 * vq[:, None])), -1), "fur ground")
g = np.random.default_rng(31); FURP, FURN = [], []
def strand(p, n, d, ln, wd, two, soft_n):
    """one lock of hair; it is lit like the brim under it (soft_n), so the fur reads as one soft body"""
    d = unit(d); m = unit(n - d * (n @ d)); s = np.cross(d, m); k = np.linspace(0, 1, 4)[:, None]; way = g.normal() * .34; C = p + d * ln * k + m * ln * (.20 * k - .34 * k ** 2) + s * ln * way * k ** 2; w = wd * np.array([.80, .92, .60, .05]); q = np.array([-1, 0, 1.]); G = C[:, None] + s * (w[:, None] * q)[..., None] - m * (.55 * w[:, None] * np.abs(q))[..., None]
    u0 = g.uniform(.05, .70); uv = np.stack(np.broadcast_arrays(TUFT[0] + (TUFT[2] - TUFT[0]) * (u0 + .12 * (q[None] + 1)), TUFT[1] + (TUFT[3] - TUFT[1]) * (.985 - .97 * k)), -1); nn = np.broadcast_to(m, G.shape); face(G, uv, nn, "fur"); FURP.append(G.reshape(-1, 3)); f = unit(soft_n + m * .42 + d * (.25 * k[:, None] - .05) + s * (q[None, :, None] * .22)); FURN.append(f.reshape(-1, 3))
    if two: H_ = G - m * .0004; face(H_, uv, -nn, "fur"); FURP.append(H_.reshape(-1, 3)); FURN.append(f.reshape(-1, 3))
for s0, gap, ln, wd, two in ((.08, .0085, .017, .0036, True), (.17, .0080, .022, .0038, False), (.26, .0076, .025, .0040, False), (.35, .0073, .027, .0040, False), (.44, .0068, .027, .0038, False), (.53, .0066, .025, .0036, True), (.62, .0072, .020, .0034, True), (.72, .0100, .016, .0034, False)):
    n_ = int(TAU * .165 / gap)
    for i in range(n_):
        x = -np.pi + (i + g.uniform(.05, .95)) / n_ * TAU; s1 = max(s0 + g.normal() * .024, .05)
        if abs(x) > .95 and s1 < .15: continue                       # behind, the neck cloth is there
        p = brim(x, s1); up = unit(brim(x, s1 + .02) - brim(x, s1 - .02)); t = unit(brim(x + .01, s1) - brim(x - .01, s1)); n = np.cross(up, t); mid = brim(x, .72) * .5 + brim(x, .2) * .5; n = n if n @ (p - mid) > 0 else -n
        d = up * (1 if s0 > .10 else -.8) + n * g.uniform(.16, .46) + t * (g.normal() * .20 + .16 * math.sin(3 * x + 5 * s1)); strand(p - n * .0014, n, d, ln * g.uniform(.72, 1.15) * (.78 + .26 * high(x) / .08), wd * g.uniform(.8, 1.2), two, n)


# ---- the braided cord over the band, knotted on the wearer's left; one end short with a tassel, the other over the brim with the lantern
AK = 1.18; q = np.linspace(-np.pi, np.pi, 90) + AK; braid(crown(q, .0990, .0042), np.stack([np.sin(q), -np.cos(q), .4 + 0 * q], -1), .0033, (RED_, OCHRE_, CREAM_), .028, 4)
K0, NK = crown(AK, .0985, .0085), out_(AK, .0985); t = unit(np.cross(NK, Zp))
for s_, r_ in ((1, .0085), (-1, .0068)): y = np.linspace(0, TAU, 19); tube(K0 + t * (s_ * .0035 + r_ * np.cos(y))[:, None] + Zp * (r_ * .8 * np.sin(y))[:, None] + NK * (.0024 * np.sin(2 * y) * s_)[:, None], .0030, (RED_, OCHRE_)[s_ < 0], "knot", 7, 9)
def tassel(p, L, r, place, wrap=OCHRE_, count=22, d=(0, 0, -1), seed=0):
    k = np.random.default_rng(seed); d = unit(np.array(d, float)); e1 = unit(np.cross(d, (.3, 1, .1))); e2 = np.cross(d, e1); lathe([(0, -.001), (r * .55, .0005), (r * .72, r * .8), (r * .60, r * 1.5), (r * .78, r * 2.0), (r * .9, r * 3.2), (0, r * 3.4)], place, p, d, 10, "tassel")
    y = np.linspace(0, TAU * 2.5, 31); tube(p + d * (r * 1.5 + (y / y[-1] - .5) * r * .5)[:, None] + e1 * (r * .70 * np.cos(y))[:, None] + e2 * (r * .70 * np.sin(y))[:, None], r * .14, wrap, "wound", 5, 9)
    for i in range(count):
        f, ro = k.uniform(0, TAU), r * .75 * math.sqrt(k.random()); v = e1 * math.cos(f) + e2 * math.sin(f); x = np.linspace(0, 1, 6)[:, None]; l = L * k.uniform(.84, 1.06); tube(p + d * (r * 1.7 + l * x) + v * (ro + r * .55 * x ** .7 * k.uniform(.5, 1.2)) + np.array([0, 0, -1.]) * (l * .10 * x ** 2) + v * .0010 * np.sin(6 * x + f), np.array([.0013, .0014, .0014, .0013, .0011, .0005]) * (r / .006) ** .5, place, "threads", 4, 6)
# the short end
C = np.stack([K0 - Zp * .004 + t * .004, K0 - Zp * .018 + t * .010 + NK * .012, K0 - Zp * .034 + t * .014 + NK * .030]); pass
top_at = lambda a_: brim(a_, .60)
def over(a_, down):
    """a line from the knot over the brim's fur and down outside"""
    o = np.array([math.sin(a_), -math.cos(a_), 0]); e = brim(a_, .62) + Zp * .0080; f = brim(a_, .40) + o * .0135; return smoothline3(np.array([K0 + NK * .002, K0 * .45 + e * .55 + Zp * .006, e + o * .004, f, f * [1, 1, 0] + Zp * (e[2] - down)]))
def smoothline3(P, m=40):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = np.linspace(0, s[-1], m); Q = np.stack([np.interp(f, s, P[:, i]) for i in range(3)], 1)
    for _ in range(14): Q[1:-1] = .5 * Q[1:-1] + .25 * (Q[2:] + Q[:-2])
    return Q
for a_, down in ((1.50, .066), (.98, .046)):
    Q = over(a_, down); o = np.array([math.sin(a_), -math.cos(a_), .3]); braid(Q, o, .0025, (RED_, OCHRE_, CREAM_), .020, 4)
    if a_ > 1.2: HL = Q[-1]; lathe([(0, .0062), (.0040, .0050), (.0060, .0018), (.0060, -.0018), (.0040, -.0050), (0, -.0062)], BRONZE, HL, (0, 0, 1), 12, "bead"); y = np.linspace(0, TAU, 15); HL = HL - Zp * .0100; tube(HL + np.array([0, 1, 0]) * (.0046 * np.cos(y))[:, None] + Zp * (.0046 * np.sin(y))[:, None], .0010, BRONZE, "ring", 6, 9); HL = HL - Zp * .0046
    else: lathe([(0, .0052), (.0036, .0042), (.0052, .0015), (.0052, -.0015), (.0036, -.0042), (0, -.0052)], BRONZE, Q[-1], (0, 0, 1), 12, "bead"); tassel(Q[-1] - Zp * .0050, .026, .0052, HAIR, seed=4)
# ---- the button on the tip and the horsehair from under it, down the wearer's left side of the crown towards the back
top = crown(0, .2620); ax = unit(top - crown(0, .20) * [0, 1, 1] - [crown(0, .20)[0] * 0, 0, 0]); ax = unit(np.array([-.03, .16, 1.])); lathe([(.0170, -.0100), (.0176, -.0070), (.0150, -.0035), (.0118, -.0010), (.0105, .0010), (.0118, .0026), (.0104, .0044), (.0060, .0056), (.0052, .0074), (.0082, .0100), (.0096, .0140), (.0082, .0180), (.0046, .0206), (.0020, .0226), (0, .0232)], BRONZE, top, ax, 20, "button")
for f in np.linspace(0, TAU, 11)[:-1]: e1 = unit(np.cross(ax, X_)); e2 = np.cross(ax, e1); lathe([(.0021, -.0008), (.0016, .0010), (0, .0015)], BRONZE, top - ax * .0058 + (e1 * math.cos(f) + e2 * math.sin(f)) * .0166, unit(e1 * math.cos(f) + e2 * math.sin(f) + ax * .5), 7, "bead")
for i in range(56):
    x = np.linspace(0, 1, 8); a1 = 1.95 + g.normal() * .36; l = g.uniform(.72, 1.0); z = .250 - .128 * l * x ** 1.05; a_ = 1.95 + (a1 - 1.95) * (.55 + .75 * x) + g.normal() * .05 + .10 * np.sin(4 * x + g.uniform(0, 6)) * x; off = .0030 + .0060 * g.random() * np.sin(np.pi * np.clip(x * .8 + .12, 0, 1)) + .0045 * x; Q = crown(a_, z, off); Q[0] = Q[0] * .6 + (top - ax * .006) * .4; tube(Q, .0023 * np.array([.7, 1, 1.1, 1.05, 1, .85, .6, .2]) * g.uniform(.8, 1.2), HAIR, "horsehair", 3, 5)
y = np.linspace(0, 1, 9); p0 = crown(1.95 + np.linspace(-.62, .62, 9), .2360, .0075)
# ---- the hawk's feathers behind the band, on the wearer's right
def quill(p, d, n, ln, wd, bend, seed):
    k = np.linspace(0, 1, 17)[:, None]; q = np.linspace(-1, 1, 7)[None]; d = unit(d); n = unit(n - d * (n @ d)); x = np.cross(d, n); env = np.interp(k, [0, .10, .20, .50, .80, .92, .98, 1], [.04, .08, .62, .95, 1, .74, .36, .05]); rag = 1 - .05 * (np.sin(37 * k + seed) > .75) * np.abs(q); G = np.asarray(p) + d * (ln * (k - .20 * bend ** 2 * k ** 3))[..., None] + n * (-ln * bend * k ** 2 * .5 - .22 * wd * env * np.abs(q) ** 1.6 + .012 * wd * np.sin(20 * k))[..., None] + x * (wd / 2 * env * q * rag * np.where(q < 0, .82, 1.12))[..., None]
    uv = np.stack(np.broadcast_arrays(.5 + .485 * q, .985 - .97 * k), -1); slab(G, .0009, PLUME, "feather", uv, np.broadcast_to(n, G.shape)); tube(G[:-1, 3] + n * .0004, np.linspace(.0017, .0005, 16), CREAM_, "shaft", 5, 9)
for a0, z0, up, side, back, ln, wd, bd, sd in ((-1.28, .060, 1.0, -.30, .34, .210, .036, .30, 1), (-1.02, .060, 1.0, -.42, .02, .150, .031, .26, 2)):
    o = np.array([math.sin(a0), -math.cos(a0), 0]); quill(crown(a0, z0, .0068), Zp * up + X_ * side + Y_ * back, o * .75 - Y_ * .65, ln, wd, bd, sd)
p, n = crown(-1.15, .076, .0068), out_(-1.15, .076); lathe([(.0150, -.0010), (.0152, .0006), (.0140, .0022), (.0122, .0018), (.0104, .0014), (.0092, .0030), (.0058, .0052), (0, .0060)], BRONZE, p, n, 22, "brooch")
for f in np.linspace(0, TAU, 13)[:-1]: e1 = unit(np.cross(n, Zp)); e2 = np.cross(n, e1); lathe([(.0018, 0), (.0014, .0014), (0, .0018)], BRONZE, p + n * .0012 + (e1 * math.cos(f) + e2 * math.sin(f)) * .0126, n, 7, "bead")
print("PARTS", {x: PART.count(x) * 2 for x in sorted(set(PART))}); hat = build("hat")
def soften(o):
    """the locks take the way the brim looks for their light"""
    from mathutils.kdtree import KDTree
    P_, N_ = np.concatenate(FURP), np.concatenate(FURN); kd = KDTree(len(P_)); [kd.insert(p, i) for i, p in enumerate(P_)]; kd.balance(); me = o.data; mw = o.matrix_world; iv = np.array(mw.to_3x3().inverted()); hit = {}
    for v in me.vertices:
        c, i, far = kd.find(mw @ v.co)
        if far < 2e-5: hit[v.index] = unit(iv @ N_[i])
    L = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", L); L = L.reshape(-1, 3); vi = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", vi)
    for l, v in enumerate(vi):
        if v in hit: L[l] = hit[v]
    me.normals_split_custom_set(L.tolist()); print("KIT softened", len(hit), "points of", len(P_))
# ---- the present hat: only the scarf, the neck cloth and one lantern stay; its picture is the left half
me = old.data; mw = old.matrix_world.copy(); b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); W = np.array([mw @ v.co for v in b.verts]); key = np.unique(np.round(W, 5), axis=0, return_inverse=True)[1].ravel(); par = np.arange(key.max() + 1)
def root(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for e in b.edges: x, y = root(key[e.verts[0].index]), root(key[e.verts[1].index]); par[x] = y
comp = np.array([root(k) for k in key]); keep, lamp = np.zeros(len(W), bool), np.zeros(len(W), bool)
for c in np.unique(comp):
    m = comp == c; q = W[m]; lo, hi = q.min(0), q.max(0)
    if lo[0] > .200 and hi[0] < .285 and lo[1] > -.215 and hi[1] < -.145 and hi[2] < 1.76 and lo[2] > 1.60: lamp[m] = hi[2] < 1.7375
    elif hi[2] < 1.70 and np.abs(q[:, 0]).max() < .24 and not (np.abs(q[:, 0]).min() > .19 and q[:, 1].max() < -.14): keep[m] = True
    elif lo[2] < 1.70 and hi[2] < 1.845 and np.abs(q[:, 0]).max() < .166: keep[m] = True
print("KEPT", keep.sum(), "lamp", lamp.sum(), W[lamp].min(0).round(3), W[lamp].max(0).round(3), "gone", (~keep & ~lamp).sum()); lc = (W[lamp].min(0) + W[lamp].max(0)) / 2; mv = HL + Zp * .0030 - np.array([lc[0], lc[1], W[lamp][:, 2].max()]); inv = mw.inverted()
for i in np.flatnonzero(lamp): b.verts[i].co = inv @ Vector(W[i] + mv)
bmesh.ops.delete(b, geom=[v for v in b.verts if not (keep[v.index] or lamp[v.index])], context="VERTS"); b.to_mesh(me); b.free(); me.update()
for o, k in ((old, 0), (hat, .5)): l = o.data.uv_layers[0]; l.name = "UVMap"; q = np.empty(len(l.data) * 2, np.float32); l.data.foreach_get("uv", q); q = q.reshape(-1, 2); q[:, 0] = np.clip(q[:, 0], .0005, .9995) * .5 + k; l.data.foreach_set("uv", q.ravel())
weigh(hat, arm, lambda c: {"j017": 1.0}); mat = bpy.data.materials.new("game_material_0"); [o.data.materials.clear() or o.data.materials.append(mat) for o in (old, hat)]; bpy.ops.object.select_all(action="DESELECT"); old.select_set(True); hat.select_set(True); bpy.context.view_layer.objects.active = old; bpy.ops.object.join(); soften(old)
for m in list(bpy.data.materials):
    if m is not mat: bpy.data.materials.remove(m)
mat.name = "game_material_0"; textured(mat, os.path.join(ME, "tex_src", "hat"), 2); os.makedirs(os.path.join(ME, "glb"), exist_ok=True); export(os.path.join(ME, "glb", "hat_rigged.glb"), [old], arm); print("KIT hat", len(old.data.vertices), "points", sum(len(p.vertices) - 2 for p in old.data.polygons), "triangles")
