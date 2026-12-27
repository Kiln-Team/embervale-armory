"""python cuff.py: Wolfskin's bracers: the shape of the modelled cuff of curls as closed rows of roots, from the inner side over the rim to the lower outer edge -> wolfskin_hands.npz (left arm, x > 0)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys, numpy as np; sys.path.insert(0, (gear_paths.WORK + "/py"))
from glb import Glb; from scipy import ndimage as nd
g = Glb((gear_paths.ROOT + "/sets/wolfskin_f/glb/hands_rigged.glb")); z = np.load("fine/wolfskin/work/hands_fine.npz"); P = g.a["POSITION"].astype(float); P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); P = P[np.unique(g.T[z["pelt"][:len(g.T)]])]; P[:, 0] = abs(P[:, 0])
W, E = np.array([.521, .077, 1.044]), np.array([.351, .116, 1.235]); U = (E - W) / np.linalg.norm(E - W); A = np.cross(U, [0, 1., 0]); A /= np.linalg.norm(A); B = np.cross(U, A); v = P - W; t = v @ U; ph = np.arctan2(v @ B, v @ A); r = np.hypot(v @ A, v @ B); N = 48; TH = np.radians(np.array([205, 170, 135, 105, 75, 45, 15, -15, -40])); G = np.zeros((len(TH), N, 2)); C = np.zeros((N, 2))   # theta: 0 outwards, 90 up the arm
cut = lambda j, w=.22: abs((ph - (j / N * 2 * np.pi) + np.pi) % (2 * np.pi) - np.pi) < w
for j in range(N): m = cut(j); C[j] = [(np.percentile(r[m], 3) + np.percentile(r[m], 97)) / 2, (np.percentile(t[m], 3) + np.percentile(t[m], 97)) / 2]
C = nd.gaussian_filter1d(C, 1.5, axis=0, mode="wrap")
for j in range(N):
    m = cut(j); q = np.stack([r[m], t[m]], 1) - C[j]; a = np.arctan2(q[:, 1], q[:, 0]); l = np.hypot(*q.T)
    for i, h in enumerate(TH): k = abs((a - h + np.pi) % (2 * np.pi) - np.pi) < .3; G[i, j] = np.percentile(l[k], 80) if k.sum() > 5 else np.nan
G = G[..., 0]; print("no points", np.isnan(G).sum()); G = np.where(np.isnan(G), np.array([np.nanmedian(x) if (~np.isnan(x)).sum() > 8 else .020 for x in G])[:, None], G); G = nd.gaussian_filter(G, (.7, 1.6), mode=("nearest", "wrap")) - .003; print("middle r,t", C.mean(0).round(3), "radius by row", G.mean(1).round(4))
f = np.arange(N) / N * 2 * np.pi; R_ = np.cos(f)[:, None] * A + np.sin(f)[:, None] * B; pt = lambda i: W + R_ * (C[:, :1] + np.cos(TH[i]) * G[i][:, None]) + U * (C[:, 1:] + np.sin(TH[i]) * G[i][:, None]); Q = np.stack([pt(i) for i in range(len(TH))]); o = {"count": len(TH)}
for i in range(len(TH)):
    d = Q[min(i + 1, len(TH) - 1)] - Q[max(i - 1, 0)]; d /= np.linalg.norm(d, axis=1, keepdims=True); s = np.roll(Q[i], -1, 0) - np.roll(Q[i], 1, 0); n = np.cross(s, d); n /= np.linalg.norm(n, axis=1, keepdims=True); want = R_ * np.cos(TH[i]) + U * np.sin(TH[i]); n *= np.sign((n * want).sum(1, keepdims=True)); ln = np.interp(i, [0, 3, 5, 8], [.022, .032, .036, .034]); o.update({"P%d" % i: Q[i], "n%d" % i: n, "d%d" % i: d, "q%d" % i: np.array([ln, .014, 0, .30, .10])})
# two more rows for the plain sheets that close it: 9 = in to the bracer's wall below, 10 = the middle of the opening (the arm comes through it)
for i, r_, k, n_ in ((9, .052, 8, -1), (10, .006, 0, 1)):
    q = Q[k] - W; t_ = q @ U; o.update({"P%d" % i: W + U * (t_[:, None] - (.012 if i == 9 else .004)) + R_ * r_, "n%d" % i: R_ * 0 + U * n_, "d%d" % i: -R_ if i == 9 else R_, "q%d" % i: np.array([.01, .014, 0, .1, .1])}); o["count"] = i + 1
np.savez("wolfskin_hands.npz", **o)
