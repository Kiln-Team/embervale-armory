"""python stonecoil_n/hands.py : the small ammonites on the Stonecoil's forearms and on the backs of its hands become the shoulders' shell (make.py), smaller. One picture of it for all four.
stonecoil_n/src/hands -> glb/hands_rigged.glb, tex_src/hands"""
import make as K
from make import *  # noqa
H = os.path.join(ME, "src", "hands")


def islands(M):
    _, same = np.unique(M["U_raw"].round(6), axis=0, return_inverse=True); t = same.ravel()[M["T"]]; k = t.max() + 1; return connected_components(coo_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (k, k)), False)[1][t[:, 0]]


if __name__ == "__main__":
    M, J, B = read(os.path.join(H, "glb", "hands_rigged.glb")); p = parts(M["P"], M["T"]); C = back(M["P"][M["T"]]); gone = np.zeros(len(p), bool); old = load_tex(os.path.join(H, "tex_src", "hands")); jobs = []; U0 = M["U"][M["T"]]; c = (U0.mean(1) * SIZE).astype(int).clip(0, SIZE - 1); glow = old["emissive"][c[:, 1], c[:, 0]].max(1)
    ids = np.unique(p); info = {i: ((p == i).sum(), C[p == i].reshape(-1, 3)) for i in ids}
    for i in ids:
        n, v = info[i]
        if n not in (2390, 1617): continue
        gone |= p == i; lo, hi = v.min(0) - .004, v.max(0) + .004; jobs.append((n, v, mean_w(M, p == i)))
        for k in ids:
            x = info[k][1]
            if k != i and (x.min(0) > lo).all() and (x.max(0) < hi).all() and (glow[p == k].mean() > .3 or info[k][0] in ((140,) if n == 2390 else (70, 84, 88))) or (n == 1617 and info[k][0] == 36 and np.linalg.norm(x.mean(0) - v.mean(0)) < .038): gone |= p == k; print("N out", k, info[k][0])
    assert len(jobs) == 4, len(jobs); z = dict(isl=islands(M), new=U0, cloth=np.zeros(len(p), bool)); stay = ~gone; E = pieces()[:9]; D = mesh_of(E + pieces()[9:]); d = 900.
    while True:
        size = [np.ceil(np.ptp(e[1], axis=0) * d * e[6]).astype(int) + 1 for e in E]; Q = rearrange(z, stay, size, 2)
        if Q is not None: break
        d *= .94; print("N tries %.0f" % d, flush=True)
    step, at, moves = Q; im = move(old, moves); U = bake_all(im, E, D, at, size); m = Mesh(); print("N %.2f mm a pixel on the forearm, %.2f on the hand" % (400 / d, 235 / d))
    for n, v, w in jobs:
        c = v.mean(0); sd = np.sign(c[0]); l, A = np.linalg.eigh(np.cov((v - c).T)); nrm = A[:, 0] * np.sign(A[0, 0]) * sd; big = n == 2390; down_ = unit(np.array([sd * .62, -.10, -.78])); t = Mesh()
        scale, flat = (.40, 1.0) if big else (.232, .56); small(t, E, D, U, c, nrm, -down_, (0, -1., 0), scale, flat, w, coarse=not big); P, N = t.P[0], t.N[0]; e1 = unit(-down_ - nrm * (-down_ @ nrm)); e2 = np.cross(nrm, e1); F = np.stack([e1, e2, nrm]); a, b = (v - c) @ F.T, (P - c) @ F.T; shift = np.r_[(a[:, :2].max(0) + a[:, :2].min(0) - b[:, :2].max(0) - b[:, :2].min(0)) / 2, 0]; b = b + shift; nn = N @ F.T
        if big: b[:, 2] += a[:, 2].min() - b[:, 2].min() + .010; b[:, 0] -= .010
        else:                                                        # the hand's back is round: bent like the old one
            X = lambda q: np.stack([1 + 0 * q[:, 0], q[:, 0], q[:, 1], q[:, 0] ** 2, q[:, 0] * q[:, 1], q[:, 1] ** 2], 1); k = np.linalg.lstsq(X(a), a[:, 2], rcond=None)[0]; r = a[:, 2] - X(a) @ k; g = np.stack([k[1] + 2 * k[3] * b[:, 0] + k[4] * b[:, 1], k[2] + 2 * k[5] * b[:, 1] + k[4] * b[:, 0]], 1); b[:, 2] += X(b) @ k + np.quantile(r, .02) - b[:, 2].min() - .0018; nn = unit(nn - np.concatenate([g * nn[:, 2:], 0 * g[:, :1]], 1))
        m.add(b @ F + c, nn @ F, t.U[0], t.T[0], w); q = b @ F + c; print("N", "forearm" if big else "hand", "old", v.min(0).round(3), v.max(0).round(3), "new", q.min(0).round(3), q.max(0).round(3), {k: round(x, 2) for k, x in w.items()})
    M["U_raw"], M["T"] = moved(M, gone, step); O_ = m.into(M, gone); os.makedirs(os.path.join(ME, "glb"), exist_ok=True); write(os.path.join(ME, "glb", "hands_rigged.glb"), O_, J, B); save_tex(os.path.join(ME, "tex_src", "hands"), im); print("N hands points %d -> %d, triangles %d -> %d" % (len(M["P"]), len(O_["P"]), len(M["T"]), len(O_["T"])))
