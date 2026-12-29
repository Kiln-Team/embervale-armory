"""armhole_side.py <chest.glb> <new.glb> <base_color.png> deep|flush [x0,y0,x1,y1,pixels a metre]: a piece of cloth in both armholes, for chests one looks into with the bow drawn (seen in the game 2026-12-29).
deep   the side of the wearer's body, 1 cm behind the plates, in the second material where there is one (Noon Lion: past the edge of the breastplate one looked through the empty chest at the floor)
flush  the robe goes on across its deep cut armhole, 7 mm inside its edge, in the robe's own cloth (Sporecap: a dark hole as long as a hand on each side)
The numbers: a rectangle of the picture (0..1) to take the cloth from, a hanging strip whose hem points to the right (Sporecap: .365,.855,.55,.985,890); without them the piece one sees most of.
The pieces go with the trunk alone. No new picture; no point that was there changes"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import os, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, "sets", "fine"), os.path.join(G, "release"), (gear_paths.WORK + "/py")]
import json, numpy as np, armsup as a, armhole_mend as am
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree


def two(q): return (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])


def outer(P, T, c, D, most):
    """the outermost hit of rays from the points c along D, nan where there is none"""
    A, E, F_ = P[T[:, 0]], P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; out = np.full(len(c), np.nan)
    for i, (o, d) in enumerate(zip(c, D)):
        h = np.cross(d, F_); k = (E * h).sum(1); ok = np.abs(k) > 1e-12; f = np.where(ok, 1 / np.where(ok, k, 1), 0); s = o - A; u = f * (s * h).sum(1); q = np.cross(s, E); v = f * (q @ d); t = f * (F_ * q).sum(1); t = t[ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .05) & (t < most)]
        if len(t): out[i] = t.max()
    return out


def side(P, T, W, s, first, flush, n=41, z0=1.10, z1=1.40):
    """first: triangles of the first material"""
    trunk = W[:, a.ac.ARMS].sum(1) < (.35 if flush else .02); use = trunk[T].all(1) & (first if flush else True); z = np.linspace(z0, z1, n); g = np.radians(np.linspace(-75, 75, n)); Z, A = np.meshgrid(z, g, indexing="ij"); D = np.stack([s * np.cos(A), np.sin(A), 0 * A], -1).reshape(-1, 3); c = np.stack([0 * Z, 0 * Z + .015, Z], -1).reshape(-1, 3); hit = outer(P, T[use], c, D, .26).reshape(n, n); hole = np.isnan(hit)
    if flush:
        hole = nd.binary_opening(hole, np.ones((3, 3))); r = np.where(np.isnan(hit), np.nanmean(hit), hit)
        for _ in range(3000): r = np.where(hole | np.isnan(hit), nd.uniform_filter(r, 3, mode="nearest"), r)
        r = nd.gaussian_filter(nd.minimum_filter(r - .007, 3, mode="nearest"), 1., mode="nearest"); keep = nd.binary_dilation(hole, iterations=3)
    else:
        w = np.interp(z, [1.13, 1.25, 1.36, 1.45], [.140, .158, .168, .150])[:, None]; b = np.interp(z, [1.13, 1.25, 1.36, 1.45], [.105, .118, .118, .095])[:, None]; body = ((np.abs(np.cos(A)) / w) ** 2.3 + (np.abs(np.sin(A)) / b) ** 2.3) ** (-1 / 2.3)
        r = np.where(hole, body, np.minimum(np.nan_to_num(hit, nan=9) - .010, body * 1.12)); r = nd.gaussian_filter(nd.minimum_filter(r, 3, mode="nearest"), 1.2, mode="nearest"); keep = np.ones((n, n), bool)
    X = c + D * r.reshape(-1, 1); i = np.arange(n * n).reshape(n, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); q = q[keep.ravel()[q].all(1)]; F = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); lab = am.parts(F); F = F[lab == np.bincount(lab).argmax()]; u, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); X = X[u]
    N = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    if ((X[F].mean(1) - (0, .015, 0)) * N * (1, 1, 0)).sum(1).mean() < 0: F = F[:, ::-1]; N = -N
    vn = np.zeros_like(X); [np.add.at(vn, F[:, k], N) for k in range(3)]; vn /= np.linalg.norm(vn, axis=1, keepdims=True); k = np.unique(T[use]); d, j = cKDTree(P[k]).query(X, 8); e = 1 / (d + .01); w8 = (W[k[j]] * (e / e.sum(1, keepdims=True))[..., None]).sum(1); w8[:, a.ac.ARMS] = 0; top = np.argsort(-w8, 1)[:, :4]; we = np.take_along_axis(w8, top, 1); return X, vn, F, top, we / we.sum(1, keepdims=True)


def main(fi, fo, png, how, rect=None):
    flush = how == "flush"; V, U, T, W = a.ac.worn(fi); im = np.asarray(Image.open(png).convert("RGB")).astype(float); S = im.shape[0] // 2; b = open(fi, "rb").read(); n = int.from_bytes(b[12:16], "little"); J = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:])
    nodes = [x for x in J["nodes"] if "mesh" in x and "skin" in x]; pr = [(p, x["skin"]) for x in nodes for p in J["meshes"][x["mesh"]]["primitives"]]; cnt = [J["accessors"][p["indices"]]["count"] // 3 for p, _ in pr]; which = np.repeat(np.arange(len(pr)), cnt); assert len(which) == len(T); mat = [p.get("material", 0) or 0 for p, _ in pr]; first = np.array([m == 0 for m in mat])[which]
    t = 0 if flush or len(pr) == 1 else max(range(len(pr)), key=lambda i: mat[i]); p, skin = pr[t]; T0 = T[which == t]
    if mat[t]: lum = np.ones((S, S)); lab = np.zeros(len(T0), int); ok = lab == 0      # the game's own cloth: its picture is not here, any place that is in use
    else:
        lum = nd.uniform_filter(im[: 2 * S, : 2 * S].reshape(S, 2, S, 2, 3).mean((1, 3)) @ (.2126, .7152, .0722), 3); lab = am.parts(np.unique(np.round(U * 4096), axis=0, return_inverse=True)[1].reshape(-1)[T0]); c = V[T0].mean(1); near = (c[:, 2] > 1.02) & (c[:, 2] < 1.40); see = np.zeros(len(T0))
        for d in ((1, .6, 0), (-1, .6, 0), (0, 1, 0), (1, -.6, 0), (-1, -.6, 0)): I = a.picture(V, T0, np.array((0, 0, 1.2)), a.unit(np.array(d, float)))[0]; see += np.bincount(I[I >= 0], minlength=len(T0))
        ok = lab == np.bincount(lab[near], see[near]).argmax()      # the piece of the picture that one sees most of on the flanks and the back
    q = U[T0][ok] * S; R, I = np.full((S, S), 1e9), np.full((S, S), -1); a.r.raster(np.concatenate([q, np.zeros((len(q), 3, 1))], -1).reshape(-1, 9), S, S, R, I, np.zeros((S, S)), np.zeros((S, S))); mask = I >= 0; dens = np.median(np.linalg.norm(q[:, 0] - q[:, 1], axis=1) / np.maximum(1e-9, np.linalg.norm(V[T0[ok][:, 0]] - V[T0[ok][:, 1]], axis=1))); sg = np.sign(np.median(two(q))); print("SIDE material %d, %d triangles, %.1f %% of the picture" % (mat[t], ok.sum(), 100 * mask.mean()))
    jn = [int(J["nodes"][q]["name"].split("_")[0][1:]) for q in J["skins"][skin]["joints"]]; of = {j: i for i, j in enumerate(jn)}; new = {k: [] for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")}; F = []; o = J["accessors"][p["attributes"]["POSITION"]]["count"]
    for s in (1, -1):
        X, N, f, top, we = side(V, T, W, s, first, flush); rc = rect and [float(x) for x in rect.split(",")]; y, _ = am.flat(X, f); mine = np.sign(np.median(two(y[f]))); r = None if rc else am.place(y, mask, lum, dens, sg * mine)
        if rc: t_ = np.arctan2(X[:, 1] - .015, s * X[:, 0]) * np.hypot(X[:, 0], X[:, 1] - .015).mean() * s; e_ = np.stack([-X[:, 2], t_], 1) * rc[4] / im.shape[0]; e_ -= (e_.max(0) + e_.min(0)) / 2; k_ = min(1, *((np.array(rc[2:4]) - rc[:2]) / np.ptp(e_, axis=0))); r = (((np.array(rc[2:4]) + rc[:2]) / 2 + e_ * k_) * S, k_)
        assert r, "no room in the picture"; print("SIDE %s: %d points, %.0f x %.0f cm, at %.0f %% of the cloth's own size" % ("left" if s > 0 else "right", len(X), *(100 * np.ptp(X, axis=0)[1:]), 100 * r[1]))
        ax = lambda x: np.stack([x[:, 0], x[:, 2], -x[:, 1]], 1); new["POSITION"].append(ax(X)); new["NORMAL"].append(ax(N)); new["TEXCOORD_0"].append(r[0] / S); new["JOINTS_0"].append(np.array([[of[int(j)] if w > 0 else 0 for j, w in zip(*x)] for x in zip(top, we)])); new["WEIGHTS_0"].append(we); F.append(f + o); o += len(X)
    def get(i): c = J["accessors"][i]; v = J["bufferViews"][c["bufferView"]]; assert "byteStride" not in v; return np.frombuffer(bytes(B), am.CT[c["componentType"]], c["count"] * am.WD[c["type"]], v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, am.WD[c["type"]])
    def put(i, x):
        c = J["accessors"][i]; B.extend(b"\0" * (-len(B) % 4)); d = x.astype(am.CT[c["componentType"]]).tobytes(); v = {k: q for k, q in J["bufferViews"][c["bufferView"]].items() if k == "target"}; v.update(buffer=0, byteOffset=len(B), byteLength=len(d)); B.extend(d); J["bufferViews"].append(v); c["bufferView"] = len(J["bufferViews"]) - 1; c.pop("byteOffset", None); c["count"] = len(x)
        if "min" in c: c["min"], c["max"] = x.min(0).tolist(), x.max(0).tolist()
    assert set(p["attributes"]) <= set(new), p["attributes"]
    for k, i in p["attributes"].items(): x = np.concatenate(new[k]); y = get(i); put(i, np.concatenate([y, (x if k != "WEIGHTS_0" or y.dtype == np.float32 else np.round(x * np.iinfo(y.dtype).max)).astype(y.dtype)]))
    if o > 65535: J["accessors"][p["indices"]]["componentType"] = 5125
    put(p["indices"], np.concatenate([get(p["indices"]).reshape(-1, 3), np.concatenate(F)]).reshape(-1, 1)); B.extend(b"\0" * (-len(B) % 4)); J["buffers"][0]["byteLength"] = len(B); t = json.dumps(J, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    open(fo, "wb").write(b"glTF" + (2).to_bytes(4, "little") + (28 + len(t) + len(B)).to_bytes(4, "little") + len(t).to_bytes(4, "little") + b"JSON" + t + len(B).to_bytes(4, "little") + b"BIN\0" + bytes(B)); print("SIDE", fo, o, "points in this part")


if __name__ == "__main__": main(*sys.argv[1:6])
