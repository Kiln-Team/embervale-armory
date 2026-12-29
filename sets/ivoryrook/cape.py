"""python ivoryrook/cape.py: Castled, the set's cloak item: half a cape of heavy green cloth that hangs from under the yoke over the right shoulder, long outside and short at the spine. After glb/chest_rigged.glb of both bodies is made.
Written like unlithour/veil.py (game frame: x across, y up, the back at -z): cloak/cloak.json + .render.bin, cloak/cloth.json, work/cloak_mesh.npz"""
import copy, json, os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["make_cloak.py", "ivoryrook"]; sys.path[:0] = [os.path.join(ME, "..", "noon_lion"), ME]
import make_cloak as mc
from make_cloak import ct, encode, gltf_in, rm
ROWS, COLS, PIN = 25, 37, 3
F = dict(folds=4, left=(-.066, -.062, -.052, -.030), right=(.172, .204, .262, .372), deep=(.002, .005, .012, .021, .028), long=(.52, .62, .82, .965, .945), press=(0, .010, .019), fall=(0, .010, .030, .060), sewn=(.150, .170), leash=((3, 6, 24), (.25, 1., 1.)), clear=.004)
# its own shapes for the game (joint, end, radius, end, radius), game frame: one on the upper back, which carries it when the wearer bends, and a short one on the hips that keeps it off the tassets; a long one on the hips alone
# blows a cloak up like an egg in the run (the Lady of the Unlit Hour)
SHAPES = [(15, (0, 1.30, .045), .285, (0, 1.12, .050), .295), (1, (0, .98, .004), .276, (.012, .70, -.006), .374)]; ROOM = .016; assert len(SHAPES) <= 2, 'the body has 28 of the 32 spheres one piece of cloth may have, a capsule takes two: a third one and nothing collides at all'
E_ = os.environ.get("CAPE_TRY"); F.update(json.loads(E_) if E_ else {})


def grid():
    """built with x to the wearer's right (game frame: +x). As wide at rest as it hangs: more cloth than that folds over itself. A length for every place of the hem: short at the spine, long outside"""
    def pts(f): return np.concatenate([np.array(g["pos"]) for g in gltf_in.load_static_groups(f, material=0, keep_origin=True, scale=1.0)[0]])
    import drape
    G = np.concatenate([pts(os.path.join(ME, *f, "glb", "chest_rigged.glb")) for f in ((), ("fem",))]); G = G[(G[:, 2] < .02) & (G[:, 1] < 1.500)]; s = np.linspace(0, 1, COLS); f_ = np.linspace(0, 1, ROWS); X = np.zeros((ROWS, COLS, 3)); wave = .5 - .5 * np.cos(2 * np.pi * F["folds"] * s); vary = 1 + .24 * np.sin(s * 9. + 1.); LEN = np.interp(s, [0, .18, .5, .82, 1], F["long"]); k = np.hanning(9)[1:-1]; k /= k.sum(); LEN = np.convolve(np.pad(LEN, 3, "edge"), k, "valid"); top = 1.462 + .006 * np.sin(np.pi * s)
    ys = np.linspace(1.48, .45, 70); xs = np.linspace(-.08, .34, 22); R = np.zeros((70, 22))
    for a, y in enumerate(ys):
        for b, x in enumerate(xs): q = G[(np.abs(G[:, 1] - y) < .024) & (np.abs(G[:, 0] - x) < .040)]; R[a, b] = -q[:, 2].min() if len(q) else 0.
    for a in range(1, 70): R[a] = np.maximum(R[a], R[a - 1] - .004)      # it never comes in again quickly
    from scipy import ndimage as nd
    R = nd.gaussian_filter(np.maximum(R, nd.gaussian_filter(R, 1.5)), 1.5, mode="nearest"); at = lambda x, y: nd.map_coordinates(R, [(1.48 - y) / (1.48 - .45) * 69, (x + .08) / .42 * 21], order=1, mode="nearest")
    for r, f in enumerate(f_):
        y = top - LEN * f; d = top - y; x0, x1 = np.interp(d, [0, .12, .4, 1.], F["left"]), np.interp(d, [0, .12, .4, 1.], F["right"]); x = x0 + (x1 - x0) * s; amp = np.interp(f, [0, .08, .3, .6, 1], F["deep"]) * vary; X[r] = np.stack([x, y, -(at(x, y) + np.interp(f, [0, .08, .3, 1], [.004, .010, .016, .030]) + amp * wave - np.interp(f, [0, .1, .4, 1], F["fall"]) * np.clip((s - .55) / .45, 0, 1) ** 2)], -1)
        if r >= PIN:
            p = np.interp(f, [0, .25, 1], F["press"]) * wave; X[r, :, 2] = [min(X[r, c, 2], mc.behind_shapes(X[r, c, 0], X[r, c, 1], ROOM, SHAPES) - p[c]) for c in range(COLS)]
    for r, d in enumerate(F["sewn"]): X[r, :, 2] = -(d - .020 * np.clip(np.abs(X[r, :, 0]) / .18, 0, 1) ** 2)      # the sewn rows: tucked under the yoke
    bl = lambda p: np.stack([-np.asarray(p, float)[..., 0], -np.asarray(p, float)[..., 2], np.asarray(p, float)[..., 1]], -1); C = [(bl(a), ra, bl(b), rb) for j, a, ra, b, rb in SHAPES]; Q = bl(X); shift = np.zeros((ROWS, COLS))      # below them it is laid round the shapes the game gives both bodies, the arm's too
    for w in ("male", "female"):
        for a, ra, b, rb, j in drape.shapes(w):
            if j in ("j013", "j015", "j070"): C.append((a, ra, b, rb))
    for y_ in np.arange(0, .14, .002): q = Q.copy(); q[..., 1] += y_; bad = np.linalg.norm(drape.push(q.reshape(-1, 3).copy(), C, F["clear"]) - q.reshape(-1, 3), axis=1).reshape(ROWS, COLS) > 1e-6; shift = np.where(bad, y_ + .002, shift)
    k = np.hanning(19)[1:-1]; k /= k.sum(); up = np.array([shift[:, max(0, c - 5):c + 6].max(1) for c in range(COLS)]).T; shift = np.array([np.convolve(np.pad(q, 8, "edge"), k, "valid") for q in up]); shift[:2] = 0; X[..., 2] -= shift; Z = nd.gaussian_filter1d(X[..., 2], 1.0, axis=0, mode="nearest"); X[2:, :, 2] = np.minimum(Z, X[..., 2] + .004)[2:]
    return X


def main():
    X = grid(); pos = [tuple(map(float, q)) for q in X.reshape(-1, 3)]; tank = rm.load_record(mc.TANK + ".json"); nl = len(tank["lods"]); lods = [ct.grid_triangles(ROWS, COLS, 1)] * nl; nrm = ct.vertex_normals(pos, lods[0], 1.0); nrm = [tuple(-a for a in n) for n in nrm] if sum(n[2] for n in nrm) > 0 else nrm
    D = np.linalg.norm(np.diff(X, axis=1), axis=2); D = np.c_[np.zeros(ROWS), np.cumsum(D, 1)]; u = .004 + .992 * D / D[:, -1:]; uv = [(float(u[r, c]), .004 + .992 * r / (ROWS - 1)) for r in range(ROWS) for c in range(COLS)]; al = [0 if r < PIN else max(1, int(round(255 * np.interp(r, F["leash"][0], F["leash"][1])))) for r in range(ROWS) for _ in range(COLS)]; smap = [15]
    g = {"material": 0, "cloth": 1, "lods": lods, "pos": pos, "nrm": nrm, "uv": uv, "col": [(255, 255, 255, a) for a in al], "skin": [([0], [1.0])] * len(pos)}; g["tan"] = gltf_in.tangents_from_uv(pos, nrm, uv, lods[0]); blob, f = encode.build([g], palette=smap, raw_palette=True); m = copy.deepcopy(tank)
    m.update({k: f[k] for k in ("boundingBox", "boundingSphere", "positionScale", "positionOffset", "meshes", "lods", "vertexData", "skinningData", "indexData", "meshletData", "blendShapeData", "skinningMap", "jointCount")}); m["debugName"] = "ivoryrook_cloak"; os.makedirs(os.path.join(ME, "cloak"), exist_ok=True); stem = os.path.join(ME, "cloak", "cloak"); json.dump(m, open(stem + ".json", "w")); open(stem + ".render.bin", "wb").write(blob)
    again = [x for x in encode.groups_from_model(rm.load_record(stem + ".json"), blob, raw_palette=True) if x["cloth"]][0]; rec = ct.record(again, m["skinningMap"], max(tank["cloth"]["meshes"][0]["data"]["simulationInvMasses"]), lambda s, first: (0, 0, 0)); json.dump([dict(joint=j, a=a, ra=ra, b=b, rb=rb) for j, a, ra, b, rb in SHAPES], open(os.path.join(ME, "cloak", "shapes.json"), "w")); json.dump({"meshes": [rec]}, open(os.path.join(ME, "cloak", "cloth.json"), "w"))
    np.savez(os.path.join(ME, "work", "cloak_mesh.npz"), pos=X.reshape(-1, 3), tri=np.array(lods[0]), uv=np.array(uv), rows=ROWS, cols=COLS); print("CAPE %d points, %d particles, %d fixed, box %s %s" % (len(pos), len(rec["simulationPositions"]), len(rec["skinnedVertexIndices"]), X.min((0, 1)).round(3).tolist(), X.max((0, 1)).round(3).tolist()))


if __name__ == "__main__": main()
