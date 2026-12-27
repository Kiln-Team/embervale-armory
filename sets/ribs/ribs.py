"""python ribs.py <set> [try]: <set>_f's chest with a coat side that stays on the body and an armpit that folds softly, and sleeve parts that no longer hang on the body -> <set>_r_f/glb/chest_rigged.glb (weights only, written into the
file's own bytes), soft/ (kit3/softchest.py), with a measure before and after. The arm's share is spread like heat over the coat between the body (0) and the sleeve (1): loose parts take what the cloth under them has."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
from rib import *; import shutil, subprocess
from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import spsolve; from scipy.sparse.csgraph import connected_components
def solve(c, D_=None, own=False):
    G = c.D.copy() if own else torso(c); arms = np.array([j in {"j%03d" % k for k in ARMS_} for j in c.joints]); P = c.P; a = G[:, arms].sum(1); D = G.copy()
    K = np.unique(np.round(P / 1e-4).astype(int), axis=0, return_inverse=True)[1].ravel(); n = K.max() + 1; first = np.zeros(n, int); first[K[::-1]] = np.arange(len(K))[::-1]; X = P[first]; T = K[c.T]; E = np.unique(np.sort(np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]], 1), axis=0); E = E[E[:, 0] != E[:, 1]]; nc, l = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False); sz = np.bincount(l)
    # 1. whole parts on the sleeve that hang on the body: the sleeve's weights under them, one set a part
    zone = (np.abs(P[:, 0]) > .29) & (P[:, 1] > 1.02) & (P[:, 1] < 1.38); body = 1 - c.D[:, arms].sum(1); lp = l[K]; cnt = np.bincount(lp); hit = np.bincount(lp[zone & (body > .3)], minlength=nc); swing = np.zeros(len(P), bool)
    if D_ and os.path.exists(D_ + '/work/chest_chains.json'):
        V = [v for k in json.load(open(D_ + '/work/chest_chains.json')) for v in k['verts']]
        if V: V = np.array(V); swing = cKDTree(np.c_[V[:, 0], V[:, 2], -V[:, 1]]).query(P)[0] < 2e-4
    ok = np.flatnonzero(zone & (body < .02) & (cnt[lp] > 200)); lost = []; on = np.zeros(len(P), bool)
    if len(ok):
        tr = cKDTree(P[ok])
        for k in np.flatnonzero((hit == cnt) & (hit > 0)):
            v = np.flatnonzero(lp == k); d, i = tr.query(P[v], k=4)
            if np.median(d[:, 0]) > (.09 if len(v) < 60 else .04) or swing[v].any(): continue                    # a wing or a scroll beside the sleeve, not on it
            D[v] = c.D[ok[np.unique(i)]].mean(0); on[v] = True; lost.append(len(v))
    # 2. the armpit
    main = np.argmax(sz); sh, el = np.array([.18, 1.44]), np.array([.35, 1.23]); ax = (el - sh) / np.linalg.norm(el - sh); xa = np.c_[np.abs(X[:, 0]), X[:, 1]]; t = (xa - sh) @ ax; A = a[first]
    free = (xa[:, 0] > .15) & (xa[:, 1] > LOW) & (xa[:, 1] < UP) & (t < REACH) & (l == main); L = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); w = 1 / np.maximum(L, .002)
    e = (l[E[:, 0]] == main); W = coo_matrix((np.r_[w[e], w[e]], (np.r_[E[e, 0], E[e, 1]], np.r_[E[e, 1], E[e, 0]])), (n, n)).tocsr(); f, h = np.flatnonzero(free), np.flatnonzero(~free & (l == main)); H = diags(np.asarray(W[f].sum(1)).ravel()) - W[f][:, f]; u = A.copy(); u[f] = np.clip(spsolve(H.tocsc() + 1e-9 * diags(np.ones(len(f))), W[f][:, h] @ A[h]), 0, 1)
    tr = cKDTree(X[f]); near = np.flatnonzero((l != main) & (xa[:, 0] > .15) & (xa[:, 1] > LOW) & (xa[:, 1] < UP) & (t < REACH)); d, i = tr.query(X[near], k=6); ch = u[f] - A[f]; q = 1 / (d + .003) ** 2; q /= q.sum(1, keepdims=True); fade = np.clip(1.6 - d[:, 0] / .03, 0, 1); add = (ch[i] * q).sum(1) * fade
    # small loose parts (rivets, locks, thorns) move as one; larger ones point by point
    for k in np.unique(l[near]):
        m = l[near] == k
        if sz[k] < 80: add[m] = add[m].mean()
    u[near] = np.clip(A[near] + add, 0, 1); new = u[K]; sel = (np.abs(new - a) > .004) & ~on & ~swing; Ar = np.where(arms, G, 0); Br = np.where(arms, 0, G)
    # what kinds of arm and body joints: smooth too, from the points round about
    good = np.flatnonzero(Ar.sum(1) > .3); ga = np.flatnonzero(Br.sum(1) > .3); s = np.flatnonzero(sel)
    for src, M in ((good, Ar), (ga, Br)):
        d, i = cKDTree(P[src]).query(P[s], k=24); q = np.exp(-(d / .02) ** 2) + 1e-6; R = np.einsum("nk,nkj->nj", q, M[src][i] / M[src][i].sum(2, keepdims=True)); same = np.sign(P[src][i][:, :, 0]) == np.sign(P[s][:, :1]); R /= R.sum(1, keepdims=True); M[s] = R
    D[s] = Ar[s] * new[s, None] + Br[s] * (1 - new[s, None])
    # evened out along each part's own mesh; what did not change stays as it is
    z = np.zeros(n, bool); z[K[s]] = True; Dn = D[first]; z &= sz[l] >= 80; Wn = coo_matrix((np.r_[w, w], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr()[z]; Wn = diags(1 / np.maximum(np.asarray(Wn.sum(1)).ravel(), 1e-9)) @ Wn
    for _ in range(EVEN): Dn[z] = .4 * Dn[z] + .6 * (Wn @ Dn)
    top = np.sort(Dn, 1)[:, -4:-3]; Dn = np.where(Dn >= top, Dn, 0); Dn /= Dn.sum(1, keepdims=True); m = np.zeros(len(P), bool); m[s] = True; m &= z[K]; D[m] = Dn[K[m]]
    # what still tears: neighbours that follow very different bones, evened with three rings round them
    Dn = D[first].copy(); box = (xa[:, 0] > .12) & (xa[:, 0] < .34) & (X[:, 1] > 1.10) & (X[:, 1] < 1.42); sw = np.zeros(n, bool); sw[K[swing | on]] = True; box &= ~sw
    AD = coo_matrix((np.r_[w, w], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); jump = np.abs(Dn[E[:, 0]] - Dn[E[:, 1]]).sum(1) * .5; bad = (jump > .30) & (jump / np.maximum(L, .004) > 12) & box[E].all(1); z = np.zeros(n, bool); z[E[bad].ravel()] = True
    for _ in range(3): z = (z | (AD @ z.astype(float) > 0)) & box
    if z.any():
        Wz = AD[z]; Wz = diags(1 / np.maximum(np.asarray(Wz.sum(1)).ravel(), 1e-9)) @ Wz
        for _ in range(25): Dn[z] = .4 * Dn[z] + .6 * (Wz @ Dn)
        top = np.sort(Dn, 1)[:, -4:-3]; Dn = np.where(Dn >= top, Dn, 0); Dn /= Dn.sum(1, keepdims=True); m = z[K]; D[m] = Dn[K[m]]; sel = sel | m
    # a small loose part (feather, leaf, buckle) moves as one piece, with its end that is nearest to the body
    aD = D[:, arms].sum(1); od = np.argsort(lp, kind="stable"); cut_ = np.r_[0, np.cumsum(cnt)]
    for k in np.flatnonzero((cnt < 220) & (cnt > 2)):
        v = od[cut_[k]:cut_[k + 1]]; Q = P[v]
        if np.ptp(aD[v]) < .25 or swing[v].any() or on[v].any() or np.ptp(Q, 0).max() > .16 or not ((np.abs(Q[:, 0]) > .10) & (np.abs(Q[:, 0]) < .34) & (Q[:, 1] > 1.10) & (Q[:, 1] < 1.45)).all(): continue
        r = D[v[np.argsort(aD[v])[:max(2, len(v) // 5)]]].mean(0); r = np.where(r >= np.sort(r)[-4], r, 0)
        if r[arms].sum() > .15 * r.sum(): continue                                                             # hangs between body and sleeve: it may bend
        D[v] = r / r.sum(); sel[v] = True
    return D, sel | on | (np.abs(G - c.D).max(1) > .004), lost
KEEP = ("noon_lion", "regent")                                               # an open armhole with its own shirt: or coral in loose pieces: better as they are
EVEN = int(os.environ.get("EVEN", 20)); UP = float(os.environ.get("UP", 1.38)); LOW = float(os.environ.get("LOW", 1.20)); REACH = float(os.environ.get("REACH", .21))
def folder(s):
    """<set>_r_f beside the sets, on drive E"""
    e, d = (gear_paths.WORK + "/fine/%s_r_f") % s, S + s + "_r_f"; os.makedirs(e, exist_ok=True)
    if not os.path.exists(d): import _winapi; _winapi.CreateJunction(os.path.normpath(e), os.path.normpath(d))
    return d
def cloak(s, c, D, E):
    """mm the coat reaches through the set's resting cloak (below 0: the room left), deepest and number of points, before and after: arms hanging and raised"""
    f = S + s + "/cloak/cloth.json"
    if not os.path.exists(f): return None
    from scipy.interpolate import LinearNDInterpolator
    q = json.load(open(f))["meshes"][0]["simulationPositions"]; q = np.array([[p[k] for k in "xyz"] for p in q]); q[:, 0] *= -1; I = LinearNDInterpolator(q[:, :2], q[:, 2]); out = []
    for r in ("rest", "down", "fwd90", "side90"):
        for M in (D, E): Q = c.pose(M, POSES.get(r, [])); d = I(Q[:, 0], Q[:, 1]) - Q[:, 2]; d = np.nan_to_num(d, nan=-1); d = d[Q[:, 2] < 0]; out.append((round(float(d.max()) * 1e3), int((d > 0).sum())))
    return out
if __name__ == "__main__":
    s = sys.argv[1]; src = S + s + "_f"; out = folder(s); soft = os.path.exists(src + "/work/chest_soft.npz"); c = Chest(src + "/glb/chest_rigged.glb"); D, on, lost = solve(c, src)
    if not any(v[0] for v in measure(c, c.D)[0].values()):           # its own weights hold the side already: start from them where that folds softer
        X = solve(c, src, True); score = lambda M: sum(v[1] for v in measure(c, M)[0].values()); D, on, lost = X if score(X[0]) < score(D) else (D, on, lost)
    if s in KEEP: D = torso(c) if soft else c.D.copy(); on = np.abs(D - c.D).max(1) > .004
    if not soft and sum(v[1] for v in measure(c, D)[0].values()) >= sum(v[1] for v in measure(c, c.D)[0].values()): D, on = c.D.copy(), on & False
    os.makedirs(out + "/glb", exist_ok=True); c.write(out + "/glb/chest_rigged.glb", D, on); b = Chest(out + "/glb/chest_rigged.glb")
    G = torso(c) if soft else c.D; assert len(c.b) == len(b.b) and (b.P == c.P).all() and (b.N == c.N).all() and (b.UV == c.UV).all() and (b.T == c.T).all() and b.joints == c.joints and np.abs(b.W.sum(1) - 1).max() < 1e-5
    A, n = measure(c, G); B, _ = measure(c, b.D); R, _ = measure(c, c.D); r = {"set": s, "cloth": soft, "changed": int(on.sum()), "points": len(c.P), "lost": lost, "glb": R, "game": A, "new": B, "cloak": cloak(s, c, G, b.D)}
    if soft:
        os.makedirs(out + "/work", exist_ok=True); [shutil.copy(src + "/work/" + k, out + "/work/" + k) for k in ("chest_soft.npz", "chest_chains.json")]; p = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "soft_r.py"), s], capture_output=True, text=True); open(out + "/work/softchest.log", "w").write(p.stdout + p.stderr); assert p.returncode == 0, p.stderr[-600:]
    json.dump(r, open(out + "/ribs.json", "w")); f = lambda r: " ".join("%d/%.1f" % (v[1], v[2]) for v in r.values()); print("%-13s holes glb %s game %s new %s | stretched/worst game %s -> new %s | cloak mm/points before,after rest+down+fwd90+side90 %s | lost %s" % (s, [v[0] for v in R.values()], [v[0] for v in A.values()], [v[0] for v in B.values()], f(A), f(B), " ".join("%d/%d>%d/%d" % (*a, *b) for a, b in zip(r["cloak"][::2], r["cloak"][1::2])) if r["cloak"] else None, lost), flush=True)
