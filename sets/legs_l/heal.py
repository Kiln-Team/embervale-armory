"""python legs_l/heal.py <set>: specks of the baked shadow of <set>_l_f that are exactly 0 in the middle of a bright surface (a bake fault: a black square in the cloth) get the shadow and the slope round them. Run between mesh.py and paint.py"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys
import numpy as np
sys.path.insert(0, (gear_paths.WORK + "/py"))
from scipy import ndimage as nd
f = "%s_l_f/work/legs_bake.npz" % sys.argv[1]; z = np.load(f); occ, nrm = z["occ"].astype(np.float32), z["nrm"].astype(np.float32); lab, n = nd.label(occ[..., 0] == 0); k = 0; where = []
for i, s in enumerate(nd.find_objects(lab)):
    h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
    if max(h, w) > 24: continue
    b = (slice(max(s[0].start - 9, 0), s[0].stop + 9), slice(max(s[1].start - 9, 0), s[1].stop + 9)); m = lab[b] == i + 1; near = nd.binary_dilation(m, iterations=4); ring = nd.binary_dilation(m, iterations=8) & ~near; r = occ[b][..., 0][ring]
    if not ring.any() or np.percentile(r, 8) < .55: continue                 # beside a dark place or an edge: a true shadow
    for a in (occ, nrm): q = a[b]; q[near] = np.median(q[ring], 0)
    k += 1; where.append((round(s[1].start / 2048, 3), round(1 - s[0].start / 2048, 3)))
if k: np.savez(f, occ=occ.astype(np.float16), nrm=nrm.astype(np.float16))
print("HEAL %s: %d specks" % (sys.argv[1], k), where[:8])
