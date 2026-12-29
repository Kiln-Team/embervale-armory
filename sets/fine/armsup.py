"""Which triangles of a chest one sees when the arms are NOT at the sides: bow drawn (either side), one-hand blow and its wind-up (either side), two-hand blow, staff raised, climbing (either side), gliding.
fine/mesh.py leaves out what nobody sees; until 2026-12-29 it looked at the rest pose only, and nine chests were open under the arm with the bow drawn (../../release/armhole_check.py).
  python fine/armsup.py <in.npz> <out.npy>    in: P (triangles, 3, 3) standing as Blender has them, J and W (triangles, 3, 4) joints and weights -> True for every triangle somebody sees, and their neighbours
Without Blender; mesh.py calls it with the python of the system. As the game does it: a face that looks away is not there."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import math, os, sys
G = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path[:0] = [os.path.join(G, "release"), os.path.join(G, "sets", "pose"), (gear_paths.WORK + "/py")]
import numpy as np, archer, figure as f, raster as r, armhole_check as ac
unit = archer.unit; full = lambda M: np.concatenate([M, np.repeat(np.eye(4)[None], max(0, 102 - len(M)), 0)])
SWAP = np.arange(102); SWAP[2:10] = np.r_[6:10, 2:6]; SWAP[39:69], SWAP[69:99] = np.arange(69, 99), np.arange(39, 69); MIR = np.diag([-1., 1, 1, 1])
def mirrored(M): return MIR @ M[SWAP] @ MIR


def arms(pose, **want):
    """a standing pose with the arms where they are wanted: left/right = (direction of the upper arm, of the forearm), x to the wearer's left, y back, z up. The collar bone takes a quarter of the lift, as in the game"""
    M = full(f.mats(pose)); H, par = f.cs.skeleton(); at = lambda k: M[k][:3, :3] @ H[k] + M[k][:3, 3]
    def turn(j, R):
        c = at(j); g = np.eye(4); g[:3, :3] = R; g[:3, 3] = c - R @ c; todo = [j]
        while todo: k = todo.pop(); M[k] = g @ M[k]; todo += [i for i in range(len(H)) if par[i] == k and i != k]
    def aim(j, d, part=1.):
        a, d = unit(at(j + 2) - at(j)), unit(d); x = np.cross(a, d); s = np.linalg.norm(x)
        return archer.rot(x, part * math.atan2(s, a @ d)) if s > 1e-6 else np.eye(3)
    for side, (up, fore) in want.items(): j = dict(left=40, right=70)[side]; turn(j - 1, aim(j, up, .25)); turn(j, aim(j, up)); turn(j + 2, aim(j + 2, fore))
    return M


def poses():
    P = {}; bow = ac.posed(); P["bow drawn"] = bow; P["bow drawn, left-handed"] = mirrored(bow)
    one = arms("wind", right=((-.45, .35, .80), (.1, .55, .80))); low = arms("blow", right=((.45, -.85, -.15), (.6, -.75, -.3)))
    for n, M in (("one-hand blow, arm back", one), ("one-hand blow, across", low)): P[n] = M; P[n + ", left"] = mirrored(M)
    P["two-hand blow"] = arms("blow", right=((-.35, -.35, .87), (.45, .35, .8)), left=((.35, -.40, .85), (-.45, .3, .84))); P["staff raised"] = arms("stand", right=((-.40, -.45, .80), (0, -.1, 1)), left=((.65, -.55, .52), (-.4, -.3, .85)))
    P["climb"] = arms("stand", right=((-.40, -.35, .85), (.05, -.25, .97)), left=((.60, -.75, -.25), (-.05, -.45, .90))); P["climb, left"] = mirrored(P["climb"]); BI = np.linalg.inv(f.B2G)
    for t in (0, 30): P["glide %d" % t] = full(BI @ (f.pl.posed(f.pl.LOOP, t) @ f.PB) @ f.B2G)
    return P


def eyes(M, n=8, belly=False):
    """(middle, direction to the eye) round both armpits of a pose; belly: also round the trunk above the belt"""
    H = f.cs.skeleton()[0]; at = lambda k: M[k][:3, :3] @ H[k] + M[k][:3, 3]; T = M[17][:3, :3] if len(M) > 17 else np.eye(3); out = []
    for j in (40, 70):
        c, e = at(j), at(j + 2); m = c + unit(e - c) * .02 - T @ (0, 0, .06)
        for k in range(n):
            for el in (-.6, 0., .5): out.append((m, unit(T @ unit((math.cos(k * 2 * math.pi / n), math.sin(k * 2 * math.pi / n), el)))))
    if belly:
        c = (at(17) + at(1)) / 2
        for k in range(12): out.append((c, unit((math.cos(k * math.pi / 6), math.sin(k * math.pi / 6), .1))))
    return out


def picture(Q, F, at, d, n=440, tall=.46, back=False):
    """-> number of the first triangle in every pixel (-1: none) and its depth; back: also those that look away"""
    k = np.arange(len(F)); T = Q[F]; c = T.mean(1) - at; near = (np.abs(c @ d) < 1.2) & (np.linalg.norm(c, axis=1) < 1.2); away = np.einsum("ij,j->i", np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), d) <= 0; use = k[near if back else near & ~away]; u = np.cross((0, 0, 1.), d) if abs(d[2]) < .98 else np.array((1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); s = n / tall; q = T[use] - at
    S = np.stack([n / 2 + q @ u * s, n / 2 - q @ w * s, 50 - q @ d], -1); Z = np.full((n, n), 1e9); I = np.full((n, n), -1); r.raster(S.reshape(-1, 9), n, n, Z, I, np.zeros((n, n)), np.zeros((n, n))); I = np.where(I >= 0, use[I], -1); return I, Z, away


def welded(V, F, eps=4):
    """the same number for every copy of a place"""
    return np.unique(np.round(V, eps), axis=0, return_inverse=True)[1].reshape(-1)[F]


def ring(hit, w, times=1):
    for _ in range(times): hot = np.zeros(w.max() + 1, bool); hot[w[hit].ravel()] = True; hit = hot[w].any(1)
    return hit


def seen(V, F, W, belly=False):
    """triangles that somebody sees in any of the poses"""
    N = np.zeros(len(F), int)
    for M in poses().values():
        Q = f.bend(V, W, M)
        for m, d in eyes(M, 8, belly): I, Z, _ = picture(Q, F, m, d); n = len(I); y, x = np.mgrid[:n, :n]; I = I[(I >= 0) & (((y - n / 2) ** 2 + (x - n / 2) ** 2) * (.46 / n) ** 2 + (50 - Z) ** 2 < .19 ** 2)]; N += np.bincount(I, minlength=len(F))
    return (N >= 4) & (V[F].mean(1)[:, 2] > 1.08)      # within 19 cm of the armpit; not what one sees up the skirt


if __name__ == "__main__":
    z = np.load(sys.argv[1]); P, J, W4 = z["P"], z["J"], z["W"]; n = len(P); V = P.reshape(-1, 3).astype(float); W = np.zeros((n * 3, 102)); np.add.at(W, (np.repeat(np.arange(n * 3), J.shape[-1]), J.reshape(-1)), W4.reshape(-1)); W /= np.maximum(W.sum(1, keepdims=True), 1e-9); F = np.arange(n * 3).reshape(-1, 3)
    S = seen(V, F, W); S = ring(S, welded(V, F)); np.save(sys.argv[2], S); print("ARMSUP %d of %d triangles are seen round the armpits with the arms up" % (S.sum(), n))
