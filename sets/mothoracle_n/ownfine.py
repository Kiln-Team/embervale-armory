"""python ownfine.py <set> <piece> <mode>: fur2's list of islands made from the finished piece itself (where fine/mesh.py's own no longer fits): fine/<set>/work/<piece>_fine.npz with pelt = the triangles that go"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys, os, json, numpy as np; sys.path[:0] = [(gear_paths.WORK + "/py"), "."]
from glb import Glb; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from PIL import Image
S = (gear_paths.ROOT + "/sets/"); s, p, mode = sys.argv[1:4]
g = Glb(S + "%s_f/glb/%s_rigged.glb" % (s, p)); T = g.T; uv = g.a["TEXCOORD_0"].astype(float).copy(); uv[:, 1] = 1 - uv[:, 1]; size = Image.open(S + "%s_f/tex_src/%s/base_color.png" % (s, p)).size[0]
def comps(k): w = np.unique(k, axis=0, return_inverse=True)[1].ravel(); e = w[T]; n = w.max() + 1; return np.unique(connected_components(coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n)), directed=False)[1][e[:, 0]], return_inverse=True)[1]
isl = comps(np.round(uv * 1e5).astype(int)); part = comps(np.round(g.a["POSITION"] / 4e-5).astype(int)); P = g.a["POSITION"]; P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); c = P[T].mean(1)
if mode.startswith("like:"):            # like:<glb>:<fine folder>: the triangles that are fur in that earlier state
    _, gl, f = mode.split(":"); sys.path.insert(0, S + "kit3"); import places; b = Glb(S + gl); z = np.load(S + f + "/work/%s_fine.npz" % p); K = json.load(open(S + f + "/work/%s_kinds.json" % p)); PL = places.of(p); tc = z["old"].mean(1); far = np.stack([np.maximum(np.maximum(x0 - tc[:, 0], tc[:, 0] - x1), 0) + np.maximum(np.maximum(y0 - tc[:, 1], tc[:, 1] - y1), 0) for x0, y0, x1, y1 in PL.values()], 1); fur = np.array([K.get(k) == "pelt" for k in PL])[far.argmin(1)]
    bu = b.a["TEXCOORD_0"].astype(float).copy(); bu[:, 1] = 1 - bu[:, 1]; bv = fur.repeat(3)[cKDTree(z["new"].reshape(-1, 2)).query(bu)[1]]; bc = b.a["POSITION"][b.T].mean(1); d, i = cKDTree(bc).query(g.a["POSITION"][T].mean(1)); pelt = (d < 1e-4) & bv[b.T].all(1)[i]
elif mode.startswith("sizes:"):         # sizes:16,12: loose parts of so many triangles
    n = np.bincount(part)[part]; pelt = np.isin(n, [int(x) for x in mode[6:].split(",")])
isP = np.zeros(isl.max() + 1); n_ = np.bincount(isl); bad = np.bincount(isl, weights=pelt, minlength=len(n_)); mixed = (bad > 0) & (bad < n_); pelt = bad[isl] == n_[isl]; os.makedirs("fine/%s/work" % s, exist_ok=True)
new = uv[T]; f = S + "%s_f/work/%s_soft.npz" % (s, p)
if os.path.exists(f):                    # the cloth's places too
    Z = np.load(f)
    for i in range(int(Z["count"])): U = Z["U%d" % i].astype(float); a, b = U.shape[:2] if U.ndim == 3 else Z["P%d" % i].shape[:2]; U = U.reshape(-1, 2); n = np.arange(a * b).reshape(a, b); tr = np.concatenate([np.stack([n[:-1, :-1], n[:-1, 1:], n[1:, 1:]], -1).reshape(-1, 3), np.stack([n[:-1, :-1], n[1:, 1:], n[1:, :-1]], -1).reshape(-1, 3)]); new = np.concatenate([new, U[tr]]); isl = np.r_[isl, np.full(len(tr), isl.max() + 1)]; pelt = np.r_[pelt, np.zeros(len(tr), bool)]
k = "fine/%s/work/%s_" % (s, p); np.savez(k + "fine.npz", new=new, old=new, isl=isl, size=size, pelt=pelt, part=part); pelt = pelt[:len(T)]; json.dump({}, open(k + "kinds.json", "w")); print("OWN", s, p, "islands", len(n_), "mixed", mixed.sum(), "pelt triangles", pelt.sum(), "of", len(T), "parts", len(np.unique(part[pelt])))
