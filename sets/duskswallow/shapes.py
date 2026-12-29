"""Shapes of the Dusk Swallow: quills (feather plates of real thickness with a raised copper border), calm shells round the trunk, the closer cut for the female body."""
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


# ---------------------------------------------------------------- folded plates
SK = .68                                                            # where in a fold its crest lies: a fold leans over the next one, as hair does


def folds(n, both=True):
    """the places of the points across a plate with n folds (to each side of its middle, or in one run) -> u (0 .. 1), how high the fold stands there (0 .. 1)"""
    q = np.r_[0, .05, .30, SK - .040, SK, SK + .035, .93]
    if both: x = np.unique(np.r_[[(i + q) for i in range(n + 1)]].ravel()) - SK; x = np.unique(np.r_[0, x[(x > 0) & (x < n)], n]); x = np.r_[-x[::-1], x[1:]]; u = (x / n + 1) / 2; t = np.mod(np.abs(x) + SK, 1)
    else: x = np.unique(np.r_[np.ravel([(i + q) for i in range(n)]), n]); u = x / n; t = np.mod(x, 1); t[-1] = 1
    h = np.where(t < SK, (t / SK) ** 1.12, (1 - t) / (1 - SK)); return u, .82 * h + .18 * h * h * (3 - 2 * h)      # flat flanks and a sharp crease: bent steel


def lame(f, n, L, off=.012, amp=.010, tooth=.020, lift=0., rows=6, place=None, both=True, bevel=.0052, thick=.0048, sides=False, wide=.30, edge=None, top=0., back=False, head_=0.):
    """a folded plate on the surface f(u, v, o) (u across, v = 0 at the root and 1 at the lower edge, o = metres above it), L = its length in metres. Every fold ends in a tooth with a ground edge.
    tooth: how much longer the crests are than the valleys (metres), lift: how far the lower edge stands off, top: how high the folds already stand at the root"""
    u, h = folds(n, both); m_ = (2 if both else 1) * n + 1; vary = np.interp(u, L01(0, 1, m_), rng.uniform(.45, 1.45, m_)); amp = amp * (.55 + .45 * vary); V1 = 1 + (h ** 1.15 - .45) * tooth * vary / L; k = 1 - (1 - L01(0, 1, rows)) ** 1.35; o = lambda q: off + amp * h * (top + (1 - top) * np.clip(q, 0, 1) ** 2.1) + lift * np.asarray(q) ** 2; U = np.broadcast_to(u, (rows, len(u))); Vb = V1 - bevel / L; VV = k[:, None] * Vb[None]
    G = f(U, VV, np.stack([o(q) for q in k])); N_ = unit(f(U, VV, np.stack([o(q) for q in k]) + .002) - G); s0 = rng.uniform(.0, .98 - wide * 2); uv = np.stack(put(place or S.p.M1, *np.broadcast_arrays((s0 + .02 + wide * 2 * u)[None], (.98 - .96 * k)[:, None])), -1); face(G, uv, N_, "plate")
    a, b, c = f(u, Vb, o(1.)), f(u, V1, o(1.) - thick * .72), f(u, V1 - .013 / L, o(1.) - thick * 1.5); r = edge or S.p.S1; ue = np.broadcast_to(.03 + .94 * u, (2, len(u))); face(np.stack([a, b]), np.stack(put(r, ue, np.array([[.8], [.2]]) + 0 * ue), -1), np.broadcast_to(N_[-1], (2,) + a.shape), "ground"); down = unit(b - a); face(np.stack([b, c]), np.stack(put(S.p.S2, ue, np.array([[.8], [.2]]) + 0 * ue), -1), np.stack([down - N_[-1]] * 2), "lip")
    if head_: q = np.stack([G[0], G[0] - N_[0] * head_ * .5, G[0] - N_[0] * head_]); d = unit(G[0] - G[1]); q[1] += d * .003; tube(G[0] - N_[0] * .0014, .0032, r, "rim", 6, 8); face(q, np.stack(put(S.p.S2, np.broadcast_to(ue[0], (3, len(u))), np.array([[.8], [.5], [.2]]) + 0 * u[None]), -1), np.broadcast_to(d, q.shape), "headband")      # its upper edge: bound, and closed towards the body
    if back: q = np.concatenate([G[::2], (b - N_[-1] * thick * .5)[None]]); m = np.concatenate([N_[::2], N_[-1:]]); q = q - m * thick * 1.5; ue = np.broadcast_to(.03 + .94 * u, q.shape[:2]); face(q, np.stack(put(S.p.S3, ue, np.broadcast_to(L01(.97, .03, len(q))[:, None], ue.shape)), -1), -m, "back")
    if sides:                                                       # its two ends: ground as well
        for j, w in ((0, -1), (-1, 1)):
            x = np.concatenate([G[:, j], b[None, j]]); m = np.concatenate([N_[:, j], N_[-1:, j]]); t = unit(np.gradient(x, axis=0)); out = unit(np.cross(t, m)); out = out * np.sign((out * (G[:, j] - G[:, j + (1 if j == 0 else -1)]).mean(0)).sum(-1, keepdims=True)); y = np.stack([x, x + out * bevel * .8 - m * thick * .72, x - m * thick * 2.2]); ue = np.broadcast_to(L01(.03, .97, len(x)), (2, len(x))); face(y[:2], np.stack(put(r, ue, np.array([[.8], [.2]]) + 0 * ue), -1), np.stack([m, m]), "ground"); face(y[1:], np.stack(put(S.p.S2, ue, np.array([[.8], [.2]]) + 0 * ue), -1), np.stack([out, out]), "lip")
    return G, N_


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


def on_head(a0, a1, z0, z1, bow=0.): return lambda U, V, O: head(a0 + (a1 - a0) * np.asarray(U), z0 + (z1 - z0) * np.asarray(V) - bow * (1 - (2 * np.asarray(U) - 1) ** 2), O)
def on_crown(half, g0, g1):
    """over the top of the skull, from the brow (g < 0) to the back"""
    def f(U, V, O): U, V, O = np.broadcast_arrays(*(np.asarray(x, float) for x in (U, V, O))); b = half * (2 * U - 1); g = g0 + (g1 - g0) * V; d = np.stack([np.sin(b), np.cos(b) * np.sin(g), np.cos(b) * np.cos(g)], -1); return np.array([0, -.002, ZC]) + d * np.array([.121, .151, TOP]) + unit(d / np.array([.121, .151, TOP])) * O[..., None]
    return f


# ---------------------------------------------------------------- spines, teeth, links, fur
def spine(C, w, t, n, place=None, tip=None, edge=.16, prof=([0, .12, .35, .7, 1], [.72, 1, .84, .42, .012])):
    """a forged spine, flat, with a ridge on both sides and ground edges: along the points C, w = half width, t = half thickness, n = the way its flat side looks"""
    C = np.asarray(C, float); k = L01(0, 1, len(C)); T = unit(np.gradient(C, axis=0)); n = np.broadcast_to(np.asarray(n, float), C.shape); s = unit(np.cross(T, n)); m = np.cross(s, T); W = w * ip(k, *prof); H = t * ip(k, [0, .12, .5, 1], [.9, 1, .75, .04])
    for sg in (1, -1):
        x, y = np.array([-1 + edge, -.35, -.05, .05, .35, 1 - edge]), np.array([.36, .78, 1, 1, .78, .36]); G = C[:, None] + s[:, None] * (W[:, None] * x)[..., None] + m[:, None] * (sg * H[:, None] * y)[..., None]; u0 = rng.uniform(0, .5); face(G, np.stack(put(place or S.p.M1, *np.broadcast_arrays(u0 + .25 * (x + 1), (.98 - .96 * k)[:, None])), -1), m[:, None] * sg + 0 * G, "spine")
        for e in (1, -1): G = np.stack([C + s * (W * e * (1 - edge))[:, None] + m * (sg * H * .36)[:, None], C + s * (W * e)[:, None]]); u_ = np.broadcast_to(L01(.03, .97, len(C)), (2, len(C))); face(G, np.stack(put(tip or S.p.S1, u_, np.array([[.8], [.2]]) + 0 * u_), -1), np.stack([m * sg + s * e] * 2), "ground")


def fang(c, d, L, r, to=(0, 0, 0), place=None, rows=7, sides=8, flat=.82, power=.75, across=None):
    """a tooth: root at c, along d, its tip bent towards to"""
    d = unit(d); to = np.asarray(to, float); k = L01(0, 1, rows); C = np.asarray(c, float) + d * (L * k)[:, None] + to * (L * k ** 2)[:, None]; T = unit(np.gradient(C, axis=0)); a = np.asarray(across if across is not None else np.cross(d, (0, .1, 1) if abs(d[2]) < .9 else (0, 1, 0)), float); e1 = unit(a - T * (T @ a)[:, None]); e2 = np.cross(T, e1); R = r * np.interp(k, [0, .10, .22, 1], [.86, 1.0, .97, .0]) * np.where(k > .22, np.clip((1 - k) / .78, 0, 1) ** (power - 1) if False else 1, 1); R = r * np.where(k < .2, .86 + .14 * np.sin(k / .2 * pi / 2), np.clip((1 - k) / .8, 0, 1) ** power) + .0002; q = L01(0, TAU, sides + 1)
    grid(C[:, None] + (e1[:, None] * np.cos(q)[None, :, None] * flat + e2[:, None] * np.sin(q)[None, :, None]) * R[:, None, None], np.stack(put(place or S.p.BONE, *np.broadcast_arrays((.03 + .94 * q / TAU)[None], (.98 - .96 * k)[:, None])), -1), "tooth")


def link(c, t, n, a=.0150, b=.0098, r=.0030, place=None, open_=0., sides=6):
    """one link of a chain: long along t, flat across n; open_: how far (radians) it is bent open at its lower end"""
    t, n = unit(t), np.asarray(n, float); n = unit(n - t * n.dot(t)); s = np.cross(n, t); q = L01(0, TAU, 19) if not open_ else L01(-pi + open_, pi, 19); f = lambda x: np.sign(x) * np.abs(x) ** .80; P = np.asarray(c, float) + t * (a * f(np.cos(q)))[:, None] + s * (b * f(np.sin(q)))[:, None]
    if open_: P = P + s * (-.55 * b * np.clip(1 - np.arange(19) / 6, 0, 1) ** 1.5)[:, None] - t * (.35 * a * np.clip(1 - np.arange(19) / 6, 0, 1) ** 1.5)[:, None]
    tube(P, r * (1 + .10 * np.sin(q * 3 + 1)), place or S.p.RUST, "link", sides, 6)


def chain(P, a=.0150, b=.0098, r=.0030, first=None, last=0., turn=0.):
    """links one through the other along the line P[0] .. P[-1]"""
    P = np.asarray(P, float); d = P[-1] - P[0]; L = np.linalg.norm(d); d = d / L; step = 2 * (a - r * 1.05); m = max(int(round(L / step)), 1); e = unit(np.cross(d, (1, .2, .1) if abs(d[0]) < .8 else (0, 1, 0))); f = np.cross(d, e)
    for i in range(m): w = (i % 2) * pi / 2 + turn + .10 * math.sin(i * 2.3); link(P[0] + d * step * (i + .5), d, e * math.cos(w) + f * math.sin(w), a, b, r, None, last if i == m - 1 else 0.)
    return P[0] + d * step * m


def lock_of_hair(c, d, n, L, w, sweep=0., place=None, u=0., rows=5):
    """one lock of a pelt: three sided, bent, drawn out to a point"""
    d = unit(d); n = np.asarray(n, float); n = unit(n - d * n.dot(d)); s = np.cross(d, n); k = L01(0, 1, rows); C = np.asarray(c, float) + d * (L * k)[:, None] + n * (L * (.26 * np.sin(k * 2.2) - .30 * k ** 2))[:, None] + s * (L * sweep * k ** 2)[:, None]; T = unit(np.gradient(C, axis=0)); b = unit(np.cross(T, n)); m = np.cross(b, T); W = w * ip(k, [0, .25, .55, .82, 1], [.62, 1, .78, .36, .015])
    x, y = np.array([-1, 0, 1, 0, -1.]), np.array([-.10, .50, -.10, -.34, -.10]); G = C[:, None] + b[:, None] * (W[:, None] * x)[..., None] + m[:, None] * (W[:, None] * y)[..., None]; grid(G, np.stack(put(place or S.p.FUR, *np.broadcast_arrays((u + .16 * (np.array([0, .5, 1, .5, 0])))[None], (.97 - .94 * k)[:, None])), -1), "hair")


def pelt_(P, N_, D_, L, w, seed=0, locks=3, lift=.22):
    """tufts at the points P, away along N_, combed along D_"""
    q = np.random.default_rng(seed); N_, D_ = (np.broadcast_to(np.asarray(x, float), P.shape) for x in (N_, D_))
    for i in range(len(P)):
        n = unit(N_[i]); d0 = unit(D_[i] + n * lift * q.uniform(.5, 1.5)); s = np.cross(d0, n); way = q.normal() * .22; L0 = L * q.uniform(.78, 1.22)
        for j in range(locks): x = (j - (locks - 1) / 2) / max((locks - 1) / 2, 1); lock_of_hair(P[i] + s * w * 1.05 * x + n * q.uniform(0, .003), d0 + s * (.20 * x + way + q.normal() * .10), n, L0 * (1.05 - .28 * abs(x)) * q.uniform(.85, 1.12), w * q.uniform(.8, 1.2), q.normal() * .16, None, .83 if q.random() < .13 else q.uniform(0, .62))


def bolt(c, n, r, place=None, seg=8): lathe([(r * 1.12, -.0008), (r * 1.0, r * .30), (r * .70, r * .62), (0, r * .74)], place or S.p.S2, c, n, seg)


def arm_at(t, s, o): c = S.W + S.UP * t; d = S.OUT * math.cos(s) + S.SIDE * math.sin(s); return np.array(c + d * ((reach(c, d) or .05) + o))
def arm_n(s): return np.array(S.OUT * math.cos(s) + S.SIDE * math.sin(s))
def shin_at(z, s, o): c = Vector((-.153, .062, z)); d = S.Y * math.cos(s) + S.X * math.sin(s); return np.array(c + d * ((reach(c, d) or .06) + o))
def shin_n(s): return np.array(S.Y * math.cos(s) + S.X * math.sin(s))


def stitches(P, n, r=.0011, gap=.012, place=None):
    """thick saddler's thread along a line, one short stitch after another"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = int(L[-1] / gap); n = np.broadcast_to(n, P.shape)
    for i in range(m): t = np.array([i + .18, i + .5, i + .82]) * gap; C = np.stack([np.interp(t, L, P[:, j]) for j in range(3)], -1); N_ = np.stack([np.interp(t, L, n[:, j]) for j in range(3)], -1); tube(C + N_ * np.array([0, .0012, 0])[:, None], r, place or S.p.S3, "thread", 4, 6)


# ---------------------------------------------------------------- quills
FEATHER = ([0, .10, .34, .62, .84, .95, 1], [.62, .80, 1, .93, .60, .24, 0.])          # the outline of a feather: a broad vane, a pointed end
BLADE_ = ([0, .15, .5, .8, 1], [.70, .95, 1, .62, 0.])


def quill(C, N_, w, place=None, prof=FEATHER, thick=.0045, border=.0036, bead=.0016, crown=.0030, cup=3.0, shaft=.0016, rim=None, back=None, skew=0.):
    """a feather as a plate with a body: C = its middle line, N_ = outwards, w = half its width. Vane slightly arched, a ridge along the shaft, a raised copper border that runs into a point, a closed back"""
    C, N_ = np.asarray(C, float), np.asarray(N_, float); N_ = np.broadcast_to(N_, C.shape); n = len(C); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; k = k / k[-1]; T = unit(np.gradient(C, axis=0)); N_ = unit(N_ - T * (N_ * T).sum(-1, keepdims=True)); S_ = np.cross(T, N_)
    W = np.maximum(w * pch(k, *prof), .0004); e = np.minimum(border, W * .55); fi = W - e; end_ = np.clip(W / (2.2 * border), .12, 1); th = thick * (.35 + .65 * end_); H = crown * end_
    at_ = lambda m, h: C + S_ * (m + skew * w * k ** 2)[:, None] + N_ * (h - cup * m * m)[:, None]; hf = lambda m: H * (1 - (m / W) ** 2); s0 = np.minimum(.0030, fi * .30); r_ = shaft * end_ * (1 - .5 * k)
    F_ = [at_(-fi, hf(fi)), at_(-fi * .55, hf(fi * .55)), at_(-s0, hf(s0)), at_(0 * W, hf(0 * W) + r_), at_(s0, hf(s0)), at_(fi * .55, hf(fi * .55)), at_(fi, hf(fi))]; u = np.array([.03, .24, .44, .5, .56, .76, .97]); G = np.stack(F_, 1); face(G, np.stack(put(place or S.p.M2, *np.broadcast_arrays(u[None], (.98 - .96 * k)[:, None])), -1), np.broadcast_to(N_[:, None], G.shape), "vane")
    L_ = k * np.linalg.norm(np.diff(C, axis=0), axis=1).sum() * 6 % 2; L_ = np.where(L_ < 1, L_, 2 - L_) * .96 + .02; b = bead * end_
    for sg in (1, -1):
        R = np.stack([at_(sg * fi, hf(fi)), at_(sg * (W - .74 * e), hf(fi) + b), at_(sg * (W - .26 * e), hf(fi) + b * .9), at_(sg * W, hf(W) - th * .30), at_(sg * (W - .12 * e), hf(W) - th)]); face(R, np.stack(put(rim or S.p.S1, np.broadcast_to(L_, R.shape[:2]), np.broadcast_to(np.array([.95, .72, .5, .28, .05])[:, None], R.shape[:2])), -1), np.broadcast_to(N_ + S_ * sg * .6, R.shape), "bead")
    q = np.array([-1, -.4, .4, 1]); B_ = np.stack([at_((W - .12 * e) * x, hf(W) - th - .0004 * end_ * (abs(x) < .9)) for x in q], 1); face(B_, np.stack(put(back or S.p.S2, *np.broadcast_arrays((.5 + .47 * q)[None], (.98 - .96 * k)[:, None])), -1), np.broadcast_to(-N_[:, None], B_.shape), "back")
    a = np.stack([np.stack([x[0] for x in F_]), np.stack([B_[0, 0] * (1 - x) + B_[0, 3] * x for x in (u - .03) / .94])]); face(a, np.stack(put(S.p.S2, *np.broadcast_arrays(u[None], np.array([[.8], [.2]]))), -1), np.broadcast_to(-T[0], a.shape), "root"); return C, N_, S_


def along_body(a, z, off, n=17, joint=True):
    """a line over the trunk through the angles a at the heights z -> points, normals"""
    t = L01(0, 1, len(a)); q = L01(0, 1, n); A_, Z, O = pch(q, t, np.asarray(a, float)), pch(q, t, np.asarray(z, float)), np.interp(q, L01(0, 1, len(np.atleast_1d(off))), np.atleast_1d(off)); e = .012; f = lambda da, dz: at_body(A_ + da, Z + dz, 0.); N_ = unit(np.cross(f(e, 0) - f(-e, 0), f(0, e) - f(0, -e))); r = at_body(A_, Z, 0.) - np.stack([0 * Z, 0 * Z + body_kit.CY, Z], -1); N_ = N_ * np.sign((N_ * r).sum(-1, keepdims=True)); return at_body(A_, Z, 0.) + N_ * O[:, None], N_


def along_head(a, z, off, n=17):
    t = L01(0, 1, len(a)); q = L01(0, 1, n); P = head(pch(q, t, np.asarray(a, float)), pch(q, t, np.asarray(z, float)), 0.); N_ = hn(P); return P + N_ * np.interp(q, L01(0, 1, len(np.atleast_1d(off))), np.atleast_1d(off))[:, None], N_


def along(f, u, v, off, n=13):
    """the same on any surface f(U, V, O)"""
    t = L01(0, 1, len(u)); q = L01(0, 1, n); U, V = pch(q, t, np.asarray(u, float)), pch(q, t, np.asarray(v, float)); O = np.interp(q, L01(0, 1, len(np.atleast_1d(off))), np.atleast_1d(off)); P = f(U, V, O); return P, unit(f(U, V, O + .004) - P)


def shell_(TH, Z, off, place, rim=.0030, thick=.0050, lines=True, uv=None):
    """a calm plate round the trunk, over a grid of angles and heights; its whole edge is bound in copper"""
    P = at_body(TH, Z, off); n = nr(np.broadcast_to(TH, P.shape[:2])); slab(P, thick, place, "plate", uv, n)
    if rim: tube(hoop(P) + np.concatenate([n[0], n[1:, -1], n[-1, ::-1][1:], n[::-1, 0][1:]]) * .0004, rim, S.p.S1, "rim", 6, 8)
    return P, n


# ---------------------------------------------------------------- the cut
def cut(P, fem):
    """draws the finished chest in: in small steps for everybody (WHO = 0), closer for the female body. Works on places only, so both models have the same points, faces and pictures.
    What must meet other pieces stays where it is: the neck above 1.50 m, everything below the belt, the sleeves from the elbow on"""
    P = np.array(P, float); x, y, z = P[..., 0].copy(), P[..., 1].copy(), P[..., 2].copy(); ax = np.abs(x); Z_k = [1.02, 1.065, 1.11, 1.155, 1.20, 1.25, 1.31, 1.37, 1.43, 1.48, 1.52]
    fx = pch(z, Z_k, [1, .970, .840, .715, .672, .710, .815, .870, .872, .925, 1] if fem else [1, 1, .965, .925, .905, .925, .960, .985, 1, 1, 1]); fy = pch(z, Z_k, [1, .980, .905, .825, .800, .830, .900, .930, .945, .975, 1] if fem else [1, 1, .98, .955, .945, .955, .975, .99, 1, 1, 1])
    A0, D1 = np.array(B.A0), np.array(k3.d1); q = np.stack([ax, y, z], -1) - A0; t = q @ D1; r = np.linalg.norm(q - t[..., None] * D1, axis=-1); arm = np.clip((ax - .195) / .05, 0, 1) * np.clip((.17 - r) / .04, 0, 1) * np.clip((t + .02) / .05, 0, 1); fade = 1 - np.clip((t - .10) / .16, 0, 1) ** 2 * (3 - 2 * np.clip((t - .10) / .16, 0, 1))
    far = 1 - arm * (1 - fade) if True else 1; lim = .190; nx = ax - (1 - fx) * np.minimum(ax, lim) * far; ny = y - (1 - fy) * np.clip(y - body_kit.CY, -.17, .17) * far
    if fem:
        h = np.clip((1.062 - z) / .15, 0, 1.3) * .095; nx, ny = nx * (1 + h), body_kit.CY + (ny - body_kit.CY) * (1 + h * .8)          # the feathers of the skirt stand out a little more
        k = np.clip(-(y - .02) / .06, 0, 1); ny -= .016 * np.exp(-((z - 1.330) / .050) ** 2) * np.exp(-(ax / .120) ** 4) * k      # one arched breastplate
    s = arm * fade; c = A0 + t[..., None] * D1; c[..., 0] -= (1 - fx) * lim * fade; m = np.stack([nx, ny, z], -1); shr = 1 - (.25 if fem else .07) * s; m = c + (m - c) * shr[..., None]; nx, ny, z = m[..., 0], m[..., 1], m[..., 2]
    return np.stack([np.sign(x) * nx, ny, z], -1)


def tailor(fem):
    kit_mesh.V[:] = [cut(q, fem) for q in kit_mesh.V]; MARKS[:] = [(cut(g, fem), w) for g, w in MARKS]
    mw = S.shirt.matrix_world; inv = mw.inverted(); Q = cut(np.array([mw @ v.co for v in S.shirt.data.vertices]), fem); [setattr(v, "co", inv @ Vector(q)) for v, q in zip(S.shirt.data.vertices, Q)]; S.shirt.data.update()

