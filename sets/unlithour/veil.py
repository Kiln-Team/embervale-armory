"""python unlithour/veil.py: Longest Night, the set's cloak item: the long veil that hangs from under the fan over the back, in soft folds, its end cut to a point. After glb/chest_rigged.glb of both bodies is made.
Written like duskswallow/tails.py (game frame: x across, y up, the back at -z): cloak/cloak.json + .render.bin, cloak/cloth.json, work/cloak_mesh.npz"""
import copy, json, os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["make_cloak.py", "unlithour"]; sys.path[:0] = [os.path.join(ME, "..", "noon_lion"), ME]
import make_cloak as mc
from make_cloak import ct, encode, gltf_in, rm
ROWS, COLS, PIN, RADIUS = 23, 43, 3, 2.; TOP = 1.478
# folds, half width at 0 / .12 / .4 / 1 of the length, fold depth, the same where it stands on the shapes, how much shorter the sides are, how far the sides come forward, the two rows under the cape, freedom in metres
# by row, distance from the shapes. The first cloak was 26 cm half wide at the hem but hung only 17 cm wide: the rest slid to the middle and stood on edge there (pale slits)
F = dict(folds=5, wide=(.108, .119, .142, .203), deep=(.002, .004, .0075, .0135, .0195), press=(0, .0075, .01425), cut=.24, fall=(.04, .035, .045, .05), sewn=(.150, .184), leash=((3, 8, 15, 22), (.024, .024, .03, .08)), clear=.004, side=.2, lean=.012, cloth=((3, 10, 22), (1., .90, .88)))
# its own shapes for the game, as the other cloaks have them (joint, end, radius, end, radius): one on the back, which carries it when she bends, a short one on the hips. A long one on the hips alone swung
# out behind in the run and blew the cloak up like an egg. The one on the hips reaches up over the girdle's cord, 4 cm outside it, or the cord shows through: cordgap.py measures it
SHAPES = [(15, (0, 1.26, .045), .270, (0, 1.12, .050), .270), (1, (0, 1.10, .008), .280, (0, .86, .020), .265)]; ROOM = .016          # it hangs clear of them; lying on them pressed its folds flat


def grid():
    def pts(f): return np.concatenate([np.array(g["pos"]) for g in gltf_in.load_static_groups(f, material=0, keep_origin=True, scale=1.0)[0]])
    z = [np.load(os.path.join(ME, *f, "work", "chest_soft.npz")) for f in ((), ("fem",))]; G = np.concatenate([pts(os.path.join(ME, *f, "glb", "chest_rigged.glb")) for f in ((), ("fem",))] + [np.stack([-q["P0"][..., 0], q["P0"][..., 2], -q["P0"][..., 1]], -1).reshape(-1, 3) for q in z]); s = np.linspace(-1, 1, COLS); X = np.zeros((ROWS, COLS, 3)); lift = np.where(np.abs(s) < 1, 0, 0)
    wave = .5 + .5 * np.cos(np.pi * s * F["folds"]); vary = 1 + .30 * np.sin(s * 5.1 + .8) + .18 * np.sin(s * 11.)
    end = .960 - F["cut"] * np.abs(s) ** 1.5; yy = lambda f: TOP - .014 * np.abs(s) ** 2 - end * f; back = []
    ys = np.linspace(TOP + .01, .25, 60); raw = []
    for y in ys:                                                    # how far back everything under it reaches, smoothed, never coming in again below the hips
        q = G[(np.abs(G[:, 1] - y) < .022) & (np.abs(G[:, 0]) < .16) & (G[:, 2] < 0) & (G[:, 1] < 1.500)]; q = q[~((q[:, 1] > 1.485))]; raw.append(-q[:, 2].min() if len(q) else 0.)
    raw = np.array(raw); raw[:4] = np.minimum(raw[:4], .128); raw = np.maximum(raw, .128); raw = np.convolve(np.pad(raw, 4, "edge"), np.ones(9) / 9, "valid"); raw = np.maximum(raw, np.maximum.accumulate(np.where(ys < 1.40, raw, 0)) * .96); reach = lambda y: np.interp(-y, -ys, raw)
    for r, f in enumerate(np.linspace(0, 1, ROWS)):
        y = yy(f); d = TOP - y; hw = np.interp(f, [0, .12, .4, 1], F["wide"]); amp = np.interp(f, [0, .06, .25, .6, 1], F["deep"]) * vary; dep = reach(y) + np.interp(f, [0, .08, .3, 1], [.010, .014, .020, F["lean"]]); x = hw * np.sin(s * 1.18) / np.sin(1.18) if False else hw * s * (1 - .10 * (1 - np.abs(s)) * 0); fall = np.interp(f, [0, .15, .5, 1], F["fall"]) * np.abs(s) ** 2.4
        X[r] = np.stack([x + .003 * f * np.sin(s * np.pi * F["folds"]), y, -(dep + amp * wave - fall)], -1)
    X[..., 2] = np.array([[min(X[r, c, 2], mc.behind_shapes(X[r, c, 0], X[r, c, 1], ROOM, SHAPES) - (amp0 := np.interp(r / (ROWS - 1), [0, .25, 1], F["press"])) * wave[c]) if r >= 3 else X[r, c, 2] for c in range(COLS)] for r in range(ROWS)])
    for r, d in enumerate(F["sewn"]): X[r, :, 2] = -(d - .014 * np.abs(s) ** 2)      # the sewn rows: under the shoulder cape, close to the outside of the shapes of the back and the arms, or its upper corners tear
    # below them it is laid around the body's own shapes of both bodies too: they reach 4 to 7 cm further out than the sewn rows, and pushed the first free row out in the game: the cloth was
    # stretched there by 10 to 40 % and lay on the bent back like a skin
    import drape
    bl = lambda p: np.stack([-np.asarray(p, float)[..., 0], -np.asarray(p, float)[..., 2], np.asarray(p, float)[..., 1]], -1); C = [(bl(a), ra, bl(b), rb) for j, a, ra, b, rb in SHAPES]; Q = bl(X); shift = np.zeros((ROWS, COLS))
    for w in ("male", "female"):
        for a, ra, b, rb, j in drape.shapes(w):
            if j in ("j013", "j015"): C.append((a, ra, b, rb))
    for y_ in np.arange(0, .12, .002):                              # straight back until every shape is F["clear"] away
        q = Q.copy(); q[..., 1] += y_; bad = np.linalg.norm(drape.push(q.reshape(-1, 3).copy(), C, F["clear"]) - q.reshape(-1, 3), axis=1).reshape(ROWS, COLS) > 1e-6; shift = np.where(bad, y_ + .002, shift)
    k = np.hanning(19)[1:-1]; k /= k.sum(); up = np.array([shift[:, max(0, c - 5):c + 6].max(1) for c in range(COLS)]).T; shift = np.array([np.convolve(np.pad(q, 8, "edge"), k, "valid") for q in up]); shift[:2] = 0      # one calm curve across, the folds keep their form
    X[..., 2] -= shift
    return X


def narrower(rec, X):
    """the cloth is cut as wide as it ends up (F["cloth"], by row) while its places stay: the sides hang 2 cm further in than they are laid, and what was too much stood on edge in the middle"""
    P = np.array([[q[k] for k in "xyz"] if isinstance(q, dict) else q[:3] for q in rec["simulationPositions"]], float); G = X.reshape(-1, 3); at = np.array([np.linalg.norm(G - q, axis=1).argmin() for q in P]); row = at // COLS; k = np.interp(row, *F["cloth"]); assert np.linalg.norm(G[at] - P, axis=1).max() < .002
    fb = rec["fabric"]; ix = np.array(fb["indices"]).reshape(-1, 2); Q = P.copy(); Q[:, 0] *= k; d = lambda A: np.linalg.norm(A[ix[:, 0]] - A[ix[:, 1]], axis=1); fb["restValues"] = [float(v) for v in np.array(fb["restValues"]) * d(Q) / d(P)]


def freedom():
    """metres, rows x columns: the sides (F["side"] of the middle's) are held shorter, or they slide in and the middle stands on edge. Never under 3 of 255: 2 and less count as sewn"""
    s = np.abs(np.linspace(-1, 1, COLS)); m = np.interp(np.arange(ROWS), F["leash"][0], F["leash"][1])[:, None] * (1 - (1 - F["side"]) * s ** 1.5); m = np.maximum(m, 3 * RADIUS / 255); m[:PIN] = 0; return m


def main():
    X = grid(); pos = [tuple(map(float, q)) for q in X.reshape(-1, 3)]; tank = rm.load_record(mc.TANK + ".json"); nl = len(tank["lods"]); lods = [ct.grid_triangles(ROWS, COLS, 1)] * nl; nrm = ct.vertex_normals(pos, lods[0], 1.0); nrm = [tuple(-a for a in n) for n in nrm] if sum(n[2] for n in nrm) > 0 else nrm
    S = np.linalg.norm(np.diff(X, axis=1), axis=2); S = np.c_[np.zeros(ROWS), np.cumsum(S, 1)]; u = .004 + .992 * S / S[:, -1:]; uv = [(float(u[r, c]), .004 + .992 * r / (ROWS - 1)) for r in range(ROWS) for c in range(COLS)]; al = [int(round(255 / RADIUS * q)) for q in freedom().ravel()]; smap = [15]
    g = {"material": 0, "cloth": 1, "lods": lods, "pos": pos, "nrm": nrm, "uv": uv, "col": [(255, 255, 255, a) for a in al], "skin": [([0], [1.0])] * len(pos)}; g["tan"] = gltf_in.tangents_from_uv(pos, nrm, uv, lods[0]); blob, f = encode.build([g], palette=smap, raw_palette=True); m = copy.deepcopy(tank)
    m.update({k: f[k] for k in ("boundingBox", "boundingSphere", "positionScale", "positionOffset", "meshes", "lods", "vertexData", "skinningData", "indexData", "meshletData", "blendShapeData", "skinningMap", "jointCount")}); m["debugName"] = "unlithour_cloak"; os.makedirs(os.path.join(ME, "cloak"), exist_ok=True); stem = os.path.join(ME, "cloak", "cloak"); json.dump(m, open(stem + ".json", "w")); open(stem + ".render.bin", "wb").write(blob)
    again = [x for x in encode.groups_from_model(rm.load_record(stem + ".json"), blob, raw_palette=True) if x["cloth"]][0]; rec = ct.record(again, m["skinningMap"], max(tank["cloth"]["meshes"][0]["data"]["simulationInvMasses"]), lambda s, first: (0, 0, 0)); narrower(rec, X); json.dump([dict(joint=j, a=a, ra=ra, b=b, rb=rb) for j, a, ra, b, rb in SHAPES], open(os.path.join(ME, "cloak", "shapes.json"), "w")); json.dump({"meshes": [rec]}, open(os.path.join(ME, "cloak", "cloth.json"), "w"))
    P = np.array(again["pos"]); np.savez(os.path.join(ME, "work", "cloak_mesh.npz"), pos=X.reshape(-1, 3), tri=np.array(lods[0]), uv=np.array(uv), rows=ROWS, cols=COLS, free=freedom()); print("VEIL %d points, %d particles, %d fixed, %d triangles, box %s %s" % (len(P), len(rec["simulationPositions"]), len(rec["skinnedVertexIndices"]), len(lods[0]), P.min(0).round(3).tolist(), P.max(0).round(3).tolist()))


if __name__ == "__main__": main()
