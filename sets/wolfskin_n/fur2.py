"""python fur2.py <set> <piece> <fine folder with work/<piece>_fine.npz> <roots.npz> <out folder> [options as json]: the finished piece <set>_f with its paper leaves of fur taken off and locks of hair on see-through cards put on.
Everything that is not fur keeps its points, normals, weights and pixels: its places in the picture are only moved (by whole pixels) to free a square of 1024 for the hair."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, shutil, sys, io
import numpy as np
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, (gear_paths.WORK + "/py")]
from scipy import ndimage as nd; from scipy.spatial import cKDTree; from PIL import Image
from glb import Glb; import hair, pals
SETS = os.environ.get("SETS", (gear_paths.ROOT + "/sets")); sys.path.insert(0, SETS + "/kit3"); import places
name, piece, fine, roots, out = sys.argv[1:6]; O = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}; O["dense"] = O.get("dense", 1.6) * float(os.environ.get("THIN", 1)); src = "%s/%s%s" % (SETS, name, os.environ.get("SFX", "_f")); src = src + "/work/n_before" if os.path.isdir(src + "/work/n_before/glb") and os.path.exists(src + "/work/n_before/glb/%s_rigged.glb" % piece) else src; fine = os.path.join(SETS, fine); F = 1024; PAD = 3
WK = src if src.endswith("n_before") and os.path.exists(src + "/%s_soft.npz" % piece) else src + "/work"      # putin.py keeps the cloth beside glb
unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12); q = np.random.default_rng(O.get("seed", 11)); toB = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); toG = lambda P: np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)
g = Glb(src + "/glb/%s_rigged.glb" % piece); z = np.load(fine + "/work/%s_fine.npz" % piece); S = int(z["size"]); K = json.load(open(fine + "/work/%s_kinds.json" % piece)); K.update(O.get("kinds", {})); PL = K.pop("_places", None) or places.of(piece); new, old, isl = z["new"], z["old"], z["isl"]
tc = old.mean(1); far = np.stack([np.maximum(np.maximum(x0 - tc[:, 0], tc[:, 0] - x1), 0) + np.maximum(np.maximum(y0 - tc[:, 1], tc[:, 1] - y1), 0) for x0, y0, x1, y1 in PL.values()], 1); pelt = np.array([K.get(k, "set") == "pelt" for k in PL])[far.argmin(1)]; pelt = z["pelt"] if "pelt" in z.files else pelt
# ---- the old picture's islands, moved together
uv = g.a["TEXCOORD_0"].astype(float).copy(); uv[:, 1] = 1 - uv[:, 1]; tree = cKDTree(new.reshape(-1, 2)); d, i = tree.query(uv); assert (d * S > .05).sum() < 20 and d.max() * S < 8, "the picture's places do not fit this piece: %.2f" % (d.max() * S); vi = isl.repeat(3)[i]
isP = np.zeros(isl.max() + 1, bool); isP[np.unique(isl[pelt])] = True; 
if O.get("only_near"):          # fur that is not in the rows of roots (the small coat on a glove's back) stays
    z_ = np.load(roots); RP = np.concatenate([z_["P%d" % i] for i in range(int(z_["count"]))]); RP = np.concatenate([RP, RP * [-1, 1, 1]]); d_ = cKDTree(RP).query(toB(g.a["POSITION"].astype(float)))[0]; m_ = np.full(len(isP), 9.); np.minimum.at(m_, vi, d_); isP &= m_ < .016
keepT = ~isP[vi[g.T]].any(1); os.makedirs(out + "/work", exist_ok=True); np.save(out + "/work/%s_keep.npy" % piece, keepT)
if os.environ.get("ONLYKEEP"): sys.exit()
n0 = len(g.T); ids = np.flatnonzero(~isP & (np.bincount(isl, minlength=len(isP)) > 0)); lo = np.full((len(isP), 2), 9.); hi = np.zeros((len(isP), 2)); np.minimum.at(lo, isl.repeat(3), new.reshape(-1, 2)); np.maximum.at(hi, isl.repeat(3), new.reshape(-1, 2))
a0 = np.maximum(np.round(lo * S).astype(int) - PAD, 0); a1 = np.minimum(np.round(hi * S).astype(int) + PAD, S); wh = a1 - a0
SC = np.ones(len(isP))          # islands that will lie under the new locks may take less room: scale, python on x, y, z, a
if O.get("shrink"):
    c_ = toB(g.a["POSITION"][g.T].mean(1).astype(float)); vi_ = vi[g.T[:, 0]]; nI = np.maximum(np.bincount(vi_, minlength=len(isP)), 1); c_ = np.stack([np.bincount(vi_, weights=c_[:, k], minlength=len(isP)) / nI for k in range(3)], 1); SC[eval(O["shrink"][1], {"np": np, "x": c_[:, 0], "y": c_[:, 1], "z": c_[:, 2], "a": np.abs(np.arctan2(c_[:, 0], -(c_[:, 1] - .03)))})] = O["shrink"][0]; SC[np.bincount(vi_, minlength=len(isP)) == 0] = 1
wh0 = wh.copy(); wh = np.where(SC[:, None] < 1, np.ceil(wh * SC[:, None]).astype(int), wh); SS = wh / np.maximum(wh0, 1)
def small(P, k):
    if SC[k] == 1: return P
    f = np.float32; P = P if P.ndim == 3 else P[..., None]; r_ = np.stack([np.asarray(Image.fromarray(P[..., c].astype(f)).resize((int(wh[k, 0]), int(wh[k, 1])), Image.BOX)) for c in range(P.shape[2])], -1); return np.round(r_).astype(P.dtype) if P.dtype == np.uint8 else r_.astype(P.dtype)
def pack(F, t):
    r_ = np.random.default_rng(t); sky = np.zeros(S // 4); sky[(S - F) // 4:] = F; at = np.zeros((len(isP), 2), int); j = 1 + (.25 * r_.random(len(isP)) if t else 0); key = wh[:, 1] * j if t % 3 < 2 else wh.max(1) * j
    for k in sorted(ids, key=lambda k: (-key[k], -wh[k, 0])):
        w = int(np.ceil(wh[k, 0] / 4)); m = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(m.argmin()); y = int(m[x])
        if y + wh[k, 1] > S: return None
        at[k] = x * 4, y; sky[x:x + w] = y + wh[k, 1]
    return at, sky
r_ = next(((f, x) for f in O.get("squares", [1024, 896, 768, 640, 512, 448, 384]) for t in range(40) for x in [pack(f, t)] if x), None); assert r_, "no room"; F, (at, sky) = r_; print("FUR the hair's square: %d" % F)
print("FUR islands %d kept, %d of fur gone; highest row %d of %d" % (len(ids), isP.sum(), sky.max(), S)); place = lambda u, k: (at[k] + (u * S - a0[k]) * SS[k]) / S
T0 = os.environ.get("PAINTED") or src + "/tex_src/" + piece; T1 = out + "/tex_src/" + piece; [os.makedirs(x, exist_ok=True) for x in (T1, out + "/glb", out + "/work")]
C, A, Nn, R, box = hair.plumage(**O["plumage"]) if O.get("plumage") else hair.picture(**{**pals.PAL[O.get("pal", name)], **O.get("hair", {})}); A = np.ones_like(A)
if F != 1024:
    zz = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((F, F), Image.LANCZOS)); Ap = zz(A); C = np.clip(np.stack([zz(C[..., k]) for k in range(3)], -1), 0, 1); Nn = unit(np.stack([zz(Nn[..., k]) for k in range(3)], -1)); R, A = zz(R), np.ones((F, F))
full = np.zeros((S, S), bool); full[:F, S - F:] = True
for k in ids: full[at[k, 1]:at[k, 1] + wh[k, 1], at[k, 0]:at[k, 0] + wh[k, 0]] = True
near = tuple(nd.distance_transform_edt(~full, return_distances=False, return_indices=True)); bias = np.array(O.get("tint", [1, 1, 1])); PNG = {}
def moved(P, f, fill=True):
    Q = np.zeros_like(P)
    for k in ids: Q[at[k, 1]:at[k, 1] + wh[k, 1], at[k, 0]:at[k, 0] + wh[k, 0]] = small(P[a0[k, 1]:a1[k, 1], a0[k, 0]:a1[k, 0]], k)
    Q[:F, S - F:] = f; return Q[near] if fill else Q
def load(n, m): return np.asarray(Image.open((src + "/tex_src/" + piece if n == "normal.png" else T0) + "/" + n).convert(m))[::-1]
if O.get("cloth"):               # the cloth's own places painted anew: tufts laid over each other, in the light and shade of the old picture
    import hair as H_; zc = np.load(WK + "/%s_soft.npz" % piece); PN = {}
    for i in O["cloth"]["panels"]:
        P_, U_ = zc["P%d" % i].astype(float), zc["U%d" % i].astype(float).reshape(*zc["P%d" % i].shape[:2], 2); a_, b_ = np.floor(U_.min((0, 1)) * S).astype(int), np.ceil(U_.max((0, 1)) * S).astype(int); w_, h_ = b_ - a_
        PN[i] = (a_, b_, P_, U_)
    CLOTH = PN
def coat_on(P, what):            # what: 0 colour (sRGB, 3 or 4 channels), 1 normal, 2 rough
    if not O.get("cloth"): return P
    P = P.copy()
    for i, (a_, b_, P_, U_) in CLOTH.items():
        w_, h_ = b_ - a_; mm = O["cloth"]; c0_ = P_.shape[1] // 2; dn = U_[-1, c0_] - U_[0, c0_]; dn = dn * np.sign(P_[0, c0_, 2] - P_[-1, c0_, 2]); side = abs(dn[0]) > abs(dn[1]); L_ = w_ if side else h_      # dn: which way is down in the picture
        px_ = L_ / np.linalg.norm(P_[-1, c0_] - P_[0, c0_]); c, n_, r = H_.coat(h_ if side else w_, L_, pals.PAL[O.get("pal", name)]["pal"], int(mm["length"] * px_), int(mm["width"] * px_), 50 + i); s_ = np.s_[a_[1]:b_[1], a_[0]:b_[0]]
        if side: c, n_, r = c.transpose(1, 0, 2), n_.transpose(1, 0, 2)[..., [1, 0, 2]], r.T
        if side and dn[0] > 0: c, n_, r = c[:, ::-1], n_[:, ::-1] * [-1, 1, 1], r[:, ::-1]
        if not side and dn[1] > 0: c, n_, r = c[::-1], n_[::-1] * [1, -1, 1], r[::-1]
        if what == 0: old_ = (P[s_][..., :3] / 255.) ** 2.2; l_ = nd.gaussian_filter(old_.mean(-1), 26, mode="nearest"); c = c * (mm.get("gain", 1) * np.clip(l_ / np.percentile(l_, 80), .25, 1.15))[..., None]; P[s_][..., :3] = (np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
        if what == 1: P[s_] = ((n_ * .5 + .5) * 255 + .5).astype(np.uint8)
        if what == 2: P[s_] = (r[..., None] * 255 + .5).astype(np.uint8)
    return P
u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); rgba = moved(coat_on(load("base_color.png", "RGBA"), 0), np.dstack([u8((C * bias) ** (1 / 2.2)), u8(A)])); Image.fromarray(rgba[::-1]).save(T1 + "/base_color.png", compress_level=3); Image.fromarray(moved(coat_on(load("normal.png", "RGB"), 1), u8(Nn * .5 + .5))[::-1]).save(T1 + "/normal.png", compress_level=3); Image.fromarray(moved(load("metallic.png", "RGB"), np.zeros((F, F, 3), np.uint8))[::-1]).save(T1 + "/metallic.png", compress_level=3); Image.fromarray(moved(coat_on(load("roughness.png", "RGB"), 2), u8(np.repeat(R[..., None], 3, -1)))[::-1]).save(T1 + "/roughness.png", compress_level=3)
E0 = src + "/tex_src/" + piece; e = np.load(E0 + "/emissive_linear.npy") if os.path.exists(E0 + "/emissive_linear.npy") else None
if e is not None:
    es = S // e.shape[0]; e = np.repeat(np.repeat(e, es, 0), es, 1) if es > 1 else e; e = moved(e, 0, False).astype(np.float32); e = e.reshape(S // es, es, S // es, es, 3).mean((1, 3)) if es > 1 else e; np.save(T1 + "/emissive_linear.npy", e); Image.fromarray(u8(np.clip(e, 0, 1) ** (1 / 2.2))[::-1]).save(T1 + "/emissive.png", compress_level=3)
if os.path.exists(WK + "/%s_soft.npz" % piece):
    s_ = dict(np.load(WK + "/%s_soft.npz" % piece))
    for i in range(int(s_["count"])): U = s_["U%d" % i]; f = U.reshape(-1, 2).astype(float); d, j = tree.query(f); assert d.max() * S < .05; s_["U%d" % i] = place(f, isl.repeat(3)[j]).reshape(U.shape).astype(U.dtype)
    np.savez(out + "/work/%s_soft.npz" % piece, **s_)
if os.path.exists(WK + "/%s_chains.json" % piece): shutil.copy(WK + "/%s_chains.json" % piece, out + "/work")
uv = place(uv, vi)
# ---- where the old fur stood: rows of roots made to surfaces, new locks set over them
z = np.load(roots) if os.path.exists(roots) else {"count": 0}; rows = [dict(P=z["P%d" % i], n=z["n%d" % i], d=z["d%d" % i], ln=z["q%d" % i][0], wd=z["q%d" % i][1], lift=z["q%d" % i][3], bend=z["q%d" % i][4]) for i in range(int(z["count"]))]
at_u = lambda A_, x: np.stack([np.interp(x, np.linspace(0, 1, len(A_)), A_[:, k]) for k in range(A_.shape[1])], 1)
V, Nr, UV, TR = [], [], [], []; nv = 0; cards = 0; oldP = toB(g.a["POSITION"][np.unique(g.T[~keepT])].astype(float)); oldP = oldP if len(oldP) else np.zeros((1, 3)); ob = cKDTree(oldP); swirl = [(unit(q.normal(size=3)) * q.uniform(18, 60), q.uniform(0, 6.3)) for _ in range(6)]
def lean(P): return sum(np.sin(P @ a + b) for a, b in swirl) / 2.6
def add(P, N, U, T):
    global nv; V.append(P.reshape(-1, 3)); Nr.append(unit(N.reshape(-1, 3))); UV.append(U.reshape(-1, 2)); TR.append(np.asarray(T).reshape(-1, 3) + nv); nv += P.size // 3
def grid_tris(a, b): i = np.arange(a * b).reshape(a, b); p, r, s, t = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); return np.concatenate([np.stack([p, r, s], 1), np.stack([p, s, t], 1)])
def turned(P, N, T):          # wound so that the faces look along the normals
    c = np.cross(P.reshape(-1, 3)[T[:, 1]] - P.reshape(-1, 3)[T[:, 0]], P.reshape(-1, 3)[T[:, 2]] - P.reshape(-1, 3)[T[:, 0]]); return T if (c * N.reshape(-1, 3)[T[:, 0]]).sum() > 0 else T[:, ::-1]
FREE = [0]; MAXW = O.get("point", .0088)     # no point of a lock wider than this
def card(p, n, d, ln, hw, bx, lift, bend, side, NR=4, cup=.32, flatn=.55, face=None):
    """one lock, its shape cut in the mesh (the game does not cut by the picture's alpha): p root, n outwards, d along the lie, hw half width, side = how far it leans aside at the tip. It splits into 1, 2 or 3 points of unequal length"""
    global cards; e0 = unit(d + n * lift); m = unit(n - e0 * n.dot(e0)); s = np.cross(e0, m); wisp = bx in WISP; c_ = 9 if wisp else LOCK.index(bx); M = 2 if c_ < 6 else 3 if c_ < 9 else 1; W = min(2 * hw * (1 if wisp or M == 3 else .62 if M == 2 else .36), MAXW * M); u0, v0, u1, v1 = bx; fl = -1 if q.random() < .5 else 1
    at = lambda k, x, up=0.: p + e0 * (ln * k) + m * (ln * bend * (1.7 * k - 2.3 * k ** 2) + ln * up) + s * (ln * side * k ** 1.6 + x) - m * (cup * abs(x))
    long_ = ln > O.get("mid", .055); ks = q.uniform(*O.get("split", [.48, .62])) if M > 1 else .42; cols = np.linspace(-1, 1, M + 1 if M > 1 else 3); G, X_, K_, T = [], [], [], []
    def v(k, x, u, up=0.): G.append(at(k, x, up)); X_.append(u); K_.append(k); return len(G) - 1
    a = [v(0., W / 2 * .85 * c, c) for c in cols]; b = [v(ks, W / 2 * c, c) for c in cols]
    for i in range(len(cols) - 1): T += [(a[i], a[i + 1], b[i + 1]), (a[i], b[i + 1], b[i])]
    if M == 1:
        if long_: c3 = [v(.74, W / 2 * .72 * c, c) for c in cols]; T += [t for i in range(2) for t in ((b[i], b[i + 1], c3[i + 1]), (b[i], c3[i + 1], c3[i]))]; b = c3
        t_ = v(1., 0, 0); T += [(b[0], b[1], t_), (b[1], b[2], t_)]
    else:
        best = q.integers(M); w = W / M
        for i in range(M):
            end = 1. if i == best else q.uniform(.74, .96); c = (i + .5) / M * 2 - 1; aim = c * W / 2 + ln * q.normal() * .045 + c * ln * .03; up = q.normal() * .035; l_, r_ = b[i], b[i + 1]
            if long_: k = ks + (end - ks) * .5; x = c * W / 2 * .4 + aim * .6; c0, c1 = v(k, x - w * .40, c - 1 / M, up * .4), v(k, x + w * .40, c + 1 / M, up * .4); T += [(l_, r_, c1), (l_, c1, c0)]; l_, r_ = c0, c1
            T.append((l_, r_, v(end, aim, c, up)))
    G, X_, K_ = np.array(G), np.array(X_), np.array(K_); k = np.linspace(0, 1, 13); hh = under_(np.array([at(x, 0.) for x in k])); a_ = np.flatnonzero(~hh)
    if not FREE[0] and (not len(a_) or a_[0] > 4 or hh[a_[0]:a_[-1]].sum() > 1): return     # only its tip would come through the armour
    t = e0 + m * (bend * (1.7 - 4.6 * K_))[:, None]; mm = unit(m - e0 * (bend * (1.7 - 4.6 * K_))[:, None]); mm = np.where((mm * n).sum(-1, keepdims=True) < 0, -mm, mm); Nn_ = unit(flatn * n + (1 - flatn) * mm) + s * (.42 * X_)[:, None]
    U = np.stack([(u0 + u1) / 2 + (u1 - u0) / 2 * X_ * fl, v1 + (v0 - v1) * K_], -1); T = np.array(T); add(G, Nn_, U, turned(G, Nn_, T)); cards += 1
fu = lambda b: ((S - F + b[0] * F) / S, b[1] * F / S, (S - F + b[2] * F) / S, b[3] * F / S)
LOCK, WISP, UNDER = [fu(b) for b in box["lock"]], [fu(b) for b in box["wisp"]], fu(box["under"])
KP = toB(g.a["POSITION"].astype(float)); kt = g.T[keepT]; E = KP[kt]; ar = np.linalg.norm(np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0]), axis=1) / 2; m_ = q.poisson(ar / .004 ** 2); i_ = np.repeat(np.arange(len(kt)), m_); u_ = q.random((len(i_), 2)); fl_ = u_.sum(1) > 1; u_[fl_] = 1 - u_[fl_]; Kn = np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0])[i_]; Kn = unit(Kn); KS = cKDTree((E[i_] * np.c_[1 - u_.sum(1), u_][..., None]).sum(1))
def under_(P):
    d, i = KS.query(P); return (d < .03) & (((P - KS.data[i]) * Kn[i]).sum(1) < -.0025)
def hidden(P):                  # under a surface of the armour near by (within 2 cm)
    d, i = KS.query(P); return bool(((d < .05) & (((P - KS.data[i]) * Kn[i]).sum(1) < -.0035)).all())
def leaves(rowsP, far=.016):
    """the old leaves (whole pieces of the old fur) that stand further than far from every recorded root: root, tip, half width, normal of what lies under it"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    T = g.T[~keepT]; _, w_ = np.unique(np.round(KP / 4e-5).astype(np.int64), axis=0, return_inverse=True); w_ = w_.ravel(); e = w_[T]; n = w_.max() + 1; _, lab = connected_components(coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n)), directed=False); lab = lab[e[:, 0]]; L = []; tr = cKDTree(rowsP) if len(rowsP) else None
    for l in np.unique(lab):
        Q = KP[np.unique(T[lab == l])]
        if len(Q) < 6: continue
        c = Q.mean(0); ax = np.linalg.svd(Q - c, full_matrices=False)[2][0]; t = (Q - c) @ ax; lo, hi = t.min(), t.max(); f = lambda m: np.linalg.norm((Q[m] - Q[m].mean(0)) - np.outer((Q[m] - Q[m].mean(0)) @ ax, ax), axis=1).max() if m.any() else 0
        if f(t < lo + .3 * (hi - lo)) < f(t > hi - .3 * (hi - lo)): ax, t = -ax, -t; lo, hi = t.min(), t.max()
        a, b = Q[t < lo + .15 * (hi - lo)].mean(0), Q[t > hi - .08 * (hi - lo)].mean(0)
        if tr is not None and tr.query(a)[0] < far: continue
        _, i = KS.query(a, k=40); L.append((a, b, f(t < 9), unit(Kn[i].mean(0))))
    return L
def over(P, N, most):
    """how far each root has to go out to lie over the armour under it (parts that stand out more than most stay in sight)"""
    r = np.zeros(len(P))
    for i, h in enumerate(KS.query_ball_point(P + N * most / 2, most / 2 + .012)):
        if h: v = KS.data[h] - P[i]; a = v @ N[i]; s = np.linalg.norm(v - a[:, None] * N[i], axis=1) < .011; r[i] = max(0, a[s].max(initial=0)) if s.any() else 0
    return r
fields = []
for f in O["fields"]:           # rows: which roots; cut: [a, b] part of a row; step: metres between locks, across and along; ln, wd, lift: factors
    if f.get("cowl"):           # over the hood's cowl of cloth (kit3.cowl, the same shape): cowl = [from, to] down it, from = where it starts beside the face
        B = []; th = np.linspace(f["from"], 2 * np.pi - f["from"], 160)
        for q_ in np.linspace(*f["cowl"], 6):
            def pt(q_): R_ = np.interp(q_, [0, .22, .5, .8, 1], [.104, .124, .134, .168, .206]); f_ = .010 * np.sin(q_ * 17 + .9 * np.cos(th) + .5 * np.sin(2 * th)) + .004 * np.sin(7 * th + 6 * q_) * q_; zz_ = np.interp(q_, [0, .22, .5, .8, 1], [1.668, 1.640, 1.585, 1.525, 1.492]) - .014 * np.cos(th) * q_ - .016 * np.exp(-(((th + np.pi) % (2 * np.pi) - np.pi) / .5) ** 2) * q_; return np.stack([(R_ + f_) * np.sin(th) * (1 + .16 * q_), .030 - (R_ + f_) * np.cos(th) * (.98 - .12 * q_), zz_], -1)
            o_ = unit(np.stack([np.sin(th), -np.cos(th), .4 + 0 * th], -1)); B.append(dict(P=pt(q_) + o_ * .005, n=o_, d=unit(pt(q_ + .1) - pt(q_ - .02) - np.array([0, 0, .01])), ln=f["length"], wd=.015, lift=.30, bend=.10))
        fields.append((f, B)); continue
    if f.get("leaves") or f.get("cover") or f.get("plumes"): fields.append((f, [])); continue
    if f.get("beside") is not None:     # from the fringe's line (that row) back to where the rows of f["to"] start, on both sides
        e = rows[f["beside"]]["P"]
        for sd in (1, -1):
            B = []
            for i, dz in [(f["to"][0], z_) for z_ in f.get("above", [])] + [(i, 0) for i in f["to"]]:
                r_ = rows[i]; j = (r_["P"][:, 0] * sd > .03); c_ = r_["P"][j]; a = c_[c_[:, 1].argmin()]; dd = r_["d"][j][c_[:, 1].argmin()]; a = a + [0, 0, dz]; h = e[(e[:, 0] * sd > .02)]; b = h[np.abs(h[:, 2] - a[2]).argmin()]; L_ = b + (a - b) * np.linspace(f.get("a", .15), f.get("b", 1.1), 9)[:, None]; dq, k = KS.query(L_, k=30); on = KS.data[k].mean(1); nn = unit(Kn[k].mean(1)); nn = np.where((nn * (on - [0, .03, on[0, 2]])).sum(1, keepdims=True) < 0, -nn, nn); B.append(dict(P=on + nn * .002, n=nn, d=(lambda v: unit(v - nn * (v * nn).sum(1, keepdims=True)))(np.broadcast_to(dd * .6 + np.array([0, .75, -.75]), nn.shape)), ln=f["length"], wd=.014, lift=.22, bend=.10))
            fields.append((f, B))
        continue
    if f.get("mane"):           # single roots (32 along the crest of the head, in 5 lines): made to 5 rows
        nm = 32; B = [dict(P=np.concatenate([rows[k * nm + i]["P"] for i in range(nm)]) + [f.get("spread", 0) * np.sign(sx) * (k > 0) * abs(sx), 0, 0], d=np.concatenate([rows[k * nm + i]["d"] for i in range(nm)]), n=np.tile(unit(np.array([sx, .0, .25])), (nm, 1)), ln=f.get('full', 1) * rows[k * nm]["ln"] / rows[0]["ln"], wd=.02, lift=0., bend=.10) for k, sx in ((4, -1.), (2, -.6), (0, .3), (1, .6), (3, 1.))]; f["_ln"] = [rows[i]["ln"] * float(np.interp(i, [20, 31], [1, f.get("nape", 1)])) for i in range(nm)]; rows_mid = np.concatenate([rows[i]['P'] for i in range(nm)]); rows_d = np.concatenate([rows[i]['d'] for i in range(nm)]); fields.append((f, B)); continue
    rr = [rows[i] if isinstance(i, int) else {k: (rows[i[0]][k][i[1]:i[2]] if k in 'Pnd' else rows[i[0]][k]) for k in rows[i[0]]} for i in f["rows"]]; c = f.get("cut"); part = [(r, slice(*[int(round(x * len(r["P"]))) for x in c]) if c else slice(None)) for r in rr]; B = [{k: (r[k][s] if k in "Pnd" else r[k]) for k in r} for r, s in part]
    if f.get("closed"): B = [{k: (np.concatenate([b[k], b[k][:1]]) if k in "Pnd" else b[k]) for k in b} for b in B]
    if len(B) > 1 and ((B[-1]["P"].mean(0) - B[0]["P"].mean(0)) * unit(B[0]["d"].mean(0) if not f.get("closed") else np.array([0, 0, -1.]))).sum() < 0: B = B[::-1]
    fields.append((f, B))
    if f.get('mirror'): fields.append((f, [{k: (b[k] * [-1, 1, 1] if k in 'Pnd' else b[k]) for k in b} for b in B]))
bones = []
for f, B in fields:
    n_first = nv
    FREE[0] = f.get("free", 0)
    if f.get("leaves"):
        L = leaves(np.concatenate([r_["P"] for r_ in rows] + [r_["P"] * [-1, 1, 1] for r_ in rows]) if rows and not f.get("all") else [], f.get("far", .016)); box_ = f.get("box"); L = [x for x in L if not box_ or (np.array(box_[0]) <= x[0]).all() and (x[0] <= np.array(box_[1])).all()]; print("FUR %d old leaves made to locks" % len(L)); nl = f.get("own", 2)
        for a, b_, w, n in L:
            d = unit(b_ - a); ln = np.linalg.norm(b_ - a); s = np.cross(d, n)
            if np.linalg.norm(s) < .2: continue
            s = unit(s); m = unit(np.cross(s, d)); m = m if m @ n > 0 else -m
            for k in range(nl): card(a + s * w * q.uniform(-.5, .5) * (nl > 1), m, unit(d + s * q.normal() * .10 + m * .06 * q.normal()), ln * f.get("ln", 1) * q.uniform(.8, 1.1), w * f.get("wd", 1) * q.uniform(.85, 1.15), (WISP if q.random() < f.get("wisps", .15) else LOCK)[q.integers(4)] if q.random() < .5 else LOCK[q.integers(12)], 0, .06, q.normal() * .06, f.get("points", 4))
            if f.get("under", True):    # a solid patch of short fur below each
                G = np.stack([np.stack([a + d * ln * y - m * w * .25 + s * w * h * x for x in (-1, 1)]) for y, h in ((-.05, 1.1), (.35, 1.0), (.62, .45))]); NN_ = np.broadcast_to(m, G.shape); u0, v0, u1, v1 = UNDER; x0 = q.uniform(0, .75); U = np.stack(np.broadcast_arrays(u0 + (u1 - u0) * (x0 + .25 * np.array([0, 1.]))[None], (v1 + (v0 - v1) * np.array([0, .45, .8]))[:, None]), -1); add(G, NN_, U, turned(G, NN_, grid_tris(3, 2)))
        bones.append(np.zeros(nv - n_first, bool)); continue
    if f.get("plumes"):         # old feathers (grids of rows x 5 points, a front and a back) made to real ones: the same middle line, a quill, two vanes that fall away from it, their edges split along the barbs
        w_ = np.unique(np.round(KP / 4e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e = w_[g.T[~keepT]]; n = w_.max() + 1; lab = connected_components(coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n)), directed=False)[1][w_]; ids_ = np.unique(g.T[~keepT]); lab = lab[ids_]; o_ = np.argsort(lab, kind="stable"); cut_ = np.flatnonzero(np.diff(lab[o_])) + 1; GR = sorted((np.sort(ids_[c]) for c in np.split(o_, cut_)), key=lambda c: c[0]); assert len(GR) % 2 == 0
        img = load("base_color.png", "RGB").astype(float); nb = len(box["lock"]); made = 0
        for ga in GR[::2]:
            H = KP[ga].reshape(-1, 5, 3); NW_ = toB(g.a["NORMAL"][ga].astype(float)).reshape(-1, 5, 3)[:, 2]; r_ = len(H); C_ = H[:, 2]; hw = np.linalg.norm(H[:, 4] - H[:, 0], axis=1).max() / 2 * f.get("wd", 1); ln = np.linalg.norm(np.diff(C_, axis=0), axis=1).sum(); ut = g.a["TEXCOORD_0"][ga[-3]]; c_ = img[int((1 - ut[1]) * S) % S + 0, int((ut[0] + .02) * S) % S]; ut3 = g.a["TEXCOORD_0"][ga].astype(float).mean(0); rust = f["rust"][0] <= ut3[0] <= f["rust"][1] and f["rust"][2] <= ut3[1] <= f["rust"][3]
            bank = [i for i in range(nb) if (i % 2 == 0) == rust]; bx = fu(box["lock"][bank[q.integers(len(bank))]]); u0, v0, u1, v1 = bx; fl = -1 if q.random() < .5 else 1; ln_ = q.uniform(*f.get("ln", [.94, 1.12])); turn_ = q.normal() * f.get("turn", .07); kk = np.linspace(0, 1, r_); roll = q.normal() * f.get("roll", .10); arch = f.get("arch", .02) * q.uniform(.4, 1.6)
            T_ = unit(np.gradient(C_, axis=0)); S_ = unit(H[:, 4] - H[:, 0]); M_ = unit(np.cross(T_, S_)); M_ *= np.sign((M_ * NW_).sum(1, keepdims=True)); C2 = C_[0] + (C_ - C_[0]) * ln_ + S_ * (ln * turn_ * kk ** 1.5)[:, None] - M_ * (ln * arch * kk ** 3)[:, None]
            def at_(k, x): i3 = lambda A_: np.stack([np.interp(k, kk, A_[:, j]) for j in range(3)], -1); a = np.abs(x); return i3(C2) + i3(S_) * (x * hw)[:, None] - i3(M_) * ((f.get("cup", .34) * a ** 1.4 + roll * x) * hw)[:, None], unit(i3(M_) + i3(S_) * (x * .45)[:, None])
            wid = lambda k: np.interp(k, [0, .05, .16, .32, .62, .80, .92, .97, 1], [.45, .62, .90, 1, 1, .92, .68, .42, 0]); K_, X_, TT = [], [], []
            def pt(k, x): K_.append(k); X_.append(x); return len(K_) - 1
            sp = [0., .22, .48, .74, 1.]; mid_ = [pt(k, 0.) for k in sp]
            for sd in (-1, 1):
                ed = [(.0, .45), (.10, .80), (.30, 1.)]; cuts = np.sort(q.uniform(.42, .84, q.integers(1, 4))); cuts = cuts[np.r_[True, np.diff(cuts) > .13]]
                for kc in cuts: g_ = q.uniform(.025, .05); dp = q.uniform(.38, .68); ed += [(kc, wid(kc) * q.uniform(.95, 1.06)), (kc - .045 - .05 * (1 - dp), wid(kc) * dp), (kc + g_, wid(kc + g_) * q.uniform(.80, .95))]
                if not len(cuts) or cuts[-1] < .72: ed.append((.84, wid(.84)))
                ed.append((.955, .48))
                E_ = [pt(k, sd * x) for k, x in ed]; i = j = 0          # zipped to the quill
                while i < 4 or j < len(E_) - 1:
                    ki, kj = (sp[i + 1] if i < 4 else 9), (max(ed[j + 1][0], ed[j][0]) if j < len(E_) - 1 else 9)
                    if ki - .10 <= kj and i < 3 or j == len(E_) - 1: TT.append((mid_[i], mid_[i + 1], E_[j])); i += 1
                    else: TT.append((mid_[i], E_[j + 1], E_[j])); j += 1
            K_, X_, TT = np.array(K_), np.array(X_), np.array(TT); P_, N_ = at_(K_, X_); U = np.stack([(u0 + u1) / 2 + (u1 - u0) / 2 * X_ * fl * .97, v1 + (v0 - v1) * K_], -1); c = np.cross(P_[TT[:, 1]] - P_[TT[:, 0]], P_[TT[:, 2]] - P_[TT[:, 0]]); TT = np.where(((c * N_[TT[:, 0]]).sum(1) < 0)[:, None], TT[:, ::-1], TT)
            add(P_, N_, U, TT); made += 1
            if f.get("back", True): add(P_ - N_ * .0005, -N_, U, TT[:, ::-1])
        print("FUR %d feathers" % made); cards += made; bones.append(np.zeros(nv - n_first, bool)); continue
    if f.get("cover"):          # locks all over a modelled coat of fur, which stays as the solid undercoat. where: python on x, y, z, n (normals), c (colour sRGB 0..255); step: metres between locks
        c0 = E.mean(1); fn = np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0]); aw = np.linalg.norm(fn, axis=1, keepdims=True); nt_ = cKDTree(KS.data); im = load("base_color.png", "RGB"); tuv = g.a["TEXCOORD_0"][kt].astype(float); px = lambda uv_: im[np.clip(((1 - uv_[:, 1]) * S).astype(int), 0, S - 1), np.clip((uv_[:, 0] * S).astype(int), 0, S - 1)].astype(float)
        m_ = q.poisson(aw[:, 0] / 2 / .003 ** 2); ii = np.repeat(np.arange(len(kt)), m_); uu = q.random((len(ii), 2)); ff = uu.sum(1) > 1; uu[ff] = 1 - uu[ff]; bw = np.c_[1 - uu.sum(1), uu][..., None]; SP = (E[ii] * bw).sum(1); SN = unit(fn[ii]); SC = px((tuv[ii] * bw).sum(1)); sm_ = cKDTree(SP)
        ax = np.array(f.get("axis", [0, .03])); an = np.arctan2(np.abs(SP[:, 0]) - (abs(ax[0]) if ax[0] else 0) if ax[0] else SP[:, 0], -(SP[:, 1] - ax[1])); rad = np.stack([SP[:, 0] - ax[0] * np.sign(SP[:, 0]), SP[:, 1] - ax[1], 0 * an], -1); r_ = np.linalg.norm(rad, axis=1); rad = unit(rad); t = 0 * an; Uw = np.broadcast_to([0, 0, 1.], SP.shape)
        if f.get("arm"):        # round a limb: arm = [wrist, elbow] of the left one (x > 0); flow's third number runs along it
            w0, w1 = np.array(f["arm"], float); sg = np.stack([np.sign(SP[:, 0]), 1 + 0 * an, 1 + 0 * an], 1); U_ = unit(w1 - w0); t = (SP * sg - w0) @ U_; v_ = SP * sg - w0 - t[:, None] * U_; r_ = np.linalg.norm(v_, axis=1); rad = unit(v_) * sg; Uw = U_ * sg
        x, y, z_, n, c = SP[:, 0], SP[:, 1], SP[:, 2], SN, SC; ok = eval(f["where"], {"np": np, "x": x, "y": y, "z": z_, "n": n, "c": c, "r": r_, "a": np.abs(an), "rad": rad, "t": t}); ok &= (n * rad).sum(1) + (n * Uw).sum(1) * f.get("top", .8) > .10
        idx = np.flatnonzero(ok); idx = idx[q.permutation(len(idx))]; step = f["step"] / np.sqrt(O["dense"] / 1.6); taken = {}; pick = []
        for i in idx:               # no two nearer than the step
            k_ = tuple((SP[i] / step).astype(int)); near_ = [taken.get((k_[0] + a_, k_[1] + b_, k_[2] + c_)) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1) for c_ in (-1, 0, 1)]
            if all(h is None or np.linalg.norm(SP[h] - SP[i]) > step for h in near_): taken[k_] = i; pick.append(i)
        good = cKDTree(SP[idx]); flow = np.array(f.get("flow", [0, .55, -1.])); zz_ = f.get("ln_z"); B_ = sm_.query(SP[pick], k=60)[1]
        for i, bb in zip(pick, B_):
            n_ = unit(np.where((SN[bb] @ SN[i])[:, None] > 0, SN[bb], 0).sum(0)); d = (flow[2] * Uw[i] if f.get("arm") else flow) + rad[i] * f.get("outw", 0) ; d = d - n_ * d.dot(n_)
            if np.linalg.norm(d) < .15: continue
            d = unit(d); p_ = SP[i]; h = lean(p_[None])[0]; s = np.cross(d, n_); d = unit(d + s * (.30 * h * f.get("swirl", 1) + q.normal() * .10)); ln = (np.interp(p_[2], *zz_) if zz_ else f["length"]) * q.uniform(.7, 1.12)
            def off(L_): Q_ = p_ + d * L_ * np.array([[.5], [.8], [1.]]); return ((good.query(Q_)[0] > f.get("reach", .016)) & ((KS.query(Q_)[0] < .010) if f.get("hang") else True)).any() or (~ok[sm_.query(Q_)[1]] & ((sm_.query(Q_)[0] < .010) if f.get("hang") else True)).sum() > f.get("cross", 1)
            if off(ln): ln *= .55       # its end would lie over something else
            if off(ln): continue
            wisp = q.random() < f.get("wisps", .15); card(p_ - n_ * f.get("in", .002), n_, d, ln, (.0085 if wisp else .0165) * f.get("wd", .8) * q.uniform(.85, 1.15), (WISP if wisp else LOCK)[q.integers(4 if wisp else 12)], f.get("lift", .30) * q.uniform(.6, 1.4), .10, .10 * h + q.normal() * .07)
        print("FUR cover: %d places, %d locks so far" % (len(pick), cards)); weld_at = SP[idx]; bones.append(np.ones(nv - n_first, bool))
        if f.get("weld", True):     # one normal at each point of the coat below: it was cut into flat pieces, which costs twice the vertices
            key = np.unique(np.c_[np.round(KP / 4e-5).astype(np.int64), np.round(uv * 1e5).astype(np.int64)], axis=0, return_inverse=True)[1].ravel(); near_ = cKDTree(weld_at).query(KP)[0] < .010; k2 = np.where(near_, key, key.max() + 1 + np.arange(len(key))); _, first_, inv = np.unique(k2, return_index=True, return_inverse=True); inv = inv.ravel(); Ns = np.zeros((len(first_), 3)); np.add.at(Ns, inv, g.a["NORMAL"]); m0 = near_[first_]; NW = g.a["NORMAL"].copy(); NW[first_[m0]] = unit(Ns[m0]); g.a["NORMAL"] = NW.astype(np.float32); REP = first_[inv]; g.T = np.where(keepT[:, None], REP[g.T], g.T)
        continue
    if f.get("own"):            # a few single tufts: locks at the recorded roots themselves
        for b in B:
            for p, n, d in zip(b["P"], b["n"], b["d"]):
                s = np.cross(d, n)
                for k in range(f["own"]): card(p + s * q.normal() * .002, n, unit(d + s * q.normal() * .18), b["ln"] * f.get("ln", 1) * q.uniform(.7, 1.1), .0085 * f.get("wd", 1), LOCK[q.integers(12)], b["lift"] * q.uniform(.6, 1.2), b["bend"], q.normal() * .08, 4)
            if f.get("ball"):       # the solid middle of a bobble
                c = (b["P"] - b["d"] * 0).mean(0); r_ = np.linalg.norm(b["P"] - c, axis=1).mean() * f["ball"]; th, ph = np.meshgrid(np.linspace(0, np.pi, 7), np.linspace(0, 2 * np.pi, 13), indexing="ij"); N_ = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1); u0, v0, u1, v1 = UNDER; U = np.stack([u0 + (u1 - u0) * np.abs((ph / np.pi * 2) % 2 - 1), v0 + (v1 - v0) * th / np.pi], -1); G = c + N_ * r_; add(G, N_, U, turned(G, N_, grid_tris(7, 13)))
        bones.append(np.zeros(nv - n_first, bool)); continue
    nR = len(B); M = 200; X = np.linspace(0, 1, M); PP, NN, DD = (np.stack([at_u(b[k], X) for b in B]) for k in "Pnd"); sm = lambda A_: nd.gaussian_filter1d(A_, f.get("smooth", 3), axis=1, mode="wrap" if f.get("closed") else "nearest"); NN, DD = unit(sm(NN)), unit(sm(DD)); most = f.get('over', 0); rise = np.stack([over(PP[j], NN[j], most) if most else np.zeros(M) for j in range(nR)]) * ((PP[..., 1] < 0) | (piece != 'chest')); rise = nd.gaussian_filter1d(nd.maximum_filter(rise, (3, 13), mode=('nearest', 'wrap' if f.get('closed') else 'nearest')), 4, axis=1, mode='wrap' if f.get('closed') else 'nearest'); PP = PP + NN * (rise + (rise > .0005) * .002)[..., None]; PP = nd.gaussian_filter1d(PP, f['round'], axis=1, mode='wrap' if f.get('closed') else 'nearest') if f.get('round') else PP; PP = PP + NN * f.get('out', 0); wide = np.linalg.norm(np.diff(PP, axis=1), axis=2).sum(1); along = np.r_[0, np.cumsum([np.median(np.linalg.norm(PP[j + 1] - PP[j], axis=1)) for j in range(nR - 1)])]
    scal = lambda k: np.array([b[k] for b in B], float); s1, s2 = f.get("step", [.019, .020]); L = along[-1]; nK = f.get('layers') or max(int(round(L / s2)) + 1, 1); up = f.get("above", 0)
    def surf(a, x):              # a: metres down from the first row, x: 0..1 across
        j = np.interp(a, along, np.arange(nR)) if nR > 1 else np.zeros_like(a); c = np.stack([j, np.mod(x, 1) * (M - 1) if f.get("closed") else np.clip(x, 0, 1) * (M - 1)]); g3 = lambda A_: np.stack([nd.map_coordinates(A_[..., k], c, order=1, mode="nearest") for k in range(3)], -1); return g3(PP), unit(g3(NN)), unit(g3(DD)), j
    # the short coat under the locks
    if f.get("under", True):
        ln = scal("ln").mean(); cols = max(int(round(wide.max() / .028)), 4) + 1; aa = np.r_[np.linspace(0, L, max(int(L / .035) + 1, 2)) if L > 0 else [0.]]; xs = np.linspace(0, 1, cols); G, N_ = [], []
        for a in aa: p, n, d, _ = surf(np.full(cols, a), xs if not f.get("closed") else np.r_[xs[:-1], 0]); G.append(p - n * f.get("sink", .004) + d * f.get('under_in', 0)); N_.append(n)
        G.append(G[-1] + unit(d + n * .02) * ln * f.get("hem", .42)); N_.append(n); G = np.stack(G); N_ = np.stack(N_); per = 2; ph = np.arange(cols) % (2 * per); uu = np.where(ph <= per, ph, 2 * per - ph) / per; down = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))] / .11; vv = np.abs((down + 1) % 2 - 1)
        u0, v0, u1, v1 = UNDER; U = np.stack(np.broadcast_arrays(u0 + (u1 - u0) * uu[None], (v1 + (v0 - v1) * vv)[:, None]), -1); add(G, N_, U, turned(G, N_, grid_tris(*G.shape[:2])))
    if '_ln' in f:              # the mane's solid core: two sheets of short fur that lean together
        for sx in (-1, 1):
            C_m = np.stack([np.interp(np.linspace(0, 31, 24), np.arange(32), rows_mid[:, k]) for k in range(3)], 1); D_m = unit(np.stack([np.interp(np.linspace(0, 31, 24), np.arange(32), rows_d[:, k]) for k in range(3)], 1)); L_m = np.interp(np.linspace(0, 31, 24), np.arange(32), f['_ln']); G = np.stack([C_m + [sx * w, 0, 0] + D_m * (L_m * h)[:, None] for w, h in ((.030, -.06), (.024, .28), (.006, .60))]); N_ = np.broadcast_to(unit(np.array([sx, 0, .3])), G.shape); ph = np.arange(24) % 4; uu = np.where(ph <= 2, ph, 4 - ph) / 2; u0, v0, u1, v1 = UNDER; U = np.stack(np.broadcast_arrays(u0 + (u1 - u0) * uu[None], (v1 + (v0 - v1) * np.array([0, .5, 1]))[:, None]), -1); add(G, N_, U, turned(G, N_, grid_tris(3, 24)))
    for r in range(nK):
        a = min(L, r * L / max(nK - 1, 1)); w_ = np.interp(a, along, wide) if nR > 1 else wide[0]; n_ = max(int(round(w_ / s1 * (f['dense'] * float(os.environ.get('THIN', 1)) if 'dense' in f else O['dense']))), 2); x = (np.arange(n_) + (.5 if r % 2 else 0) + q.uniform(-.22, .22, n_)) / n_; x = np.clip(x, 0, 1) if not f.get("closed") else np.mod(x, 1); p, n, d, j = surf(np.clip(a + q.uniform(-.3, .3, n_) * s2, 0, max(L, 0)), x); ln, wd, li, be = (np.interp(j, np.arange(nR), scal(k)) for k in ("ln", "wd", "lift", "bend")); le = lean(p); ln = ln * (np.interp(x * 31, np.arange(32), f['_ln']) if '_ln' in f else 1)
        if f.get('yaw'): n = unit(np.stack([v * np.cos(h) + np.cross(d[k], v) * np.sin(h) for k, (v, h) in enumerate(zip(n, q.uniform(-1, 1, n_) * f['yaw']))]))
        for i in range(n_):
            if q.random() < f.get('both', 0): n[i] = -n[i]; p[i] = p[i] + n[i] * f.get('gap', .009); li[i] = li[i] * f.get('inlift', .1) if np.ndim(li) else li          # on the inner side of a standing collar
            s = np.cross(d[i], n[i]); w = (hash((round(p[i][0] * 40), round(p[i][1] * 40), round(p[i][2] * 40))) % 97) / 97; d_ = unit(d[i] + s * (.30 * le[i] * f.get("swirl", 1) + q.normal() * .09)); wisp = q.random() < f.get("wisps", .16)
            card(p[i] + n[i] * (.0015 * q.random() + f.get('stack', 0) * r), n[i], d_, ln[i] * f.get("ln", 1) * q.uniform(.72, 1.08) * (1.06 if wisp else 1), (.0085 if wisp else .0165) * f.get("wd", 1) * q.uniform(.85, 1.15), (WISP if wisp else LOCK)[q.integers(4 if wisp else 12)], li[i] * f.get("lift", 1) * q.uniform(.55, 1.15) * (1.5 if wisp else 1), be[i] * q.uniform(.7, 1.6), .10 * le[i] + q.normal() * .07, f.get("points", 4), flatn=f.get("flat", .60))
    if f.get("crest"):          # the upper edge: short locks that stand up and fall over it, so that no line of roots shows
        n_ = max(int(round(wide[0] / f.get("crest_step", .014))), 2); x = (np.arange(n_) + q.uniform(0, 1, n_)) / n_; p, n, d, j = surf(np.zeros(n_), x)
        p, n, d, j = surf(np.full(n_, f.get("crest_at", .012)) if L > 0 else np.zeros(n_), x)
        for i in range(n_): s = np.cross(d[i], n[i]); card(p[i] - n[i] * .001, n[i], unit(-d[i] + s * q.normal() * .55), scal("ln")[0] * f["crest"] * q.uniform(.5, 1.3), .0125 * q.uniform(.8, 1.2), (WISP if q.random() < .3 else LOCK)[q.integers(4)], f.get("crest_lift", .45) * q.uniform(.6, 1.3), .12, q.normal() * .15, 3, flatn=.75)
    bones.append(np.full(nv - n_first, bool(f.get('kept'))))
V, Nr, UV, TR = np.concatenate(V), np.concatenate(Nr), np.concatenate(UV), np.concatenate(TR)
d_, _ = cKDTree(V).query(oldP); print('FUR old fur with nothing new within 3 cm: %d of %d points, middle %s' % ((d_ > .03).sum(), len(oldP), oldP[d_ > .03].mean(0).round(2) if (d_ > .03).any() else ''))
if O.get("after"): exec(open(O["after"]).read())
# weights: those the old fur had at the same place
bones = np.concatenate(bones); mix = np.zeros((len(V), len(g.joints)), np.float32)
for on, ov in ((~bones, np.unique(g.T[~keepT])), (bones, np.unique(g.T[keepT]))):
    if on.any(): J_, W_ = g.a["JOINTS_0"][ov], g.a["WEIGHTS_0"][ov]; dense = np.zeros((len(ov), len(g.joints)), np.float32); [np.add.at(dense, (np.arange(len(ov)), J_[:, k]), W_[:, k]) for k in range(4)]; d, i = cKDTree(KP[ov]).query(V[on], k=12); w = 1 / (d + .003) ** 2; w /= w.sum(1, keepdims=True); mix[on] = (dense[i] * w[..., None]).sum(1)
top = np.argsort(-mix, 1)[:, :4]; tw = np.take_along_axis(mix, top, 1); tw[tw < .01] = 0; tw /= tw.sum(1, keepdims=True); top[tw == 0] = 0
used = np.unique(g.T[keepT]); re_ = np.full(len(uv), -1); re_[used] = np.arange(len(used)); uvn = np.concatenate([uv[used], UV]); uvn[:, 1] = 1 - uvn[:, 1]; b = {k: v[used] for k, v in g.a.items()}
g.a = {"POSITION": np.concatenate([b["POSITION"], toG(V).astype(np.float32)]), "NORMAL": np.concatenate([b["NORMAL"], toG(Nr).astype(np.float32)]), "TEXCOORD_0": uvn.astype(np.float32), "JOINTS_0": np.concatenate([b["JOINTS_0"], top.astype(b["JOINTS_0"].dtype)]), "WEIGHTS_0": np.concatenate([b["WEIGHTS_0"], tw.astype(np.float32)])}; g.T = np.concatenate([re_[g.T[keepT]], TR + len(used)])
if (len(g.a["POSITION"]) > 64500 or len(g.T) > 1.21 * n0) and float(os.environ.get("THIN", 1)) > .4: print("FUR too many: %d vertices, %+.0f%% triangles" % (len(g.a["POSITION"]), 100 * (len(g.T) / n0 - 1))); sys.exit(7)
g.write(out + "/glb/%s_rigged.glb" % piece)
np.savez(out + "/work/%s_fur.npz" % piece, first=len(used), tris=int(keepT.sum()))
print("FUR %s %s: %d locks; %d vertices (others %d), %d triangles (before %d, %+.0f%%); off the old fur: median %.0f mm, 95%% %.0f mm" % (name, piece, cards, len(g.a["POSITION"]), len(used), len(g.T), n0, 100 * (len(g.T) / n0 - 1), np.median(d[:, 0]) * 1000, np.percentile(d[:, 0], 95) * 1000)); assert len(g.a["POSITION"]) < 65000
