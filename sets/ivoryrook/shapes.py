"""Shapes every slim set shares (taken from ../duskswallow/shapes.py): smooth tables of the body, weights, the closer cut for the female body."""
import lean  # noqa
from kit3 import *  # noqa
import body_kit, kit_mesh, kit3 as k3
import small as nd
L01 = np.linspace; ip = lambda x, a, b: np.interp(x, a, b); pi = np.pi; MARKS = []; CHEST_ = {"j015": 1.}; HIP_ = {"j001": 1.}
sq = lambda a, b, r: np.stack(put(r, *np.meshgrid(L01(.03, .97, b), L01(.97, .03, a))), -1)
pch = nd.pchip


class rides:
    """everything laid down inside goes with these joints; w: a dict, or a function of the point"""
    def __init__(s, w): s.w = w if callable(w) else (lambda c: w)
    def __enter__(s): s.V = kit_mesh.V; s.n = len(s.V)
    def __exit__(s, *a): MARKS.extend((np.asarray(q).reshape(-1, 3), s.w) for q in s.V[s.n:])


def own_weights():
    old = k3.weigh_parts
    def f(o, arm):
        old(o, arm); from mathutils.kdtree import KDTree
        A = [(q, w) for g, w in MARKS for q in g]; kd = KDTree(max(len(A), 1)); [kd.insert(Vector(q), i) for i, (q, _) in enumerate(A)]; kd.balance(); name = {g.name.split("_")[0]: g for g in o.vertex_groups}; bones = {b.name.split("_")[0]: b.name for b in arm.data.bones}; n = 0
        for v in o.data.vertices:
            _, i, d = kd.find(v.co)
            if d is None or d > 2e-5: continue
            n += 1; [g.remove([v.index]) for g in o.vertex_groups if any(e.group == g.index for e in v.groups)]
            for j, x in A[i][1](v.co).items():
                if x < .003: continue
                if j not in name: name[j] = o.vertex_groups.new(name=bones[j])
                name[j].add([v.index], x, "REPLACE")
        print("KIT own weights", n, "points")
    k3.weigh_parts = f; wo = k3.w_of
    def flank(c, sleeve=False, body=False):
        """the undersuit's side stays with the trunk: only what lies close round the arm's bones goes up with it (else a raised arm draws a sail out of the ribs)"""
        w = wo(c, sleeve, body)
        if not sleeve or c.z < 1.0: return w
        t, q, _ = body_kit.on_arm(c); s = float(sm((Vector((abs(c.x), c.y, c.z)) - q).length, .078, .112)) * float(sm(t, .02, .09)) * (1 - float(sm(t, body_kit.L1, body_kit.L1 + .08)) * float(abs(c.x) > .36))
        if s <= 0: return w
        b = wo(Vector((0, c.y, c.z)), sleeve, body); return {j: w.get(j, 0) * (1 - s) + b.get(j, 0) * s for j in {*w, *b}}
    k3.w_of = flank


def spline(P, n=24):
    P = np.asarray(P, float); Q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); t = L01(0, len(P) - 1, n); i = np.clip(t.astype(int), 0, len(P) - 2); f = (t - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


_RB = {}
def rb(th, z):
    """how far the clothed body reaches: from one smooth table, so that plates come out large and even; below the hip nothing comes back in"""
    if "R" not in _RB:
        T, Z = L01(-pi, pi, 145), np.arange(.66, 1.561, .0125); R = np.array([[body_kit.radius(float(t), float(max(x, .80))) for t in T[:-1]] for x in Z]); R = nd.maximum_filter(R, (3, 5), mode=("nearest", "wrap")); lo = np.flatnonzero(Z < 1.0)[::-1]
        for i in lo: R[i] = np.maximum(R[i], R[i + 1] * 1.00125)
        R = nd.gaussian_filter(R, (1.6, 2.0), mode=("nearest", "wrap")); _RB.update(R=np.c_[R, R[:, :1]], Z=Z)
    R, Z = _RB["R"], _RB["Z"]; th = np.mod(np.asarray(th, float) + pi, TAU); return nd.map_coordinates(R, [np.clip((np.asarray(z, float) - Z[0]) / .0125, 0, len(Z) - 1), th / TAU * 144], order=1)


def at_body(th, z, o): th, z, o = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float), np.asarray(o, float)); r = rb(th, z) + o; return np.stack([r * np.sin(th), body_kit.CY - r * np.cos(th), z], -1)


def on_trunk(mid, half, z0, z1, sag=0.): return lambda U, V, O: at_body(mid + half * (2 * np.asarray(U) - 1), z0 + (z1 - z0) * np.asarray(V) - sag * (1 - (2 * np.asarray(U) - 1) ** 2), O)


def on_shoulder(sd, t0, t1, r0, r1, wd, mid=0.):
    A0, D1, U0, F0 = np.array(B.A0), np.array(k3.d1), np.array(k3.up0), np.array(k3.fw); m = np.array([sd, 1, 1])
    def f(U, V, O): U, V, O = np.broadcast_arrays(*(np.asarray(x, float) for x in (U, V, O))); a = mid + wd * (2 * U - 1); r = r0 + (r1 - r0) * np.sin(np.clip(V, 0, 1.1) * pi / 2) ** .8 + O; return (A0 + D1 * (t0 + (t1 - t0) * V + .020 * np.cos(a) * V)[..., None] + (U0 * np.cos(a)[..., None] + F0 * np.sin(a)[..., None]) * r[..., None]) * m
    return f


def round_limb(axis, k, d1_, d2_, A_):
    """how far the limb reaches at the places k along its axis, in the directions A_: smoothed"""
    D = [d1_ * math.cos(a) + d2_ * math.sin(a) for a in A_]; R = np.array([[reach(axis(float(x)), d) or np.nan for d in D] for x in k]); m = np.nanmedian(R); R = np.where(np.isnan(R), m, np.clip(R, m * .72, m * 1.4))
    for _ in range(3): R[:, 1:-1] = .5 * R[:, 1:-1] + .25 * (R[:, :-2] + R[:, 2:])
    return R, np.array([list(d) for d in D])


def on_limb(axis, d1_, d2_, mid, wide, smooth_=2.):
    """axis(0) .. axis(1) from the plate's root to its lower edge"""
    kk = L01(-.10, 1.25, 23); A_ = L01(-wide * 1.02, wide * 1.02, 33); R, _ = round_limb(axis, kk, d1_, d2_, mid + A_); R = nd.gaussian_filter(np.maximum(R, nd.maximum_filter(R, (3, 1))), (smooth_, 1.)); X0, X1 = np.array(axis(0.)), np.array(axis(1.)); d1n, d2n = np.array(d1_), np.array(d2_)
    def f(U, V, O): U, V, O = np.broadcast_arrays(*(np.asarray(x, float) for x in (U, V, O))); a = wide * (2 * U - 1); r = nd.map_coordinates(R, [np.clip((V + .10) / 1.35 * 22, 0, 22), np.clip((a / (wide * 1.02) + 1) / 2 * 32, 0, 32)], order=1) + O; return X0 + (X1 - X0) * V[..., None] + (d1n * np.cos(mid + a)[..., None] + d2n * np.sin(mid + a)[..., None]) * r[..., None]
    return f


def bolt(c, n, r, place=None, seg=8): lathe([(r * 1.12, -.0008), (r * 1.0, r * .30), (r * .70, r * .62), (0, r * .74)], place or S.p.S2, c, n, seg)


def arm_at(t, s, o): c = S.W + S.UP * t; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); return np.array(c + d * ((reach(c, d) or .05) + o))


def arm_n(s): return np.array(S.OUT * math.cos(s) + S.SIDE * math.sin(s))


def shin_at(z, s, o): c = Vector((-.153, .062, z)); d = S.Y * math.cos(s) + S.X * math.sin(s); return np.array(c + d * ((reach(c, d) or .06) + o))


def shin_n(s): return np.array(S.Y * math.cos(s) + S.X * math.sin(s))


def stitches(P, n, r=.0011, gap=.012, place=None):
    """thick saddler's thread along a line, one short stitch after another"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = int(L[-1] / gap); n = np.broadcast_to(n, P.shape)
    for i in range(m): t = np.array([i + .18, i + .5, i + .82]) * gap; C = np.stack([np.interp(t, L, P[:, j]) for j in range(3)], -1); N_ = np.stack([np.interp(t, L, n[:, j]) for j in range(3)], -1); tube(C + N_ * np.array([0, .0012, 0])[:, None], r, place or S.p.S3, "thread", 4, 6)


def along_body(a, z, off, n=17, joint=True):
    """a line over the trunk through the angles a at the heights z -> points, normals"""
    t = L01(0, 1, len(a)); q = L01(0, 1, n); A_, Z, O = pch(q, t, np.asarray(a, float)), pch(q, t, np.asarray(z, float)), np.interp(q, L01(0, 1, len(np.atleast_1d(off))), np.atleast_1d(off)); e = .012; f = lambda da, dz: at_body(A_ + da, Z + dz, 0.); N_ = unit(np.cross(f(e, 0) - f(-e, 0), f(0, e) - f(0, -e))); r = at_body(A_, Z, 0.) - np.stack([0 * Z, 0 * Z + body_kit.CY, Z], -1); N_ = N_ * np.sign((N_ * r).sum(-1, keepdims=True)); return at_body(A_, Z, 0.) + N_ * O[:, None], N_


def cut(P, fem):
    """draws the finished chest in: in small steps for everybody (WHO = 0), closer for the female body. Works on places only, so both models have the same points, faces and pictures.
    What must meet other pieces stays where it is: the neck above 1.50 m, everything below the belt, the sleeves from the elbow on"""
    P = np.array(P, float); x, y, z = P[..., 0].copy(), P[..., 1].copy(), P[..., 2].copy(); ax = np.abs(x); Z_k = [1.02, 1.065, 1.11, 1.155, 1.20, 1.25, 1.31, 1.37, 1.43, 1.48, 1.52]
    fx = pch(z, Z_k, [1, .970, .840, .715, .672, .710, .815, .870, .872, .925, 1] if fem else [1, 1, .965, .925, .905, .925, .960, .985, 1, 1, 1]); fy = pch(z, Z_k, [1, .980, .905, .825, .800, .830, .900, .930, .945, .975, 1] if fem else [1, 1, .98, .955, .945, .955, .975, .99, 1, 1, 1])
    A0, D1 = np.array(B.A0), np.array(k3.d1); q = np.stack([ax, y, z], -1) - A0; t = q @ D1; r = np.linalg.norm(q - t[..., None] * D1, axis=-1); arm = np.clip((ax - .195) / .05, 0, 1) * np.clip((.17 - r) / .04, 0, 1) * np.clip((t + .02) / .05, 0, 1); fade = 1 - np.clip((t - .10) / .16, 0, 1) ** 2 * (3 - 2 * np.clip((t - .10) / .16, 0, 1))
    far = 1 - arm * (1 - fade) if True else 1; lim = .190; nx = ax - (1 - fx) * np.minimum(ax, lim) * far; ny = y - (1 - fy) * np.clip(y - body_kit.CY, -.17, .17) * far
    if fem:
        h = np.clip((1.062 - z) / .15, 0, 1.3) * .040; nx, ny = nx * (1 + h), body_kit.CY + (ny - body_kit.CY) * (1 + h * .8)          # the feathers of the skirt stand out a little more
        k = np.clip(-(y - .02) / .06, 0, 1); ny -= .016 * np.exp(-((z - 1.330) / .050) ** 2) * np.exp(-(ax / .120) ** 4) * k      # one arched breastplate
    s = arm * fade; c = A0 + t[..., None] * D1; c[..., 0] -= (1 - fx) * lim * fade; m = np.stack([nx, ny, z], -1); shr = 1 - (.25 if fem else .07) * s; m = c + (m - c) * shr[..., None]; nx, ny, z = m[..., 0], m[..., 1], m[..., 2]
    return np.stack([np.sign(x) * nx, ny, z], -1)
