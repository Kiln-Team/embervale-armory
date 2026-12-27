"""What the last weapons share: balls, stars, hoops, wheels (from orrery.py), insect wings"""
from wild import *  # noqa


def ball(c, r, place, d=(0, 0, 1), seg=20, m=11): a = np.linspace(-np.pi / 2, np.pi / 2, m); lathe([(max(r * math.cos(x), 0), r * math.sin(x)) for x in a], place, c, d, seg, "ball")


def star(c, n, up, R, place, points=8, inner=.36, deep=.22, long=1.0, turn=0.):
    """a star with a ridge down each point, every other one shorter; each facet flat"""
    n = unit(np.asarray(n, float)); u = np.asarray(up, float); u = unit(u - n * u.dot(n)); s = np.cross(u, n); m = points * 2; i = np.arange(m + 1); a = i * TAU / m + turn; r = np.where(i % 2 == 1, inner * .62, np.where(i % 4 == 0, 1.0, .62)) * R; r = np.where(i % m == 0, r * long, r); O = np.array(c) + u * (r * np.cos(a))[:, None] + s * (r * np.sin(a))[:, None]
    for sg in (1, -1):
        for j in range(m): q = np.stack([O[j:j + 2], np.broadcast_to(np.array(c) + n * sg * R * deep, (2, 3))]); face(off(q), uvs(place, np.array([[.1, .9], [.5, .5]]), np.array([[.05, .05], [.95, .95]])), np.broadcast_to(n * sg, q.shape), "star")


def hoop(c, n, R, a, b, place, sec=None, m=97, wide=True, up=(0, 0, 1), arc=(0, TAU)):
    """a ring of metal: wide: its broad side looks outwards (a half its width along n, b its thickness), else along n"""
    n = unit(np.asarray(n, float)); u = np.cross(up, n); u = unit(u if np.linalg.norm(u) > 1e-3 else np.cross((1, 0, 0), n)); v = np.cross(n, u); q = np.linspace(*arc, m); o = u * np.cos(q)[:, None] + v * np.sin(q)[:, None]; C = np.asarray(c, float) + o * R; N_ = np.broadcast_to(n, C.shape); sweep(C, N_ if wide else o, o if wide else N_, sec or cham(.18, .55), a, b, place, "hoop", caps=arc != (0, TAU)); return lambda x: (u * math.cos(x) + v * math.sin(x)), n


def gear(c, n, R, teeth, h, place, bore=.35):
    n = unit(np.asarray(n, float)); u = unit(np.cross(n, (0, 1, .001))); v = np.cross(n, u); k = np.arange(teeth * 4 + 1); a = TAU * k / (teeth * 4) - .12 / teeth; r = np.where(k % 4 < 2, R, R * .84); O = u * (r * np.cos(a))[:, None] + v * (r * np.sin(a))[:, None]; I = u * (R * .70 * np.cos(a))[:, None] + v * (R * .70 * np.sin(a))[:, None]; B = I * bore / .70; c = np.asarray(c, float)
    for i in range(len(k) - 1): P = np.stack([c + O[i:i + 2] - n * h, c + O[i:i + 2] + n * h]); face(off(P), uvs(place, np.array([[i / len(k), (i + 1) / len(k)]]), np.array([[.02], [.12]])), np.broadcast_to(O[i], P.shape), "tooth")
    for y in (1, -1):
        for A_, B_, h0, h1, v0 in ((O, I, h, h, .15), (I, I * .96, h, h * .55, .4), (I * .96, B, h * .55, h * .55, .5)): P = np.stack([c + A_ + n * y * h0, c + B_ + n * y * h1]); face(off(P), uvs(place, (k / len(k) * .96 + .02)[None], np.array([[v0], [v0 + .2]])), np.broadcast_to(n * y, P.shape), "gear")


def bugwing(b, d, lead, L, w, seed=0, arch=.03, rows=19, cols=9, r=.0028, place=None, hooks=True):
    """a dragonfly's wing: b its root, d along it, lead: the side of its strong front edge; a spar along that edge, two ribs, a thick cell near the tip"""
    b = np.asarray(b, float); d = unit(np.asarray(d, float)); lead = np.asarray(lead, float); s = unit(lead - d * lead.dot(d)); n = unit(np.cross(d, s)); k = np.linspace(0, 1, rows); front = ip(k, [0, .08, .30, .52, .60, .85, .96, 1], [.05, .10, .24, .30, .285, .28, .20, .02]); rear = -ip(k, [0, .08, .22, .45, .70, .90, .98, 1], [.05, .22, .56, .70, .64, .42, .16, .0]); f = np.linspace(0, 1, cols)
    Q = lambda K, F: (lambda fr, re: b + d * (L * K)[..., None] + s * (w * (re + (fr - re) * F))[..., None] + n * (L * arch * np.sin(K * 2.7) + w * .035 * np.sin(F * 11 + 1) * ip(K, [0, .2, 1], [0, 1, .4]))[..., None])(np.interp(K, k, front), np.interp(K, k, rear)); K, F = np.meshgrid(k, f, indexing="ij"); G = Q(K, F)
    for y in (1, -1): face(G + n * y * .0008, uvs(place or p.WING, .02 + .96 * F, .02 + .96 * K), n * y + 0 * G, "wing")
    def rib(K, F, r0, r1, pl): C = Q(np.asarray(K, float), np.asarray(F, float)); T = unit(np.gradient(C, axis=0)); R = np.linspace(r0, r1, len(C)); sweep(C, unit(np.cross(T, n)), n + 0 * C, [(1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87)], R, R, pl, "rib", hard=False)
    kk = np.linspace(0, .985, 16); rib(kk, 0 * kk + 1.0, r * 1.25, r * .40, p.GOLD); kk = np.linspace(0, .80, 9); rib(kk, 1 - .20 * np.sin(kk * 2.4), r * .8, r * .25, p.GOLD); kk = np.linspace(0, .74, 9); rib(kk, 1 - .52 * np.sin(kk * 1.7), r * .7, r * .2, p.GOLD)
    kk = np.linspace(.74, .84, 4); C = Q(kk, 0 * kk + .955); [sweep(C + n * y * .0010, s + 0 * C, n * y + 0 * C, cham(.4, .4), w * .032 * np.array([.4, 1, 1, .4]), np.full(4, .0014), p.LIGHT, "cell") for y in (1, -1)]


def antler(C, R, v0, v1, n=15, seed=0, e0=X_):
    """a beam or a tine: long grooves that run with it, small beads near the root; v towards 1: polished"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, e0)); f = np.cross(T, e); m = np.linspace(0, 1, len(C)); a = np.linspace(0, TAU, n + 1); v = v0 + (v1 - v0) * m; g = 1 + (.085 * np.sin(a[None] * 5 + 1.6 * np.sin(m * 5 + seed)[:, None] + seed) + .045 * np.sin(a[None] * 3 - m[:, None] * 4)) * np.clip(1.15 - v, .12, 1)[:, None]; G = C[:, None] + (e[:, None] * np.cos(a)[None, :, None] + f[:, None] * np.sin(a)[None, :, None]) * (np.asarray(R)[:, None] * g)[..., None]; face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * v[:, None]), G - C[:, None], "antler")
