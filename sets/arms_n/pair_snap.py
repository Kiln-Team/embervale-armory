"""python arms_n/pair_snap.py: the Snap Decision without what hangs from it, at the size of the pair -> pairs_n/single/snaphatchet.glb (then fine/weapons_x/pair.py)"""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(S, "pairs_throw_trial"))
from make_fine import read, write  # noqa
P, N, U, T = read(os.path.join(S, "snap_n/glb/hatchet_rigged.glb")); C = np.concatenate([np.array(c["verts"]) for c in json.load(open(os.path.join(S, "snap_n/work/hatchet_chains.json")))])
Q = np.stack([P[:, 0], -P[:, 2], P[:, 1]], -1); d = min((cKDTree(C).query(q)[0] for q in (P, Q)), key=lambda d: np.median(np.sort(d)[:1000])); 
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
w = np.unique(np.round(P, 5), axis=0, return_inverse=True)[1].ravel(); e = w[T]; lab = connected_components(coo_matrix((np.ones(e.size), (e.ravel(), np.roll(e, 1, 1).ravel())), shape=(w.max() + 1,) * 2), directed=False)[1][w]
near = np.bincount(lab, d < 1.2e-3) / np.bincount(lab); print("parts", len(near), "charms", (near > .5).sum(), "doubtful", near[(near > .05) & (near < .9)].round(2)); far = np.array([np.percentile(d[lab == i], 90) for i in range(len(near))]); rad = np.array([np.hypot(P[lab == i, 0].mean(), P[lab == i, 2].mean()) for i in range(len(near))]); is_ = (far < .009) & (rad > .008); m = is_[lab]; f = m[T]; q = P[m]; print("charms box", q.min(0).round(3), q.max(0).round(3)); T = T[~f.any(1)]; i, t = np.unique(T, return_inverse=True); out = os.path.join(S, "pairs_n", "single"); os.makedirs(out, exist_ok=True); write(os.path.join(out, "snaphatchet.glb"), P[i] * .86, N[i], U[i], t.reshape(-1, 3)); print("left out", f.any(1).sum(), "kept", len(T))
