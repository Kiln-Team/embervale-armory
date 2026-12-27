"""python arms_n/depth.py <old glb> <new glb> [radius .25]: how deep two shields lie behind their fronts round the grip (Blender's axes: x to the front, the grip at y = z = 0); minus: the new one lies further back, millimetres"""
import os, sys
import numpy as np
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from glb_read import rd
S, N = .0025, 200


@njit
def maps(T, S, N, own):
    F = np.full((2 * N, 2 * N), -9.); B = np.full((2 * N, 2 * N), 9.)
    for t in range(len(T)):
        a, b, c = T[t, 0], T[t, 1], T[t, 2]; ax, ay, bx, by, cx, cy = a[1] / S + N, a[2] / S + N, b[1] / S + N, b[2] / S + N, c[1] / S + N, c[2] / S + N; d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-9: continue
        nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
        for y in range(max(int(min(ay, by, cy)), 0), min(int(max(ay, by, cy)) + 2, 2 * N)):
            for x in range(max(int(min(ax, bx, cx)), 0), min(int(max(ax, bx, cx)) + 2, 2 * N)):
                l0 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d; l1 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d; l2 = 1 - l0 - l1
                if l0 >= -1e-6 and l1 >= -1e-6 and l2 >= -1e-6:
                    v = l0 * a[0] + l1 * b[0] + l2 * c[0]; F[y, x] = max(F[y, x], v)
                    if v > own and nx < 0: B[y, x] = min(B[y, x], v)
    return F, B


def load(f): j, m = rd(f); P = m["POSITION"].astype(float); P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], -1); return P[m["idx"]]
if __name__ == "__main__":
    r = float(sys.argv[3]) if len(sys.argv) > 3 else .25; g = (np.arange(2 * N) - N) * S; Y, Z = np.meshgrid(g, g); R = np.hypot(Y, Z)
    (Fo, Bo), (Fn, Bn) = (maps(load(f), S, N, .012) for f in sys.argv[1:3]); m = (R < r) & (Fo > 0) & (Fn > 0)
    for n, d in (("front", Fn - Fo), ("back", np.where((Bn < 5) & (Bo < 5), Bn - Bo, np.nan))):
        q = d[m] * 1000; k = np.nanargmin(np.where(m, d, np.nan)); print("%-5s lowest %6.1f  1%% %6.1f  middle %6.1f  share deeper than 3 mm %4.1f%%  worst at y %.3f z %.3f" % (n, np.nanmin(q), np.nanpercentile(q, 1), np.nanmedian(q), 100 * np.nanmean(q < -3), Y.flat[k], Z.flat[k]))
        for y0 in (.20, .10, 0, -.10, -.20): i = int(round(y0 / S)) + N; print("   z %5.2f " % y0, " ".join("%6.1f/%5.1f" % (((Fo, Bo)[n == "back"][i, x] * 1000), d[i, x] * 1000) if m[i, x] else "     .      " for x in (np.array([-.2, -.1, 0, .1, .2]) / S + N).round().astype(int)))
    for cap in (.115, .125, .135): b = m & (Fn < np.minimum(Fo - .003, cap)); print("in front of a forearm that reaches %.3f: %5.1f%% of the round deeper than before" % (cap, 100 * b.sum() / m.sum()), ("y %.2f..%.2f z %.2f..%.2f, lowest new front %.3f, most %.0f mm" % (Y[b].min(), Y[b].max(), Z[b].min(), Z[b].max(), Fn[b].min(), ((Fo - Fn)[b].max()) * 1000)) if b.any() else "")
    bad = m & (Bo < 5) & (Fn < Bo + .009); print("the new front behind the old PLATE's front (its back + 12 mm, ornament left out) by over 3 mm: %.2f%%" % (100 * bad.sum() / m.sum()), "y %.2f..%.2f z %.2f..%.2f most %.0f mm" % (Y[bad].min(), Y[bad].max(), Z[bad].min(), Z[bad].max(), (Bo + .012 - Fn)[bad].max() * 1000) if bad.any() else ""); hole = (R < r) & (Fo > 0) & ~(Fn > 0); print("open now, closed before: %.2f%%" % (100 * hole.sum() / (R < r).sum()))
    if len(sys.argv) > 4: print("\n".join("".join("#" if bad[i, x] else "o" if hole[i, x] else "." if m[i, x] else " " for x in range(100, 300, 4)) for i in range(299, 100, -8)))
