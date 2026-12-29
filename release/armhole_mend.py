"""armhole_mend.py <set> <rough set folder> <work folder> [part=n,...] [belly] [noshirt] [max=points]: puts the shirt cloth back that the finishing pass had left out as never seen (it is, with the arms up).
Takes sets/<set>_f/glb/chest_rigged.glb and the rough model it was made from; the shirt = the loose part of the rough model with the sleeves. Of its triangles that the finished chest lacks, those come back that one sees
in any of ../sets/fine/armsup.py's poses (belly: also from round the trunk; part: further loose parts of the rough model, only at the sides of the body), each with the rough model's point, normal and weights; at the seam the finished chest's own point and weights.
No new picture: the piece is laid flat and put on a bright stretch of the same cloth in the finished picture. noshirt: only the inner side, for a chest that is near its 63,000 points. What still looks away there gets an inner side (lining). -> <work folder>/<set>_f/glb/chest_rigged.glb; everything else there is copied. Nothing is written into sets/. FROM=<folder>: the finished chest is taken from <folder>/<set>_f, for a second try after the first has gone into sets/"""
import json, os, shutil, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, "sets", "fine"), os.path.join(G, "release")]
import numpy as np, armsup as a, armour
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
CT = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; WD = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def parts(w): n = w.max() + 1; return connected_components(coo_matrix((np.ones(2 * len(w)), (np.r_[w[:, 0], w[:, 1]], np.r_[w[:, 1], w[:, 2]])), (n, n)), directed=False)[1][w[:, 0]]
def areas(A): return np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / 2


def shirt(V, T, W):
    """the loose part(s) with the most cloth on the arms below the shoulder caps"""
    A = V[T]; m = A.mean(1); lab = parts(a.welded(V, T)); arm = (np.abs(m[:, 0]) > .30) & (m[:, 2] < 1.40) & (m[:, 2] > 1.05) & (W[T][:, :, a.ac.ARMS].sum(2).mean(1) > .5); n = np.bincount(lab, areas(A) * arm); return lab == n.argmax(), lab


def choose(VF, F, WF, V, L, W, belly):
    """which of the triangles L come back; also how often one is seen in front of cloth that lies right behind it (it would poke through)"""
    nF = len(F); P = np.r_[VF, V]; Q_ = np.r_[WF, W]; T = np.r_[F, L + len(VF)]; good = np.zeros(len(L), int); bad = np.zeros(len(L), int)
    for name, M in [*a.poses().items(), *((k, a.full(a.f.mats(k))) for k in ("stand", "run", "run2", "block", "crouch"))]:
        Q = a.f.bend(P, Q_, M)
        for k, (m, d) in enumerate(a.eyes(M, 8, belly)):
            I0, Z0, _ = a.picture(Q, F, m, d); I1, Z1, _ = a.picture(Q, T, m, d); n = len(I0); y, x = np.mgrid[:n, :n]; r = .19 if k < 48 else .30
            new = I1 >= nF; close = new & (I0 >= 0) & (Z0 - Z1 < .010); near = ((y - n / 2) ** 2 + (x - n / 2) ** 2) * (.46 / n) ** 2 + (50 - Z1) ** 2 < r * r
            if name not in ("stand", "run", "run2", "block", "crouch"): good += np.bincount(I1[new & near & ~close] - nF, minlength=len(L))
            bad += np.bincount(I1[close] - nF, minlength=len(L))
    return good, bad


def flat(X, T):
    """X points, T triangles of one piece -> places in metres, as true to the angles as can be, the right size on the whole"""
    n = len(X); e1 = X[T[:, 1]] - X[T[:, 0]]; e2 = X[T[:, 2]] - X[T[:, 0]]; l = np.linalg.norm(e1, axis=1) + 1e-12; u = e1 / l[:, None]; N = np.cross(e1, e2); A2 = np.linalg.norm(N, axis=1) + 1e-12; v = np.cross(N / A2[:, None], u); p = np.stack([np.zeros(len(T)) + 0j, l + 0j, (e2 * u).sum(1) + 1j * (e2 * v).sum(1)], 1); s = np.sqrt(A2)
    g = np.stack([p[:, 2] - p[:, 1], p[:, 0] - p[:, 2], p[:, 1] - p[:, 0]], 1) / s[:, None]; k = np.arange(len(T)); C = coo_matrix((g.ravel(), (np.repeat(k, 3), T.ravel())), (len(T), n)).tocsc(); c = X - X.mean(0); ax = np.linalg.svd(c, full_matrices=False)[2]; i, j = int((c @ ax[0]).argmin()), int((c @ ax[0]).argmax()); free = np.setdiff1d(np.arange(n), (i, j)); fix = np.zeros(n, complex); fix[j] = np.linalg.norm(X[i] - X[j])
    b = -(C @ fix); R = C[:, free]; H = (R.conj().T @ R).tocsc() + 1e-12 * coo_matrix((np.ones(len(free)), (np.arange(len(free)),) * 2)).tocsc(); fix[free] = spsolve(H, R.conj().T @ b); q = np.stack([fix.real, fix.imag], 1); w = q[T]; at = ((w[:, 1, 0] - w[:, 0, 0]) * (w[:, 2, 1] - w[:, 0, 1]) - (w[:, 1, 1] - w[:, 0, 1]) * (w[:, 2, 0] - w[:, 0, 0])) / 2
    return q * np.sqrt(A2.sum() / 2 / abs(at.sum())), (np.sign(at) == np.sign(at.sum())).mean()


def place(q, mask, lum, dens, turnsign):
    """where a flat piece (metres) lies on the picture: inside one island of the cloth, bright and even; smaller only if it must be"""
    lab, n = nd.label(mask); d = nd.distance_transform_edt(mask); want = np.median(lum[mask]); q = q - (q.max(0) + q.min(0)) / 2; q = q * (1, turnsign); s = q[np.random.default_rng(1).choice(len(q), min(400, len(q)), replace=False)]; h, w = mask.shape; best = None
    for k in .92 ** np.arange(22):
        for ang in np.arange(12) * np.pi / 6:
            R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]) * dens * k; p = s @ R.T; lo, hi = p.min(0), p.max(0)
            for y in np.arange(-lo[1] + 3, h - hi[1] - 3, 8):
                for x in np.arange(-lo[0] + 3, w - hi[0] - 3, 8):
                    i, j = (p[:, 1] + y).astype(int), (p[:, 0] + x).astype(int); z = d[i[::8], j[::8]]
                    if z.min() < 2: continue
                    if d[i, j].min() < 2 or np.ptp(lab[i, j]): continue
                    g = lum[i, j]; c = abs(np.median(g) - want) / want + 1.5 * max(0, 1 - np.percentile(g, 5) / want) + .5 * g.std() / want
                    if best is None or c < best[0]: best = (c, R, (x, y), k, ang)
        if best: break
    if not best: return None
    c, R, t, k, ang = best; return q @ R.T + t, k, c


def main(name, rough, out, only=None, belly=False, again=False, most=62500):
    t0 = time.time(); src = os.path.join(os.environ.get("FROM") or os.path.join(G, "sets"), name + "_f"); dst = os.path.join(out, name + "_f"); f = (dst if again else src) + "/glb/chest_rigged.glb"; g = os.path.join(G, "sets", rough, "glb", "chest_rigged.glb"); soft = os.path.exists(src + "/work/chest_soft.npz"); [os.makedirs(dst + x, exist_ok=True) for x in ("/glb", "/work")]
    for x in ("chest_soft.npz", "chest_chains.json", "chest_fine.npz"):
        if os.path.exists(src + "/work/" + x): shutil.copy(src + "/work/" + x, dst + "/work")
    if only == -1: shutil.copy(f, dst + "/glb/chest_rigged.glb"); return
    VF, UF, F, WF = a.ac.worn(f); V, U, T, W0 = armour.raw(g); W = a.ac.torso(V, W0); W0 = W0 if soft else W; mine, lab = shirt(V, T, W0)
    m_ = V[T].mean(1); area = mine & (m_[:, 2] > 1.08)
    if only is not None: mine = lab == only; area = mine & (np.abs(m_[:, 0]) > .12) & (np.abs(m_[:, 0]) < .34) & (np.abs(m_[:, 1] - .02) < .13) & (m_[:, 2] > 1.08) & (m_[:, 2] < 1.42)      # coat and corset: only their sides, never the back below the cloak, nor the shoulders, where it comes through
    lost = area & (cKDTree(VF[F].mean(1)).query(V[T].mean(1))[0] > 5e-4); L = T[lost]; good, bad = choose(VF, F, WF, V, L, W, belly); w = a.welded(V, L); least = 4; import shield_mend; have = shield_mend.points(f)
    while True:
        back = (good >= least) & (bad <= .5 * good + 1); seen = back.sum(); back = a.ring(back, w, 2) & (bad <= .5 * good + 1)
        if back.any(): lb = parts(w[back]); ar = areas(V[L[back]]); keep = np.bincount(lb, ar)[lb] > 4e-4; back[np.flatnonzero(back)[~keep]] = False
        if have + 1.1 * len(np.unique(w[back])) <= most - 600 or least > 4000: break
        least = int(least * 1.3) + 1      # near the limit: only what one sees most
    if least > 4: print("MEND   near the limit of %d points: only what is seen in %d pixels or more" % (most, least))
    print("MEND %s: %s of %s has %d triangles, %d left out, %d of them seen with the arms up, %d put back (%.0f cm2); poking through %.1f %% of their pictures" % (name, "shirt" if only is None else "part %d" % only, rough, mine.sum(), lost.sum(), seen, back.sum(), 1e4 * areas(V[L[back]]).sum(), 100 * bad[back].sum() / max(1, (good + bad)[back].sum())))
    if not back.any(): shutil.copy(f, dst + "/glb/chest_rigged.glb") if not again else 0; return
    # ---- the glb: the new points behind the first skinned part whose picture has the cloth
    b = open(f, "rb").read(); n = int.from_bytes(b[12:16], "little"); J = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); prims = [p for nd_ in J["nodes"] if "mesh" in nd_ and "skin" in nd_ for p in J["meshes"][nd_["mesh"]]["primitives"]]
    def get(i): c = J["accessors"][i]; v = J["bufferViews"][c["bufferView"]]; assert not v.get("byteStride") or v["byteStride"] == np.dtype(CT[c["componentType"]]).itemsize * WD[c["type"]]; return np.frombuffer(bytes(B), CT[c["componentType"]], c["count"] * WD[c["type"]], v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, WD[c["type"]])
    def put(i, x):
        c = J["accessors"][i]; B.extend(b"\0" * (-len(B) % 4)); d = x.astype(CT[c["componentType"]]).tobytes(); v = {k: q for k, q in J["bufferViews"][c["bufferView"]].items() if k == "target"}; v.update(buffer=0, byteOffset=len(B), byteLength=len(d)); B.extend(d); J["bufferViews"].append(v); c["bufferView"] = len(J["bufferViews"]) - 1; c.pop("byteOffset", None); c["count"] = len(x)
        if "min" in c: c["min"], c["max"] = x.min(0).tolist(), x.max(0).tolist()
    # which material the cloth has: that of the finished triangles nearest to the shirt's kept ones
    kept = V[T[mine & ~lost]].mean(1); own = [np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)[get(p["indices"]).reshape(-1, 3).astype(int)].mean(1) for p in prims for q in [get(p["attributes"]["POSITION"]).astype(float)]]; near = [cKDTree(c).query(kept)[0] < 5e-4 for c in own]; pi = int(np.argmax([x.sum() for x in near])); p = prims[pi]; at = p["attributes"]; O = {k: get(i) for k, i in at.items()}; I = get(p["indices"]).reshape(-1, 3).astype(np.int64); second = pi > 0 and len({q.get("material") for q in prims}) > 1
    # ---- the picture
    tri, inv = np.unique(L[back], return_inverse=True); inv = inv.reshape(-1, 3); X = V[tri]; Uv = U[tri].copy(); wx = np.unique(np.round(X, 4), axis=0, return_inverse=True)[1].reshape(-1); lp = parts(wx[inv]) if len(inv) else []
    if not second:
        tex = os.path.join(G, "sets", name + "_f") + "/tex_src/chest/base_color.png"; im = np.asarray(Image.open(tex).convert("RGB")).astype(float); S = im.shape[0]; half = im[: S // 2 * 2, : S // 2 * 2].reshape(S // 2, 2, S // 2, 2, 3).mean((1, 3)); lum = nd.uniform_filter(half @ (.2126, .7152, .0722), 3)
        ok = cKDTree(kept).query(own[pi])[0] < 5e-4; tk = I[ok]; uv = O["TEXCOORD_0"].astype(float); mask = np.zeros((S // 2, S // 2), bool); q = uv[tk] * (S // 2); r_ = np.full(mask.shape, 1e9); id_ = np.full(mask.shape, -1); a.r.raster(np.concatenate([q, np.zeros((len(q), 3, 1))], -1).reshape(-1, 9), S // 2, S // 2, r_, id_, np.zeros(mask.shape), np.zeros(mask.shape)); mask = nd.binary_closing(np.pad(id_ >= 0, 4), iterations=1)[4:-4, 4:-4]
        e = np.linalg.norm(O["POSITION"][tk[:, 0]] - O["POSITION"][tk[:, 1]], axis=1).astype(float); dens = np.median(np.linalg.norm(q[:, 0] - q[:, 1], axis=1) / np.maximum(e, 1e-6)); sg = np.sign(np.median((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])))
        for c in sorted(np.unique(lp), key=lambda c: -(lp == c).sum()):
            t = wx[inv[lp == c]]; u, ti = np.unique(t, return_inverse=True); ti = ti.reshape(-1, 3); first = np.array([np.flatnonzero(wx == k)[0] for k in u]); y, same = flat(X[first], ti); z = y[ti]; mine_ = np.sign(np.median((z[:, 1, 0] - z[:, 0, 0]) * (z[:, 2, 1] - z[:, 0, 1]) - (z[:, 1, 1] - z[:, 0, 1]) * (z[:, 2, 0] - z[:, 0, 0]))); r = place(y, mask, lum, dens, sg * mine_)
            if r is None: print("MEND no room in the picture for a piece of %d triangles" % len(ti)); raise SystemExit(1)
            back_ = {k: r[0][i] / (S // 2) for i, k in enumerate(u)}
            for i in np.unique(inv[lp == c]): Uv[i] = back_[wx[i]]
            if len(ti) > 60: print("MEND   piece of %d triangles, %.0f x %.0f cm, %.0f %% lie the same way round, at %.0f %% of the cloth's own size, at %s" % (len(ti), *(100 * np.ptp(y, axis=0)), 100 * same, 100 * r[1], (r[0].mean(0) / (S // 2)).round(2)))
    # ---- points: Blender's axes back to the file's; at the seam the finished chest's own place, normal, weights
    Pn = np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1); bb = open(g, "rb").read(); m_ = int.from_bytes(bb[12:16], "little"); JS = json.loads(bb[20:20 + m_]); BS = bb[28 + m_:]
    def gs(i): c = JS["accessors"][i]; v = JS["bufferViews"][c["bufferView"]]; return np.frombuffer(BS, CT[c["componentType"]], c["count"] * WD[c["type"]], v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, WD[c["type"]])
    ps = [q for m in JS["meshes"] for q in m["primitives"] if "JOINTS_0" in q["attributes"]]; NS = np.concatenate([gs(q["attributes"]["NORMAL"]) for q in ps]); assert len(NS) == len(V); jn = [int(J["nodes"][q]["name"].split("_")[0][1:]) for q in J["skins"][next(nd_["skin"] for nd_ in J["nodes"] if "skin" in nd_)]["joints"]]; of = {j: i for i, j in enumerate(jn)}
    top = np.argsort(-W0[tri], axis=1)[:, :4]; we = np.take_along_axis(W0[tri], top, 1); we /= we.sum(1, keepdims=True); ji = np.array([[of.get(int(j), 0) if q > 0 else 0 for j, q in zip(*r)] for r in zip(top, we)]); lack = {int(j) for r, q in zip(top, we) for j, x in zip(r, q) if x > 0 and int(j) not in of}; assert not lack, ("joints the finished chest does not have", lack)
    new = {"POSITION": Pn, "NORMAL": NS[tri].copy(), "TEXCOORD_0": Uv, "JOINTS_0": ji, "WEIGHTS_0": we}; d, i = cKDTree(O["POSITION"]).query(Pn); seam = d < 2e-5; print("MEND   %d points, %d on the seam" % (len(Pn), seam.sum()))
    one = np.unique(np.round(np.concatenate([Pn * 1e4, NS[tri] * 2, Uv * 4096], 1)), axis=0, return_index=True, return_inverse=True); new = {k: v[one[1]] for k, v in new.items()}; seam, i, Pn = seam[one[1]], i[one[1]], Pn[one[1]]; inv = one[2].reshape(-1)[inv]      # the old picture's seams are gone: one point there again
    for k in ("POSITION", "JOINTS_0", "WEIGHTS_0"):
        v = O[k][i[seam]].astype(float)
        if k == "WEIGHTS_0" and O[k].dtype != np.float32: v /= np.iinfo(O[k].dtype).max
        new[k][seam] = v
    assert set(at) <= set(new) | {"TANGENT", "COLOR_0"}, set(at); O2 = {}
    for k in at:
        x = new.get(k); 
        if x is None: x = O[k][i]
        elif k == "WEIGHTS_0" and O[k].dtype != np.float32: x = np.round(x * np.iinfo(O[k].dtype).max)
        O2[k] = np.concatenate([O[k], x.astype(O[k].dtype)])
    nv = len(O2["POSITION"]); I2 = np.concatenate([I, inv + len(O["POSITION"])])
    if J["accessors"][p["indices"]]["componentType"] == 5123 and nv > 65535: J["accessors"][p["indices"]]["componentType"] = 5125
    for k, i in at.items(): put(i, O2[k])
    put(p["indices"], I2.reshape(-1, 1)); B.extend(b"\0" * (-len(B) % 4)); J["buffers"][0]["byteLength"] = len(B); t = json.dumps(J, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    open(dst + "/glb/chest_rigged.glb", "wb").write(b"glTF" + (2).to_bytes(4, "little") + (28 + len(t) + len(B)).to_bytes(4, "little") + len(t).to_bytes(4, "little") + b"JSON" + t + len(B).to_bytes(4, "little") + b"BIN\0" + bytes(B)); print("MEND   %d triangles before, %d now, %d points in this part  %.0f s" % (len(F), len(F) + len(inv), nv, time.time() - t0), flush=True)


def lining(f, belly=False, most=62500):
    """what still looks away from the eye near the armpits (single-sided plates, leaves, a coat's far side) gets an inner side: the same triangles turned round, with the same picture"""
    t0 = time.time(); V, _, F, W = a.ac.worn(f); small = (2.5, 5, 9, 15, 25); hit = np.zeros((len(small), len(F)), int); z = V[F].mean(1)[:, 2]
    for M in a.poses().values():
        Q = a.f.bend(V, W, M)
        for k, (m, d) in enumerate(a.eyes(M, 10, belly)):
            I, Z, away = a.picture(Q, F, m, d, back=True); n = len(I); y, x = np.mgrid[:n, :n]; r = .15 if k < 60 else .30; q = (I >= 0) & away[I] & (((y - n / 2) ** 2 + (x - n / 2) ** 2) * (.46 / n) ** 2 + (50 - Z) ** 2 < r * r); q = nd.binary_opening(q, np.ones((3, 3))); L, c = nd.label(q); size = np.bincount(L.ravel()) * (.46 / n) ** 2 * 1e4; size[0] = 0; hit += [np.bincount(I[size[L] > c], minlength=len(F)) for c in small]      # single hairs and edges are no holes
    import shield_mend; have = shield_mend.points(f); least = 12; way = 0
    while have + len(np.unique(F[(hit[way] >= least) & (z > 1.08)])) > most:
        if way < len(small) - 1: way += 1      # near the limit: only the larger holes
        else: least += 5
    turn = (hit[way] >= least) & (z > 1.08); nv = shield_mend.turned(f, f, turn)
    print("MEND   inner side for %d triangles, holes over %.1f cm2, seen in %d pixels or more (%.0f cm2), %d now, %d points  %.0f s" % (turn.sum(), small[way], least, 1e4 * areas(V[F[turn]]).sum(), len(F) + turn.sum(), nv, time.time() - t0), flush=True)


if __name__ == "__main__":
    name, rough, out = sys.argv[1:4]; x = sys.argv[4:]; belly = "belly" in x; most = max([int(q[4:]) for q in x if q.startswith("max=")] or [62500]); main(name, rough, out, -1 if "noshirt" in x else None, belly, False, most)
    for q in x:
        if q.startswith("part="): [main(name, rough, out, int(i), belly, True, most) for i in q[5:].split(",")]
    lining(os.path.join(out, name + "_f", "glb", "chest_rigged.glb"), belly, most)
