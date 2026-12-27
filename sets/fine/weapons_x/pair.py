"""python fine/weapons_x/pair.py <out folder> <key>=<glb of the single weapon> [...]: the pair made again from its single weapon, <out>/glb/<key>_r_f.glb and _l_f.glb (the left one mirrored), as
pairs_throw_trial/make_fine.py does it and under the names sets_v1/pairs.py looks for. A pair wears the single weapon's picture, so it has to be made anew whenever that one gets a new layout."""
import os, sys
import numpy as np
SETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); sys.path.insert(0, os.path.join(SETS, "pairs_throw_trial"))
from make_fine import read, write  # noqa
out = os.path.join(sys.argv[1], "glb"); os.makedirs(out, exist_ok=True)
for a in sys.argv[2:]:
    key, f = a.split("=", 1); P, N, U, T = read(f)
    for h in ("_r", "_l"):
        m = np.array([-1 if h == "_l" else 1, 1, 1], np.float32); g = os.path.join(out, key + h + "_f.glb"); write(g, P * m, N * m, U, T[:, [0, 2, 1]] if h == "_l" else T); q = read(g)
        n = np.cross(q[0][q[3][:, 1]] - q[0][q[3][:, 0]], q[0][q[3][:, 2]] - q[0][q[3][:, 0]]); ok = ((n * q[1][q[3]].mean(1)).sum(1) > 0).mean()
        assert np.allclose(q[0], P * m) and (q[2] == U).all(); print(key + h, len(P), "points", len(T), "triangles, faces that look out %.3f" % ok)
