"""Blender: a stitched work boot in kit3's hands, shared by the farmer sets' boots (<set>_b/make.py). The game's boot, smoothed, is the last it is built on; every
piece of leather is cut over it: spine(s) runs s metres from the toe over the instep up the shin, the angle a goes round it (0 = on top / in front, + outwards)."""
from kit3 import *  # noqa
import kit3 as K3
SP = np.array([(-.180, -.165, .034), (-.180, -.120, .034), (-.178, -.070, .038), (-.174, -.022, .046), (-.166, .018, .066), (-.158, .044, .100), (-.154, .058, .145), (-.153, .062, .200), (-.153, .062, .300), (-.153, .062, .460)])
_q = np.linspace(0, len(SP) - 1, 400); _c = np.stack([np.interp(_q, range(len(SP)), SP[:, i]) for i in range(3)], -1)
for _ in range(60): _c[1:-1] = .5 * _c[1:-1] + .25 * (_c[2:] + _c[:-2])
_L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_c, axis=0), axis=1))]; LEN = _L[-1]


def spine(s):
    """-> the point s metres along, the way up (over the foot) or forward (up the shin) there"""
    p = np.array([np.interp(s, _L, _c[:, i]) for i in range(3)]); t = np.array([np.interp(s + .012, _L, _c[:, i]) - np.interp(s - .012, _L, _c[:, i]) for i in range(3)]); d = np.array([0, -t[2], t[1]]); return p, d / np.linalg.norm(d)


def s_at(z): return float(np.interp(z, _c[200:, 2], _L[200:]))       # where the spine is z metres high (above the ankle)


def last(rounds=26, slim=()):
    """the game's boot made smooth: lumps, seams and folds go, its own points and weights stay"""
    b = bmesh.new(); b.from_mesh(S.body.data); mw = S.body.matrix_world; b.verts.ensure_lookup_table(); same = {}; own = []
    for v in b.verts: own.append(same.setdefault(tuple(round(x, 4) for x in v.co), v.index))
    own = np.array(own); P = np.array([mw @ v.co for v in b.verts]); E = own[np.array([[v.index for v in e.verts] for e in b.edges])]; n = np.bincount(E.ravel(), minlength=len(P)).astype(float); w = np.clip((.40 - P[:, 2]) / .05, 0, 1) * np.where(P[:, 2] < .012, .25, 1); P0 = P.copy()
    for k in range(rounds * 2):
        q = np.stack([np.bincount(E[:, 0], P[E[:, 1], i], len(P)) + np.bincount(E[:, 1], P[E[:, 0], i], len(P)) for i in range(3)], -1) / np.maximum(n, 1)[:, None]; q = np.where(n[:, None] > 0, q, P); P = P + (q - P) * (w * (.55 if k % 2 == 0 else -.50))[:, None]; P = P[own]
    inv = mw.inverted()
    for v in b.verts: v.co = inv @ Vector(P[v.index])
    b.to_mesh(S.body.data); b.free(); S.body.data.update(); Q = [Vector(p) for p in P]; S.half = BVHTree.FromPolygons(Q, [tuple(f.vertices) for f in S.body.data.polygons if Q[f.vertices[0]].x < .002]); S.P = P; print("BOOT lowest %.4f, toe %.3f, heel %.3f, moved up to %.1f mm" % (P[:, 2].min(), P[:, 1].min(), P[:, 1].max(), 1000 * np.abs(P - P0).max()))


def on(s, a, off=0.0):
    """a point of the boot's skin -> point, the way out"""
    c, u = LIMB_.spine(s) if hasattr(LIMB_, "spine") else spine(s); d = u * math.cos(a) + np.array(S.X) * math.sin(a); r = reach(Vector(c), Vector(d), .13); return c + d * ((r if r else np.nan) + off), d


def heel_ax(s): return np.array([-.160, .058, s]), np.array([0, -1.0, 0])                      # for the counter: s = the height


def cut(s0, s1, a0, a1, off, r, rows=12, cols=15, thick=.0035, amount=.26, puff=0.0, edge=True, soft=3, part="leather", spine=spine):
    """a piece of leather: s from s0 to s1 (numbers or functions of the way across 0..1), a from a0 to a1 (numbers or functions of the way along 0..1); its edges bend down to the last"""
    f = lambda x: x if callable(x) else (lambda k: x); s0, s1, a0, a1 = map(f, (s0, s1, a0, a1)); C, D, R = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 3)), np.zeros((rows, cols))
    for i, k in enumerate(np.linspace(0, 1, rows)):
        for j, x in enumerate(np.linspace(0, 1, cols)):
            s = s0(x) + (s1(x) - s0(x)) * k; a = a0(k) + (a1(k) - a0(k)) * x; c, u = spine(s); d = u * math.cos(a) + np.array(S.X) * math.sin(a); q = reach(Vector(c), Vector(d), .13); C[i, j], D[i, j], R[i, j] = c, d, q if q else np.nan
    m = np.nanmedian(R); R = np.where(np.isnan(R), m, np.clip(R, m * .55, m * 1.7))
    for _ in range(soft): R[:, 1:-1] = np.maximum(R[:, 1:-1], .25 * (R[:, :-2] + R[:, 2:]) + .5 * R[:, 1:-1]); R[1:-1] = np.maximum(R[1:-1], .25 * (R[:-2] + R[2:]) + .5 * R[1:-1])
    y, x = np.meshgrid(np.linspace(-1, 1, rows), np.linspace(-1, 1, cols), indexing="ij"); low = np.maximum(np.abs(x), np.abs(y)) ** 14 if edge else 0 * x
    P = C + D * (R + off + puff * (1 - x ** 2) * (1 - y ** 2) - (off * .35) * low)[..., None]; e1, e2 = np.linalg.norm(np.diff(P[rows // 2], axis=0), axis=1).sum() / amount, np.linalg.norm(np.diff(P[:, cols // 2], axis=0), axis=1).sum() / amount; e1, e2 = min(e1, .96), min(e2, .96); u0, v0 = rng.uniform(.02, .98 - e1), rng.uniform(.02, .98 - e2); uv = np.stack(np.meshgrid(np.linspace(u0, u0 + e1, cols), np.linspace(v0 + e2, v0, rows)), -1)
    slab(P, thick, r, part, uv, D); return P, D


def toe(off, r, back=1.75, wide=2.05, scallop=0.0, rows=13, cols=31, thick=.0036, c=(-.180, -.122, .030), dip=.12, amount=.34):
    """the toe cap: a dome round the point c, closed in front; back = how far over it reaches (radians from straight ahead)"""
    c = np.array(c); f = np.linspace(.0, 1, rows); a = np.linspace(-wide, wide, cols); G, D = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 3)); R = np.zeros((rows, cols))
    for j, x in enumerate(a):
        top = back - dip * math.cos(x * 1.5) - scallop * abs(math.cos(x * 5.0)) ** .7
        for i, k in enumerate(f): ph = top * k ** .85; d = -Y_ * math.cos(ph) + math.sin(ph) * (Z_ * math.cos(x) + np.array(S.X) * math.sin(x)); D[i, j] = d; q = reach(Vector(c), Vector(d), .13); R[i, j] = q if q else np.nan
    m = np.nanmedian(R); R = np.where(np.isnan(R), m, np.clip(R, m * .5, m * 1.6)); R[0] = R[0].mean()
    for _ in range(3): R[:, 1:-1] = .5 * R[:, 1:-1] + .25 * (R[:, :-2] + R[:, 2:]); R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    R[1] = .5 * R[1] + .5 * R[1].mean(); R[0] = R[1].mean() + .0004
    P = c + D * (R + off - off * .35 * (f[:, None] ** 16))[..., None]; P[..., 2] = np.maximum(P[..., 2], .0190); w = np.array([[k_ ** .85 * (back - dip * math.cos(x * 1.5)) for x in a] for k_ in f]) * np.median(R); slab(P, thick, r, "toe", np.stack([np.clip(.5 + w * np.sin(a)[None] / amount, .02, .98), np.clip(.45 + w * np.cos(a)[None] / amount, .02, .98)], -1), D); return P, D


def tally():
    q = {}
    for a, f in zip(PART, F): q[a] = q.get(a, 0) + 4                      # two triangles a face, two boots
    print("PARTS", dict(sorted(q.items(), key=lambda x: -x[1])), "last", sum(len(f.vertices) - 2 for f in S.body.data.polygons))


def cord(P, r, place, sides=5, vs=8.0): tube(np.asarray(P), r, place, "cord", sides, vs)


def stitches(P, n, place, gap=.0085, ln=.0052, r=.00095, lift=.0004, skew=0.0):
    """thick thread, stitch by stitch along the points P; n = outwards"""
    P = np.asarray(P, float); n = np.broadcast_to(np.asarray(n, float), P.shape); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for x in np.arange(gap * .5, L[-1], gap):
        g = lambda A, y: np.array([np.interp(y, L, A[:, i]) for i in range(3)]); m = unit(g(n, x)); a, b = g(P, x - ln / 2), g(P, x + ln / 2); t = np.cross(m, b - a) * skew; q = np.linspace(0, 1, 4)[:, None]; tube((a - t) * (1 - q) + (b + t) * q + m * (lift + r * 1.3 * np.sin(np.pi * q) - r * .6), [r * .75, r, r, r * .75], place, "stitch", 4, 40)


def outline(top=.050, out=0.0, n=76):
    """the foot seen from below: its hull, evenly spaced, from the heel round"""
    from mathutils.geometry import convex_hull_2d
    Q = [Vector((p[0], p[1])) for p in S.P if p[2] < top and p[0] < 0]; H = np.array([Q[i] for i in convex_hull_2d(Q)]); H = np.concatenate([H, H[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; x = np.linspace(0, L[-1], n, False); P = np.stack([np.interp(x, L, H[:, i]) for i in (0, 1)], -1)
    P[:, 0] = np.where((P[:, 0] > -.165), P[:, 0] - .007 * np.exp(-((P[:, 1] - .015) / .035) ** 2), P[:, 0] + .003 * np.exp(-((P[:, 1] - .02) / .035) ** 2))      # the waist of the sole
    for _ in range(3): P = .5 * P + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); N_ = np.stack([T[:, 1], -T[:, 0]], -1); N_ /= np.linalg.norm(N_, axis=1)[:, None]; N_ = N_ if (N_ * (P - P.mean(0))).sum() > 0 else -N_; k = int(P[:, 1].argmax()); P, N_ = np.roll(P, -k, 0), np.roll(N_, -k, 0); return P + N_ * out, N_


def layer(P, N_, prof, r, bottom, zf=None):
    """one layer of the sole: P, N_ = outline points in order round it; prof = (outwards, z) from its upper to its lower edge; then the flat below"""
    P = np.concatenate([P, P[:1]]); N_ = np.concatenate([N_, N_[:1]]); m = P[:-1].mean(0); zf = zf or (lambda y: 0 * y); ring_ = lambda o, z, q=1.0: np.c_[m + (P + N_ * o - m) * q, z + zf(P[:, 1])]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = (L / .30) % 2; u = np.where(u < 1, u, 2 - u) * .96 + .02
    G = np.stack([ring_(o, z) for o, z in prof]); v = np.linspace(.96, .04, len(prof)); grid(G, np.stack([np.stack(put(r, u, np.full_like(u, x)), -1) for x in v]), "sole", bool(False) if False else None)
    o, z = prof[-1]; B = np.stack([ring_(o, z, q) for q in (1, .97, .5, .02)]); uv = np.stack([np.stack(put(bottom, np.clip((B[i, :, 0] + .265) / .18, .02, .98), np.clip((B[i, :, 1] + .195) / .37, .02, .98)), -1) for i in range(4)]); face(B, uv, np.broadcast_to(-Z_, B.shape), "sole")
    o, z = prof[0]; T = np.stack([ring_(o, z), ring_(o - .012, z + .0004)]); face(T, np.stack([np.stack(put(r, u, np.full_like(u, .97)), -1), np.stack(put(r, u, np.full_like(u, .90)), -1)]), np.broadcast_to(Z_, T.shape), "sole"); return G


def part_of(P, N_, lo, hi):
    """the outline between two y: the stretch closed straight across"""
    from mathutils.geometry import convex_hull_2d
    Q = np.array([p for p in P if lo <= p[1] <= hi]); y = hi if hi < .1 else lo; X_at = lambda y: sorted(P[i, 0] + (P[(i + 1) % len(P), 0] - P[i, 0]) * (y - P[i, 1]) / (P[(i + 1) % len(P), 1] - P[i, 1]) for i in range(len(P)) if (P[i, 1] - y) * (P[(i + 1) % len(P), 1] - y) < 0); a, b = X_at(y)[0], X_at(y)[-1]; Q = np.concatenate([Q, [(x, y + .004 * math.sin(math.pi * k) * (1 if lo > -.1 else 1)) for k, x in ((k, a + (b - a) * k) for k in np.linspace(0, 1, 11))]])
    H = np.array([Q[i] for i in convex_hull_2d([Vector(q) for q in Q])]); H = np.concatenate([H, H[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; x = np.linspace(0, L[-1], 48, False); H = np.stack([np.interp(x, L, H[:, i]) for i in (0, 1)], -1); T = np.roll(H, -1, 0) - np.roll(H, 1, 0); M = np.stack([T[:, 1], -T[:, 0]], -1); M /= np.linalg.norm(M, axis=1)[:, None]; M = M if (M * (H - H.mean(0))).sum() > 0 else -M; return H, M


def sole(edge, bottom, thread, nail, out=.0088, z0=-.004, welt=True):
    """a welted sole: a middle layer with its seam, the outer sole under the ball, a stacked heel, hobnails"""
    P, N_ = outline(); up = lambda y: .010 * np.clip((-.125 - y) / .06, 0, 1) ** 2                 # the toe lifts a little
    layer(P, N_, [(out - .002, .0170), (out, .0160), (out + .0006, .0125), (out, .0080), (out - .0014, .0070)], edge, bottom, up)
    H, M = part_of(P, N_, -9, -.012); layer(H, M, [(out - .0012, .0072), (out + .0002, .0062), (out, z0 + .0020), (out - .0018, z0)], edge, bottom, up); SO = H
    H, M = part_of(P, N_, .044, 9)
    for a, b, o in ((.0074, .0030, 0), (.0024, z0, -.0006)): layer(H, M, [(out - .0014 + o, a), (out + o, a - .0010), (out + o, b + .0010), (out - .0016 + o, b)], edge, bottom)
    if welt: Q = np.concatenate([P + N_ * (out - .0036), (P + N_ * (out - .0036))[:1]]); stitches(np.c_[Q, .0171 + up(Q[:, 1])], Z_, thread, .0092, .0056, .0011)
    for q, ins, m in ((SO, .012, 15), (SO, .030, 8), (H, .010, 11)):                                # hobnails
        c = q.mean(0); T = c + (q - c) * (1 - ins / np.linalg.norm(q - c, axis=1))[:, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[T, T[:1]], axis=0), axis=1))]
        for x in (np.arange(m) + .5) / m * L[-1]: y = np.array([np.interp(x, L, np.r_[T, T[:1]][:, i]) for i in (0, 1)]); turned([(.0040, 0), (.0034, .0014), (0, .0022)], "stud", nail, at((y[0], y[1], z0 + float(up(y[1])) * (q is SO) + .0002), -Z_), 6)


def eyelet(p, d, r, place): lathe([(r * .55, -.0006), (r * .62, .0010), (r * .85, .0014), (r, .0004), (r, -.0010)], place, p, d, 10, "eyelet")


def lace(rows, half, off, r, place, eye=None, eyer=.0042, bow=True, out=.0035, tails=.055):
    """rows of eyelets at s = rows, half(s) = the angle of an eyelet; the lace crosses between them and ends in a bow"""
    E = [[on(s, sg * half(s), off) for s in rows] for sg in (1, -1)]
    if eye:
        for side in E: [eyelet(p, d, eyer, eye) for p, d in side]
    for i in range(len(rows) - 1):
        for k, sg in enumerate((0, 1)):
            q = np.linspace(0, 1, 11); s = rows[i] + (rows[i + 1] - rows[i]) * q; h = half(rows[i]) * (1 - q) + half(rows[i + 1]) * q; a = h * (1 - 2 * q) * (1 if sg == 0 else -1); lift = out + (r * 1.5 if (i + k) % 2 else 0) * np.sin(np.pi * q); P = np.array([on(x, y, off + l * min(1, 6 * min(z, 1 - z) + .1))[0] for x, y, l, z in zip(s, a, lift, q)]); P[1:-1] = .5 * P[1:-1] + .25 * (P[2:] + P[:-2]); cord(P, r, place)
    q = np.linspace(-1, 1, 9); s = rows[0]; cord([on(s, x * half(s), off + out * (1 - abs(x) ** 4))[0] for x in q], r, place)
    if bow:
        s = rows[-1]; p, d = on(s, 0, off + out + r); t = unit(on(s + .01, 0, off)[0] - on(s, 0, off)[0]); x = np.array(S.X); lathe([(0, -r * 1.7), (r * 1.6, -r * 1.2), (r * 1.9, 0), (r * 1.6, r * 1.2), (0, r * 1.7)], place, p + d * r * .6, x, 10, "knot")
        for k in (1, -1):
            w = np.linspace(0, 1, 15); lp = .038 if k > 0 else .034; C = np.stack([lp * np.sin(np.pi * w) ** .8 * 1.0, -.016 * np.sin(2 * np.pi * w) - .016 * np.sin(np.pi * w)], -1); P = p + d * r + x * k * C[:, :1] + t * C[:, 1:] + d * (.006 * np.sin(np.pi * w))[:, None]; cord(P, r, place)
            w = np.linspace(0, 1, 9)[:, None]; cord(p + d * r + (x * k * .45 - t * .9) * tails * (w if k > 0 else w * .85) + x * k * .006 * np.sin(w * 5) + d * .004 * np.sin(w * 3), r * .95, place)
        for k in (0, 1): a, b = E[k][-1][0], p; w = np.linspace(0, 1, 6)[:, None]; cord(a * (1 - w) + b * w + d * out * np.sin(np.pi * w) * .5, r, place)


LIMB_ = NS(at=lambda z: np.array([-.153, .062, z]), up=Z_, top=.435)      # what straps and cuffs go round: here the shin; the gloves put the forearm in its place


def strap(z, r, hw=.008, off=.0060, a0=1.1, rimplace=None, tilt=0.0, buckle=(.0125, .0110), tail=.6, thick=.0032):
    """a strap round the shaft with a real buckle at the angle a0 and a loose end"""
    U = LIMB_.up; th = np.linspace(a0 - .10, a0 + TAU - .10, 73); D = [np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a) for a in th]; c0 = LIMB_.at(z); R = np.array([max([reach(Vector(c0 + U * (tilt * math.cos(a) + h)), Vector(d), .13) or 0 for h in (-hw, 0, hw)]) for a, d in zip(th, D)]); R = np.where(R > 0, R, np.median(R)); R = np.maximum(R, .5 * (np.roll(R, 1) + np.roll(R, -1)))
    for _ in range(4): R = .5 * R + .25 * (np.roll(R, 1) + np.roll(R, -1))
    P = np.array([c0 + U * tilt * math.cos(a) + d * (q + off) for a, d, q in zip(th, D, R)]); band(P, np.array(D), hw, r, "strap", 0, thick, 4); b, d = P[2], D[2]; t = unit(P[3] - P[1]); u = np.cross(d, t); w, h = buckle
    K_ = [(-w, -h), (-w * .9, -h * 1.1), (w * .9, -h * 1.1), (w, -h), (w, h), (w * .9, h * 1.1), (-w * .9, h * 1.1), (-w, h), (-w, -h), (-w * .9, -h * 1.1)]; tube(np.array([b + d * .0040 + t * x + u * y for x, y in K_]), .0019, rimplace, "buckle", 6, 12); tube(np.array([b + d * .0045 - t * w, b + d * .0062, b + d * .0045 + t * w * 1.05]), .0014, rimplace, "buckle", 5, 12)
    n = int(tail / (TAU / 72)); T = np.array([P[-1 - (0)] + 0 * d] + [P[i] + D[i] * (.0048 + .004 * (i / n) ** 2) - U * .010 * (i / n) ** 2 for i in range(3, n + 4)]); band(T, np.array([d] + [D[i] for i in range(3, n + 4)]), hw * .86, r, "strap", 0, .0024, 1)
    q = int(n * .55) + 3; band(np.array([P[q] + D[q] * .0075 + U * x for x in np.linspace(-hw * 1.35, hw * 1.35, 5)]), D[q], .0042, r, "keeper", 0, .002, .2); return P, D


def cuff(ztop, zlow, place, off=.007, puff=.011, wave=.004, seed=0, hang=.006, rows=10, cols=61, split=None, lining=None, thick=.0035, roll=True, tears=0.0):
    """the turned-down top: up from inside, over the edge, down outside; split = the angle where its ends lap over"""
    q = np.random.default_rng(seed); a = (np.linspace(-np.pi - .05, np.pi + .09, cols) if split is not None else np.linspace(-np.pi, np.pi, cols)) + (split if split is not None else np.pi); D = np.array(S.Y) * np.cos(a)[:, None] + np.array(S.X) * np.sin(a)[:, None]; c = LIMB_.at; U = LIMB_.up; R = np.array([max(reach(Vector(c(z)), Vector(d), .13) or 0 for z in np.linspace(zlow, min(ztop, LIMB_.top), 6)) for d in D]); R = np.where(R > .03, R, np.median(R)); R = np.minimum(R, np.median(R) * 1.22)
    for _ in range(6): R[1:-1] = .5 * R[1:-1] + .25 * (R[2:] + R[:-2])
    if split is None: R[0] = R[-1] = .5 * (R[0] + R[-1])
    ph = q.uniform(0, 6, 4); lap = np.linspace(.0045, 0, cols) if split is not None else 0 * a; f = np.linspace(0, 1, rows)[:, None]; g = lambda a, f: wave * (np.sin(5 * a + ph[0] + 3 * f) + .6 * np.sin(9 * a + ph[1] - 4 * f) + .35 * np.sin(17 * a + ph[2])) * f
    Zt = ztop + .005 * np.sin(2 * a + ph[0]) + .003 * np.sin(5 * a + ph[1]); Zl = zlow - hang * np.sin(3 * a + ph[3]) - .5 * hang * np.sin(7 * a + ph[1]) + tears * np.interp(a, np.linspace(a[0], a[-1], 90), q.random(90))
    G = c(0) + D[None] * (R + off + lap + puff * np.sin(np.pi * np.clip(f * .85 + .12, 0, 1)) ** .8 + g(a, f))[..., None] + U * (Zt * (1 - f) + Zl * f)[..., None]
    I_ = c(0) + D[None] * (R[None] + off + lap - .010 - .004 * np.linspace(0, 1, 4)[:, None])[..., None] + U * (Zt - np.linspace(.004, .050, 4)[:, None])[..., None]; O_ = c(0) + D * (R + off + lap - .003)[:, None] + U * (Zt + .0045)[:, None]
    F_ = np.concatenate([G[::-1], O_[None], I_]); w = np.concatenate([np.linspace(.03, .97, rows), [.985], np.linspace(.97, .60, 4)]); u = (np.linspace(0, 1, cols) * 3) % 2; u = np.where(u < 1, u, 2 - u) * .96 + .02; face(F_, np.stack([np.stack(put(place, u, np.full_like(u, x)), -1) for x in w]), np.broadcast_to(D, F_.shape), "cuff")
    B_ = np.stack([G[-1], G[-1] - D * thick, G[-3] - D * (thick + .002), G[-5] - D * .006]); face(B_, np.stack([np.stack(put(place, u, np.full_like(u, x)), -1) for x in (.03, .02, .06, .12)]), np.broadcast_to(-D, B_.shape), "cuff")
    if roll: tube(G[-1] - D * .0008, .0030, lining or place, "hem", 6, 9)
    if split is not None:
        for e, sg in ((0, 1), (-1, -1)): tube(G[:, e] - D[e] * .0012, .0026, lining or place, "hem", 6, 9)
    return G, D, R


def ear(P, size, place, n=9, awn=.045):
    """an ear of wheat on its stalk, light enough for a boot"""
    P = np.asarray(P, float); m = len(P) * 3 // 5; tube(P[:m + 2], .0013, place, "stalk", 5, 4); T = P[m:]; L = np.linspace(0, len(T) - 1.001, n)
    for i, x in enumerate(L):
        j = int(x); p = T[j] + (T[j + 1] - T[j]) * (x - j); ax = unit(T[j + 1] - T[j]); s0 = unit(np.cross(ax, [.3, .2, 1])); s1 = np.cross(ax, s0)
        for k in range(3):
            q = TAU * (k / 3 + (i % 2) / 6); o = s0 * math.cos(q) + s1 * math.sin(q); g = (.0135 - .0035 * i / n) * size; d = unit(ax + o * .48); s = np.cross(d, o); e = unit(np.cross(s, d)); u0 = rng.uniform(.02, .75); w = np.linspace(0, TAU, 6); H = np.stack([p + o * .0012 + d * g * h + (s * np.cos(w)[:, None] * .30 + e * np.sin(w)[:, None] * .24) * g * r for h, r in ((0, .35), (.3, 1), (.65, .85), (1, .06))]); grid(H, np.stack([np.stack(put(place, u0 + .2 * np.arange(6) / 5, np.full(6, v)), -1) for v in (.05, .35, .65, .95)]), "wheat")
            if awn: c = p + d * g * .9; z = np.linspace(0, 1, 4)[:, None]; tube(c + unit(ax + o * rng.uniform(.10, .26)) * awn * size * rng.uniform(.7, 1.1) * z - Z_ * .004 * z ** 2, [.00055, .0005, .0004, .0002], place, "awn", 3, 5)


def _cull(extra):
    """after the last is tucked in: its faces that no way leads to from outside are left out"""
    _tuck0(extra); mw = S.body.matrix_world; P = [mw @ v.co for v in S.body.data.vertices]; T1 = BVHTree.FromPolygons([extra.matrix_world @ v.co for v in extra.data.vertices], [tuple(f.vertices) for f in extra.data.polygons]); Pr = [right(q) for q in P]; T2 = BVHTree.FromPolygons(Pr, [tuple(f.vertices) for f in S.body.data.polygons if P[f.vertices[0]].x < .002])
    q = np.random.default_rng(3); D = [Vector(d / np.linalg.norm(d)) for d in q.normal(size=(56, 3))]; dead = []
    for f in S.body.data.polygons:
        Q = [Pr[i] for i in f.vertices]; c = sum(Q, Vector()) / len(Q); n = (Q[1] - Q[0]).cross(Q[2] - Q[0]); n = n if P[f.vertices[0]].x < 0 else -n
        if n.length < 1e-12 or c.z > .345: continue
        n = n.normalized(); see = False
        for x in (c, *(c * .15 + v * .85 for v in Q)):
            for d in D:
                d = d if d.dot(n) > 0 else -d
                if T1.ray_cast(x + n * .0006, d, .8)[0] is None and T2.ray_cast(x + n * .0006, d, .8)[0] is None: see = True; break
            if see: break
        if not see: dead.append(f.index)
    b = bmesh.new(); b.from_mesh(S.body.data); b.faces.ensure_lookup_table(); m = len(b.faces); bmesh.ops.delete(b, geom=[b.faces[i] for i in dead], context="FACES"); b.to_mesh(S.body.data); b.free(); S.body.data.update(); print("PARTS of the last left out", len(dead), "of", m)


_tuck0 = K3._tuck; K3._tuck = _cull
