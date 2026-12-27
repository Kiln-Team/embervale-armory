"""What the round's last weapons share: branching coral, snakes, lightning, plates of chitin"""
from birds import *  # noqa


def knobby(C, R, place, q, n=10, v0=0., v1=1., flat=.85, rough=.12, root=True, tip=True, lumps=1.7):
    """something grown: an uneven round shape along C"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, X_ + .1 * Y_)); f = np.cross(T, e); R = np.asarray(R, float).copy(); m = len(C)
    if root: C = np.concatenate([C[:1] - T[:1] * R[0] * .75, C[:1] - T[:1] * R[0] * .45, C]); R = np.r_[R[0] * .12, R[0] * .80, R]
    if tip: C = np.concatenate([C, C[-1:] + T[-1] * R[-1] * .6, C[-1:] + T[-1] * R[-1] * .95]); R = np.r_[R, R[-1] * .80, R[-1] * .12]
    ix = np.clip(np.arange(len(C)) - (2 if root else 0), 0, m - 1); e, f = e[ix], f[ix]; a = np.linspace(0, TAU, n + 1); bump = 1 + rough * np.sin(a[None] * 3 + np.arange(len(C))[:, None] * lumps + q.uniform(0, 6)) + rough * .7 * q.normal(size=(len(C), n + 1)) * np.r_[np.ones(n), 0]; bump[:, -1] = bump[:, 0]
    G = C[:, None] + (e[:, None] * np.cos(a)[None, :, None] + f[:, None] * np.sin(a)[None, :, None] * flat) * (R[:, None] * bump)[..., None]; face(G, uvs(place, .02 + .96 * a[None] / TAU, .02 + .96 * (v0 + (v1 - v0) * np.linspace(0, 1, len(C)))[:, None]), G - C[:, None], "grown"); return T, e, f


def branch(c, d, L, r, depth, q, lean, v0=0., first=True, spread=(.50, .82), foot=1.18):
    """coral: swells at each fork, thins out, leans, ends in blunt tips"""
    d = unit(np.asarray(d, float)); m = 7; t = np.linspace(0, 1, m); s = unit(np.cross(d, X_ + .1 * Y_)); w = np.cross(s, d); b1, b2 = q.normal(0, .16, 2); C = np.asarray(c, float) + d * (L * t)[:, None] + (s * b1 + w * b2) * (L * np.sin(t * 2.2))[:, None] + lean * (L * .16 * t ** 2)[:, None]; last = depth == 0; r1 = r * (.60 if last else .72); rr = r + (r1 - r) * t ** .8
    if first: rr = rr * ip(t, [0, .10, .25, 1], [foot, foot, 1.05, 1])
    rr = rr * (ip(t, [0, .7, 1], [1, .95, 1.22]) if last else ip(t, [0, .7, 1], [1, 1, 1.22])); v1 = v0 + (1 - v0) * (.42 if depth else 1.); T, e, f = knobby(C, rr, p.CORAL, q, 9 if depth > 1 else 8 if depth else 7, v0, v1, .82, .12, first, last)
    if last: return
    k = 3 if (depth == 2 and q.random() < .55) else 2; A0 = q.uniform(0, TAU)
    for i in range(k): A = A0 + TAU * i / k + q.normal(0, .3); o = e[-1] * math.cos(A) + f[-1] * math.sin(A) * .75; g = q.uniform(*spread) * (.75 if i == 0 else 1.05); branch(C[-1] - T[-1] * r1 * .35, T[-1] + o * g, L * q.uniform(.62, .92), r1 * (1.02 if i == 0 else .84), depth - 1, q, lean, v1, False, spread)
    if q.random() < .7: A = q.uniform(0, TAU); o = e[3] * math.cos(A) + f[3] * math.sin(A); branch(C[3] + o * rr[3] * .4, o + T[3] * .5, L * .30, rr[3] * .52, 0, q, lean, v1 * .8, False, spread)


def bolt(a, b, amp, seed, r=.0028, n=9, twigs=2, away=None):
    """lightning from a to b: sharp turns, thin twigs"""
    q = np.random.default_rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); s = unit(np.cross(d, (.3, .2, 1))); w = np.cross(s, d); t = np.linspace(0, 1, n) + np.r_[0, q.uniform(-.25, .25, n - 2) / n, 0]; j = np.r_[0, q.uniform(.45, 1, n - 2) * np.where(np.arange(n - 2) % 2, 1, -1), 0]; j2 = np.r_[0, q.normal(0, .5, n - 2), 0]; C = a + (b - a) * t[:, None] + (s * j[:, None] + w * j2[:, None]) * amp
    if away is not None: C = C + np.asarray(away, float) * np.sin(np.pi * t)[:, None]
    def ray(C, r0, r1): T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, w + .01)); R = np.linspace(r0, r1, len(C)); sweep(C, e, np.cross(T, e), [(1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87)], R, R, p.LIGHT, "bolt", hard=False)
    ray(C, r, r * .75)
    for i in range(twigs): k = 2 + (i * 3) % (n - 3); o = unit(d + (s * q.normal() + w * q.normal()) * .9); L = np.linalg.norm(b - a) * .16; ray(np.array([C[k], C[k] + o * L * .4 + s * amp * .4, C[k] + o * L * .7 - s * amp * .2, C[k] + o * L]), r * .7, r * .15)


def scroll(c, n, up, R, r, turn, place, coils=1.35, stem=None):
    """a curl of metal, thick at its foot, round knob at its heart"""
    n, up = unit(np.asarray(n, float)), unit(np.asarray(up, float)); s = np.cross(n, up) * turn; t = np.linspace(0, 1, 26); a = -t * TAU * coils; rr = R * (1 - .80 * t); C = np.asarray(c, float) + s * (rr * np.cos(a))[:, None] - up * (rr * np.sin(a))[:, None] + n * (r * 1.1 * t)[:, None]; T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, n)); w = r * (1.05 - .55 * t); sweep(C, e, np.cross(T, e), cham(.45, .45), w, w * .9, place, "scroll", hard=False); lathe([(r * .95, -.3 * r), (r * 1.05, .3 * r), (r * .6, r), (0, r * 1.15)], place, C[-1], n, 10, "knob")


def scaled(C, R, place, flat=1., n=14, up=X_, v0=0., v1=1.):
    """a snake's body: a rounder back, a keel, a flat belly"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, up)); f = np.cross(e, T); a = np.linspace(0, TAU, n + 1); R = np.asarray(R, float); G = C[:, None] + (e[:, None] * np.cos(a)[None, :, None] + f[:, None] * np.sin(a)[None, :, None] * flat) * R[:, None, None]; face(G, uvs(place, .02 + .96 * a[None] / TAU, .02 + .96 * (v0 + (v1 - v0) * np.linspace(0, 1, len(C)))[:, None]), G - C[:, None], "snake")


def jaw(z0, L, W, H, y0, sg, scale_, lining, n=22, rim=.0022):
    """half a snake's head along z, open towards the axis; W, H, y0: its half width, height, and how far its lip lies from the axis, as lists over its length"""
    t = np.linspace(0, 1, n); k = np.linspace(0, 1, len(W)); sm_ = lambda A: (lambda B: [B.__setitem__(slice(1, -1), .5 * B[1:-1] + .25 * (B[:-2] + B[2:])) for _ in range(3)] and B)(np.interp(t, k, A)); W, H, Y0 = sm_(W), sm_(H), sm_(y0); z = z0 + L * t; a = np.linspace(0, np.pi, 17); sq = lambda x, e: np.sign(x) * np.abs(x) ** e; G = np.stack([W[:, None] * sq(np.cos(a), .85), sg * (Y0[:, None] + H[:, None] * sq(np.sin(a), .80)), np.repeat(z[:, None], 17, 1)], -1)
    ax = np.stack([0 * z, sg * Y0, z], -1); face(G, uvs(scale_, .02 + .96 * a[None] / np.pi, .02 + .96 * t[:, None]), G - ax[:, None], "head"); I = np.stack([W[:, None] * .90 * np.cos(a), sg * (Y0[:, None] + .30 * H[:, None] * np.sin(a)), np.repeat(z[:, None], 17, 1)], -1); face(I, uvs(lining, .02 + .96 * a[None] / np.pi, .02 + .96 * t[:, None]), -Y_ * sg + 0 * I, "mouth")
    L_ = np.concatenate([G[2:, 0], [G[-1, 8] * [1, 1, 1] + Z_ * .001], G[2:, -1][::-1]]); T = unit(np.gradient(L_, axis=0)); sweep(L_, unit(np.cross(T, Y_)), Y_ + 0 * L_, RND, rim, rim, scale_, "lip", hard=False); return lambda tt, aa: np.array([float(np.interp(tt, t, G[:, :, i] @ (np.arange(17) == int(round(aa / np.pi * 16))))) for i in range(3)]), G


def placed(i0, o, y_, z_):
    """what was laid down since i0 = len(V), built round the origin along z with its top towards y, goes to o"""
    z_ = unit(np.asarray(z_, float)); y_ = np.asarray(y_, float); y_ = unit(y_ - z_ * y_.dot(z_)); A = np.stack([np.cross(y_, z_), y_, z_])
    for i in range(i0, len(V)): V[i] = np.asarray(V[i], float) @ A + np.asarray(o, float)


def pole(z0, z1, r, place, n=60, sway_=.0022, seg=15):
    q = np.linspace(z0, z1, n); a = np.linspace(0, TAU, seg); rr = r * (1 + .05 * np.sin(q * 19) + .035 * np.sin(q * 47)); sw = sway_ * np.sin(q * 6) * (np.abs(q) > .10); G = np.stack([np.outer(rr, np.cos(a)) + sw[:, None], np.outer(rr, np.sin(a)), np.repeat(q[:, None], seg, 1)], -1); face(G, uvs(place, .02 + .96 * a[None] / TAU, np.linspace(.02, .98, n)[:, None]), G - np.stack([sw, 0 * q, q], -1)[:, None], "pole")


def orb(c, r, place, d=Z_, seg=16, rows=9, flat=1., part="orb"): v = np.linspace(-np.pi / 2, np.pi / 2, rows); lathe([(max(r * math.cos(x), 0), r * flat * math.sin(x)) for x in v], place, c, d, seg, part)


def frill(C, o, w, place, seed=0, n=27, ruff=.42, cols=5, waves=9., v=(.02, .98)):
    """a ribbon with a ruffled edge along C, its face towards o"""
    C = curve(C, n); m = np.linspace(0, 1, n); T = unit(np.gradient(C, axis=0)); s = unit(np.cross(T, o)); f = np.cross(s, T); x = np.linspace(-1, 1, cols); W = w * ip(m, [0, .10, .45, .85, 1], [.45, .85, 1, .55, .04]); ph = m[:, None] * waves * TAU / 2 + x[None] * .9 + seed; Q = C[:, None] + s[:, None] * (W[:, None] * x)[..., None] + f[:, None] * (W[:, None] * ruff * np.sin(ph) * x[None] ** 2 * np.sign(x)[None])[..., None]
    for y in (1, -1): face(Q + f[:, None] * y * .0012, uvs(place, (.5 + .47 * x)[None], (v[0] + (v[1] - v[0]) * m)[:, None]), f[:, None] * y + 0 * Q, "frill")


def thread(C, r, place, n=13, end=None):
    C = curve(C, n); T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, X_ + .1 * Y_)); R = r * (1.1 - .6 * np.linspace(0, 1, n)); sweep(C, e, np.cross(T, e), [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 5)[:-1]], R, R, place, "thread", hard=False)
    if end: lathe([(0, -end * 1.3), (end * .8, -end * .6), (end, .1 * end), (end * .6, end * .8), (0, end)], place, C[-1], T[-1], 7, "drop")
