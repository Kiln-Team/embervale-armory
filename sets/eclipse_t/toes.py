"""Blender: a foot of its own for the combat sets' boots (<set>_t/make.py). The shaft comes from the set's own make.py (<set>_fur), run without its lines for the foot; the foot is a shell
described by stations from the toe to the instep, on which plates, caps and ornaments are laid; a sole with a heel closes it from below, a counter from behind."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(HERE, ".."); sys.path[:0] = [os.path.join(SETS, "kit3"), os.path.join(SETS, "harvest_b")]
from kit3 import *  # noqa
import kit3 as K3
FOOT = ("foot_ax(", "lathe([(.050, -.016)", "lathe([(.047, -.016)", "wrap(shin_ax(.150, .012)", "(-.179 + x", "tusk(np.array([[-.165 + x", "barnacles((-.200", "(-.153 + x, -.205", "[-.153 + x * .8", "lathe([(.0480", "[-.182 + x, -.176", "shard((-.185", "leaf((-.172", "horn((-.179", "[x, -.190, .046]", "for y in (.030, -.045, -.100)")


def shaft(name, folder, change=lambda t: t):
    """runs the feet branch of the set's own make.py without its foot; -> its names (sun, coral, jaw ...)"""
    t = open(os.path.join(SETS, name + "_fur", "make.py"), encoding="utf-8").read(); L = t.split("\n"); a = next(i for i, l in enumerate(L) if re.match(r'(el)?if which == "(?:helm|hood|hat)"', l)); b = next(i for i, l in enumerate(L) if re.match(r'(el)?if which == "feet"', l)); c = next((i for i in range(b + 1, len(L)) if re.match(r'(elif|else|if)\b', L[i])), len(L)); body = []
    for l in L[b + 1:c]:
        l = re.sub(r";\s*end\(\)\s*$", "", l)
        if l.strip() == "end()" or not l.strip(): continue
        if any(f in l for f in FOOT):
            k = [] if l.strip().startswith(("for ", "if ")) else [x for x in l.strip().split("; ") if not any(f in x for f in FOOT)]; print("PARTS shaft without:", l.strip()[:90])
            if not k: continue
            l = l[:len(l) - len(l.lstrip())] + "; ".join(k)
        body.append(l)
    g = {"__file__": os.path.join(folder, "make.py"), "__name__": "shaft"}; exec(compile("\n".join(L[:a]) + "\nif True:\n" + change("\n".join(body)), name, "exec"), g)
    global WB; import workboot as WB; WB.last(); return g


class Foot:
    """stations toe -> instep: (y of the lower edge, y of the ridge, height of the ridge, middle x, half width, height of the lower edge)"""
    BASE = [(-.204, -.200, .034, -.170, .018, .012), (-.196, -.189, .054, -.171, .039, .011), (-.166, -.156, .074, -.172, .058, .011), (-.128, -.116, .095, -.174, .071, .011), (-.086, -.076, .120, -.176, .079, .011), (-.040, -.044, .150, -.176, .078, .011), (.012, -.030, .182, -.172, .075, .011)]
    def __init__(s, st=None, box=.86, arch=.80, keel=0.0, clear=.0040, front=None):
        A = np.array(st or s.BASE, float); s.fit(A, front); s.n = len(A); q = np.linspace(0, s.n - 1, (s.n - 1) * 24 + 1); T = np.stack([np.interp(q, range(s.n), A[:, i]) for i in range(6)], -1)
        for _ in range(60): T[1:-1] = .5 * T[1:-1] + .25 * (T[2:] + T[:-2])
        s.q, s.T, s.box, s.arch, s.keel, s.clear = q, T, box, arch, keel, clear
    def fit(s, A, front):
        """front = the y the toe may reach: the stations before the ball of the foot are drawn together"""
        if front is None: return
        f = (front + .100) / (A[0, 0] + .100)
        for i in (0, 1): A[:, i] = np.where(A[:, i] < -.100, -.100 + (A[:, i] + .100) * f, A[:, i])
    def raw(s, k, u):
        if k < 0:                                                         # k -1 .. 0: the front goes down to the sole
            P = s.raw(0.0, u); z = np.interp(0, s.q, s.T[:, 5]); P[1] -= .0015 * math.sin(-k * math.pi / 2); P[2] = z + (P[2] - z) * (1 + max(k, -1)); return P
        yb, yt, zt, cx, hw, zb = (np.interp(np.clip(k, 0, s.n - 1), s.q, s.T[:, i]) for i in range(6)); a = np.clip(u, -1, 1) * math.pi / 2; c, sn = max(math.cos(a), 0) ** s.arch, math.copysign(abs(math.sin(a)) ** s.box, u)
        P = np.array([cx - hw * sn, yb + (yt - yb) * c, zb + (zt - zb) * c + s.keel * math.exp(-(u / .16) ** 2)])
        if s.clear is not None:
            o = Vector((cx, min(P[1], -.0), .026)); o.y = max(o.y, -.160); d = Vector(P) - o; r = d.length
            if r > 1e-4 and u * u < .96: h = K3.reach(o, d / r, .16); r2 = max(r, (h or 0) + s.clear) if h and h < .15 else r; P = np.array(o + d / r * r2)
        return P
    def at(s, k, u, off=0.0):
        """a point of the shell, off metres above it -> point, the way out"""
        e = .05; P = s.raw(k, u); a = s.raw(min(k + e, s.n - 1), u) - s.raw(max(k - e, -1), u); b = s.raw(k, min(u + e, 1)) - s.raw(k, max(u - e, -1)); n = unit(np.cross(a, b)); cx = np.interp(k, s.q, s.T[:, 3])
        if n @ (P - np.array([cx, P[1] + .05 * (k < .3) + .02 * (.3 <= k < 1), .02])) < 0: n = -n
        return P + n * off, n
    def grid(s, k0, k1, off=0.0, u0=-1.0, u1=1.0, rows=7, cols=23, front=None, back=None, puff=0.0, soft=2):
        """k0 = the front edge, k1 = the back edge; front(u), back(u) are added to them"""
        G, D = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 3))
        for j, u in enumerate(np.linspace(u0, u1, cols)):
            a, b = k0 + (front(u) if front else 0), k1 + (back(u) if back else 0)
            for i, x in enumerate(np.linspace(0, 1, rows)): G[i, j], D[i, j] = s.at(b + (a - b) * x, u, off(x) if callable(off) else off + puff * math.sin(math.pi * x))
        for _ in range(soft): D[1:-1] = unit(.5 * D[1:-1] + .25 * (D[2:] + D[:-2])); D[:, 1:-1] = unit(.5 * D[:, 1:-1] + .25 * (D[:, 2:] + D[:, :-2]))
        G[..., 2] = np.maximum(G[..., 2], .0085); return G, D


def uv_true(G, amount=.30, seed=0):
    """the paint in true measure, somewhere in its place"""
    a, b = G.shape[:2]; x = np.linalg.norm(np.diff(G[a // 2], axis=0), axis=1).sum() / amount; y = np.linalg.norm(np.diff(G[:, b // 2], axis=0), axis=1).sum() / amount; x, y = min(x, .95), min(y, .95); q = np.random.default_rng(seed + 50); u, v = q.uniform(.02, .98 - x), q.uniform(.02, .98 - y); return np.stack(np.meshgrid(np.linspace(u, u + x, b), np.linspace(v + y, v, a)), -1)


def lame(F_, k0, k1, off, r, rim=None, rimr=.0028, thick=.0045, seed=0, part="plate", rim_at="all", **kw):
    """one plate over the foot, its front edge rimmed"""
    G, D = F_.grid(k0, k1, off, **kw); slab(G, thick, r, part, uv_true(G, seed=seed), D)
    if rim: tube(hoop(G) if rim_at == "all" else G[rim_at] + D[rim_at] * .0006, rimr, rim, "rim", 5, 8)                 # rim_at: 0 = only its back edge, -1 = only its front edge
    return G, D


def line_on(F_, ks, us, off, r, place, sides=5):
    ks, us = np.broadcast_arrays(np.asarray(ks, float), np.asarray(us, float)); P = np.array([F_.at(k, u, off)[0] for k, u in zip(ks, us)]); tube(P, r, place, "seam", sides, 7); return P


def ground(F_, edge, bottom, out=.0050, heel=True, thick=.0125, z0=-.0045, top=.0150, lift=.004, n=58, smooth=1, heelout=0.0):
    """the sole under the shell: an edge all round, an arch, a heel of its own; lift = how far the toe stands off the ground"""
    from mathutils.geometry import convex_hull_2d
    Q = [Vector((c + s * w, y)) for y, c, w in F_.T[:, [0, 3, 4]] if y < -.005 for s in (1, -1)] + [Vector((p[0], p[1])) for p in S.P if p[2] < .050 and p[0] < 0 and p[1] > -.06]; H = np.array([Q[i] for i in convex_hull_2d(Q)]); H = np.concatenate([H, H[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; x = np.linspace(0, L[-1], n, False); P = np.stack([np.interp(x, L, H[:, i]) for i in (0, 1)], -1); t = P[P[:, 1].argmin()].copy()
    for _ in range(smooth): P = .5 * P + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))
    P[P[:, 1].argmin()] = t; T = np.roll(P, -1, 0) - np.roll(P, 1, 0); M = np.stack([T[:, 1], -T[:, 0]], -1); M /= np.linalg.norm(M, axis=1)[:, None]; M = M if (M * (P - P.mean(0))).sum() > 0 else -M; k = int(P[:, 1].argmax()); P, M = np.roll(P, -k, 0), np.roll(M, -k, 0); y0 = P[:, 1].min(); up = lambda y: lift * np.clip((y0 + .075 - y) / .075, 0, 1) ** 2
    WB.layer(P, M, [(out - .0016, top), (out, top - .0012), (out + .0004, top - .0050), (out - .0004, .0060), (out - .0018, .0050)], edge, bottom, up)
    a, B = WB.part_of(P, M, -9, -.012); WB.layer(a, B, [(out - .0022, .0052), (out - .0010, .0042), (out - .0012, z0 + .0016), (out - .0028, z0)], edge, bottom, up)
    if heel: a, B = WB.part_of(P, M, .044, 9); WB.layer(a, B, [(out - .0010 + heelout, .0052), (out + heelout, .0040), (out + heelout, z0 + .0016), (out - .0016 + heelout, z0)], edge, bottom)
    return P, M, up


def counter(r, off=.013, rim=True, rimr=.0036, z1=.150, wide=1.75, belly=.006, drop=0.0, z0=.012): return wrap(shin_ax(z1, z0), S.Y, S.X, math.pi, wide, off, r, 9, 25, belly=belly, rimr=rimr if rim else 0, drop=drop)


class Broken:
    """the foot as sherds: nodes in (k, u), patches of four nodes; neighbours share one jagged edge, on which a seam lies"""
    def __init__(s, F_, nodes, jag=.10, seed=0, n=8): s.F, s.N, s.jag, s.seed, s.n, s.E = F_, nodes, jag, seed, n, {}
    def edge(s, a, b):
        key = (min(a, b), max(a, b))
        if key not in s.E:
            A, B = np.array(s.N[key[0]], float), np.array(s.N[key[1]], float); q = np.random.default_rng(s.seed + sum(map(ord, "".join(key))) * 7 + ord(key[0][0])); x = np.linspace(0, 1, s.n); d = (B - A) * np.array([.045, .11]); m = np.array([-d[1], d[0]]) / np.array([.045, .11]); o = q.choice([-1, 1]) * np.interp(x, np.linspace(0, 1, 5), [0, q.uniform(.5, 1), -q.uniform(.4, 1), q.uniform(.3, .9), 0]) * s.jag
            if abs(A[1]) == 1 and A[1] == B[1]: o = o * 0
            s.E[key] = A + (B - A) * x[:, None] + m * o[:, None]
        return s.E[key] if key[0] == a else s.E[key][::-1]
    def sherd(s, a, b, c, d, off, r, puff=.0022, thick=.0035, seed=0, part="sherd"):
        """a b = the back edge, d c = the front edge"""
        T, B, L, R = s.edge(a, b), s.edge(d, c), s.edge(a, d), s.edge(b, c); n = s.n; y, x = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing="ij"); C = (1 - y)[..., None] * T[None] + y[..., None] * B[None] + (1 - x)[..., None] * L[:, None] + x[..., None] * R[:, None] - ((1 - x) * (1 - y))[..., None] * T[0] - (x * (1 - y))[..., None] * T[-1] - ((1 - x) * y)[..., None] * B[0] - (x * y)[..., None] * B[-1]
        G, D = np.zeros((n, n, 3)), np.zeros((n, n, 3))
        for i in range(n):
            for j in range(n): G[i, j], D[i, j] = s.F.at(C[i, j, 0], C[i, j, 1], off + puff * (16 * x[i, j] * (1 - x[i, j]) * y[i, j] * (1 - y[i, j])) ** .5)
        G[..., 2] = np.maximum(G[..., 2], .0085); slab(G, thick, r, part, uv_true(G, seed=seed), D)
    def seams(s, off, r, place, skip=()):
        for i, (key, E) in enumerate(s.E.items()):
            if key in skip or key[0] == key[1]: continue
            P = np.array([s.F.at(k, u, off)[0] for k, u in E]); P[:, 2] = np.maximum(P[:, 2], .0085); tube(P, r * (1 + .28 * np.sin(np.arange(len(P)) * 1.9 + i)), place, "seam", 5, 7)


def shell(F_, hinge, front, r, rim=None, off=.007, ribs=9, rib=.0028, w0=.22, wide=1.0, back=.9, flare=.004, rows=11, fine=6, rimr=.0024, thick=.0040, mid=0.0, seed=0, scal=.10, way=None):
    """a scallop shell laid over the foot: its ribs fan out from the hinge (k) to the front edge (k); way: the rim as points (k, u) instead, so that it can run round the toe along the sole"""
    v = np.linspace(-1, 1, ribs * fine + 1); f = np.cos(v * ribs * math.pi); G, D = np.zeros((rows, len(v), 3)), np.zeros((rows, len(v), 3))
    if way:
        q = np.linspace(0, len(way) - 1, 121); W = np.stack([np.interp(q, range(len(way)), np.array(way, float)[:, i]) for i in (0, 1)], -1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([F_.at(*w)[0] for w in W]), axis=0), axis=1))]; W = np.stack([np.interp((v + 1) / 2 * L[-1], L, W[:, i]) for i in (0, 1)], -1)
        for i, x in enumerate(np.linspace(0, 1, rows)):
            for j, a in enumerate(v): y = x * (1 - scal * .5 * (1 - f[j]) * x); ku = np.array([hinge, a * w0]) * (1 - y) + W[j] * y; G[i, j], D[i, j] = F_.at(ku[0], ku[1], off + rib * f[j] * x ** .5 + .0035 * math.sin(math.pi * min(x * .9 + .05, 1)) + flare * x ** 5)
    else:
      for i, x in enumerate(np.linspace(0, 1, rows)):
        for j, a in enumerate(v): G[i, j], D[i, j] = F_.at(hinge + (front - hinge) * x * (1 - .0 * a) + back * a * a * x - scal * f[j] * x ** 2, mid + a * wide * (w0 + (1 - w0) * math.sin(x * math.pi / 2) ** .8), off + rib * f[j] * x ** .5 + .0035 * math.sin(math.pi * min(x * .9 + .05, 1)) + flare * x ** 5)
    G[..., 2] = np.maximum(G[..., 2], .0090); slab(G, thick, r, "shell", np.stack(np.broadcast_arrays(.5 + .46 * v[None], .97 - .94 * np.linspace(0, 1, rows)[:, None]), -1), D)
    if rim: tube(G[-1], rimr, rim, "rim", 5, 8)
    return G, D


def blade(F_, ka, kb, ua, ub, w, off, r, rib=None, ribr=.0018, lift=0.0, cup=.0030, rows=9, cols=7, thick=.0030, seed=0, blunt=.55, start=.12, part="petal"):
    """a petal, leaf or scute laid over the foot from its root (ka, ua) to its tip (kb, ub); w = its half width in u; lift = how far the tip stands off"""
    X, V = np.linspace(0, 1, rows), np.linspace(-1, 1, cols); G, D = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 3))
    for i, x in enumerate(X):
        W = w * (math.sin(math.pi * (start + (1 - start) * x)) ** blunt * .97 + .03)
        for j, v in enumerate(V): G[i, j], D[i, j] = F_.at(ka + (kb - ka) * x, max(min(ua + (ub - ua) * x + W * v, 1), -1), off + cup * (1 - v * v) + lift * x ** 2.5)
    G[..., 2] = np.maximum(G[..., 2], .0090); slab(G, thick, r, part, uv_true(G, seed=seed), D)
    if rib: m = cols // 2; tube(G[:, m] + D[:, m] * ribr * .5, ribr * (1 - .6 * X), rib, "rib", 5, 9)
    return G, D


def behind(a, z, off):
    """a point off the heel at the angle a (0 = straight back) and the height z -> point, the way out"""
    d = np.array(-S.Y * math.cos(a) + S.X * math.sin(a)); c = Vector((-.153, .062, z)); return np.array(c) + d * ((reach(c, Vector(d), .14) or .085) + off), d


def round_toe(P, up, top=.0150, y1=-.04):
    """the sole's upper edge round the toe, from one side to the other: points, the way out"""
    Q = P[P[:, 1] < y1]; j = int(np.linalg.norm(np.diff(Q, axis=0), axis=1).argmax()); Q = np.roll(Q, -j - 1, 0) if np.linalg.norm(Q[0] - Q[-1]) < .03 else Q; G = np.c_[Q, top + up(Q[:, 1])]; t = np.gradient(G, axis=0); m = np.stack([t[:, 1], -t[:, 0], 0 * t[:, 0]], -1); m = unit(m); c = Q.mean(0); m = m if ((m[:, :2] * (Q - c)).sum() > 0) else -m; return G, m


def quarter(r, off=.0065, strap=None, disc=None, z1=.128, yb=.075):
    """the foot's side between the counter and the toe piece, inner and outer: seen from the foot's middle straight to the side; its edges reach under the counter and just over the toe piece's edge"""
    n, m = 9, 11
    for sd in (1, -1):
        d = np.array([-sd, 0., 0.]); W, Y = np.zeros((n, m)), np.zeros((n, m)); Z = np.linspace(.0110, z1, n)
        for i, z in enumerate(Z):
            yf = np.interp(z, [.011, .070, .128], [-.022, -.032, -.018]); Y[i] = np.linspace(yb, yf, m)
            for j, y in enumerate(Y[i]):
                a = [reach(Vector((-.170, y + e, z + g)), Vector(d), .16) for e in (-.006, .006) for g in (0, .008)]; a = [q for q in a if q and q > .03]; W[i, j] = max(a) if a else np.nan
        W = np.where(np.isnan(W), np.nanmedian(W), W); W0 = W.copy()
        for _ in range(3): W[1:-1] = .5 * W[1:-1] + .25 * (W[2:] + W[:-2]); W[:, 1:-1] = .5 * W[:, 1:-1] + .25 * (W[:, 2:] + W[:, :-2]); W = np.maximum(W, W0 - .001)
        at = lambda i, j, o: np.array([-.170 - sd * (W[i, j] + o), Y[i, j], Z[i]]); G = np.array([[at(i, j, off - .0035 * max(j - 6, 0) / 4) for j in range(m)] for i in range(n)]); D = np.broadcast_to(d, G.shape); slab(G, .0035, r, "plate", uv_true(G, seed=60 + sd), D)
        if strap: P = np.array([at(int(round(4.4 - .28 * j)), j, 0) for j in range(1, m)]); P[:, 2] = np.linspace(.092, .052, m - 1); P[:, 0] = [-.170 - sd * (np.interp(z, Z, W[:, j + 1]) + off + .0050) for j, z in enumerate(P[:, 2])]; band(P, d, .0085, strap, thick=.0035)
        if disc:
            b = at(3, 4, off + .001); b[1] = .026; lathe([(.0165, -.003), (.0165, .0020), (.0145, .0040), (.0130, .0028), (.0060, .0045), (0, .0065)], disc, b, d, 18, "disc")


def close(): WB.tally(); end(views=[("front", (0, -1, .15)), ("tq", (-.9, -1, .35)), ("side", (-1, -.02, .03)), ("back", (.5, 1, -.45))])
