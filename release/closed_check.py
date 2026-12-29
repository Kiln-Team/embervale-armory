"""closed_check.py <glb ... or built pack ...>: holes the game shows and Blender hides. Looks at a shield from both flat sides and counts where the first surface faces away: the game doesn't draw it, one sees through.
No single number is a verdict: leaves and thin cloth give a few percent; over 8 % = LOOK HERE.
Then rays straight through the shield and slanted by 25 and 45 degrees to six sides (a knob hides what lies behind it from the front), 2 mm apart, from both sides: places inside its outline where nothing at all is drawn, one sees daylight.
"HOLE" = there is a surface, but only one that faces away: a fault. "open" = no surface at all: may be meant (rims, spokes, antlers); listed only. Smaller than 0.4 cm2 or thinner than 3 mm: not named"""
import sys, json, struct, os, re, numpy as np


def load(f):
    b = open(f, "rb").read(); n = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; P, F, k = [], [], 0
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = np.dtype({5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]); c = {"SCALAR": 1, "VEC3": 3}[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride") or c * t.itemsize
        return np.ndarray((a["count"], c), t, d, o, (s, t.itemsize)).copy()
    for m in j["meshes"]:
        for p in m["primitives"]: x = acc(p["attributes"]["POSITION"]); F.append(acc(p["indices"]).reshape(-1, 3).astype(int) + k); P.append(x.astype(float)); k += len(x)
    return np.concatenate(P), np.concatenate(F)


def look(P, F, ax, side, step):      # -> share of the seen places whose first surface faces away, and where (distance from the middle, 0..1)
    o = [i for i in range(3) if i != ax]; T = P[F]; q = T[:, :, o]; h = T[:, :, ax] * side; lo = P[:, o].min(0); n = np.ceil(np.ptp(P[:, o], axis=0) / step).astype(int) + 1; Z = np.full(n, -9.); W = np.zeros(n, bool)
    area = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]); s = side * (1 if ax != 1 else -1); face = area * s > 0
    a = np.ceil((q.min(1) - lo) / step).astype(int); b = np.floor((q.max(1) - lo) / step).astype(int)
    for t in np.nonzero((a <= b).all(1) & (np.abs(area) > 1e-12))[0]:
        u, v = np.meshgrid(np.arange(a[t, 0], b[t, 0] + 1), np.arange(a[t, 1], b[t, 1] + 1), indexing="ij"); x, y = lo[0] + u * step, lo[1] + v * step; A, B, C = q[t]
        w1 = ((x - A[0]) * (C[1] - A[1]) - (y - A[1]) * (C[0] - A[0])) / area[t]; w2 = ((B[0] - A[0]) * (y - A[1]) - (B[1] - A[1]) * (x - A[0])) / area[t]; m = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1); z = h[t, 0] + w1 * (h[t, 1] - h[t, 0]) + w2 * (h[t, 2] - h[t, 0]); m &= z > Z[u, v]; Z[u[m], v[m]] = z[m]; W[u[m], v[m]] = not face[t]
    seen = Z > -9; g = np.argwhere(seen & W) * step + lo; c = (P[:, o].min(0) + P[:, o].max(0)) / 2; r = np.linalg.norm(g - c, axis=1) / (np.ptp(P[:, o], axis=0).max() / 2); return (seen & W).sum() / seen.sum(), np.histogram(r, (0, .25, .5, .75, 1.01))[0] / max(1, len(r))


def through(P, F, ax, side, tilt, step=.002):      # -> [(kind, cm2, width mm, place)]: what lies inside the outline and shows daylight
    from scipy import ndimage as nd
    o = [i for i in range(3) if i != ax]; c = (P.min(0) + P.max(0)) / 2; Q = P - c; v = np.zeros(3); v[ax] = side; v[o[0]], v[o[1]] = np.tan(np.radians(tilt[0])) * np.array([np.cos(tilt[1]), np.sin(tilt[1])]); v /= np.linalg.norm(v); u = np.cross(v, np.eye(3)[o[1]]); u /= np.linalg.norm(u); w = np.cross(v, u)      # v points to the eye
    S = np.stack([Q @ u, Q @ w], -1); T = S[F]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; ar = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; lo = S.min(0) - 4 * step; n = np.ceil((S.max(0) + 4 * step - lo) / step).astype(int) + 1; D = np.zeros(n, bool); A = np.zeros(n, bool)
    a = np.ceil((T.min(1) - lo) / step).astype(int); b = np.floor((T.max(1) - lo) / step).astype(int)      # u x w = v: a face towards the eye turns anticlockwise in (u, w)
    for t in np.nonzero((a <= b).all(1) & (np.abs(ar) > 1e-12))[0]:
        i, j = np.meshgrid(np.arange(a[t, 0], b[t, 0] + 1), np.arange(a[t, 1], b[t, 1] + 1), indexing="ij"); x, y = lo[0] + i * step - T[t, 0, 0], lo[1] + j * step - T[t, 0, 1]; w1 = (x * e2[t, 1] - y * e2[t, 0]) / ar[t]; w2 = (e1[t, 0] * y - e1[t, 1] * x) / ar[t]; m = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6); A[i[m], j[m]] = True
        if ar[t] > 0: D[i[m], j[m]] = True
    R = []; out = nd.binary_fill_holes(nd.binary_closing(np.pad(A, 6), iterations=2))[6:-6, 6:-6]
    for kind, M in (("HOLE", A & ~D), ("open", out & ~A)):
        M = nd.binary_opening(M, np.ones((2, 2))); L, k = nd.label(M); dt = nd.distance_transform_edt(M)
        for q in range(1, k + 1):
            m = L == q; cm = m.sum() * step * step * 1e4; wd = 2 * dt[m].max() * step * 1000
            if cm > .4 and wd >= 3: g = np.argwhere(m).mean(0) * step + lo; R.append((kind, cm, wd, np.linalg.norm(g) / (np.ptp(S, axis=0).max() / 2)))
    return R


def pack(d):      # every shield of a built pack, its closest level
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lods
    t = open(d + "/src/content_sets_v1_content.lua", encoding="utf-8").read(); names = sorted(set(re.findall(r'look = SHIELD_LOOK, icon = "(\w+)"', t))) + ["flameguard_shield"]
    for k in names:
        if not os.path.exists("%s/src/%s_blob.lua" % (d, k)): print("no model", k); continue
        _, _, _, blob, M, table, sc, of, sec = lods.read(d, k); o, c = table[0]; P, F, n = [], [], 0
        for m in M[o:o + c]: p, a = lods.points(blob, sec, m, sc, of); f = np.frombuffer(blob, "<u2", lods.num(m, "indexCount"), sec["indexData"][0] + 2 * lods.num(m, "indexOffset")).reshape(-1, 3).astype(int); g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); f = f if (g * a[f, :3].sum(1)).sum() > 0 else f[:, ::-1]; P.append(p.astype(float)); F.append(f + n); n += len(p)
        yield os.path.basename(os.path.normpath(d)) + " " + k, np.concatenate(P), np.concatenate(F)


if __name__ == "__main__":
    for f, P, F in (x for a in sys.argv[1:] for x in (pack(a) if os.path.isdir(a) else [(a, *load(a))])):
        ax = int(np.argmin(np.ptp(P, axis=0))); R = [look(P, F, ax, s, np.ptp(P, axis=0).max() / 160) for s in (1, -1)]
        print("%-46s" % f, "   ".join("%s side %4.1f %%%s" % (n, 100 * r, " LOOK HERE, from the middle out " + " ".join("%.0f" % (100 * x) for x in w) if r > .08 else "") for n, (r, w) in zip("+-", R)))
        for n, side in (("+", 1), ("-", -1)):
            q = [(*x, d) for d, a in [(0, 0)] + [(d, a) for d in (25, 45) for a in np.arange(6) * np.pi / 3] for x in through(P, F, ax, side, (d, a))]
            for kind, lo, hi in (("HOLE", 0, .85), ("HOLE", .85, 9), ("open", 0, 9)):      # at the rim: mostly leaves and points with one side only
                k = sorted((x for x in q if x[0] == kind and lo <= x[3] < hi), key=lambda x: -x[1])
                if k: print("    %s side  %s%s, %d in 13 views, the largest: " % (n, kind, " at the rim" if lo else "", len(k)) + "; ".join("%.1f cm2, %.0f mm wide, %.0f %% out, at %d deg" % (x[1], x[2], 100 * x[3], x[4]) for x in k[:3]))
