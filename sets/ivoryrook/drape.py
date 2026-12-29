"""The game's cloth, near enough for pictures: particles on a grid, the constraints NvCloth cooks, the body's shapes on their bones (sets/cloak_trial/work/body_colliders.json). numpy only."""
import json, os
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); BODY = json.load(open(os.path.join(ME, "..", "cloak_trial", "work", "body_colliders.json"))); bl = lambda p: np.array([-p[0], -p[2], p[1]])


def calm(P, flare=float(os.environ.get('FLARE', 1.)), pleats=float(os.environ.get('PLEAT', 1.)), leash=(float(os.environ.get('L0', 1.)), float(os.environ.get('L1', 1.)))):
    """the gown as the game can hold it. As drawn it has 40 % more cloth round than it hangs wide: the bell sinks together under its weight and the pleats turn over. So: less flare, pleats half as deep below the
    sewn rows, and a leash (metres from the place the legs give it) in place of the slit's freedom alone. P (R, C, 3), z up -> P, leash per point"""
    R, C = P.shape[:2]; k = np.arange(-30, 31); g = np.exp(-.5 * (k / 5.) ** 2); g /= g.sum(); Q = np.concatenate([2 * P[:, :1] - P[:, 30:0:-1], P, 2 * P[:, -1:] - P[:, -2:-32:-1]], 1); S = np.stack([np.stack([np.convolve(Q[r, :, a], g, "valid") for a in range(3)], -1) for r in range(R)])
    f = np.interp(np.arange(R), [0, 1, 5], [1, 1, pleats])[:, None, None]; o = S + (P - S) * f; o[..., :2] = o[:1, :, :2] + (o[..., :2] - o[:1, :, :2]) * flare; o[0] = P[0]; return o, np.repeat(np.linspace(*leash, R)[:, None], C, 1)


def joint(p):
    x, _, z = p; l = x > 0
    if abs(x) > .185 and z > .95: return ("j040" if l else "j070") if z > 1.228 else ("j042" if l else "j072")
    if z > 1.6: return "j017"
    if z > 1.32: return "j015"
    if z > 1.15: return "j013"
    if z > .87: return "j001"
    return ("j002" if l else "j006") if z > .52 else ("j003" if l else "j007")


def shapes(who):
    """[a, ra, b, rb, joint]"""
    c = BODY[who]; o = []
    for q in c["spheres"]: p = bl(q[0]); o.append((p, q[1], p, q[1], joint(p)))
    for q in c["capsules"]:
        a, b = bl(q[0]), bl(q[2]); m = (a + b) / 2; j = joint(m); o.append((a, q[1], b, q[3], j))
    return o


def push(P, caps, room):
    for a, ra, b, rb in caps:
        d = b - a; L = d @ d; k = np.clip(((P - a) @ d) / max(L, 1e-9), 0, 1) if L > 1e-9 else np.zeros(len(P)); c = a + d * k[:, None]; v = P - c; r = np.linalg.norm(v, axis=1); R = ra + (rb - ra) * k + room; i = r < R; P[i] = c[i] + v[i] / np.maximum(r[i], 1e-6)[:, None] * R[i][:, None]
    return P


def fix(M):
    """nearest turning matrices of a stack"""
    u, _, v = np.linalg.svd(M[:, :3, :3]); d = np.sign(np.linalg.det(u @ v)); u[:, :, 2] *= d[:, None]; o = M.copy(); o[:, :3, :3] = u @ v; return o


def run(P0, W, names, mats, who, free, pin=2, steps=(36, 90), wind=(0, 0, 0), iters=14, room=.004, damping=.35, extra=()):
    """P0 (R, C, 3) the cloth at rest; W (R, C, k) its weights to names; mats {joint: 4 x 4 from rest to pose}; free (R, C) 0 .. 1 -> the cloth in the pose"""
    R, C = P0.shape[:2]; n = R * C; X = P0.reshape(-1, 3).copy(); idx = np.arange(n).reshape(R, C); row = np.repeat(np.arange(R), C); im = np.where(row < pin, 0., 1.); lead = np.clip((row - pin + 1) / 4, 0, 1) * free.reshape(-1); caps = shapes(who) + [(bl(q["a"]), q["ra"], bl(q["b"]), q["rb"], "j%03d" % q["joint"]) for q in extra]; jn = sorted({*names, *(c[4] for c in caps)}); M1 = np.stack([mats[j] for j in jn]); I = np.broadcast_to(np.eye(4), M1.shape); at = {j: i for i, j in enumerate(jn)}; Wj = np.zeros((n, len(jn)))
    for k, j in enumerate(names): Wj[:, at[j]] += W.reshape(n, -1)[:, k]
    H = np.c_[X, np.ones(n)]; sets = []
    def add(a, b, stiff):
        a, b = a.ravel(), b.ravel(); sets.append((a, b, np.linalg.norm(X[a] - X[b], axis=1), stiff))
    for o in (0, 1): add(idx[o:-1:2], idx[o + 1::2], .95) if len(idx[o:-1:2]) == len(idx[o + 1::2]) else add(idx[o:-1:2][:len(idx[o + 1::2])], idx[o + 1::2], .95); a, b = idx[:, o:-1:2], idx[:, o + 1::2]; m = min(a.shape[1], b.shape[1]); add(a[:, :m], b[:, :m], .95)
    for o in (0, 1): a, b = idx[o:-1:2], idx[o + 1::2]; m = min(len(a), len(b)); add(a[:m, :-1], b[:m, 1:], .5); add(a[:m, 1:], b[:m, :-1], .5)
    for o in range(4): a, b = idx[:, o:-2:4], idx[:, o + 2::4]; m = min(a.shape[1], b.shape[1]); add(a[:, :m], b[:, :m], .45); a, b = idx[o:-2:4], idx[o + 2::4]; m = min(len(a), len(b)); add(a[:m], b[:m], .35)
    seg = np.r_[np.zeros((1, C)), np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=2), 0)]; tet = (seg - seg[pin - 1]).ravel(); anchor = np.tile(idx[pin - 1], R); P = X.copy(); V = np.zeros_like(P); dt = 1 / 60; free_ = im > 0; g = np.array([0, 0, -9.81]) + np.asarray(wind, float)
    for t in range(sum(steps)):
        f = min((t + 1) / steps[0], 1); f = f * f * (3 - 2 * f); M = fix(I * (1 - f) + M1 * f); T = np.einsum("nj,jab,nb->na", Wj, M, H)[:, :3]; cp = [(M[at[j]][:3, :3] @ a + M[at[j]][:3, 3], ra, M[at[j]][:3, :3] @ b + M[at[j]][:3, 3], rb) for a, ra, b, rb, j in caps]; Q = P.copy(); P = P + (V * (1 - damping * .08) * dt + g * dt * dt) * im[:, None]; P[~free_] = T[~free_]
        for _ in range(iters):
            for a, b, L, s in sets: d = P[b] - P[a]; r = np.linalg.norm(d, axis=1); w = im[a] + im[b]; k = s * (r - L) / np.maximum(r, 1e-7) / np.maximum(w, 1e-6); k = k * (w > 0); P[a] += d * (k * im[a])[:, None]; P[b] -= d * (k * im[b])[:, None]
            d = P - P[anchor]; r = np.linalg.norm(d, axis=1); i = free_ & (r > tet * 1.01); P[i] = P[anchor[i]] + d[i] * (tet[i] * 1.01 / r[i])[:, None]
            d = P - T; r = np.linalg.norm(d, axis=1); lim = lead * 1.; i = free_ & (r > lim); P[i] = T[i] + d[i] * (lim[i] / np.maximum(r[i], 1e-7))[:, None]
            q = push(P[free_], cp, room); P[free_] = q
        V = (P - Q) / dt
    return P.reshape(R, C, 3), T.reshape(R, C, 3)
