"""Shapes that several of the round N weapons share: crystals, rope, stitches, sheets of hide, bristles"""
from charms import *  # noqa


def crystal(c, d, L, r, seed, back=False, place=None):
    """six sides, a point; back: a point at its foot too"""
    q = np.random.default_rng(seed); d = unit(np.asarray(d, float)); e1 = unit(np.cross(d, (.3, 1, .1))); e2 = np.cross(d, e1); a = np.linspace(0, TAU, 6, False) + q.uniform(-.12, .12, 6); w = q.uniform(.86, 1.08, 6)[:, None]; O = (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * w; c = np.asarray(c, float); s1, s0 = .72 + q.uniform(-.07, .07, 6)[:, None], (.17 + q.uniform(-.04, .04, 6)[:, None]) if back else 0 * w; tip = c + d * L + e1 * r * q.normal() * .15; foot = c + e2 * r * q.normal() * .1
    G = np.stack([foot + O * r * (.06 if back else .80), c + d * L * s0 + O * r, c + d * L * s1 + O * r * .94, tip + O * r * .05]); G = np.concatenate([G, G[:, :1]], 1); V_ = [.02, .22, .74, .98]
    for i in range(6):
        for j in range(0 if back else 1, 3): P = G[j:j + 2, i:i + 2]; m = P.mean((0, 1)); face(off(P), uvs(place or p.CORE, np.array([[(i + .06) / 6, (i + .94) / 6]]), np.array([[V_[j]], [V_[j + 1]]])), np.broadcast_to(m - c - d * (m - c).dot(d), P.shape), "crystal")


def cluster(c, n, size, num, seed, spread=.8, flat=None):
    """crystals out of one place: the tallest in the middle, the small ones leaning out; flat: a direction in which they stand closer"""
    q = np.random.default_rng(seed); n = unit(np.asarray(n, float)); e1 = unit(np.cross(n, (.2, .3, 1))); e2 = np.cross(n, e1); c = np.asarray(c, float)
    for i in range(num):
        f = i / max(num - 1, 1); A = i * 2.4 + q.uniform(-.3, .3); o = e1 * math.cos(A) + e2 * math.sin(A)
        if flat is not None: o = o - np.asarray(flat, float) * (o @ np.asarray(flat, float)) * .6
        L = size * (1 - .62 * f) * q.uniform(.88, 1.10); r = size * (.150 - .055 * f) * q.uniform(.9, 1.1); crystal(c + o * size * .24 * f ** .6 - n * L * .10, n + o * spread * f ** .8, L, r, seed * 31 + i)


def rope(C, r, sides=12, place=None, strands=3, close=False):
    """three strands laid round each other"""
    C = np.asarray(C, float); T = np.gradient(C, axis=0)
    if close: T = np.roll(C[:-1], -1, 0) - np.roll(C[:-1], 1, 0); T = np.concatenate([T, T[:1]])
    T = unit(T); u = unit(np.cross(T, np.where(np.abs(T[:, 2:]) > .9, Y_, Z_))); v = np.cross(T, u); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; a = np.linspace(0, TAU, sides + 1); R = r * (1 + .13 * np.abs(np.cos(1.5 * a)) ** .6 - .06); G = C[:, None] + u[:, None] * (R * np.cos(a))[None, :, None] + v[:, None] * (R * np.sin(a))[None, :, None]; face(G, uvs(place or p.ROPE, (.02 + .96 * a / TAU)[None], (np.clip(L / 1.6, 0, .98))[:, None]), G - C[:, None], "rope")
    if not close:
        for i, s in ((0, -1), (-1, 1)): lathe([(r * 1.02, -.0006), (r * .7, r * .35), (0, r * .5)], place or p.ROPE, C[i], T[i] * s, sides, "end")


def coil(z0, turns, R, r, step, sides=8, per=14, flat=1.0, y0=0., place=None):
    """a cord wound round something that stands along z; R: its half width, a number or a function of z"""
    a = np.linspace(0, TAU * turns, int(turns * per) + 1); z = z0 + step * a / TAU; Rz = R(z) if callable(R) else R; rope(np.c_[(Rz + r) * np.cos(a), (Rz * flat + r) * np.sin(a) + y0, z], r, sides, place)


def stitches(C, N, n, r, L, lean=.5, place=None):
    """thread over an edge: short bows along the line C, standing off along N"""
    C, N = np.asarray(C, float), np.broadcast_to(np.asarray(N, float), np.shape(C)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; T = unit(np.gradient(C, axis=0)); at = lambda A, x: np.array([np.interp(x, s, A[:, i]) for i in range(3)])
    for x in (np.arange(n) + .5) / n * s[-1]: c, t, m = at(C, x), unit(at(T, x)), unit(at(N, x)); w = np.cross(m, t); d = unit(w + t * lean); q = np.array([-1, -.6, .6, 1]); P = c + d * (L * q)[:, None] + m * (r * np.array([-.9, 1.1, 1.1, -.9]))[:, None]; sweep(P, np.cross(unit(d), m)[None].repeat(4, 0), m[None].repeat(4, 0), [(-1, -.8), (-.95, .3), (0, 1), (.95, .3), (1, -.8)], r * np.array([.7, 1, 1, .7]), r * np.array([.7, 1, 1, .7]), place or p.ROPE, "stitch", caps=False)


def bristles(ring_, out, down, n, L, r, seed, place, sides=3):
    """stiff hair out of a ring: ring_(a) -> point, out(a) -> outwards"""
    q = np.random.default_rng(seed); k = np.linspace(0, 1, 5)
    for i in range(n): a = TAU * (i + q.uniform(-.3, .3)) / n; o = out(a); l = L * q.uniform(.6, 1.1); s = q.normal(0, .15); C = ring_(a) + np.asarray(down, float) * (l * k)[:, None] + o * (l * (.22 * k + .14 * k ** 2 * q.uniform(-.6, 1)))[:, None] + np.cross(down, o) * (l * s * k ** 2)[:, None]; T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, o)); sweep(C, e, np.cross(T, e), [(math.cos(x), math.sin(x)) for x in np.linspace(0, TAU, sides, False)], r * (1.15 - .95 * k), r * (1.15 - .95 * k) * .8, place, "bristle", caps=False, hard=False)
