"""Blender: trousers whose folds are real cloth: the game's trousers grow in length and width, are pinned at the waist and in the boots, and settle under their own weight on
the leg (settle.py); patches, seams, straps and plates are then laid on that cloth, each side on its own folds. Used by <set>_l/make.py; the painter's half: legs_l/paint_legs.py.
Angles round the leg: 0 = front, + = inner side, - = outer side, pi = back; heights in metres (the knee is at .543); all parts are made for the right leg (x < 0) and mirrored."""
import os, sys, hashlib, json, subprocess
ME_L = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME_L, "..", "kit3"), os.path.join(ME_L, "..", "harvest")]
from kit3 import *  # noqa
import kit3 as K3
from legplaces import Z0, Z1
SHOWN = [(.40, .46), (.78, .88)]                                    # the heights that are seen: here the cloth keeps its points
OUT, IN, BACK = -math.pi / 2, math.pi / 2, math.pi


def legx(z):
    """the middle of the right leg at the height z (arrays too)"""
    z = np.asarray(z, float); H, K_, F_ = (np.array(q) for q in (S.HIP, S.KNEE, S.FOOT)); a = ((z - K_[2]) / (H[2] - K_[2]))[..., None]; b = ((z - F_[2]) / (K_[2] - F_[2]))[..., None]; q = np.where(z[..., None] > K_[2], K_ + (H - K_) * a, F_ + (K_ - F_) * b); q[..., 2] = z; return q


def sm_(x, a, b): return np.asarray(sm(np.asarray(x, float), a, b), float)


def world(me, mw): c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); return c.reshape(-1, 3) @ np.array(mw.to_3x3()).T + np.array(mw.translation)


def put_back(me, mw, P): me.vertices.foreach_set("co", ((P - np.array(mw.translation)) @ np.linalg.inv(np.array(mw.to_3x3())).T).ravel()); me.update()


def normals(P, F4):
    """a normal for each point from quads"""
    n = np.cross(P[F4[:, 2]] - P[F4[:, 0]], P[F4[:, 3]] - P[F4[:, 1]]); N_ = np.zeros_like(P); [np.add.at(N_, F4[:, k], n) for k in range(4)]; return N_ / (np.linalg.norm(N_, axis=1, keepdims=True) + 1e-12)


def drape(zb, long=(), wide=(), room=(), off=.0025, bands=(), seed=1, smooth_=1, relief=None, **par):
    """zb = where the boot takes over (below it the cloth lies close); long, wide = ((z, how much longer / wider the cloth is cut there), ...); room = ((z, metres the cloth may stand off), ...);
    bands = ((z, half its height, off), ...): where something ties the cloth to the leg. relief(a, z, r, side) -> metres more along the normal after the cloth has settled (quilting); par: for settle.py (bend, fold, weight, steps)"""
    par = dict(dict(bend=.008, fold=.045, weight=.008, steps=200), **par); me = S.body.data; bpy.ops.object.select_all(action="DESELECT"); S.body.select_set(True); bpy.context.view_layer.objects.active = S.body; mw = S.body.matrix_world.copy(); B0 = world(me, mw); quads = np.array([tuple(p.vertices) for p in me.polygons if len(p.vertices) == 4]); base = BVHTree.FromPolygons([Vector(q) for q in B0.tolist()], [tuple(p.vertices) for p in me.polygons])
    m = S.body.modifiers.new("fine", "SUBSURF"); m.levels = 1; m.uv_smooth = "NONE"; S.body.modifiers.move(len(S.body.modifiers) - 1, 0); bpy.ops.object.modifier_apply(modifier="fine")
    P0 = world(me, mw); F4 = np.array([tuple(p.vertices) for p in me.polygons]); N0 = normals(P0, F4); z = P0[:, 2]; print("LEGS cloth of", len(P0), "points")
    g = lambda T_, x: np.interp(x, [a for a, _ in T_], [b for _, b in T_]) if len(T_) else 0 * x
    side = np.where(P0[:, 0] < 0, 1., -1.); R = P0 * np.stack([side, 0 * side + 1, 0 * side + 1], -1); C = legx(z); d = (R - C)[:, :2]; ang = np.arctan2(d[:, 0], -d[:, 1]); rad = np.hypot(d[:, 0], d[:, 1]); leg = 1 - sm_(z, .72, .86)
    zz = np.linspace(Z0 - .02, Z1 + .02, 400); L = np.interp(z, zz, np.concatenate([[0], np.cumsum((1 + g(long, (zz[1:] + zz[:-1]) / 2)) * np.diff(zz))])) + zz[0]; Q = R.copy(); Q[:, :2] = C[:, :2] + d * (1 + g(wide, z) * leg)[:, None]; Q[:, 2] = L; Q[:, 0] *= side
    low = 1 - sm_(z, zb - .035, zb + .010); pin = np.maximum(low, sm_(z, .955, .985)); P1 = P0 + N0 * (off * (1 - low) * (1 - sm_(z, .93, .98)) + .0006)[:, None]
    for z_, h, o in bands: k = np.exp(-((z - z_) / h) ** 4) * leg; pin = np.maximum(pin, k); P1 = P1 + N0 * ((o - off) * k)[:, None]
    q = np.random.default_rng(seed); P1 = P1 + N0 * (.0012 * (1 - pin) * np.sin(ang * 5 + z * 60 + q.uniform(0, 6)) * leg)[:, None]
    key = hashlib.md5(repr((zb, long, wide, room, off, bands, seed, len(P0), sorted(par.items()), 4)).encode()).hexdigest()[:10]; f = os.path.join(S.dir, "work", "drape_%s.npy" % key)
    lim = g(room, z) if len(room) else np.full(len(P0), .02); lim = np.minimum(lim, .0012 + .05 * sm_(z, zb - .035, zb + .03)); lo = .0010 * (1 - low) + .0004
    if not os.path.exists(f):
        t_ = os.path.join(S.dir, "work", "drape_in.npz"); np.savez(t_, P=P1, Q=Q, F=F4, pin=pin, B=P0, NB=N0, lo=lo, lim=np.maximum(lim, lo + .0004), par=json.dumps(dict(par, seed=seed))); e_ = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}; subprocess.run(["python", os.path.join(ME_L, "settle.py"), t_, f], check=True, env=e_)
    P = np.load(f)
    bad = ~np.isfinite(P).all(1); P[bad] = P1[bad]
    E = np.array([tuple(e.vertices) for e in me.edges]); n = np.bincount(E.ravel(), minlength=len(P)).astype(float)[:, None]
    def soft(P, times, w=.5):
        for _ in range(times): q = np.stack([np.bincount(E[:, 0], P[E[:, 1], i], len(P)) + np.bincount(E[:, 1], P[E[:, 0], i], len(P)) for i in range(3)], -1) / n; P = P + (q - P) * w
        return P
    lq = lambda X: np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); k_ = (z[E[:, 0]] > zb + .06) & (z[E[:, 0]] < .75); print('LEGS edges: cut x%.3f, settled x%.3f, moved %.1f mm' % ((lq(Q) / lq(P0))[k_].mean(), (lq(P) / lq(P0))[k_].mean(), 1000 * np.linalg.norm(P - P1, axis=1)[(z > zb + .06) & (z < .75)].mean()))
    P = soft(P, smooth_); hit = [base.find_nearest(Vector(q)) for q in P.tolist()]; H = np.array([h[0] for h in hit]); NH = np.array([h[1] for h in hit]); D = ((P - H) * NH).sum(1); far = np.linalg.norm(P - H, axis=1); D = np.where(D > 0, far, D)
    new_ = np.clip(lo + (lim - lo) * np.tanh(np.maximum(D - lo, 0) / np.maximum(lim - lo, 1e-4)), lo, None); way = np.where((D > .0008)[:, None], (P - H) / np.maximum(far, 1e-9)[:, None], NH); P = H + way * new_[:, None]; P = soft(P, 1, .3)
    N_ = normals(P, F4)
    if relief is not None: P = P + soft(N_, 6) * (relief(ang, z, rad, side) * sm_(z, zb - .02, zb + .02))[:, None]
    put_back(me, mw, P); [setattr(p, "use_smooth", True) for p in me.polygons]; print("LEGS cloth stands off %.1f mm on average, %.1f at most; %d points outside its room" % (1000 * new_[z > zb].mean(), 1000 * new_.max(), (D > lim).sum()))
    S.P, S.F4 = P, F4; sides(); return P, ang, z


def sides():
    M = S.P * [-1, 1, 1]; r = S.F4[(S.P[S.F4][:, :, 0] < .004).all(1)]; l = S.F4[(M[S.F4][:, :, 0] < .004).all(1)]; S.trees = (BVHTree.FromPolygons([Vector(q) for q in S.P.tolist()], r.tolist()), BVHTree.FromPolygons([Vector(q) for q in M.tolist()], l[:, ::-1].tolist())); S.half = S.trees[0]


# ---------------------------------------------------------------- laid on the cloth
def ways(A): A = np.asarray(A, float); return np.stack([np.sin(A), -np.cos(A), 0 * A], -1)


def reachz(A, Z, far=.20):
    """how far the cloth is from the leg's middle in the direction A at the height Z"""
    A, Z = np.broadcast_arrays(np.asarray(A, float), np.asarray(Z, float)); C, D = legx(Z), ways(A); R = np.full(A.shape, np.nan)
    for i in np.ndindex(A.shape):
        h = S.half.ray_cast(Vector(C[i] + D[i] * far), Vector(-D[i]), far)
        if h[0]: R[i] = far - h[3]
    m = np.nanmedian(R) if np.isfinite(R).any() else .07; return np.where(np.isnan(R), m, R)


def ease(R, n, wrap=False):
    for _ in range(n):
        if R.shape[1] > 2: R[:, 1:-1] = .5 * R[:, 1:-1] + .25 * (R[:, 2:] + R[:, :-2])
        if wrap: R[:, 0] = R[:, -1] = .5 * R[:, 0] + .25 * (R[:, 1] + R[:, -2])
        if R.shape[0] > 2: R[1:-1] = .5 * R[1:-1] + .25 * (R[2:] + R[:-2])
    return R


def lay(A, Z, off, r, part="patch", uv=None, soft_=1, thick=.0022, up=None, cover=0.0, wrap=False):
    """a piece of cloth or leather on the grid A, Z (angles, heights): off = metres over the cloth (number or grid); cover = 0 follows each fold, 1 lies over them"""
    A, Z = np.broadcast_arrays(np.asarray(A, float), np.asarray(Z, float)); R = reachz(A, Z); R0 = R.copy(); R = ease(R, soft_, wrap)
    if cover: M = R0.copy(); [M.__setitem__(slice(None), np.maximum.reduce([M, np.pad(M, ((1, 0), (0, 0)), "edge")[:-1], np.pad(M, ((0, 1), (0, 0)), "edge")[1:], np.pad(M, ((0, 0), (1, 0)), "edge")[:, :-1], np.pad(M, ((0, 0), (0, 1)), "edge")[:, 1:]])) for _ in range(2)]; R = R * (1 - cover) + ease(M, 5, wrap) * cover
    R = np.maximum(R, R0 - .0008); D = ways(A); P = legx(Z) + D * (R + off)[..., None]; du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); n = unit(np.cross(du, dv)); n = np.where((n * D).sum(-1, keepdims=True) < 0, -n, n); slab(P, thick, r, part, uv, n); return P, n


def shape(zc, ac, h, w, rows=15, cols=17, turn=0.0, fit=None, rag=0.0, seed=0):
    """-> A, Z of a patch h high, w wide (metres, half sizes) round (ac, zc); fit(u, v) -> shifted u, v (-1 .. 1): its outline; rag: an uneven edge"""
    v, u = np.meshgrid(np.linspace(1, -1, rows), np.linspace(-1, 1, cols), indexing="ij"); q = np.random.default_rng(seed)
    if fit: u, v = fit(u, v)
    if rag: k = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 13), q.normal(0, 1, 13)); e = np.maximum(np.abs(u), np.abs(v)) ** 6; t = (np.arctan2(v, u) / TAU + .5) * 59; s = 1 + rag * np.interp(t, range(60), k) * e; u, v = u * s, v * s
    x, y = u * w * math.cos(turn) - v * h * math.sin(turn), u * w * math.sin(turn) + v * h * math.cos(turn); r = float(np.median(reachz(np.full(3, ac), np.array([zc - h * .5, zc, zc + h * .5])))); return ac + x / r, zc + y


def patch(zc, ac, h, w, r, off=.0018, puff=.0018, stitch=None, step=.011, big=.0046, thr=.0009, seed=0, turn=0.0, rag=.05, thick=.0022, rows=15, cols=17, fit=None, cover=.25, soft_=1, rim=None, square=True):
    """a patch sewn on: its edge drawn down to the cloth, its middle standing a little; stitch = the thread's place: hand stitches over the edge, step metres apart, big long"""
    A, Z = shape(zc, ac, h, w, rows, cols, turn, fit, rag, seed); u = np.minimum(np.linspace(0, 1, rows), np.linspace(1, 0, rows))[:, None] * h * 2; v = np.minimum(np.linspace(0, 1, cols), np.linspace(1, 0, cols))[None] * w * 2; e = np.minimum(np.broadcast_to(u, A.shape), np.broadcast_to(v, A.shape)); q = np.random.default_rng(seed + 5)
    puck = .0007 * np.sin((np.arange(rows)[:, None] * 2.1 + np.arange(cols)[None] * 1.7)) * (e < .02); P, n = lay(A, Z, off + puff * sm_(e, 0, .012) + puck, r, "patch", None, soft_, thick, cover=cover)
    if stitch: sew(hoop(P), hoop(n), P.reshape(-1, 3).mean(0), stitch, step, big, thr, seed)
    if rim: tube(hoop(P) + hoop(n) * .0004, .0014, rim, "rim", 5, 8)
    return P, n


def sew(E, NE, mid, r, step=.011, big=.0046, thr=.0009, seed=0, slant=.35, cast=None):
    """thread over an edge: E = the edge's points, NE = outwards, mid = the patch's middle"""
    q = np.random.default_rng(seed + 9); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; at_ = lambda X, x: np.array([np.interp(x, L, X[:, i]) for i in range(3)])
    for x in np.arange(step * .5, L[-1], step):
        x = x + q.normal() * step * .10; c, n = at_(E, x), unit(at_(NE, x)); t = unit(at_(E, min(x + .002, L[-1])) - at_(E, max(x - .002, 0))); i = np.cross(n, t); i = i if (mid - c) @ i > 0 else -i; i = unit(i + t * slant * (1 + .5 * q.normal())); ln = big * q.uniform(.85, 1.2); s = np.linspace(-1, 1, 4)
        tube(c + i * (s * ln + ln * .25)[:, None] + n * (.0016 * (1 - s ** 2) + .0002 - .0008 * s ** 4)[:, None], thr, r, "thread", 3, 40)


def seamline(a, z0, z1, r, hw=.0042, off=.0010, wob=0.0, thick=.0014, rows=70, soft_=1):
    """a felled seam down the leg at the angle a (a number or a function of z)"""
    Z = np.linspace(z0, z1, rows); a_ = np.array([a(x) if callable(a) else a for x in Z]) + wob * np.sin(Z * 23); R = reachz(a_, Z); s = np.linspace(-1, 1, 4); A = a_[:, None] + s[None] * hw / R[:, None]; v = np.linspace(0, (z0 - z1) / .20, rows) % 2; v = np.where(v < 1, v, 2 - v); return lay(A, Z[:, None], off * (1 - .55 * s[None] ** 2), r, "seam", np.stack(np.broadcast_arrays(.5 + .47 * s[None], .02 + .96 * v[:, None]), -1), soft_, thick)


def around(z, hw, off, r, tilt=0.0, wave=0.0, thick=.0035, part="strap", cover=.8, cols=61, a0=-np.pi, a1=np.pi, rows=5, puff=.0010, soft_=2, roll=0.0, vs=.24, phase=0.0, gather=0.0, shingle=0.0):
    """a band round the leg at the height z; tilt = how much lower its outer side is; gather = small pleats; shingle = how much further out its lower edge stands"""
    a = np.linspace(a0, a1, cols); s = np.linspace(1, -1, rows); full = abs(a1 - a0 - TAU) < 1e-6; Z = z + tilt * np.sin(a)[None] + wave * np.sin(2 * a + phase)[None] + s[:, None] * hw * (1 + .06 * np.sin(3 * a + phase)[None]); A = np.broadcast_to(a[None], Z.shape); P0_ = legx(np.full(cols, z)) + ways(a) * .085; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P0_, axis=0), axis=1))] / vs % 2; v = np.where(v < 1, v, 2 - v)
    o = off - shingle * s[:, None] + puff * (1 - s[:, None] ** 2) + roll * np.sqrt(np.clip(1 - s[:, None] ** 2, 0, 1)) + gather * np.sin(a * 26 + 2 * np.sin(a * 3))[None] * (.4 + .6 * np.abs(s[:, None]) ** 2); return lay(A, Z, o, r, part, np.stack(np.broadcast_arrays(.5 + .47 * s[:, None], .02 + .96 * v[None]), -1), soft_, thick, cover=cover, wrap=full)


def cord(A, Z, off, rad, r, sides_=6, part="cord", soft_=1, vs=12, ease_=2):
    """a round cord along angles and heights"""
    A, Z = np.broadcast_arrays(np.asarray(A, float), np.asarray(Z, float)); R = reachz(A, Z)[None]; R = np.maximum(ease(R.copy(), ease_), R - .0006)[0]; P = legx(Z) + ways(A) * (R + off)[..., None]; tube(P, rad, r, part, sides_, vs); return P


def dot(a, z, off=0.0):
    """a point of the cloth and the way out of it"""
    e = .010; R = reachz(np.array([a, a - e / .08, a + e / .08, a, a]), np.array([z, z, z, z - e, z + e])); P = legx(np.array([z, z, z, z - e, z + e])) + ways(np.array([a, a - e / .08, a + e / .08, a, a])) * R[:, None]; n = unit(np.cross(P[2] - P[1], P[4] - P[3])); n = n if n @ ways(np.array(a)) > 0 else -n; return P[0] + n * off, n


def tassel(c, n, ln, r, knot=None, thr=.0016, threads=7, seed=0, wide=.0045):
    """a tassel that hangs from c: a knot, a throat, loose threads"""
    q = np.random.default_rng(seed); n = np.asarray(n, float); sd = unit(np.cross(n, Z_)); c = np.asarray(c, float); turned([(0, .0045), (wide * .9, .0025), (wide, -.0005), (wide * .7, -.0040), (wide * .95, -.0062)], "knot", knot or r, at(c, Z_), 9); k = np.linspace(0, 1, 5)[:, None]
    for i in range(threads): a = TAU * i / threads; d = sd * math.cos(a) + n * (.6 + .6 * math.sin(a)); tube(c - Z_ * .004 + d * wide * (.6 + .8 * k) - Z_ * ln * k * q.uniform(.85, 1.1) + sd * (.002 * q.normal() * k ** 2), np.linspace(thr, thr * .6, 5), r, "thread", 4, 20)


# ---------------------------------------------------------------- the end
def clear(): [x.clear() for x in (K.V, K.F, K.U, K.PART)]


def dress(design, hard=None):
    """design(side) lays the parts of one leg (side 0 = the wearer's right, 1 = left, mirrored), hard(side) those that do not bend with the cloth (plates) -> [(object, side, hard)]"""
    out = []
    for s in (0, 1):
        for k, f in ((0, design), (1, hard)):
            if not f: continue
            S.half = S.trees[s]; clear(); K.rng = np.random.default_rng(7 + s); f(s); o = build("side%d%d" % (s, k)); me = o.data
            if s: me.transform(Matrix.Scale(-1, 4, (1, 0, 0))); me.flip_normals()
            out.append((o, s, k))
    S.half = S.trees[0]; clear(); return out


def soft_weights(o, arm, s, hard):
    """each point takes the shares of the cloth under it; plates go with their bone"""
    bw, tree = S.BW, S.WT; names = [g.name for g in S.body.vertex_groups]; W = np.zeros((len(o.data.vertices), bw.shape[1])); kn = {n.split("_")[0]: i for i, n in enumerate(names)}
    for v in o.data.vertices:
        c = v.co
        if hard: u = float(sm(c.z, S.KNEE.z - .05, S.KNEE.z + .07)); W[v.index, kn["j002" if s else "j006"]] = u; W[v.index, kn["j003" if s else "j007"]] = 1 - u; continue
        q, n, i, d = tree.find_nearest(c); t = S.F4[i]; w = 1 / (np.linalg.norm(S.P[t] - np.array(q), axis=1) + 1e-5) ** 2; W[v.index] = (bw[t] * (w / w.sum())[:, None]).sum(0)
    W[W < .004] = 0; top = np.sort(W, 1)[:, -4][:, None]; W[W < top] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    for j, n in enumerate(names):
        i = np.flatnonzero(W[:, j] > 0)
        if len(i):
            g = o.vertex_groups.new(name=n); [g.add([int(k)], float(W[k, j]), "REPLACE") for k in i]
    o.parent = arm; m = o.modifiers.new("arm", "ARMATURE"); m.object = arm


def end_legs(objs, tris=24000, strength=.55):
    body, arm = S.body, S.arm; nb = len(body.vertex_groups); BW = np.zeros((len(body.data.vertices), nb))
    for v in body.data.vertices:
        for g in v.groups: BW[v.index, g.group] = g.weight
    S.BW = BW / np.maximum(BW.sum(1, keepdims=True), 1e-9); S.WT = BVHTree.FromPolygons([Vector(q) for q in S.P.tolist()], S.F4.tolist())
    for o, s, h in objs: soft_weights(o, arm, s, h)
    bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); bpy.context.view_layer.objects.active = body; now = sum(len(p.vertices) - 2 for p in body.data.polygons); g = body.vertex_groups.new(name="_thin"); W_ = 1 - .93 * sm_(S.P[:, 2], *SHOWN[0]) * (1 - sm_(S.P[:, 2], *SHOWN[1])); [g.add([i], float(w), "REPLACE") for i, w in enumerate(W_)]
    m = body.modifiers.new("thin", "DECIMATE"); m.vertex_group = "_thin"; m.vertex_group_factor = 1.0; m.ratio = tris / now; m.use_collapse_triangulate = True; body.modifiers.move(len(body.modifiers) - 1, 0); bpy.ops.object.modifier_apply(modifier="thin"); body.vertex_groups.remove(body.vertex_groups["_thin"]); [setattr(p, "use_smooth", True) for p in body.data.polygons]
    mat = bpy.data.materials.new("game_material_0"); own = np.zeros((N, N), bool); r = S.p.L_A; own[int(r[1] * N):int(r[3] * N), int(r[0] * N):int(r[2] * N)] = True; print("LEGS cloth", sum(len(p.vertices) - 2 for p in body.data.polygons), "triangles, laid on it", [sum(len(p.vertices) - 2 for p in o.data.polygons) for o, _, _ in objs])
    o = K3._join([body] + [o for o, _, _ in objs], "legs", mat); tb, _ = textured(mat, S.out, 2); shade(o, mat, S.out, own, tb=tb, strength=strength, dist=.05); export(os.path.join(S.dir, "glb", "legs_rigged.glb"), [o], arm); print("LEGS", S.dir[-24:], len(o.data.vertices), "points", sum(len(q.vertices) - 2 for q in o.data.polygons), "triangles")
