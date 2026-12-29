"""clasp.py <chest.glb> <new.glb>: the moth on the belly laid against the body. Its wings stood 3 to 6 cm off; from the side one saw their backs, which are painted like the fronts but face the body's shadow, black in the game with the eyes glowing in it.
Every point moves straight back, wings bend round the body, 5 mm of air stay; the wings take the weights of the body behind them. Picture, triangles and all other points stay"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(G, "sets", "fine"), os.path.join(G, "release"), (gear_paths.WORK + "/py")]
import json, numpy as np, armsup as a, armhole_mend as am
from scipy import ndimage as nd
from scipy.spatial import cKDTree
fi, fo = sys.argv[1:3]; V, U, T, W = a.ac.worn(fi); lab = am.parts(a.welded(V, T)); lo = np.full((lab.max() + 1, 3), 9.); hi = -lo; [np.minimum.at(lo, lab, V[T[:, k]]) for k in range(3)]; [np.maximum.at(hi, lab, V[T[:, k]]) for k in range(3)]
ar = np.bincount(lab, am.areas(V[T])) * 1e4; n = np.bincount(lab)
mine = (lo[:, 2] > 1.13) & (hi[:, 2] < 1.396) & (np.abs(lo[:, 0]) < .22) & (np.abs(hi[:, 0]) < .22) & (lo[:, 1] < -.18) & (n >= 90); print("CLASP", mine.sum(), "parts, %.0f cm2" % ar[mine].sum()); assert mine.sum() == 20, np.flatnonzero(mine)
clasp = mine[lab]; pts = np.unique(T[clasp]); s = .005; X = np.arange(-.23, .2301, s); Z = np.arange(1.12, 1.4101, s)
def front(F, far):      # the foremost (or hindmost) y over the grid
    d = np.array((0., -1, 0)); I, D, _ = a.picture(V, F, np.array((0, 0, 1.265)), d if not far else -d, n=600, tall=.5, back=True); y, x = np.mgrid[:600, :600]; ys = 50 - D; ys = -ys if not far else ys; xs = (x - 300) / 1200 * (1 if not far else -1); zs = 1.265 - (y - 300) / 1200
    ok = I >= 0; i, j = np.round((zs[ok] - Z[0]) / s).astype(int), np.round((xs[ok] - X[0]) / s).astype(int); m = (i >= 0) & (i < len(Z)) & (j >= 0) & (j < len(X)); o = np.full((len(Z), len(X)), -9. if far else 9.); (np.maximum if far else np.minimum).at(o, (i[m], j[m]), ys[ok][m]); return o
body, back = front(T[~clasp], False), front(T[clasp], True); ok = (body < 5) & (back > -5); gap = np.where(ok, body - back, np.nan); print("CLASP air behind it now: middle %.0f mm, most %.0f mm" % (1000 * np.nanmedian(gap), 1000 * np.nanmax(gap)))
i = nd.distance_transform_edt(~ok, return_indices=True)[1]; g = np.clip((body - back)[tuple(i)] - .005, -.004, .08); g = nd.gaussian_filter(nd.minimum_filter(g, 5), 2.2)
P = V.copy(); mid = np.flatnonzero(mine & (np.abs(lo[:, 0] + hi[:, 0]) / 2 < .05)); core = np.unique(T[np.isin(lab, mid)]); at = lambda q: nd.map_coordinates(g, [(q[:, 2] - Z[0]) / s, (q[:, 0] - X[0]) / s], order=1, mode="nearest")
P[pts, 1] += at(V[pts]); P[core, 1] = V[core, 1] + np.percentile(at(V[core]), 20); print("CLASP moved back: middle %.0f mm, most %.0f mm; the body of the moth %.0f mm" % (1000 * np.median(P[pts, 1] - V[pts, 1]), 1000 * (P[pts, 1] - V[pts, 1]).max(), 1000 * (P[core, 1] - V[core, 1]).max()))
big = np.unique(T[~clasp & (ar[lab] > 200)]); d, j = cKDTree(V[big]).query(P[pts], 12); e = 1 / (d + .02); w = (W[big[j]] * (e / e.sum(1, keepdims=True))[..., None]).sum(1); w[:, a.ac.ARMS] = 0; c = np.isin(pts, core); w[c] = w[c].mean(0)      # the moth's body moves as one
top = np.argsort(-w, 1)[:, :4]; we = np.take_along_axis(w, top, 1); we /= we.sum(1, keepdims=True)
N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N0 = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); vn, v0 = np.zeros_like(V), np.zeros_like(V); [(np.add.at(vn, T[:, k], N), np.add.at(v0, T[:, k], N0)) for k in range(3)]; unit = lambda x: x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-12); vn, v0 = unit(vn), unit(v0)
b = open(fi, "rb").read(); n = int.from_bytes(b[12:16], "little"); J = json.loads(b[20:20 + n]); B = bytearray(b); k0 = 0
node = next(x for x in J["nodes"] if "skin" in x); jn = [int(J["nodes"][q]["name"].split("_")[0][1:]) for q in J["skins"][node["skin"]]["joints"]]; of = {j: i for i, j in enumerate(jn)}; pr = J["meshes"][node["mesh"]]["primitives"]; assert len(pr) == 1; at_ = pr[0]["attributes"]
def arr(i): c = J["accessors"][i]; v = J["bufferViews"][c["bufferView"]]; assert "byteStride" not in v; return np.frombuffer(B, am.CT[c["componentType"]], c["count"] * am.WD[c["type"]], 28 + n + v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, am.WD[c["type"]])
p, nr, jo, wt = (arr(at_[k]) for k in ("POSITION", "NORMAL", "JOINTS_0", "WEIGHTS_0")); assert len(p) == len(V) and np.abs(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1) - V).max() < 1e-4
turn = unit(np.stack([nr[:, 0], -nr[:, 2], nr[:, 1]], 1)[pts] + vn[pts] - v0[pts]); p[pts, 2] = -P[pts, 1]; nr[pts] = np.stack([turn[:, 0], turn[:, 2], -turn[:, 1]], 1); jo[pts] = [[of[int(j)] if x > 0 else 0 for j, x in zip(*q)] for q in zip(top, we)]; wt[pts] = we if wt.dtype == np.float32 else np.round(we * np.iinfo(wt.dtype).max)
c = J["accessors"][at_["POSITION"]]; q = p.copy(); print("CLASP box", c.get("min"), "->", q.min(0).tolist())
open(fo, "wb").write(bytes(B))
