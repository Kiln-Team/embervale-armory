"""python fine/clearance.py [set ...] [--pair name head.glb chest.glb cloth.json|-] : how deep a head piece goes into its own chest and through its own resting cloak when the head turns. No Blender.
The head turns rigidly about its bone (points follow by their share of j017; only points with more than half of it are counted). Poses: yaw 0, +-30, +-60 (the worse side), pitch -25 (looks up), 25 (nods).
CHEST: made solid on a 5 mm grid: every part of its own closes where it is no more than 10 cm thick (tubes, spikes, plates), the body is what has chest to all four sides and above. mm = the way to the open air from the
deepest point, points = head points (one per 4 mm square) more than 6 mm in. The neck opening has no roof, so it is open; what lies nearer to the neck than the collar's own inside is left out too.
SPIKE: the other way round: small parts of the chest (spikes, scrolls, chimneys: no longer than 25 cm) that stand partly inside the head piece (not the rims that run round the neck: the head covers them), which is made solid in the same way; mm = the way out of it, points = chest points (one per 3 mm square).
CLOAK: a sheet; a part of the head that stands on both sides of it goes through: mm = the lesser of how far it stands out on the one side and on the other, over the upper back only (above 1.15 m). A part wholly outside is worn over it.
Without names: every set of sets_v1/armour.py with the switches of ../release/sw.env, in two processes; a table, worst first,--json <file>: all of it, with places."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, re, struct, sys, time
import numpy as np
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.dont_write_bytecode = True; sys.path.insert(0, (gear_paths.WORK + "/py"))
from scipy.interpolate import LinearNDInterpolator  # noqa
from scipy.ndimage import distance_transform_edt  # noqa
from scipy.sparse import coo_matrix  # noqa
from scipy.sparse.csgraph import connected_components  # noqa
V, LO, HI = .005, np.array([-.46, 1.34, -.46]), np.array([.46, 2.02, .46]); SH = np.round((HI - LO) / V).astype(int)
POSES = [("rest", 0, 0), ("yaw30", 30, 0), ("yaw60", 60, 0), ("up25", 0, -25), ("nod25", 0, 25)]


def load(f, step, seed=1):
    """points over the surface (one per step square), the head bone's share, the number of the loose part each belongs to; the head bone's place"""
    R = np.random.default_rng(seed); b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]

    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); w = np.dtype(t).itemsize * c; s = v.get("byteStride", w)
        return np.frombuffer(B, t, a["count"] * c, o).reshape(-1, c) if s == w else np.stack([np.frombuffer(B, t, c, o + k * s) for k in range(a["count"])])
    S, W, C, piv, first = [], [], [], None, 0
    for nd in J["nodes"]:
        if "mesh" not in nd or "skin" not in nd: continue
        sk = J["skins"][nd["skin"]]; nm = [J["nodes"][k]["name"].split("_")[0] for k in sk["joints"]]; is_h = np.array([x == "j017" for x in nm])
        if is_h.any(): piv = np.linalg.inv(acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)[int(np.argmax(is_h))])[:3, 3]
        for p in J["meshes"][nd["mesh"]]["primitives"]:
            a = p["attributes"]; P = acc(a["POSITION"]).astype(float); w = acc(a["WEIGHTS_0"]).astype(float); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); h = (w * is_h[acc(a["JOINTS_0"])]).sum(1); T = acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3)
            _, same = np.unique(P.round(4), axis=0, return_inverse=True); same = same.ravel(); Q = same[T]; k = same.max() + 1; lab = connected_components(coo_matrix((np.ones(2 * len(Q)), (np.r_[Q[:, 0], Q[:, 1]], np.r_[Q[:, 1], Q[:, 2]])), (k, k)), False)[1][same]
            E = P[T]; ar = np.linalg.norm(np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0]), axis=1) / 2; m = R.poisson(ar / step ** 2); i = np.repeat(np.arange(len(T)), m); u = R.random((len(i), 2)); fl = u.sum(1) > 1; u[fl] = 1 - u[fl]; bc = np.c_[1 - u.sum(1), u]
            S.append((E[i] * bc[..., None]).sum(1)); W.append((h[T][i] * bc).sum(1)); C.append(lab[T[i, 0]] + first); first += lab.max() + 1
    return np.concatenate(S), np.concatenate(W), np.concatenate(C), piv


def between(G, ax, most):
    """cells that have a filled cell on both sides along ax, no further apart than most cells"""
    n = G.shape[ax]; ix = np.arange(n).reshape([-1 if i == ax else 1 for i in range(3)]); lo = np.maximum.accumulate(np.where(G, ix, -9999), ax); hi = np.flip(np.minimum.accumulate(np.flip(np.where(G, ix, 9999), ax), ax), ax); return hi - lo <= most


def solid(P, C, LO=LO, SH=SH):
    """a piece's distance field in metres (0 = open air)"""
    I = np.floor((P - LO) / V).astype(int); ok = ((I >= 0) & (I < SH)).all(1); I, C = I[ok], C[ok]; F = np.zeros(SH, bool); F[tuple(I.T)] = True; al = F.copy()
    order = np.argsort(C, kind="stable"); I, C = I[order], C[order]; cut = np.r_[0, np.nonzero(np.diff(C))[0] + 1, len(C)]
    for a, b in zip(cut[:-1], cut[1:]):
        if b - a < 30: continue
        q = I[a:b]; l, u = q.min(0), q.max(0) + 1; g = np.zeros(u - l, bool); g[tuple((q - l).T)] = True
        g = sum(between(g, x, int(.10 / V)).astype(np.int8) for x in range(3)) >= 2; F[tuple(slice(*z) for z in zip(l, u))] |= g
    n = 9999; roof = np.flip(np.logical_or.accumulate(np.flip(al, 1), 1), 1); F |= between(al, 0, n) & between(al, 2, n) & roof; return distance_transform_edt(F) * V


def collar(P, c):
    """the collar's inside: for each height and direction the nearest the chest comes to the neck's axis"""
    q = P[(P[:, 1] > 1.40) & (P[:, 1] < 1.80)]; r, a = np.hypot(q[:, 0], q[:, 2] - c[2]), np.arctan2(q[:, 0], q[:, 2] - c[2]); m = r < .20; i, j = ((q[m, 1] - 1.40) / .02).astype(int), ((a[m] + np.pi) / (2 * np.pi) * 24).astype(int) % 24; T = np.full((20, 24), .0); L = np.full((20, 24), 9.); np.minimum.at(L, (i, j), r[m]); T[L < 9] = L[L < 9]
    return lambda G: np.hypot(G[:, 0], G[:, 2] - c[2]) < T[np.clip(((G[:, 1] - 1.40) / .02).astype(int), 0, 19), ((np.arctan2(G[:, 0], G[:, 2] - c[2]) + np.pi) / (2 * np.pi) * 24).astype(int) % 24] + .008


def turn(P, h, c, yaw, pitch):
    y, x = np.radians(yaw), np.radians(pitch); M = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]) @ np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]]); return P + ((P - c) @ M.T + c - P) * h[:, None]


def check(head, chest, cloth):
    P, h, C, c = load(head, .004); K, _, KC, _ = load(chest, .003); m = K[:, 1] > LO[1] - .01; K, KC = K[m], KC[m]; D = solid(K, KC); inside = collar(K, c); m = h > .5; P, h, C = P[m], h[m], C[m]; f = None
    if cloth:
        R = np.array([[-p["x"], p["y"], p["z"]] for p in json.load(open(cloth))["meshes"][0]["renderPositions"]]); f = LinearNDInterpolator(R[:, :2], R[:, 2])
    lo, hi = P.min(0) - .02, P.max(0) + .02; sh = np.ceil((hi - lo) / V).astype(int); DH = solid(P, C, lo, sh); n = KC.max() + 1; a, b = np.full((n, 3), 9.), np.full((n, 3), -9.); np.minimum.at(a, KC, K); np.maximum.at(b, KC, K); rd = np.hypot(K[:, 0], K[:, 2] - c[2]); an = ((np.arctan2(K[:, 0], K[:, 2] - c[2]) + np.pi) / (2 * np.pi) * 12).astype(int) % 12; near = rd < .15; seen = np.zeros((n, 12), bool); seen[KC[near], an[near]] = True; s = (((b - a).max(1) < .25) & (seen.sum(1) < 9))[KC]; KS, SC = K[s], KC[s]
    out = {}
    for name, yaw, pitch in POSES:
        best = None
        for s in ((1, -1) if yaw else (1,)):
            G = turn(P, h, c, s * yaw, pitch); I = np.floor((G - LO) / V).astype(int); ok = ((I >= 0) & (I < SH)).all(1); d = np.zeros(len(G)); d[ok] = D[tuple(I[ok].T)]; d[inside(G)] = 0; hit = d > .0065
            r = {"chest_mm": round(1000 * float(d[hit].max()), 0) if hit.any() else 0, "chest_n": int(hit.sum()), "at": G[hit].mean(0).round(2).tolist() if hit.any() else None, "cloak_mm": 0, "cloak_n": 0, "cloak_at": None, "spike_mm": 0, "spike_n": 0, "spike_at": None}
            M = turn(np.vstack([np.eye(3), np.zeros(3)]) + c, np.ones(4), c, s * yaw, pitch) - c; q = (KS - c) @ (M[:3] - M[3]).T + c; I = np.floor((q - lo) / V).astype(int); ok = ((I >= 0) & (I < sh)).all(1); d = np.zeros(len(q)); d[ok] = DH[tuple(I[ok].T)]; hit = d > .0065
            if hit.any(): part = np.bincount(SC, hit, minlength=n) / np.maximum(np.bincount(SC, minlength=n), 1); hit &= part[SC] < .97
            if hit.any(): r.update(spike_mm=round(1000 * float(d[hit].max()), 0), spike_n=int(hit.sum()), spike_at=KS[hit].mean(0).round(2).tolist())
            if f is not None:
                m = (G[:, 2] < 0) & (G[:, 1] > 1.15) & (G[:, 1] < 1.53); z = np.full(len(G), np.nan); z[m] = f(G[m, :2]); w = z - G[:, 2]; g = ~np.isnan(w)      # w > 0: outside, behind the cloak
                if g.any():
                    n = C.max() + 1; far, near = np.zeros(n), np.zeros(n); np.maximum.at(far, C[g], w[g]); np.maximum.at(near, C[g], -w[g]); th = np.minimum(far, near); bad = th > .005
                    if bad.any(): q = g & bad[C] & (w > .003); r.update(cloak_mm=round(1000 * float(th.max()), 0), cloak_n=int(q.sum()), cloak_at=G[q].mean(0).round(2).tolist() if q.any() else None)
            w_ = lambda r: (max(r["chest_mm"], r["cloak_mm"], r["spike_mm"]), r["chest_n"] + r["spike_n"]); best = r if best is None or w_(r) > w_(best) else best
        out[name] = best
    return out


def files():
    for a, b in re.findall(r"export (\w+)=(\S+)", open(os.path.join(H, "..", "release", "sw.env")).read()): os.environ.setdefault(a, b)
    cwd = os.getcwd(); sys.path.insert(0, os.path.join(H, "sets_v1")); os.chdir(os.path.join(H, "sets_v1")); import armour as A; os.chdir(cwd); at = lambda *p: os.path.normpath(os.path.join(H, "sets_v1", *p)); o = {}
    for s, v in A.SETS.items():
        def first(key, ways):
            for w in ways:
                g = at(v["dir"] + w, "glb", key + "_rigged.glb")
                if os.path.exists(g): return g
        own = ["_v2"] if s in A.V2 else []; k = v["head"]; cl = at(v["dir"], "cloak", "cloth.json")
        o[s] = (first(k, (["_m"] if s in A.HELM else []) + (["_f"] if A.fine(s, k) else []) + own + [""]), first("chest", (["_f"] if A.fine(s, "chest") else []) + own + (["_soft"] if s in A.SOFT else []) + [""]), cl if os.path.exists(cl) else None)
    return o


def one(t):
    try: return t[0], check(*t[1])
    except Exception as e: return t[0], {"error": repr(e)}


def show(res):
    top = lambda r: 0 if "error" in r else max(max(x["chest_mm"], x["cloak_mm"], x["spike_mm"]) for x in r.values()); print("mm/points: head in the chest, chest parts in the head, head through the cloak\n%-13s" % "set" + "".join("%-30s" % p[0] for p in POSES))
    for s, r in sorted(res.items(), key=lambda t: -top(t[1])): print("%-13s" % s + (r["error"] if "error" in r else "".join("%-30s" % " ".join("%-9s" % ("%d/%d" % (r[p[0]][k + "_mm"], r[p[0]][k + "_n"]) if r[p[0]][k + "_n"] else ".") for k in ("chest", "spike", "cloak")) for p in POSES)))


if __name__ == "__main__":
    t0 = time.time(); a = sys.argv[1:]; js = a.pop(a.index("--json") + 1) if "--json" in a else None; a = [x for x in a if x != "--json"]; jobs = {}
    while "--pair" in a: i = a.index("--pair"); n, x, y, z = a[i + 1:i + 5]; jobs[n] = (x, y, None if z == "-" else z); del a[i:i + 5]
    if a or not jobs: F = files(); jobs.update({s: F[s] for s in (a or F)})
    if len(jobs) > 2:
        from multiprocessing import Pool
        with Pool(2) as p: res = dict(p.imap_unordered(one, list(jobs.items())))
    else: res = dict(map(one, jobs.items()))
    show(res); print("%d sets, %.0f s" % (len(res), time.time() - t0)); js and json.dump({s: {"files": jobs[s], "poses": r} for s, r in res.items()}, open(js, "w"), indent=1)
