"""Import first: tubes without the points nobody sees (a straight stretch needs none between its ends, a thin wire no eight sides), and a tally of points by part."""
import numpy as np, kit_mesh as K
from collections import Counter
TALLY = Counter(); _t, _g, _l = K.tube, K.grid, K.turned


def fewer(P, eps):
    keep = np.zeros(len(P), bool); keep[[0, -1]] = True; todo = [(0, len(P) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; L = np.linalg.norm(d); q = P[a + 1:b] - P[a]; e = np.linalg.norm(q - (q @ d)[:, None] * d / L ** 2, axis=1) if L > 1e-6 else np.linalg.norm(q, axis=1); i = int(e.argmax())
        if e[i] > eps: i += a + 1; keep[i] = True; todo += [(a, i), (i, b)]
    return np.flatnonzero(keep)


def tube(path, radius, r, part, sides=6, vscale=8.0, twist=0.0):
    path = np.asarray(path, float); rad = np.broadcast_to(np.asarray(radius, float), len(path)); m = float(rad.mean())
    if len(path) > 4 and not twist: i = fewer(np.c_[path, rad], min(max(m * .07, .00018), .0008)); path, rad = path[i], rad[i]
    return _t(path, rad, r, part, min(sides, 5 if m < .0027 else 6 if m < .0070 else 7 if m < .0095 else sides), vscale, twist)


def grid(P, UV, part, flip=None): TALLY[part] += int(np.prod(np.asarray(P).shape[:2])); return _g(P, UV, part, flip)
def tally(): print("KIT tally", ", ".join("%s %d" % x for x in TALLY.most_common(24)))


def turned(prof, part, r, m, seg=12): R = max(q for q, _ in prof); return _l(prof, part, r, m, min(seg, 8 if R < .0075 else 11 if R < .013 else 15 if R < .023 else 20 if R < .040 else 26))


K.tube, K.grid, K.turned = tube, grid, turned
