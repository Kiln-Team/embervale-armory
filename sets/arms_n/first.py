"""What the first zone's weapons share: mushroom shelves with real gills, a net of lace, roots"""
from late import *  # noqa


def shelf(c, out, up, R, H, drop, seed=0, a0=1.75, N=13, side=.86, lip=.0022, cap=None, gill=None, under=.0020):
    """a cap or a shelf of a mushroom: a dome (v from its middle to its rim), under it lamellae that run from the foot to the rim"""
    q = np.random.default_rng(seed); out = unit(np.asarray(out, float)); up = np.asarray(up, float); up = unit(up - out * up.dot(out)); s = np.cross(up, out); c = np.asarray(c, float); full = a0 > 3.1; A = np.linspace(-a0, a0, 2 * N + 1); w1, w2 = q.uniform(0, 6, 2); RR = R * (1 + .045 * np.sin(4 * A + w1) + .03 * np.sin(7 * A + w2)) * (1 if full else side + (1 - side) * np.cos(A)); wv = .10 * H * np.sin(3 * A + w2)
    if full: RR[-1], wv[-1] = RR[0], wv[0]
    d = out * np.cos(A)[:, None] + s * np.sin(A)[:, None]; row = lambda t, h, r=0.: c + d * (RR * t)[:, None] + up * (h + wv * t + r * (np.arange(len(A)) % 2 - .5))[:, None]
    t = [.0, .16, .34, .54, .74, .90, .985]; G = np.stack([row(x, H * (1 - x ** 2.3)) for x in t] + [row(1.0, -lip * .5)]); face(G, uvs(cap or p.CHITIN, (.02 + .96 * (A + a0) / (2 * a0))[None], np.array(t + [1.0])[:, None] * .94 + .03), np.broadcast_to(up, G.shape) + d[None] * np.array(t + [2.5])[:, None, None], "cap")
    G = np.stack([row(1.0, -lip * .5), row(.955, -lip * 1.6), row(.93, -lip * .9)]); face(G, uvs(cap or p.CHITIN, (.02 + .96 * (A + a0) / (2 * a0))[None], np.array([.97, .985, .995])[:, None]), -np.broadcast_to(up, G.shape) + 0 * G, "lip")
    t = [.93, .78, .58, .36, .14]; G = np.stack([row(x, -lip * .9 - drop * (1 - x) ** 1.25, under * min(1, 6 * (.96 - x)) * (.4 + .6 * x)) for x in t]); face(G, uvs(gill or p.PETAL, (.02 + .96 * (A + a0) / (2 * a0))[None], np.array(t)[:, None]), -np.broadcast_to(up, G.shape) + 0 * G, "gills")


def stem(C, R, place, seed=0, n=16, lobes=5, twist=9., deep=.10, v0=.02, v1=.98):
    """a stalk of fibres that wind round it"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, Y_ + .02 * X_)); f = np.cross(T, e); m = np.linspace(0, 1, len(C)); a = np.linspace(0, TAU, n * 2 + 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; g = 1 + deep * np.sin(a[None] * lobes + L[:, None] * twist * 4 + seed) + deep * .5 * np.sin(a[None] * (lobes + 3) - L[:, None] * twist * 2.2 + seed * 2); G = C[:, None] + (e[:, None] * np.cos(a)[None, :, None] + f[:, None] * np.sin(a)[None, :, None]) * (np.asarray(R)[:, None] * g)[..., None]; face(G, uvs(place, .02 + .96 * a[None] / TAU, (v0 + (v1 - v0) * m)[:, None]), G - C[:, None], "stem")


def lace(rad, z0, z1, cols, rows, r0, r1, place, seed=0, grow=1.25):
    """a net round the axis: cells that are not alike and grow towards the hem"""
    q = np.random.default_rng(seed); k = np.linspace(0, 1, rows + 1) ** (1 / grow); Z = z0 + (z1 - z0) * k; J = q.uniform(-.24, .24, (rows + 1, cols)); JZ = q.uniform(-.20, .20, (rows + 1, cols)); JZ[0] = JZ[-1] = 0; hz = abs(z1 - z0) / rows
    def P(r, i): i_ = i % cols; a = TAU * (i + .5 * (r % 2) + J[r, i_]) / cols; z = Z[r] + JZ[r, i_] * hz; R = rad(z); return np.array([R * math.cos(a), R * math.sin(a), z])
    for r in range(rows):
        for i in range(cols):
            for j in ((i, i + 1) if r % 2 else (i - 1, i)):
                A, B = P(r, i), P(r + 1, j); M = (A + B) / 2; M[:2] *= rad(M[2]) / np.hypot(M[0], M[1]); C = np.stack([A, M, B]); T = unit(np.gradient(C, axis=0)); o = unit(C * [1, 1, 0]); w = r0 + (r1 - r0) * k[r]; sweep(C, np.cross(T, o), o, [(math.cos(x), math.sin(x)) for x in np.linspace(0, TAU, 6)[:-1]], w * np.array([1.35, .85, 1.35]), w * np.array([1.2, .8, 1.2]), place, "lace", hard=False)
