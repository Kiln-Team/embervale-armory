"""python legs_l/settle.py <in.npz> <out.npy>: cloth cut longer and wider than the leg settles on it (positions, not forces: every thread keeps its length, so what is too much goes into folds).
in: P (points), Q (the cut: the same points where every length is the cloth's own), F (quads), pin (0 .. 1), B, NB (the leg's points and normals), lo, lim (metres each point must and may stand off the leg), par"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, sys, time
import numpy as np
sys.path.insert(0, (gear_paths.WORK + "/py"))
from numba import njit
from scipy.spatial import cKDTree


@njit(cache=True, fastmath=True)
def run(P, V, w, I, J, L0, L1, k, grow, it, a, b, n, H, NH, lo, lim, dt, g, damp, kb):
    m = len(P); O = P.copy()
    for i in range(m):
        if w[i] > 0:
            for c in range(3): V[i, c] *= damp
            V[i, 2] -= g * dt
            for c in range(3): P[i, c] += V[i, c] * dt
    A = np.zeros_like(P)
    for q in range(it):
        for e in range(len(I)):
            i, j = I[e], J[e]; s = w[i] + w[j]
            if s == 0: continue
            dx, dy, dz = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]; l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12; f = k[e] * (l - (L0[e] + (L1[e] - L0[e]) * grow)) / l / s
            P[i, 0] -= w[i] * f * dx; P[i, 1] -= w[i] * f * dy; P[i, 2] -= w[i] * f * dz; P[j, 0] += w[j] * f * dx; P[j, 1] += w[j] * f * dy; P[j, 2] += w[j] * f * dz
        A[:] = 0
        for e in range(n):                                           # cloth does not like to be bent: each point a little towards the middle of its neighbours
            i, j = a[e], b[e]
            for c in range(3): A[i, c] += P[j, c]; A[j, c] += P[i, c]
        for i in range(m):
            if w[i] > 0:
                for c in range(3): P[i, c] += w[i] * kb[i] * (A[i, c] / H[i, 3] - P[i, c])
                d = (P[i, 0] - H[i, 0]) * NH[i, 0] + (P[i, 1] - H[i, 1]) * NH[i, 1] + (P[i, 2] - H[i, 2]) * NH[i, 2]; x = 0.
                if d < lo[i]: x = lo[i] - d
                elif d > lim[i]: x = (lim[i] - d) * .5
                if x != 0:
                    for c in range(3): P[i, c] += NH[i, c] * x
                    if d < lo[i]:                                       # rubbing on the leg
                        for c in range(3): P[i, c] -= .06 * (P[i, c] - O[i, c])
    for i in range(m):
        for c in range(3): V[i, c] = (P[i, c] - O[i, c]) / dt


z = np.load(sys.argv[1]); par = json.loads(str(z["par"])); P, Q, F, pin, B, NB, lo, lim = (z[k].astype(float) if k != "F" else z[k] for k in ("P", "Q", "F", "pin", "B", "NB", "lo", "lim")); P0 = P.copy(); t0 = time.time(); r = np.random.default_rng(par.get("seed", 1))
E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); D = np.concatenate([F[:, [0, 2]], F[:, [1, 3]]]); C = np.concatenate([E, D]); K = np.r_[np.full(len(E), 1.0), np.full(len(D), par.get("shear", .35))]; o = r.permutation(len(C)); C, K = C[o], K[o]; ln = lambda X, C: np.linalg.norm(X[C[:, 0]] - X[C[:, 1]], axis=1); L0, L1 = ln(P, C), ln(Q, C)
w = np.clip(1 - pin, 0, 1); w[w < .02] = 0; n_ = np.bincount(E.ravel(), minlength=len(P)).astype(float); T = cKDTree(B); V = np.zeros_like(P); H = np.c_[P, n_]; NH = np.zeros_like(P); steps, dt = par.get("steps", 260), 1 / 90.
kb = np.full(len(P), par.get("bend", .06)); q = P / par.get("fold", .05); wave = sum(np.sin(q @ (r.normal(size=3) * np.array([1, 1, 1.4])) * 2.2 + r.uniform(0, 6)) for _ in range(9)) / 3; N0 = NB[T.query(P)[1]]; P += N0 * (.0022 * wave * w)[:, None]
for s in range(steps):
    if s % 3 == 0: i = T.query(P, workers=6)[1]; H[:, :3] = B[i]; NH = NB[i]
    x = min(s / (steps * .55), 1); run(P, V, w, C[:, 0], C[:, 1], L0, L1, K, x * x * (3 - 2 * x), par.get("it", 14), E[:, 0], E[:, 1], len(E), H, NH, lo, lim, dt, par.get("g", 9.81) * par.get("weight", 1.0), .97 if s < steps * .7 else .90, kb)
    if s == 0 or s % 60 == 59 or s == steps - 1: print("LEGS settle %d: threads x%.3f of the cut x%.3f, %.0f s" % (s + 1, (ln(P, E)[w[E].min(1) > .5] / ln(P0, E)[w[E].min(1) > .5]).mean(), (ln(Q, E)[w[E].min(1) > .5] / ln(P0, E)[w[E].min(1) > .5]).mean(), time.time() - t0), flush=True)
np.save(sys.argv[2], P)
