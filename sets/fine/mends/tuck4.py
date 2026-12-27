"""python tuck.py <set ...>: the collar of the chest goes inside the neck guard of the set's own head piece, for every way the head turns; only points move, so pictures and the cloth's numbers stay.
<chest the set wears> -> sets/<dir>_h4_f/glb/chest_rigged.glb. Layers keep their order (each direction and height is pressed in as a whole). eclipse: the collar's sun spikes are laid outwards under the helm."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); import gear_paths  # noqa: E402
import json, os, struct, sys
H = (gear_paths.ROOT + "/sets"); sys.path.insert(0, H + "/fine")
import numpy as np, clearance as c
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
NA, Y0, Y1, DY, GAP, LEAST = 72, 1.44, 1.70, .01, .008, .064
NY = int(round((Y1 - Y0) / DY))


def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


F = c.files()
for s in sys.argv[1:]:
    wide = .045 if s == "moonjelly" else 0; soft = s in ("kintsugi", "aurora")      # moonjelly's neck cloth reaches further out than the others' neck guards
    hf, cf, _ = F[s]; P, h, _, piv = c.load(hf, .003)
    pol = lambda X: (np.hypot(X[:, 0], X[:, 2] - piv[2]), np.arctan2(X[:, 0], X[:, 2] - piv[2]))
    cell = lambda X, a: (((X[:, 1] - Y0) / DY).astype(int), ((a + np.pi) / (2 * np.pi) * NA).astype(int) % NA)
    wall = np.full((NY, NA), 9.)      # the nearest the neck guard's own wall comes to the neck, over the poses (what lies nearer than 8 cm is the head piece's inner floor)
    keep = pol(P)[0] > .080
    for yaw, pitch in ((0, 0), (15, 0), (-15, 0), (30, 0), (-30, 0), (45, 0), (-45, 0), (60, 0), (-60, 0), (0, -25), (0, -12), (0, 12), (0, 25)):
        G = c.turn(P, h, piv, yaw, pitch)[keep]; r, a = pol(G); i, j = cell(G, a); q = (i >= 0) & (i < NY) & (r < .19 + wide); np.minimum.at(wall, (i[q], j[q]), r[q])
    r, a = pol(P); i, j = cell(P, a); q = (i >= 0) & (i < NY) & (r < .150); guard = np.zeros((NY, NA)); np.maximum.at(guard, (i[q], j[q]), r[q])      # the guard's outside at rest
    b = bytearray(open(cf, "rb").read()); n = struct.unpack_from("<I", b, 12)[0]; J = json.loads(b[20:20 + n]); base = 20 + n + 8; prims = []; done = set()
    for me in J["meshes"]:
        for p in me["primitives"]:
            i = p["attributes"]["POSITION"]
            if i in done or "JOINTS_0" not in p["attributes"]: continue
            done.add(i); A = J["accessors"][i]; v = J["bufferViews"][A["bufferView"]]; assert v.get("byteStride", 12) == 12; o = base + v.get("byteOffset", 0) + A.get("byteOffset", 0)
            X = np.frombuffer(b, np.float32, A["count"] * 3, o).reshape(-1, 3).astype(float); ix = J["accessors"][p["indices"]]
            I = np.frombuffer(b, {5123: np.uint16, 5125: np.uint32}[ix["componentType"]], ix["count"], base + J["bufferViews"][ix["bufferView"]].get("byteOffset", 0) + ix.get("byteOffset", 0)).reshape(-1, 3).astype(np.int64)
            _, same = np.unique(X.round(5), axis=0, return_inverse=True); same = same.ravel(); T = same[I]; k = same.max() + 1
            N_ = J["accessors"][p["attributes"]["NORMAL"]]; vn = J["bufferViews"][N_["bufferView"]]; no = base + vn.get("byteOffset", 0) + N_.get("byteOffset", 0)
            prims.append((A, o, no, X, connected_components(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (k, k)), False)[1][same]))
    K, _, KC, _ = c.load(cf, .003); r, a = pol(K); nk = KC.max() + 1; m = r < .15; seen = np.zeros((nk, 12), bool); seen[KC[m], ((a[m] + np.pi) / (2 * np.pi) * 12).astype(int) % 12] = True
    mine = lambda rad, ring: (ring >= 7) | (rad < .13 + 1.7 * wide)      # the collar and what is fixed on it; a mane or a horn of the shoulder stays where it is
    K = K[mine(np.bincount(KC, r, minlength=nk) / np.maximum(np.bincount(KC, minlength=nk), 1), seen.sum(1))[KC]]; r, a = pol(K); i, j = cell(K, a); q = (i >= 0) & (i < NY) & (r < .165 + wide); out = np.zeros((NY, NA)); np.maximum.at(out, (i[q], j[q]), r[q])
    want = np.where((wall < 9) & (out > 0), np.clip(np.maximum(wall - GAP, LEAST) / np.maximum(out, .01), .45, 1), 1.)
    if soft: ang = (np.arange(NA) + .5) / NA * 2 * np.pi - np.pi; front = 1 - sm(np.abs(ang), *((.45, .95) if s == "aurora" else (1.1, 1.8))); want = np.maximum(want, np.minimum(1, front * .100 / np.maximum(out, .01)))      # its neck guard is open and ragged in front: the collar stays wide enough there to cover it
    want = minimum_filter(want, (3, 5 if soft or s == "regent" else 3), mode=("nearest", "wrap")); want = gaussian_filter(want, (1.0, 3.5 if s == "regent" else 3.0 if s == "kintsugi" else 2.0 if soft else 1.2), mode=("nearest", "wrap")); 
    if s == "regent": want = 1 - (1 - want) * sm(np.abs((np.arange(NA) + .5) / NA * 2 * np.pi - np.pi), 1.2, 2.0)      # only the back of the collar met the helm
    if s == "aurora": want = 1 - (1 - want) * (1 - sm(np.abs((np.arange(NA) + .5) / NA * 2 * np.pi - np.pi), 1.7, 2.4))      # behind, the cowl keeps its own smooth edge over the hood's hem
    ring = np.concatenate([want, want[:, :3]], 1); most = moved = laid = 0
    for A, o, no, X, lab in prims:
        Nm = np.frombuffer(b, np.float32, A["count"] * 3, no).reshape(-1, 3).copy()
        Y = X.copy(); r, a = pol(X); u = np.clip((X[:, 1] - Y0) / DY - .5, 0, NY - 1); w = ((a + np.pi) / (2 * np.pi) * NA - .5) % NA
        k = map_coordinates(ring, [u, w], order=1, mode="nearest"); k = 1 - (1 - k) * (1 - sm(r, .150 + wide, .185 + wide)) * sm(X[:, 1], Y0, Y0 + .04)
        nl = lab.max() + 1; m = r < .15; seen = np.zeros((nl, 12), bool); seen[lab[m], ((a[m] + np.pi) / (2 * np.pi) * 12).astype(int) % 12] = True; k = np.where(mine(np.bincount(lab, r, minlength=nl) / np.bincount(lab, minlength=nl).clip(1), seen.sum(1))[lab], k, 1)
        if s == "regent": lo, hi = np.full((nl, 3), 9.), np.full((nl, 3), -9.); np.minimum.at(lo, lab, X); np.maximum.at(hi, lab, X); k = np.where((hi - lo).max(1)[lab] < .025, 1, k)      # the pearls stay one round row
        if s == "eclipse":
            for x in np.unique(lab):
                m = lab == x; ce = X[m].mean(0)
                if ce[1] < 1.63 or np.hypot(ce[0], ce[2] - piv[2]) < .10 or np.ptp(X[m], axis=0).max() > .08: continue
                q = X[m]; g = np.arctan2(ce[0], ce[2] - piv[2]); R = np.array([np.sin(g), 0, np.cos(g)]); B = q[q[:, 1] < q[:, 1].min() + .008].mean(0); d = q - B; al, up = d @ R, d[:, 1]; si = d - np.outer(al, R); si[:, 1] = 0
                t = np.radians(72); gi, gj = int((1.566 - Y0) / DY), int((g + np.pi) / (2 * np.pi) * NA) % NA; near = guard[gi, gj]; foot = np.array([0, 1.566, piv[2]]) + R * (near - .004 if near > .09 else .118)
                Y[m] = foot + .85 * (np.outer(al * np.cos(t) + up * np.sin(t), R) + np.outer(up * np.cos(t) - al * np.sin(t), [0, 1, 0]) + si); k[m] = 1; laid += 1
                al, up = Nm[m] @ R, Nm[m][:, 1]; Nm[m] = Nm[m] - np.outer(al, R) - np.outer(up, [0, 1, 0]) + np.outer(al * np.cos(t) + up * np.sin(t), R) + np.outer(up * np.cos(t) - al * np.sin(t), [0, 1, 0])
        Y[:, 0] *= k; Y[:, 2] = piv[2] + (Y[:, 2] - piv[2]) * k; d = np.linalg.norm(Y - X, axis=1); Q = np.where((d > 1e-5)[:, None], Y, X).astype(np.float32)
        most = max(most, (r * (1 - k)).max()); moved += int((d > 1e-4).sum()); b[o:o + Q.nbytes] = Q.tobytes(); b[no:no + Nm.nbytes] = Nm.astype(np.float32).tobytes(); A["min"], A["max"] = Q.min(0).tolist(), Q.max(0).tolist()
    t = json.dumps(J, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); rest = bytes(b[20 + n:])
    f = H + "/%s_h4_f/glb" % os.path.basename(os.path.dirname(os.path.dirname(cf)))[:-2]; os.makedirs(f, exist_ok=True)
    open(f + "/chest_rigged.glb", "wb").write(struct.pack("<4sIIII", b"glTF", 2, 20 + len(t) + len(rest), len(t), 0x4E4F534A) + t + rest)
    os.makedirs(f + "/../work", exist_ok=True); import shutil; shutil.copy(f + "/chest_rigged.glb", f + "/../work/chest_deep.glb")
    print("TUCK %s: %d points, in by up to %.0f mm, %d spikes laid down -> %s" % (s, moved, most * 1000, laid, f))
