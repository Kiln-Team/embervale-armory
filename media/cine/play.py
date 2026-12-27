"""play.py: the fight as a list of clip pieces for each fighter -> world matrices (glTF space) at any scene time. numpy only.
A piece: (starts at, clip, first clip frame, clip frames a second, seconds of blending in, metres pushed back while it plays)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import numpy as np
CL = (gear_paths.WORK + "/beta/cine/clips/"); _c = {}; LOOPS = {"e_walk", "e_idle", "m_idle", "v_idle", "e_run", "m_walk", "v_run2", "v_block"}       # a 7th number in a piece: metres a second forward (the running clips run on the spot)


def clip(n):
    if n not in _c: z = np.load(CL + n + ".npz"); _c[n] = {k: z[k] for k in z.files}
    return _c[n]


def q_of(M):
    m = M[..., :3, :3] / np.linalg.norm(M[..., :3, :3], axis=-2, keepdims=True); t = np.stack([1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2]], -1); k = t.argmax(-1); q = np.zeros(m.shape[:-2] + (4,))
    f = [lambda m: (1 + m[0, 0] + m[1, 1] + m[2, 2], m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]), lambda m: (m[2, 1] - m[1, 2], 1 + m[0, 0] - m[1, 1] - m[2, 2], m[0, 1] + m[1, 0], m[0, 2] + m[2, 0]),
         lambda m: (m[0, 2] - m[2, 0], m[0, 1] + m[1, 0], 1 - m[0, 0] + m[1, 1] - m[2, 2], m[1, 2] + m[2, 1]), lambda m: (m[1, 0] - m[0, 1], m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], 1 - m[0, 0] - m[1, 1] + m[2, 2])]
    for i in np.ndindex(k.shape): q[i] = f[k[i]](m[i])
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def m_of(q, t):
    w, x, y, z = q.T; M = np.tile(np.eye(4), (len(q), 1, 1)); M[:, 0, 0] = 1 - 2 * (y * y + z * z); M[:, 0, 1] = 2 * (x * y - z * w); M[:, 0, 2] = 2 * (x * z + y * w); M[:, 1, 0] = 2 * (x * y + z * w); M[:, 1, 1] = 1 - 2 * (x * x + z * z); M[:, 1, 2] = 2 * (y * z - x * w); M[:, 2, 0] = 2 * (x * z - y * w); M[:, 2, 1] = 2 * (y * z + x * w); M[:, 2, 2] = 1 - 2 * (x * x + y * y); M[:, :3, 3] = t; return M


def local(W, par): L = W.copy(); k = par >= 0; L[k] = np.linalg.inv(W[par[k]]) @ W[k]; return L


def mix(A, B, a, par):
    """two poses in their own root space, blended joint by joint"""
    if a <= 0: return A
    if a >= 1: return B
    A, B = local(A, par), local(B, par); p, q = q_of(A), q_of(B); s = np.sign((p * q).sum(1, keepdims=True)); s[s == 0] = 1; r = p * (1 - a) + q * s * a; r /= np.linalg.norm(r, axis=1, keepdims=True); L = m_of(r, A[:, :3, 3] * (1 - a) + B[:, :3, 3] * a); out = L.copy()
    for j in range(len(L)):
        if par[j] >= 0: out[j] = out[par[j]] @ L[j]
    return out


def at(c, X, f):
    """frame f (a fraction too) of a clip's matrices; holds its last frame"""
    f = max(0, min(f, len(X) - 1.001)); i = int(f); return X[i], X[i + 1], f - i


class Fighter:
    def __init__(self, x, z, yaw, pieces): self.x, self.z, self.yaw, self.p = x, z, np.radians(yaw), pieces; self.par = clip(pieces[0][1])["parents"]

    def frame(self, i, t): s, n, f0, sp, *_ = self.p[i]; f = f0 + (t - s) * sp if not callable(sp) else f0 + sp(t - s); return f % (len(clip(n)["W"]) - 1) if n in LOOPS else f

    def step(self, i, t):
        """how far piece i has walked by time t (root motion since its first frame, less the push)"""
        s, n, f0, sp, b, push, *v = self.p[i]; R = clip(n)["R"]; a, c, k = at(n, R, self.frame(i, t)); u = np.clip((t - s) / .45, 0, 1); return ((a * (1 - k) + c * k) - R[int(f0)])[[0, 2], 3] - np.array([0, push * (1 - (1 - u) ** 3) - (v[0] * (t - s) if v else 0)])

    def root(self, t):
        i = max(k for k, p in enumerate(self.p) if p[0] <= t); d = self.step(i, t)
        for k in range(i): d = d + self.step(k, self.p[k + 1][0])
        c, s = np.cos(self.yaw), np.sin(self.yaw); M = np.eye(4); M[0, 0] = c; M[0, 2] = s; M[2, 0] = -s; M[2, 2] = c; M[:3, 3] = (self.x + c * d[0] + s * d[1], 0, self.z - s * d[0] + c * d[1]); return M

    def pose(self, i, t): n = self.p[i][1]; a, c, k = at(n, clip(n)["W"], self.frame(i, t)); return mix(a, c, k, self.par)

    def world(self, t):
        i = max(k for k, p in enumerate(self.p) if p[0] <= t); P = self.pose(i, t); s, b = self.p[i][0], self.p[i][4]
        if i and b and t - s < b: u = (t - s) / b; P = mix(self.pose(i - 1, t), P, u * u * (3 - 2 * u), self.par)
        W = self.root(t) @ P; return W if not getattr(self, "look", None) else self.turn_head(W, t)

    def turn_head(self, W, t):
        """look = (joints with their shares, [(second, share)], target or f(t)): the head keeps its eyes on a point (glTF space), 65 degrees at the most, whatever the clip does"""
        js, keys, to = self.look; k = float(np.interp(t, [a for a, _ in keys], [b for _, b in keys])); to = np.array(to(t) if callable(to) else to, float)
        if k <= 0: return W
        B = clip(self.p[0][1])["B"]; W = W.copy()
        for j, share in js:
            own = [i for i in range(len(self.par)) if i == j or self.under(i, j)]; h = js[-1][0]; f = (W[h] @ np.linalg.inv(B[h]))[:3, 2]; f = f / np.linalg.norm(f); d = to - W[h][:3, 3]; d /= np.linalg.norm(d); a = np.arccos(np.clip(f @ d, -1, 1)); x = np.cross(f, d)
            if a < .01: continue
            x /= np.linalg.norm(x); a = min(a * k, 1.13) * share; S = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3) + np.sin(a) * S + (1 - np.cos(a)) * S @ S; c = W[j][:3, 3].copy(); M[:3, 3] = c - M[:3, :3] @ c; W[own] = M @ W[own]
        return W

    def under(self, i, j):
        while i >= 0:
            i = self.par[i]
            if i == j: return True
        return False


# the fight: a slam caught on the shield, three blows (the game's own chain, with its steps forward), the beast falls
SLAM = .645; C2 = 1.25; HIT1, C3 = C2 + 15 / 60, C2 + 27 / 60; HIT2, C4 = C3 + 11.5 / 60, C3 + 28 / 60; HIT3 = C4 + 16.5 / 60; END = HIT3 + 1.5
H = Fighter(0.0, 0.0, 0, [(-3, "h_block", 0, 60, 0, 0), (SLAM, "h_stag", 1, 60, .04, .25), (C2, "e_c2", 0, 60, .22, 0), (C3, "e_c3", 0, 60, .03, 0), (C4, "e_c4", 0, 60, .03, 0)])
def beast(*p): return Fighter(-0.05, 5.85, 180, [(-3, "v_combo", 91.5 - 60 * (SLAM + 3), 60, 0, 0), (SLAM + .04, "v_stag", 2, 60, .20, p[0]), (HIT1 - .44, "v_combo", 75, 28, .22, p[1]), (HIT1, "v_stag", 1, 60, .06, p[2]), (HIT2, "v_stag", 1, 60, .06, p[3]), (HIT3, "v_dead", 1, 80, .06, 1.5)])
def _solve():
    """the beast is pushed so far that its chest is where each blow lands"""
    p = [.5, 0, 0, 0, 0]
    for i, (t, z) in enumerate(((C2 - .2, 2.15), (HIT1, 2.45), (HIT2, 2.35), (HIT3, 2.78))): p[i] += z - beast(*p).world(t)[12, 2, 3] if i == 0 else 0; p[i] = p[i] if i == 0 else z - beast(*p).world(t)[12, 2, 3]
    return p
PUSH = _solve(); V = beast(*PUSH)
