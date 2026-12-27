"""Blender: plate gauntlets on top of glovekit.py: smooth forms of the hand's back and of each finger that hard plates follow, plates with a true thickness, fingers whose plates sit each on its own bone with a soft lame under
every joint, so that a fist opens no gap. The set's own materials: M1, M2, S1 .. S5, L_A .. are the places of the source's picture (upper half), B[..] and A_ our own (lower half)."""
from gloveparts import *  # noqa
sys_ = __import__("sys"); sys_.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit3"))
import places as _pl
upper = lambda r: (r[0], r[1] + 1, r[2], r[3] + 1)
M1, M2, S1, S2, S3, S4, S5 = (upper(_pl.LIMB[k]) for k in ("M1", "M2", "S1", "S2", "S3", "S4", "S5"))
TWIN = {}
def twin(*names):
    """the plates of the fingers and the soft lames take a quiet copy of the set's metal (tex.py lays it into B[6], B[7]), which fine/paint.py engraves no border on"""
    for i, k in enumerate(names): TWIN[globals()[k]] = B[6 + i]
    json_ = __import__("json"); json_.dump({"B%d" % (6 + i): k for i, k in enumerate(names)}, open(os.path.join(ME_[0], "work", "twin.json"), "w"))
ME_ = [None]
X0, X1, TT0, TT1, ST = -.095, .060, -.165, .050, .0025


def blur(a, n, ax):
    for _ in range(n): b = np.concatenate([a.take([0], ax), a, a.take([-1], ax)], ax); m = a.shape[ax]; a = .5 * a + .25 * (b.take(range(0, m), ax) + b.take(range(2, m + 2), ax))
    return a


def forms():
    """after shape(): the smooth forms"""
    xs, ts = np.arange(X0, X1, ST), np.arange(TT0, TT1, ST); H = np.full((len(ts), len(xs)), np.nan)
    for i, t in enumerate(ts):
        for j, x in enumerate(xs):
            h = G.tree.ray_cast(Vector((x, t, .09)), Vector((0, 0, -1)), .13)
            if h[0]: H[i, j] = h[0][2]
        ok = np.flatnonzero(~np.isnan(H[i]) & (np.nan_to_num(H[i], nan=-9) > np.nanmax(np.r_[H[i], -9]) - .034))
        a, b = ok[0], ok[-1]; H[i, a:b + 1] = np.interp(xs[a:b + 1], xs[ok], H[i, ok]); q = np.arange(len(xs)); H[i, :a] = H[i, a] - 1.5 * (a - q[:a]) * ST; H[i, b + 1:] = H[i, b] - 1.5 * (q[b + 1:] - b) * ST
    M = H.copy()
    for d in (-1, 1): M = np.maximum(M, np.maximum(np.roll(H, d, 0), np.roll(H, d, 1)))
    M = blur(blur(M, 5, 0), 5, 1); G.hb = np.maximum(M, blur(blur(H, 1, 0), 1, 1)); G.hb = blur(blur(G.hb, 2, 0), 2, 1); G.fb = []
    A = np.linspace(-2.2, 2.2, 23)
    for i, F in enumerate(G.F):
        s = np.linspace(-.016, F.end, 60); R = np.array([[np.linalg.norm(fin(i, x, a)[0] - _axis(i, x)) for a in A] for x in s]); k = int(np.searchsorted(s, .024 if i < 4 else .020)); lim = R[k:k + 4].mean(0) * 1.10
        R[:k] = np.minimum(R[:k], lim); near = s > F.end - .010; R[near] = np.maximum(R[near], R[~near][-1] * .80); Q = np.maximum(R, np.maximum(np.roll(R, 1, 0), np.roll(R, -1, 0))); Q[0], Q[-1] = R[0], R[-1]; G.fb.append((s, A, blur(blur(Q, 4, 0), 3, 1)))


def _axis(i, s): F = G.F[i]; return np.array([np.interp(s, F.s, F.C[:, q]) for q in range(3)])


def hb(x, t, off=0.0):
    """on the smooth back of the hand"""
    f = lambda x, t: _bil(G.hb, (t - TT0) / ST, (x - X0) / ST); e = .003; n = unit(np.array([-(f(x + e, t) - f(x - e, t)) / (2 * e), -(f(x, t + e) - f(x, t - e)) / (2 * e), 1.])); return np.array([x, t, f(x, t)]) + n * off, n


def _bil(g, a, b): a, b = min(max(a, 0), g.shape[0] - 1.001), min(max(b, 0), g.shape[1] - 1.001); i, j = int(a), int(b); a, b = a - i, b - j; return (g[i, j] * (1 - b) + g[i, j + 1] * b) * (1 - a) + (g[i + 1, j] * (1 - b) + g[i + 1, j + 1] * b) * a


def fb(i, s, a, off=0.0):
    """on the smooth form of finger i"""
    F = G.F[i]; S, A, R = G.fb[i]; k = float(np.interp(s, F.s, np.arange(len(F.s)))); j = min(int(k), len(F.s) - 2); T = unit(F.T[j] + (F.T[j + 1] - F.T[j]) * (k - j)); b, e = across(F, T); d = b[0] * math.cos(a) + e[0] * math.sin(a); c = _axis(i, s) + (T * (s - F.end) if s > F.end else 0); return c + d * (_bil(R, (s - S[0]) / (S[1] - S[0]), (a - A[0]) / (A[1] - A[0])) + off), d


def true_uv(P, amount, seed, turn=False):
    a, b = P.shape[:2]; x = np.linalg.norm(np.diff(P[a // 2], axis=0), axis=1).sum() / amount; y = np.linalg.norm(np.diff(P[:, b // 2], axis=0), axis=1).sum() / amount; x, y = min(x, .92), min(y, .92); q = np.random.default_rng(seed + 50); return q.uniform(.03, .97 - x), q.uniform(.03, .97 - y), x, y


def slab(name, fn, thick, place, nu=9, nv=5, crown=0.0, bevel=.0012, lip=.0022, deep=0.0, weight="whole", seed=0, amount=.20, us=None, vs=None, whole_uv=False, keel=0.0, keelw=.25, relief=None, flat=False, record=None, clean=False):
    """a hard plate: fn(u, v) -> point on what it lies on, normal (v = 0 its upper end); a true edge with a bevel, turned in underneath by lip; keel: a ridge down its middle; relief(u, v): more height; deep: its edge reaches so far below"""
    ln = lambda g: max(np.linalg.norm(np.diff([g(x)[0] for x in np.linspace(0, 1, 6)], axis=0), axis=1).sum(), 1e-4); lu, lv = max(ln(lambda x: fn(x, .5)), ln(lambda x: fn(x, .9)) * .8), ln(lambda x: fn(.5, x))
    def lay(n, a, L):
        e, l = min(bevel / L, .15), min(lip / L, .2); m = np.linspace(0, 1, n) if a is None else np.asarray(a, float); m = e + (1 - 2 * e) * m; return np.r_[l, 0, 0, m, 1, 1, 1 - l], np.r_[0, 0, .72, np.ones(len(m)), .72, 0, 0]
    (u, hu), (v, hv) = lay(nu, us, lu), lay(nv, vs, lv); uu, vv = np.meshgrid(u, v); k = np.minimum.outer(hv, hu); P, N = many(fn, uu, vv); uc, vc = np.clip(uu, u[3], u[-4]), np.clip(vv, v[3], v[-4]); c = (1 - (2 * uc - 1) ** 2) * (1 - (2 * vc - 1) ** 2); top = thick + crown * c ** .6 + keel * np.exp(-((uu - .5) / keelw) ** 2 * 4)
    if relief: top = top + np.vectorize(relief)(uc, vc)
    H = np.where(k >= 1, top, np.where(k > 0, top - min(thick * .16, .0005), -deep)); Q = P + N * H[..., None]
    if record: G.extra["S_" + record] = np.concatenate([uu[2:-2, 2:-2, None], vv[2:-2, 2:-2, None], Q[2:-2, 2:-2], N[2:-2, 2:-2]], -1)
    if whole_uv: UV = np.stack([uu, 1 - vv], -1)
    else: a, b, x, y = true_uv(Q[2:-2, 2:-2], amount, seed); UV = np.stack([a + x * uu, b + y * (1 - vv)], -1)
    add(name, Q, outw(Q, gridfaces(*uu.shape), N), UV, place, weight, flat); return fn


def rim(fn, where, r, place, h=.0010, n=11, weight="whole", sides=5, name="rim", pts=None, squash=1.0):
    """a cord on a plate's edge; where: front, back, left, right, all"""
    q = np.linspace(0, 1, n) if pts is None else np.asarray(pts, float); o = 0 * q
    if where == "all": m = np.linspace(0, 1, max(n // 2, 4)); U, V = np.r_[q, 0 * m[1:-1] + 1, q[::-1], 0 * m[1:-1]], np.r_[0 * q, m[1:-1], 0 * q + 1, m[::-1][1:-1]]
    else: U, V = {"front": (q, o + 1), "back": (q, o), "left": (o, q), "right": (o + 1, q), "sides": (np.r_[0 * q, q[1:], 0 * q[1:] + 1], np.r_[q, 0 * q[1:] + 1, q[::-1][1:]])}[where]
    P, N = many(fn, U, V); P = P + N * h; P = loop(P) if where == "all" else P; N = loop(N) if where == "all" else N; tube(name, P, r, place, sides, weight, ends=where != "all", n=N, squash=squash)


# ---------------------------------------------------------------- fingers
def span(i, s0, s1, half=1.15, front=None, back=None, off=.0004, rise=0.0, narrow=0.0, droop=0.0, dive=0.0):
    """a plate's lie on finger i from s0 to s1; half: how far round (rad); front(x), back(x), x = -1..1: added to its ends in metres; rise: its front end stands off more; narrow: how much less broad in front"""
    def fn(u, v): x = 2 * u - 1; a = s0 + (back(x) if back else 0); b = s1 + (front(x) if front else 0); return fb(i, a + (b - a) * v, x * (half - narrow * v), off + rise * v ** 2 - droop * abs(x) ** 3 - dive * max(a + (b - a) * v - G.F[i].end + .012, 0) ** 2 / .0004)
    return fn


def over(i, s0, s1, wide=.0112, off=.0006):
    """a lame's lie over the knuckle at finger i's root, from the hand on to the finger"""
    def fn(u, v): s = s0 + (s1 - s0) * v; c = _axis(i, s); F = G.F[i]; d = _axis(i, s + .002) - _axis(i, s - .002); e = unit(np.array([d[1], -d[0]])); e = e if e[0] > 0 else -e; q = c[:2] + e * wide * (2 * u - 1) * (1 - .12 * v); return hb(q[0], q[1], off - .0012 * abs(2 * u - 1) ** 3)
    return fn


POINT = lambda d, p=1.3: (lambda x: d * (1 - abs(x)) ** p)
BOW = lambda d: (lambda x: d * (1 - x * x))


def under(place, half=1.18, thick=.0009, reach=(.0155, .0130), rimplace=None, r=.0007, knuckle=True, who=range(5), off=.0000, crown=0.0, amount=.14, bars=(-.0036, .0036), kn_=(-.0190, .0195)):
    """the soft lames under the joints: they bend with the skin and lie under both plates"""
    place = TWIN.get(place, place)
    for i in who:
        J = G.F[i].L[1:-1]
        for q, j in enumerate(J):
            w = reach[min(q, 1)] * (1.15 if i == 4 else 1); f = span(i, j - w, j + w, half, off=off); slab("lame", f, thick, place, 7, 7, crown, .0008, .0010, .0006, "skin", 10 * i + q, amount)
            if rimplace:
                for b in bars: P, N = many(lambda x: fb(i, j + b, x, off + thick), np.linspace(-half, half, 7)); tube("lame rim", P, r, rimplace, 4, "skin", ends=False, n=N)
        if knuckle and i < 4: f = over(i, *kn_, off=off + .0012); slab("lame", f, thick, place, 7, 7, crown, .0008, .0010, .0006, "skin", 90 + i, amount)


def phalanx(i, k, a=.0030, b=.0035, first=.0165):
    """where plate k (0, 1, 2) of finger i begins and ends; the thumb: its ball, its first and its last bone"""
    L = G.F[i].L; e = G.F[i].end
    if i < 4: return [(first, L[1] - b), (L[1] + a, L[2] - b), (L[2] + a, e - .0010)][k]
    return [(.0120, L[1] - b), (L[1] + a, L[2] - b), (L[2] + a, e - .0010)][k]


def fingers(place, rimplace=None, r=.0010, half=(1.12, 1.10, 1.08, .88, 1.10), thick=.0016, crown=.0008, keel=0.0, front=None, back=None, rise=.0012, off=.0020, where="front", who=range(5), segs=(0, 1, 2), nu=9, nv=4, amount=.20, a=.0030, b=.0035, first=.0165, narrow=(.0, .04, .30), name="finger plate", fn=None, relief=None):
    """the stiff plates, one a bone. front, back: functions of x, or one for each of the three; fn(i, k, f, w): what else lies on each"""
    pick = lambda q, k: q[k] if isinstance(q, list) else q
    for i in who:
        for k in segs:
            s0, s1 = phalanx(i, k, a, b, first); hf = half[i] if isinstance(half, tuple) else pick(half, k) * (1 if i < 4 else .95); f = span(i, s0, s1, hf, pick(front, k), pick(back, k), pick(off, k), pick(rise, k), narrow[k]); w = bone_of(i, .5 * (s0 + s1)); slab(name, f, pick(thick, k), (lambda q: TWIN.get(q, q))(pick(place, k)), nu, nv, pick(crown, k), .0011, .0016, .0010, w, 7 * i + k, amount, keel=pick(keel, k), keelw=.22, relief=pick(relief, k))
            if rimplace: rim(f, pick(where, k), r, rimplace, pick(thick, k) * .55, 9, w)
            if fn: fn(i, k, f, w)


# ---------------------------------------------------------------- the back of the hand
def hand_x(t, sg):
    """how far the plates reach at t: towards the thumb (sg 1) or the outer edge (-1)"""
    return float(np.interp(t, [-.125, -.110, -.085, -.050, -.010, .030], [.0320, .0320, .0310, .0290, .0300, .0330] if sg > 0 else [-.0800, -.0795, -.0750, -.0620, -.0480, -.0440]))


def lame_h(t0, t1, off=.0010, rise=0.0, front=None, back=None, x0=0.0, x1=0.0, skew=.55, droop=0.0, waist=0.0):
    """a plate's lie across the back of the hand from t0 (above) to t1; front(x), back(x), x = -1..1; its lower edge follows the knuckles by skew"""
    def fn(u, v):
        x = 2 * u - 1; t = t0 + (back(x) if back else 0); q = t1 + (front(x) if front else 0) + skew * line_k(u) * np.clip((-.02 - t1) / .08, 0, 1); t = t + skew * line_k(u) * np.clip((-.02 - t0) / .08, 0, 1) + (q - t - skew * line_k(u) * np.clip((-.02 - t0) / .08, 0, 1)) * v; w = waist * math.sin(math.pi * min(max(v, 0), 1) ** .8); a, b = hand_x(t, -1) + x0 + w, hand_x(t, 1) + x1 - w; return hb(a + (b - a) * u, t, off + rise * v ** 1.5 - droop * abs(x) ** 3)
    return fn


def line_k(u): return float(np.interp(u, [0, .15, .40, .65, 1], [.020, .012, .0, -.004, -.001]))      # the row of knuckles is higher at the little finger


def knuck(i, off=0.0, ds=0.0, a=0.0): return fb(i, ds, a, off)


def at_hand(x, t): return ("at", bk(x, t)[0])


def ridge(P, N, w, h, place, name="ridge", weight="whole", cols=5, sharp=1.0):
    """a tapered raised line (flame, ray, vein) lying along the points P; w, h: half its width and its height along it"""
    P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); S = unit(np.cross(T, N)); w, h = (np.broadcast_to(x, len(P)) for x in (w, h)); x = np.linspace(-1, 1, cols); H = np.maximum(1 - np.abs(x) ** (1.0 / sharp if sharp > 1 else 1.3), 0); Q = P[:, None] + S[:, None] * (x[None] * w[:, None])[..., None] + N[:, None] * (H[None] * h[:, None] - .0004)[..., None]; k = np.linspace(.03, .97, len(P)); add(name, Q, outw(Q, gridfaces(len(P), cols), np.repeat(N[:, None], cols, 1)), np.stack(np.broadcast_arrays(.5 + .45 * x[None], k[:, None]), -1), place, weight)


def rivet(p, n, r, place, weight="whole", seg=8): lathe("rivet", [(r * 1.1, -.0006), (r, r * .45), (r * .55, r * .85), (0, r)], p, n, place, seg, weight)


# ---------------------------------------------------------------- what several sets use
SEAM = B[0]; KU = (0, .255, .505, .745, 1)                                # KU: the gaps between the knuckles, as shares of a plate's breadth
def open_(me, s, src=None, less=.55, top=.12, twins=()): ME_[0] = me; twin(*twins); begin(me, os.path.join(me, "..", src or s + "_fur", "glb", "hands_rigged.glb"), top=top, less=less); shape(lambda c: rolls(c)); forms(); sewn(SEAM, 1.45); return at_hand(-.02, -.05)
def scallop(d, p=1.25, flat=0.0):
    """an edge that runs out over each finger by d; p: 1 = points, 2 = bows"""
    def f(x): u = (x + 1) / 2; k = int(np.clip(np.searchsorted(KU[1:4], u), 0, 3)); a, b = KU[k:k + 2]; q = max(abs((u - a) / (b - a) * 2 - 1) - flat, 0) / (1 - flat); return -d * (1 - q ** p if p > 1.3 else (1 - q) ** p)
    return f
def ku(n=5): return np.unique(np.concatenate([np.linspace(a, b, n) for a, b in zip(KU, KU[1:])]))
def wrists(place, rimplace, r=.0014, thick=.0020, crown=.0010, amount=.20, bow=0.0, n=2):
    for i, (t0, t1, o, a, b) in enumerate(((.034, .003, .0010, .004, -.004), (.013, -.013, .0030, .006, -.006))[:n]): f = lame_h(t0, t1, o, .0014, x0=a, x1=b, front=(lambda x: -bow * (1 - x * x))); slab("wrist", f, thick, place, 11, 5, crown, seed=1 + i, weight="skin", amount=amount); rim(f, "front", r, rimplace, thick * .6, 13, "skin")
def tooth(p, d, ln, r, place, weight, bend=0.0, n=None, sides=6, rows=6, name="tooth", flat=1.0):
    """a fang, claw, thorn or tusk from p along d, bent towards n by bend (share of its length)"""
    k = np.linspace(0, 1, rows); d = unit(d); n = unit(np.asarray(n if n is not None else O_, float)); n = unit(n - d * n.dot(d)); C = np.asarray(p) + d * (ln * k)[:, None] + n * (ln * bend * k ** 2)[:, None]; tube(name, C, r * np.interp(k, [0, .2, .6, 1], [.86, 1, .66, .06]), place, sides, weight, vs=.96 / ln, n=np.broadcast_to(n, C.shape), squash=flat)
def bead(name, c, d, n, ln, w, h, place, weight, rows=6, cols=9, taper=.55):
    """half a barrel lying on the hand: length ln along d, half its breadth w, height h"""
    d, n = unit(d), unit(n); s = np.cross(d, n); a = np.linspace(-1.75, 1.75, cols); k = np.linspace(-1, 1, rows); g = (1 - taper * np.abs(k) ** 2.6); Q = np.asarray(c) + d * (ln / 2 * k)[:, None, None] + (s * np.sin(a)[:, None])[None] * (w * g)[:, None, None] + (n * np.cos(a)[:, None])[None] * (h * g)[:, None, None]; N = (s * np.sin(a)[:, None] + n * np.cos(a)[:, None])[None].repeat(rows, 0); a0, b0, x, y = true_uv(Q, .12, int(abs(c[1]) * 1e4)); uu, vv = np.meshgrid(np.linspace(0, 1, cols), np.linspace(0, 1, rows)); add(name, Q, outw(Q, gridfaces(rows, cols), N), np.stack([a0 + x * uu, b0 + y * (1 - vv)], -1), place, weight)
    for i in (0, -1): add(name, Q[i], outw(Q[i], [list(range(cols))], d * (1 if i else -1)), np.stack([a0 + x * uu[0], 0 * uu[0] + b0], -1), place, weight)
def claws(place, rimplace=None, out=.0070, half=1.02, narrow=.62, back=-.0040, dive=.0040, thick=.0018, keel=.0016, who=range(5), amount=.12, r=.0010, seed=60):
    """the last plates as nails or claws that run out in a point"""
    for i in who:
        s0, s1 = phalanx(i, 2, .0035); f = span(i, s0, s1 - .0010, half, POINT(out, 1.0), POINT(back, 1.6), .0014, .0004, narrow, dive=dive); w = bone_of(i, s1); slab("tip", f, thick, place, 9, 8, .0008, .0011, .0020, .0012, w, seed + i, amount, keel=keel, keelw=.14)
        if rimplace: rim(f, "back", r, rimplace, thick * .6, 9, w)
def gem(p, n, r, place, ring=None, weight="whole", dome=.8, seg=12):
    if ring: lathe("bezel", [(r * 1.32, -.0015), (r * 1.34, r * .30), (r * 1.16, r * .52), (r * .96, r * .42)], p, n, ring, seg, weight)
    lathe("gem", [(r, 0), (r * .98, r * .32), (r * .74, r * (.35 + .35 * dome)), (r * .38, r * (.45 + .50 * dome)), (0, r * (.48 + .55 * dome))], p, n, place, seg, weight)


def blade(a, b, w, prof=(.45, .85, 1, .92, .70, .30, .04), off=.002, off1=None, bend=0.0, hug=0.0):
    """a leaf, wing or feather on the back of the hand from a to b (x, t); w: half its breadth; off -> off1: how high it lies"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); s = np.array([d[1], -d[0]]) / L; s = s if s[0] > 0 else -s; kk = np.linspace(0, 1, len(prof)); off1 = off if off1 is None else off1
    def fn(u, v): h = w * float(np.interp(v, kk, prof)); x = 2 * u - 1; q = a + d * v + s * (h * x + bend * math.sin(math.pi * min(max(v, 0), 1))); return hb(q[0], q[1], off + (off1 - off) * v - hug * abs(x) ** 2 * w)
    return fn
def plume(a, b, w, place, off, off1, seed=0, weight="whole", rows=7, cols=5, prof=(.30, .62, .86, 1, .98, .80, .50, .10), cup=.16, ridge_=.10, bend=0.0):
    """a feather: the set's own plume picture, a quill down its middle"""
    f = blade(a, b, w, prof, off, off1, bend); k = np.linspace(0, 1, rows); M = [f(.5, x) for x in k]; E_ = [f(1., x)[0] - f(0., x)[0] for x in k]; C, N, SD = np.array([m[0] for m in M]), np.array([m[1] for m in M]), np.array(E_) / 2; j = 1 + .05 * math.sin(seed * 7.); leaf("feather", C, SD * j, N, place, cup=cup, cols=cols, weight=weight, thick=.0006, ridge=ridge_); return f
def feathered(rows, place, weight, w=.0085, ln=.036, off=.0016, step=.0011, seed=0, jitter=.0014, fan=.35, skew=.6):
    """rows of feathers from the knuckles to the wrist, each row over the one before: rows = (t of the tips at the middle, number)"""
    q = np.random.default_rng(seed)
    for r, (t, n) in enumerate(rows):
        for j in np.argsort(np.abs(np.arange(n) - (n - 1) / 2))[::-1]:
            u = (j + .5) / n; x1 = hand_x(t, -1) + (hand_x(t, 1) - hand_x(t, -1)) * (.04 + .92 * u); tt = t + line_k(u) * skew + q.normal(0, jitter); t0 = tt + ln * q.uniform(.94, 1.06); x0 = MIDX + (x1 - MIDX) * (1 - fan * .5); plume((x0, t0), (x1, tt), w * q.uniform(.93, 1.07), place, off + step * r, off + step * (r + 1.5), seed + r * 20 + j, weight)
MIDX = -.0085
def scute(place, rimplace, **k): fingers(place, rimplace, **k)
def coil(name, c, n, up, r0, r1, turns, place, weight, w0=.0040, ribs=0, h=1.0, sides=7, steps=46, w1=.0009, rib=.16):
    """a spiral horn or shell lying flat: outside r0, inside r1"""
    n = unit(n); up = unit(up - n * n.dot(up)); s = np.cross(n, up); k = np.linspace(0, 1, steps); a = k * TAU * turns; R = r0 * (r1 / r0) ** k; W = w0 * (w1 / w0) ** k; C = c + (up * np.cos(a)[:, None] + s * np.sin(a)[:, None]) * R[:, None] + n * (W * h * .55 + .0022 * k)[:, None]; N = np.broadcast_to(n, C.shape); tube(name, C, W * (1 + (rib * np.cos(np.arange(steps) * math.pi) if ribs else 0)), place, sides, weight, n=N, squash=h)
