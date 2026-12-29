"""Second half of the finishing pass: the piece's old colours carried over to the new places, then what a smith and years of use leave behind, following the shape.
  PYTHONPATH=$GEAR_WORK/py python fine/paint.py <source set folder> <piece> <new folder>      (settings: fine/settings.json, by set; one entry a piece over "all")
engrave: strength of the cut borders on metal plates; inlay [r,g,b] or null: colour in the cuts; inlay_light; wear, dirt, dents, scratches, folds, stitch: strengths; thread: metres for one thread of new cloth, weave: its depth; even: how far the old picture's clouds on metal are evened out; tool, tool_size: an ornament pressed into leather; old_metal: how much of the old picture's relief stays on metal; shapes: see there; etch_not: [[x, z, r], ...]: rounds it leaves free; etch, etch_size: an ornament (ornament.py) on the plates and its width in metres, etch_tone: how much lighter than the plate, etch_gold: how much of the inlay's colour it takes; brocade*: the same woven into cloth; lift, gloss: brighter, smoother metal; hide [r,g,b]: the colour (linear) of the wide leather pieces; edge [r,g,b]: bare metal on the edges (null: a lighter own colour)"""
import json, os, sys, time
import numpy as np
from numba import njit, prange
from scipy import ndimage as nd
from PIL import Image
src, piece, dst = sys.argv[1:4]; T0 = time.time(); C = dict(engrave=1, etch=None, etch_size=.13, etch_power=1, etch_gold=0, etch_tone=.45, etch_not=[], brocade=None, brocade_size=.17, brocade_power=.35, brocade_colour=None, shapes=[], lift=1, gloss=0, folds=1, stitch=1, old_metal=.30, inlay=None, inlay_light=0, wear=1, dirt=1, dents=1, scratches=1, edge=None, grime=[.10, .075, .05], cover=.55, relief=1, seed=1, even=.6, thread=.0040, weave=1, tool=None, tool_size=.12, tool_power=1, hide=None)
WORN = piece in ("chest", "hands", "feet", "legs", "helm", "hood", "hat"); J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")));
NAME = os.path.basename(os.path.abspath(dst))[:-2]; BASE = J["_of"].get(NAME, NAME); J = J.get(BASE, {});      # _of: a weapon with a folder of its own belongs to a set
C.update(J.get("all", {})); C.update(J.get(piece, {}))
z = dict(np.load(os.path.join(dst, "work", piece + "_fine.npz"))); z["seen"], z["scale"] = (z[k][:z["isl"].max() + 1] for k in ("seen", "scale")); S = int(z["size"]); P, N, old, new, isl, cloth = (z[k] for k in ("P", "N", "old", "new", "isl", "cloth")); dens = float(z["density"]); B = np.load(os.path.join(dst, "work", piece + "_bake.npz"))


@njit(cache=True)
def raster(uv, S):
    who = np.full((S, S), -1, np.int32); bc = np.zeros((S, S, 3), np.float32)
    for t in range(len(uv)):
        a, b, c = uv[t, 0] * S - .5, uv[t, 1] * S - .5, uv[t, 2] * S - .5; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0]))); y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
        for y in range(max(y0, 0), min(y1, S - 1) + 1):
            for x in range(max(x0, 0), min(x1, S - 1) + 1):
                if abs(d) < 1e-9: l0 = l1 = l2 = 1 / 3
                else: l0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d; l1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d; l2 = 1 - l0 - l1
                if l0 >= -1e-4 and l1 >= -1e-4 and l2 >= -1e-4: who[y, x] = t; bc[y, x, 0] = l0; bc[y, x, 1] = l1; bc[y, x, 2] = l2
                elif who[y, x] < 0 and abs(d) < 1e-9: who[y, x] = t; bc[y, x] = 1 / 3
    return who, bc


who, bc = raster(new.astype(np.float64), S); inside = who >= 0; near = nd.distance_transform_edt(~inside, return_distances=False, return_indices=True); W = who[near[0], near[1]]; bc = bc[near[0], near[1]]      # outside an island: its nearest pixel, so nothing bleeds
mixv = lambda A: (A[W] * bc[..., None]).sum(2); pos, nor, ouv = mixv(P), mixv(N), mixv(old); I = isl[W]; soft = cloth[W]
# how the old picture lies in the new one: for turning the old normals
e1, e2, u1, u2 = new[:, 1] - new[:, 0], new[:, 2] - new[:, 0], old[:, 1] - old[:, 0], old[:, 2] - old[:, 0]; det = u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]; k = np.where(np.abs(det) > 1e-12, det, 1)[:, None]
ax, ay = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / k, (e2 * u1[:, :1] - e1 * u2[:, :1]) / k; ax[np.abs(det) < 1e-12] = [1, 0]; ay[np.abs(det) < 1e-12] = [0, 1]; ax /= np.linalg.norm(ax, axis=1)[:, None] + 1e-9; ay /= np.linalg.norm(ay, axis=1)[:, None] + 1e-9; ax, ay = ax[W], ay[W]
def pic(n, d=None):
    f = os.path.join(src, "tex_src", piece, n)
    if not os.path.exists(f) and d: f = os.path.join(src, "tex_src", piece, d)
    q = np.load(f) if f.endswith("npy") else np.asarray(Image.open(f).convert("RGB"), np.float32)[::-1] / 255; h, w = q.shape[:2]; return np.stack([nd.map_coordinates(q[..., i], [ouv[..., 1] * h - .5, ouv[..., 0] * w - .5], order=1, mode="nearest") for i in range(q.shape[2] if q.ndim > 2 else 1)], -1)
base, on, met, rou = pic("base_painted.png", "base_color.png"), pic("normal.png") * 2 - 1, pic("metallic.png")[..., 0], pic("roughness.png")[..., 0]; emi = pic("emissive_linear.npy") if os.path.exists(os.path.join(src, "tex_src", piece, "emissive_linear.npy")) else np.zeros((S, S, 3), np.float32)
occ, bn = B["occ"].astype(np.float32), B["nrm"].astype(np.float32) * 2 - 1; far, close, edge = occ[..., 0], occ[..., 1], 1 - occ[..., 2]; print("PAINT read %.0f s" % (time.time() - T0))
if piece in ("chest", "chest_fem"): arm_ = np.clip((np.abs(pos[..., 0]) - .110) / .030, 0, 1) * np.clip((.36 - np.abs(pos[..., 0])) / .04, 0, 1) * np.clip((pos[..., 2] - 1.13) / .04, 0, 1); far, close = (np.maximum(q, .62 * arm_) for q in (far, close))      # the shade is baked with the arms down: under a raised arm (bow) sleeve and armhole were black
# ---- noise in space: goes over seams
rng = np.random.default_rng(C["seed"]); G = [rng.random((64, 64, 64)).astype(np.float32) for _ in range(3)]
def noise(size, g=0, stretch=(1, 1, 1)): q = pos / size * np.array(stretch); return nd.map_coordinates(G[g], [(q[..., i] + 7.3 * i) for i in range(3)], order=1, mode="grid-wrap", output=np.float32)
def fbm(size, g=0, n=4): return sum(noise(size / 2 ** i, (g + i) % 3) / 2 ** i for i in range(n)) / sum(1 / 2 ** i for i in range(n))
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# ---- what each surface is made of (kinds.py): by the place its triangles had in the old picture
import subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit3")); import places
f = os.path.join(dst, "work", piece + "_kinds.json")
if not os.path.exists(f): open(f, "w").write(subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kinds.py"), src if os.path.exists(os.path.join(src, "tex.py")) else os.path.join(os.path.dirname(os.path.abspath(src)), BASE), piece], capture_output=True, text=True).stdout.strip().split("\n")[-1] or "{}")
KN = json.load(open(f)); PLACES = KN.pop("_places", None); KN.update(C.get("kinds", {})); tc = old.mean(1); charm = np.zeros(len(tc), bool)
if os.path.isdir(os.path.join(src, "work", "strip")) and piece != "chest": import graft_places; charm = tc[:, 1] < graft_places.H; tc[:, 1] = (tc[:, 1] - graft_places.H) / (1 - graft_places.H)      # charms were added below, the old picture squeezed above them
PL = PLACES or places.of(piece); far_ = np.stack([np.maximum(np.maximum(x0 - tc[:, 0], tc[:, 0] - x1), 0) + np.maximum(np.maximum(y0 - tc[:, 1], tc[:, 1] - y1), 0) for x0, y0, x1, y1 in PL.values()], 1); kt = np.array([KN.get(k_, "set") for k_ in PL], dtype="U12")[far_.argmin(1)]; kt[charm] = "charm"
if C.get("by_colour"):                                               # a sculpted piece without a painter's layout: each surface by its colour and shine in the old picture (over its whole triangles, most of an island decides nothing)
    q_ = lambda f_, m_: np.asarray(Image.open(os.path.join(src if os.path.exists(os.path.join(src, "tex_src", piece, f_)) else src.replace("_soft", ""), "tex_src", piece, f_)).convert(m_).resize((1024, 1024), Image.BOX), np.float32) / 255; a_, m_ = q_("base_color.png", "RGB"), q_("metallic.png", "L"); x_, y_ = np.clip((tc[:, 0] * 1024).astype(int), 0, 1023), np.clip(((1 - tc[:, 1]) * 1024).astype(int), 0, 1023); c_, m_ = a_[y_, x_], m_[y_, x_]; warm = c_[:, 0] - c_[:, 2]
    kt = np.where(m_ > .5, np.where(warm > .18, "rim", "metal"), np.where((c_.max(1) > .97) & (warm > .3), "glow", np.where(warm > .10, "hide", "cloth"))).astype("U12")
    if isinstance(C["by_colour"], list): D_ = np.stack([((c_ - np.array(p_[1:])) ** 2).sum(1) for p_ in C["by_colour"]], 1); kt = np.where(m_ > .5, kt, np.array([p_[0] for p_ in C["by_colour"]], dtype="U12")[D_.argmin(1)]).astype("U12")      # [[kind, r, g, b], ...]: the nearest sample
def of(*names): return np.isin(kt, names)[W].astype(np.float32)
TEXT, HIDE_, SEWN = of("cloth", "lit_cloth", "knit"), of("hide"), of("cloth", "lit_cloth", "hide"); STILL = 1 - of("glow", "aurora", "coals", "ice", "jelly", "wing"); print("PAINT settings", sorted(set(J.get("all", {})) | set(J.get(piece, {})))); print("PAINT made of", ", ".join("%s %d" % (k_, n) for k_, n in zip(*np.unique(kt, return_counts=True))))
px = 1 / (dens * z["scale"][I]); hard = met > .5; h = np.zeros((S, S), np.float32)
# ---- plates: islands of metal wide enough to take a cut border
idx = np.arange(isl.max() + 1); lab = np.where(inside, I + 1, 0); np.seterr(invalid="ignore", divide="ignore"); import warnings; warnings.filterwarnings("ignore"); share = nd.mean(hard.astype(np.float32), lab, idx + 1); D = np.zeros((S, S), np.float32)
Q = np.round(P, 4); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; ea = np.concatenate([Q[:, a] for a in (0, 1, 2)]); eb = np.concatenate([Q[:, a] for a in (1, 2, 0)]); sw = (ea[:, 0] * 7 + ea[:, 1] * 131 + ea[:, 2] * 1009) > (eb[:, 0] * 7 + eb[:, 1] * 131 + eb[:, 2] * 1009); ek = np.where(sw[:, None], np.concatenate([eb, ea], 1), np.concatenate([ea, eb], 1))
_, ei = np.unique(ek, axis=0, return_inverse=True); ei = ei.ravel(); nT = len(P); tri = np.tile(np.arange(nT), 3); o_ = np.argsort(ei, kind="stable"); ends = np.ones(nT * 3, bool); cutsat = np.flatnonzero(np.diff(ei[o_])) + 1
for g in np.split(o_, cutsat):                                       # an edge goes on when another triangle leaves it in nearly the same direction
    if len(g) > 1: d_ = fn[tri[g]] @ fn[tri[g]].T; np.fill_diagonal(d_, -1); ends[g[d_.max(1) > .55]] = False
ends = ends.reshape(3, nT); boxes = nd.find_objects(lab); byisl = np.argsort(isl, kind="stable"); first = np.searchsorted(isl[byisl], np.arange(isl.max() + 2))
for i in range(len(boxes)):                                          # metres from each point to the true end of its own surface
    if boxes[i] is None: continue
    T = byisl[first[i]:first[i + 1]]; by, bx = [slice(max(q.start - 2, 0), min(q.stop + 2, S)) for q in boxes[i]]; seed = np.ones((by.stop - by.start, bx.stop - bx.start), bool); k = 1 / (dens * z["scale"][i])
    for e in range(3):
        for t in T[ends[e, T]]:
            a, b = new[t, e] * S - .5, new[t, (e + 1) % 3] * S - .5; n = int(np.abs(b - a).max() * 1.5) + 2; q = a + (b - a) * np.linspace(0, 1, n)[:, None]; seed[np.clip(np.round(q[:, 1]).astype(int) - by.start, 0, seed.shape[0] - 1), np.clip(np.round(q[:, 0]).astype(int) - bx.start, 0, seed.shape[1] - 1)] = False
    q = nd.distance_transform_edt(seed) * k if not seed.all() else np.full(seed.shape, .2); own_ = lab[by, bx] == i + 1; D[by, bx][own_] = q[own_]
gone = np.zeros((S, S), bool)
if C.get("cutout") and piece == "chest" and os.path.exists(os.path.join(dst, "work", "chest_soft.npz")):      # cutout: [shape, width, depth]: the lower edge of the hanging cloth cut to a shape; every measure from an edge then counts from the cut
    z_ = np.load(os.path.join(dst, "work", "chest_soft.npz")); how, cw, cd = C["cutout"][:3]; r_ = np.random.default_rng(C["seed"] + 5)
    for i_ in range(int(z_["count"])):
        P_, U_ = z_["P%d" % i_].astype(float), z_["U%d" % i_].astype(float); across = np.linalg.norm(np.diff(P_, axis=1), axis=2); W_ = across[-1].sum()
        if W_ < .09 or P_.shape[0] < 6: continue
        down = np.linalg.norm(np.diff(P_, axis=0), axis=2); down = np.concatenate([np.cumsum(down[::-1], 0)[::-1], 0 * down[:1]]); X_ = np.concatenate([np.zeros((len(P_), 1)), np.cumsum(across, 1)], 1); X_ = X_ / X_[:, -1:]
        m_ = min(len(P_) - 1, int((down[:, 0] < .16).sum())); up = lambda a: nd.zoom(a[-m_ - 1:], (m_ * 60 / (m_ + 1), 1500 / P_.shape[1]), order=1, grid_mode=False)
        u_, v_, dn, xs = up(U_[..., 0]), up(U_[..., 1]), up(down), up(X_); n_ = max(int(round(W_ / cw)), 1); t = np.mod(xs * n_, 1) - .5; j_ = np.clip((xs * n_).astype(int), 0, n_ - 1); a2 = np.abs(2 * t); ln = r_.uniform(.0, .45, n_)[j_]
        cut_ = {"scallop": lambda: 1 - np.sqrt(np.clip(1 - a2 ** 2, 0, 1)), "point": lambda: a2, "petal": lambda: a2 ** 3, "tongue": lambda: np.clip(ln + (1 - ln) * np.abs(2 * (t + .10 * np.sin(j_ * 2.4))) ** 1.25, 0, 1),
                "torn": lambda: np.clip(.55 * np.interp(xs, np.linspace(0, 1, n_ * 2 + 1), r_.random(n_ * 2 + 1)) + .35 * np.interp(xs, np.linspace(0, 1, n_ * 9 + 1), r_.random(n_ * 9 + 1)) + .5 * (np.interp(xs, np.linspace(0, 1, n_ * 5 + 1), r_.random(n_ * 5 + 1)) > .86), 0, 1)}[how]() * cd
        q_ = np.zeros((S, S), bool); y_, x_ = np.clip((v_ * S).astype(int), 0, S - 1), np.clip((u_ * S).astype(int), 0, S - 1); g_ = dn < cut_; q_[y_[g_], x_[g_]] = True; gone |= nd.binary_closing(q_, iterations=2) | q_
    gone &= inside
    for i in np.unique(I[gone]):
        by, bx = [slice(max(q.start - 2, 0), min(q.stop + 2, S)) for q in boxes[i]]; own_ = lab[by, bx] == i + 1; q = nd.distance_transform_edt(~(gone[by, bx] & own_)) / (dens * z["scale"][i]); D[by, bx][own_] = np.minimum(D[by, bx][own_], q[own_])
    print("PAINT cut the hems: %.2f%% of the picture" % (100 * gone.mean()))
wide = nd.maximum(D, lab, idx + 1); lit = z["seen"] > .12; share = np.nan_to_num(share); smith = nd.mean(of("metal", "rust", "porcelain", "rim", "void", "set", "shell") * inside, lab, idx + 1) > .5; ok = ((share > .7) | (nd.mean(of("porcelain") * inside, lab, idx + 1) > .5)) & smith & (wide > C.get("border_from", .016)) & lit; plate = ok[I]; cut = np.zeros_like(h); print("PAINT %d plates take a border" % ok.sum())
if plate.any() and C["engrave"]:
    k = np.clip(wide[I] / .045, .55, 1.25); d = D / k; line = lambda c, w: np.exp(-((d - c) / w) ** 2)
    # along the border: how far round the island's middle line, from the direction to its edge
    gy, gx = np.gradient(nd.gaussian_filter(D / px, 2)); run = np.where(np.abs(gx) > np.abs(gy), np.arange(S)[:, None], np.arange(S)[None]) * px / k; w = 2 * np.pi * run / .022; mid = .0125; y = (d - mid) / .0042
    vine = np.exp(-((y - .62 * np.sin(w)) / .23) ** 2); curl = np.exp(-(((np.hypot((np.mod(run / .011 + .5, 1) - .5) * .011 / .0042 * 1.0, y + .50 * np.sign(np.sin(w))) - .36) / .16) ** 2)); motif = np.maximum(vine, .85 * curl) * (np.abs(y) < 1.25)
    cut = np.maximum(np.maximum(line(.0068, .0006), line(.0185, .0006)), motif * .9) * plate * st(wide[I], .016, .022) * (d < .021); cut = np.maximum(cut, line(.0045, .00035) * plate * .6); h -= cut * .00042 * C["engrave"]; h -= st(D, .0050, .0062) * (1 - st(D, .0062 * k + .0125, .0074 * k + .0125)) * .00010 * plate
field = np.zeros_like(h); inner = plate * st(D, .0205 * np.clip(wide[I] / .045, .55, 1.25), .0265 * np.clip(wide[I] / .045, .55, 1.25)); front = pos[..., 1] < np.where(np.abs(pos[..., 0]) < .4, .02, 9)
for f in C["shapes"]:                                                # large shapes hammered into the plates: rays round a point, ribs across, scales, a middle ridge
    kd, dp = f["kind"], f.get("depth", .003); on_ = inner * (st(nor[..., 1] * (-1 if f.get("side", "front") == "front" else 1), -.1, .25) if "c" in f or "side" in f else 1); x, zz = pos[..., 0], pos[..., 2]
    if "box" in f: b_ = f["box"]; on_ = on_ * st(x if not f.get("both") else np.abs(x), b_[0] - .008, b_[0] + .008) * (1 - st(x if not f.get("both") else np.abs(x), b_[1] - .008, b_[1] + .008)) * st(zz, b_[2] - .008, b_[2] + .008) * (1 - st(zz, b_[3] - .008, b_[3] + .008))
    if kd == "rays": ang = np.arctan2(x - f["c"][0], zz - f["c"][1]); rad = np.hypot(x - f["c"][0], zz - f["c"][1]); t = np.abs(np.mod(ang / (2 * np.pi) * f.get("n", 24), 1) - .5) * 2; on_ = on_ * st(rad, f.get("in", .1), f.get("in", .1) + .03); q = (1 - t) ** .8 * np.clip(rad / .15, .3, 1.6)
    elif kd == "ribs": t = np.abs(np.mod((zz + f.get("arc", 0) * np.abs(x)) / f.get("size", .03), 1) - .5) * 2; q = np.sqrt(np.clip(1 - t ** 2, 0, 1))
    elif kd == "scales":
        sz = f.get("size", .03); a_ = np.arctan2(x, -pos[..., 1]) * .19 if not f.get("limb") else np.arctan2(pos[..., 1] - .08, x) * .06; q = np.zeros_like(h); row = np.floor(zz / sz * 1.35)
        for o in (0, 1): rr = row + o; cx = (np.floor(a_ / sz + .5 * np.mod(rr, 2)) + .5 - .5 * np.mod(rr, 2)) * sz; cz = (rr + 1) * sz / 1.35; g_ = np.hypot((a_ - cx) / (sz * .60), (zz - cz) / (sz * .98)); in_ = (g_ < 1) & (zz < cz + sz * .02); q = np.where(in_ & (q == 0), .35 + .65 * (1 - np.clip((cz - zz) / sz, 0, 1)) * 0 + .65 * np.clip((cz - zz) / sz, 0, 1) * np.sqrt(np.clip(1 - ((a_ - cx) / (sz * .62)) ** 2, 0, 1)), q)
    else: q = np.exp(-np.abs(x - f.get("x", 0)) / f.get("size", .02))
    field += on_ * dp * (nd.gaussian_filter(q, 1.2) - .5)
h += field; etch = np.zeros_like(h)
lo2, hi2 = (np.stack([f(ouv[..., i], lab, idx + 1) for i in (0, 1)], -1) for f in (nd.minimum, nd.maximum)); mu, mv = (np.zeros(len(idx)) for _ in "uv"); w_ = np.abs(det) * 1.0
for q, a, b in ((mu, e1 * 0, 0), (mv, e2 * 0, 1)):                    # metres for one step along each side of the old picture
    g_ = (new[:, 1] - new[:, 0]) * u2[:, 1 - b:2 - b] - (new[:, 2] - new[:, 0]) * u1[:, 1 - b:2 - b]; q[:] = np.bincount(isl, np.linalg.norm(g_, axis=1), len(idx)) / np.maximum(np.bincount(isl, w_, len(idx)), 1e-12) * S / (dens * z["scale"])
ou, ov = (ouv[..., 0] - (lo2[I, 0] + hi2[I, 0]) / 2) * mu[I], (ouv[..., 1] - (lo2[I, 1] + hi2[I, 1]) / 2) * mv[I]
def ornament(name, size): q = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ornaments", name + ".png")), np.float32) / 255; t = np.abs(np.mod(ou / size + .5, 1) - .5) * 2; return nd.map_coordinates(q, [np.mod(-ov / size, 1) * 1024, t * 511], order=1, mode="grid-wrap")
if C["etch"]:                                                        # an ornament bitten into the middle of the plates, mirrored about each plate's own middle
    etch = ornament(C["etch"], C["etch_size"]) * inner * st(wide[I], .028, .040) * (.55 + .45 * st(noise(.10, 2), .30, .46)) * C["etch_power"]; etch = etch * np.prod([st(np.hypot(pos[..., 0] - x_, pos[..., 2] - z_), r_, r_ + .004) for x_, z_, r_ in C["etch_not"]] or [np.ones_like(h)], 0).astype(np.float32); h += etch * .00040; cut = np.maximum(cut, etch * .8 * C["etch_gold"])
if C.get("by_colour") and C["etch"]:                                 # a sculpt's islands are not its plates: how far each point of steel is, in space, from the gold that can be seen; the ornament runs round the body
    from scipy.spatial import cKDTree
    is_ = (of("metal") > .5) & inside; no = pos[(of("rim", "glow") > .5) & inside & lit[I]][::5]; at_ = np.argwhere(is_); d3 = np.zeros_like(h); d3[is_] = cKDTree(no).query(pos[is_], workers=4, distance_upper_bound=.08)[0].clip(0, .08); side_ = np.abs(pos[..., 0]) > C["torso"]; cx = np.where(side_, np.sign(pos[..., 0]) * (C["torso"] + .06), 0) if piece == "chest" else np.sign(pos[..., 0]) * C["torso"]; cy = .02
    ou, ov = np.arctan2(pos[..., 0] - cx, -(pos[..., 1] - cy)) * np.where(side_, .11, .17) if piece == "chest" else np.arctan2(pos[..., 0] - cx, -(pos[..., 1] - cy)) * .08, pos[..., 2]
    if piece == "hands":                                              # round each forearm, along it
        for sg in (-1, 1):
            w_ = np.sign(pos[..., 0]) == sg; q_ = pos[is_ & w_][::5]; c_ = q_.mean(0); ax = np.linalg.svd(q_[::7] - c_, full_matrices=False)[2][0]; ax = ax * np.sign(ax[2]); e1 = np.cross(ax, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); r_ = pos - c_; ov = np.where(w_, r_ @ ax, ov); ou = np.where(w_, np.arctan2(r_ @ e1, r_ @ e2) * .055, ou)
    if piece in ("helm", "hood", "hat"): ou = np.arctan2(pos[..., 0], -(pos[..., 1] - .01)) * .11
    etch = ornament(C["etch"], C["etch_size"]) * st(d3, .013, .019) * C["etch_power"]; h -= etch * .00045; line_ = np.maximum(st(np.abs(d3 - .0085), .0016, .0009), .8 * st(np.abs(d3 - .0050), .0009, .0005)); h -= line_ * .0005; cut = np.maximum(cut, np.maximum(etch * C["etch_gold"], line_))
carve = np.zeros_like(h)
if C.get("carve"):                                                   # carve: [ornament, size]: scratched into bone and rubbed with soot, two lines along the edge
    on_ = of("bone") * lit[I] * st(wide[I], .009, .013); q = np.maximum(st(np.abs(D - .0035), .0011, .0005), .8 * st(np.abs(D - .0060), .0007, .0003)); carve = np.maximum(ornament(C["carve"][0], C["carve"][1]) * st(D, .0075, .0090), q) * on_; h -= carve * .00045
weave = np.zeros_like(h); hem = np.zeros_like(h); hem_in = np.zeros_like(h)
if piece == "legs": C["hem"] = None                                   # on trousers the one edge wide enough is the crotch: a medallion on the seat
if C.get("hem"):                                                     # hem: a sewn band along the edge of every wide piece of cloth, as on the cloaks: two cords and a small ornament between them. [ornament, r, g, b, width]
    w_ = C["hem"][4] if len(C["hem"]) > 4 else .026; a_, b_ = .011, .011 + w_; on_ = of("cloth", "lit_cloth") * lit[I] * st(wide[I], b_ + .010, b_ + .022)
    cord = np.maximum(st(np.abs(D - a_), .0021, .0012), st(np.abs(D - b_), .0021, .0012)); hem_in = st(D, a_, a_ + .001) * st(D, b_, b_ - .001) * on_
    hem = np.maximum(cord * on_, ornament(C["hem"][0], w_ * 1.9) * st(D, a_ + .003, a_ + .004) * st(D, b_ - .003, b_ - .004) * on_); h += nd.gaussian_filter(hem, .6) * .0006
if C["brocade"] and piece in ("chest", "hood", "hat"): weave = ornament(C["brocade"], C["brocade_size"]) * of("cloth", "lit_cloth") * lit[I] * st(wide[I], .045, .06) * (st(D, .010, .013) if not C.get("hem") else st(D, .040, .045)); h += weave * .00035
q = st(1 - bn[..., 2] / np.maximum(np.linalg.norm(bn, axis=-1), 1e-6), .012, .05); edge = edge * np.where(wide[I] > .016, np.maximum(1 - st(D, .006, .010), nd.gaussian_filter(q, 2)), 1)        # inside a wide plate only a real crease is an edge, not a lining that lies close behind it
flat_ = np.nan_to_num(nd.median(edge, lab, idx + 1)); flat_[wide < .004] *= .5; q = st(edge, .04, .22)[..., None]; bn = bn * q + np.array([0, 0, 1]) * (1 - q); edge = np.clip((edge - flat_[I]) / np.maximum(1 - flat_[I], .15), 0, 1); edge = np.clip(edge - .9 * nd.gaussian_filter(edge, 14), 0, 1) * 1.15        # an edge is a line: a broad patch is only where plates touch. A thin plate is not one great edge; where a plate only touches what lies under it nothing is rounded
thread = np.zeros_like(h); LINEN = of("cloth", "lit_cloth")
if LINEN.any() and C["thread"]:                                      # woven anew, one thread size everywhere: the old weave was stretched wherever its patch was
    p_ = C["thread"]; a_ = np.abs(nor); pick = a_.argmax(-1); u = np.where(pick == 0, pos[..., 1], pos[..., 0]) / p_; v = np.where(pick == 2, pos[..., 1], pos[..., 2]) / p_; u, v = u + .22 * (noise(.05, 0) - .5), v + .22 * (noise(.05, 1) - .5); odd = (np.floor(u) + np.floor(v)) % 2 > 0; fu, fv = np.mod(u, 1), np.mod(v, 1); warp, weft = np.sin(np.pi * fu) ** .7 * (.55 + .45 * np.sin(np.pi * fv)), np.sin(np.pi * fv) ** .7 * (.55 + .45 * np.sin(np.pi * fu)); thread = np.where(odd, warp, weft) * LINEN * (1 - m_ if (m_ := st(met, .4, .7)) is not None else 1); h += thread * .11 * p_ * C["weave"]
# ---- dents of the hammer, blows, scratches, on metal only
m = st(met, .4, .7)
if C["dents"]: h += m * C["dents"] * ((fbm(.055, 0) - .5) * .0012 * (~plate * .5 + plate) + (fbm(.012, 1, 3) - .5) * .00026); q = noise(.021, 2); h -= m * C["dents"] * st(q, .80, .95) * .00055
scr = np.zeros_like(h)
if C["scratches"]:
    for a, sz, g in ((.4, .0045, 0), (1.2, .0060, 1), (2.3, .0040, 2)): u, v = np.cos(a) * pos[..., 0] + np.sin(a) * pos[..., 2], -np.sin(a) * pos[..., 0] + np.cos(a) * pos[..., 2] + pos[..., 1] * .6; q = nd.map_coordinates(G[g], [u / .055 + 3, v / .0011, np.full_like(u, 5.5 + a)], order=1, mode="grid-wrap"); scr = np.maximum(scr, st(q, .90, .985) * st(noise(.05, g), .52, .68))
    scr *= m; h -= scr * .00010 * C["scratches"]
if HIDE_.any():                                                      # leather: grain, creases, and an ornament pressed into the wide pieces
    q = np.abs(noise(.0042, 0) - noise(.0042, 1)); h -= HIDE_ * st(.10 - q, 0, .10) * .00016; q = np.abs(fbm(.045, 1, 3) - .5); h -= HIDE_ * st(.022 - q, 0, .022) * .00045
    if C["tool"]: tooled = ornament(C["tool"], C["tool_size"]) * HIDE_ * lit[I] * st(wide[I], .028, .040) * st(D, .010, .014) * C["tool_power"]; h -= tooled * .00060
tooled = tooled if C["tool"] and HIDE_.any() else np.zeros_like(h)
drape = TEXT * (1 - m) * (1 - st(edge, .5, .8)); fold = np.zeros_like(h)
if C["folds"] and WORN:                                                       # cloth hangs in long folds, deeper towards the hem; sleeves crease across
    a = np.arctan2(pos[..., 0], -pos[..., 1]); hang = st(1.10 - pos[..., 2], 0, .45); q = lambda f, g, lz: nd.map_coordinates(G[g], [a * f + 9, pos[..., 2] / lz + 3 * noise(.3, 2), np.full_like(a, 4.5 + f)], order=1, mode="grid-wrap"); r_ = np.hypot(pos[..., 0], pos[..., 1])
    fold = hang * ((nd.gaussian_filter(q(5.5, 0, .55), 2) - .5) * .040 + (nd.gaussian_filter(q(13, 1, .30), 2) - .5) * .015); arm = 1 - hang; fold = fold + arm * (nd.gaussian_filter(fbm(.055, 1, 2), 2) - .5) * .018; fold *= drape * C["folds"] * st(wide[I], .02, .05); h += fold
sew = np.zeros_like(h)
if C["stitch"]:
    gy, gx = np.gradient(nd.gaussian_filter(D / px, 2)); run2 = np.where(np.abs(gx) > np.abs(gy), np.arange(S)[:, None], np.arange(S)[None]) * px; t = np.abs(np.mod(run2 / .0085, 1) - .5) * 2; band_ = (SEWN > .5) & (share[I] < .35) & (wide[I] > .010) & lit[I]
    sew = np.exp(-((D - .0055) / .0009) ** 2) * st(.72 - t, 0, .16) * band_ * C["stitch"]; h += sew * .00055; h -= np.exp(-((D - .0055) / .0016) ** 2) * band_ * .00025 * C["stitch"]
nick = edge * st(fbm(.010, 2, 3), .50, .64); h -= m * nick * .00045 * C["wear"]
# ---- one normal map: old pattern (turned), rounded edges, new relief
dy, dx = np.gradient(nd.gaussian_filter(h, .55)); same = lab == nd.minimum_filter(lab, 3); dx, dy = (np.where(same & inside, q, 0) / px * C["relief"] for q in (dx, dy)); ox, oy = on[..., 0] * ax[..., 0] + on[..., 1] * ay[..., 0], on[..., 0] * ax[..., 1] + on[..., 1] * ay[..., 1]; keep = np.where(hard, C["old_metal"], .8) * (1 - .85 * LINEN * (C['thread'] is not None))
nx, ny, nz = bn[..., 0] - dx + ox / np.maximum(on[..., 2], .3) * keep, bn[..., 1] - dy + oy / np.maximum(on[..., 2], .3) * keep, np.maximum(bn[..., 2], .25); L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nm = np.stack([nx, ny, nz], -1) / L[..., None]
# ---- colour and polish
lin = np.clip(base, 0, 1) ** 2.2; smooth = of('metal', 'rust') * C['even'] * (emi.max(-1) < .02)      # the old picture's clouds on metal give way to the plate's own colour
if smooth.any(): mean_ = np.stack([nd.median(lin[..., i], lab, idx + 1) for i in range(3)], -1); mean_ = np.nan_to_num(mean_); lin = lin * (1 - smooth[..., None]) + mean_[I] * smooth[..., None]; rou = rou * (1 - smooth) + np.nan_to_num(nd.median(rou, lab, idx + 1))[I] * smooth
e1_, e2_ = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; ax_ = e1_ / np.maximum(np.linalg.norm(e1_, axis=1, keepdims=True), 1e-9); x2_ = (e2_ * ax_).sum(1); y2_ = np.linalg.norm(e2_ - ax_ * x2_[:, None], axis=1); x1_ = np.linalg.norm(e1_, axis=1)      # how tightly the old picture lay on the surface, in its loosest direction
u1_, u2_ = old[:, 1] - old[:, 0], old[:, 2] - old[:, 0]; ja = u1_ / np.maximum(x1_, 1e-7)[:, None]; jb = (u2_ - ja * x2_[:, None]) / np.maximum(y2_, 1e-7)[:, None]; q_ = (ja ** 2).sum(1) + (jb ** 2).sum(1); d_ = np.abs(ja[:, 0] * jb[:, 1] - ja[:, 1] * jb[:, 0]); low_ = np.sqrt(np.maximum(q_ / 2 - np.sqrt(np.maximum(q_ ** 2 / 4 - d_ ** 2, 0)), 0)); ar_ = x1_ * y2_; loose = np.zeros(len(P))
woven = np.isin(kt, ("cloth", "lit_cloth")); plain_ = np.zeros((len(P), 3), np.float32)
for r_ in np.unique(isl[woven]):      # smeared cloth is painted plain, in the colour most of its surface has
    m_ = woven & (isl == r_); o_ = np.argsort(low_[m_]); med = low_[m_][o_][np.searchsorted(np.cumsum(ar_[m_][o_]), ar_[m_].sum() * .6).clip(0, m_.sum() - 1)]; loose[m_] = 1 - np.clip((low_[m_] / max(med, 1e-9) - .30) / .30, 0, 1)
    t_ = m_[W] & (inside > 0) & (loose[W] < .1)
    if t_.sum() > 50: plain_[m_] = np.median(lin[t_], 0)
    else: loose[m_] = 0
smear = nd.gaussian_filter((loose[W] * inside).astype(np.float32), 5) / np.maximum(nd.gaussian_filter(inside.astype(np.float32), 5), 1e-3); lin = lin * (1 - smear[..., None]) + plain_[W] * smear[..., None] if loose.any() else lin; print("PAINT %.1f%% of the surface was smeared" % (100 * (ar_ * loose).sum() / ar_.sum()))
big_ = np.clip((dens * z["scale"][isl]) / np.maximum(low_ * Image.open(os.path.join(src, "tex_src", piece, "base_color.png")).size[0], 1), 0, 9); blur_ = nd.gaussian_filter(np.where(inside > 0, np.clip((big_[W] - 1.3) / 1.7, 0, 1), 0).astype(np.float32), 4) * (1 - LINEN) * STILL      # where the old picture is drawn larger than it is sharp, new grain: speckle, pores and fine streaks
grain_ = (.5 * noise(.0032, 0) + .3 * noise(.0014, 1) + .2 * noise(.008, 2)) - .5; pore = st(noise(.0022, 1), .74, .86) * of("bone", "shell", "wood", "nacre", "hide", "coral_", "rust"); soft_ = np.where(met > .5, .35, 1.) * blur_; lin = lin * (1 + 1.1 * grain_ * soft_ - .30 * pore * soft_)[..., None]; h += (.00022 * grain_ - .00030 * pore) * soft_
if LINEN.any() and C["thread"]:                                      # the old threads' light and dark smoothed away inside each surface, colours and stripes kept
    g_ = inside.astype(np.float32) * LINEN; q = nd.gaussian_filter(g_, 3.0) + 1e-4; ln = lin.mean(-1); flat2 = nd.gaussian_filter(ln * g_, 3.0) / q; gain = np.clip((flat2 + .01) / (ln + .01), .4, 2.5) * (.80 + .34 * thread); lin = lin * (1 - LINEN[..., None]) + lin * gain[..., None] * LINEN[..., None]
if C["hide"] and HIDE_.any():                                         # the wide leather pieces (calf, heel) in the set's own leather; straps keep theirs
    q = (HIDE_ * st(wide[I], .022, .034) * (1 - m))[..., None] * .85; k_ = lin.mean(-1, keepdims=True); lin = lin * (1 - q) + q * np.array(C["hide"]) * np.clip(k_ / max(float(np.median(k_[q > .5])) if (q > .5).any() else 1., 1e-4), .55, 1.6)
lum = lin.mean(-1); big, small = fbm(.16, 1), fbm(.020, 0); lin *= (.78 + .44 * big)[..., None] * np.where(met > .5, C["lift"], 1)[..., None]; hollow = np.clip((1 - close) * 1.5 + cut * .75 + np.clip(-nd.gaussian_laplace(-h, 1.5) * 0, 0, 1), 0, 1)
bare = np.array(C["edge"]) ** 2.2 if C["edge"] else None; own = lin / np.maximum(lin.max(-1, keepdims=True), 1e-4); tint = lin.max(-1) - lin.min(-1); tint = st(tint / np.maximum(lin.max(-1), 1e-4), .35, .65)[..., None]; own = own * (.12 * tint + .45 * (1 - tint)) + (own ** .72) * .88 * tint + .52 * (1 - tint); polish = own * np.clip(lum * 5 + .16, .20, .80)[..., None] if bare is None else np.broadcast_to(bare, lin.shape)
w = np.clip(st(edge, .10, .42) * st(small + .25 * edge, .36, .56) + scr * .5 + m * st(small, .66, .76) * .30, 0, 1) * m * C["wear"] * (1 - hollow * .8); w = np.clip(w, 0, 1); lin = lin * (1 - w[..., None]) + polish * w[..., None]
f = np.clip(st(edge, .12, .5) * st(small, .30, .6), 0, 1) * (1 - m) * np.maximum(SEWN, .4 * STILL) * .35 * C["wear"]; lin = lin * (1 - f[..., None]) + np.clip(lin * 1.6 + .03, 0, 1) * f[..., None]                       # worn cloth and leather go pale
low = st(1.15 - pos[..., 2], 0, 1.0) * (.30 if WORN else .10); dirt = np.clip((hollow * .9 + (1 - far) * .45 + low * .5) * st(big * .5 + small * .7, .34, .74) * C["dirt"], 0, .85) * (.25 + .75 * STILL); g = np.array(C["grime"]) ** 2.2 * 1.6; lin = lin * (1 - dirt[..., None]) + (lin * .22 + g * .5) * dirt[..., None]
q = np.clip(.5 + field / .006, 0, 1); lin *= (1 + (q - .5) * .7 * (field != 0))[..., None]; bro = np.clip(lin * 2.2 + .02, 0, 1) if not C["brocade_colour"] else np.broadcast_to(np.array(C["brocade_colour"]) ** 2.2, lin.shape); w0, w1 = nd.gaussian_filter(lin.mean(-1), 4), bro.mean(-1); q = st(w0 / np.maximum(w1, 1e-3), .40, .70)[..., None] * (0 if C.get("brocade_true") else 1); bro = bro * (1 - q) + lin * (.35 * bro / np.maximum(bro.max(-1, keepdims=True), 1e-3) + .12) * q      # on cloth as pale as the thread the ornament goes darker instead
q = weave[..., None] * np.where(w0 / np.maximum(w1, 1e-3) > .55, max(C["brocade_power"], .45), C["brocade_power"])[..., None]; lin = lin * (1 - q) + bro * q; valley = np.clip(.5 + fold / .016, 0, 1); lin *= (.62 + .55 * valley)[..., None] * drape[..., None] + 1 - drape[..., None]; q = sew[..., None] * .8; lin = lin * (1 - q) + np.clip(lin * 1.5 + .10, 0, .8) * q
shade = (.50 + .50 * np.clip(far * 1.15, 0, 1)) * (.52 + .48 * np.clip(close * 1.1, 0, 1)); lin *= shade[..., None]; lin *= (1 - .55 * cut)[..., None]; lin *= (1 - .45 * tooled)[..., None]
rou = np.clip(rou + (small - .5) * .22 + (big - .5) * .12 - w * .16 + dirt * .30 + cut * .12 - m * C["gloss"] - weave * .14, .16, .97); met = met * (1 - .75 * dirt)
q = (etch * C["etch_tone"])[..., None]; lin = lin * (1 - q) + np.clip(polish * .55 * shade[..., None], 0, 1) * q; rou = np.clip(rou - etch * .10 * C["etch_tone"] / .45, .16, 1)
if C.get("fur_tone"):                                                # a wolf is not one grey: darker saddles, pale and brown patches, tuft by tuft
    f_ = of("pelt"); g_ = C["fur_tone"] * (.75 * (noise(.11, 0) - .5) + .55 * (noise(.030, 1) - .5) + .35 * (noise(.008, 2) - .5)) * 2.2; w_ = st(noise(.087, 2), .50, .70) * .5 * C["fur_tone"]; lin = lin * (1 + f_ * g_)[..., None].clip(.35, 2.2) * (1 + (f_ * w_)[..., None] * np.array([.55, .22, -.12], np.float32))
if C.get("clean"):                                                   # clean: [kinds]: what the old picture had painted on these surfaces (stretched by now) is taken off: colour and light that stand out from their surroundings
    on_ = of(*C["clean"]) * inside; q = nd.gaussian_filter(on_, 24) + 1e-4; low_c = np.stack([nd.gaussian_filter(np.minimum(lin[..., i], .30) * on_, 24) / q for i in range(3)], -1); odd = np.clip(nd.gaussian_filter(st(np.abs(lin - low_c).max(-1) / (low_c.max(-1) + .02), .8, 1.8) * on_, 1.5) * 1.6, 0, 1) * on_
    lin = lin * (1 - odd[..., None]) + low_c * odd[..., None]; emi = emi * (1 - on_[..., None]).astype(np.float32)
if C.get("glaze"):                                                   # glaze: [ornament, size, r, g, b]: painted under the glaze of porcelain, with a brush that runs dry; the old picture's blue is taken off first
    on_ = of("porcelain"); blue = st((lin[..., 2] - lin[..., 0]) / np.maximum(lin[..., 2], 1e-3), .10, .30) * on_; blue = np.clip(nd.gaussian_filter(blue, 1.5) * 1.8, 0, 1); k_ = (1 - blue) * on_ * inside + 1e-4; q = nd.gaussian_filter(k_, 14); clean = np.stack([nd.gaussian_filter(lin[..., i] * k_, 14) / q for i in range(3)], -1); lin = lin * (1 - blue[..., None]) + clean * blue[..., None]
    q = ornament(C["glaze"][0], C["glaze"][1]) * st(D, .0095, .0120) * st(wide[I], .016, .024) * on_ * (1 - st(met, .3, .6)) * (.66 + .34 * st(noise(.022, 1), .30, .62)) * .94; lin = lin * (1 - q[..., None]) + np.array(C["glaze"][2:5], np.float32) ** 2.2 * (.80 + .35 * noise(.012, 2))[..., None] * shade[..., None] * q[..., None]
if C.get("carve"): lin *= 1 - (carve * .84)[..., None] * np.array([1, 1.06, 1.12], np.float32)
if C.get("hem"): lin *= (1 - .30 * hem_in)[..., None]; q = np.clip(hem, 0, 1)[..., None] * .92; th_ = np.array(C["hem"][1:4], np.float32) ** 2.2 * (.80 + .35 * np.clip(np.sin((ou + ov) / .0011), 0, 1))[..., None]; lin = lin * (1 - q) + th_ * q
if C["inlay"]: q = st(cut, .30, .65) * st(big, .18, .36); c = np.array(C["inlay"]) ** 2.2; lin = lin * (1 - q[..., None]) + c * q[..., None] * (.75 + .5 * small[..., None]); met = met * (1 - q) + q; rou = rou * (1 - q) + .34 * q; emi = emi + (q[..., None] * c * C["inlay_light"]).astype(np.float32)
emi = emi * (shade[..., None] * .5 + .5); out = os.path.join(dst, "tex_src", piece)
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(os.path.join(out, n + ".png"), compress_level=3)
save(np.dstack([lin ** (1 / 2.2), 1 - gone.astype(np.float32)]) if gone.any() else lin ** (1 / 2.2), "base_color"); save(nm * .5 + .5, "normal"); save(np.repeat(met[..., None], 3, -1), "metallic"); save(np.repeat(rou[..., None], 3, -1), "roughness"); np.save(os.path.join(out, "emissive_linear.npy"), emi.astype(np.float32)); save(np.clip(emi, 0, 1) ** (1 / 2.2), "emissive")
print("PAINT done %.0f s: %.0f%% covered, wear %.3f, dirt %.3f, cut %.3f" % (time.time() - T0, 100 * inside.mean(), w[inside].mean(), dirt[inside].mean(), cut[inside].mean()))
