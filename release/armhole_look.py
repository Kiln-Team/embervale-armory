"""armhole_look.py <out.jpg> <set | set=chest.glb ...>: does one look INTO a chest under the arms with the bow drawn? Two pictures a chest, the worst view of each side, painted, with the largest place (cm2) that lies more than 3 cm behind the coat round it.
armhole_check.py asks only whether the first surface looks away. Sporecap's robe passed it: behind its deep armhole lies an undershirt that looks the right way, dark in the game, a hole to the eye.
The number is no verdict (a cuirass over a painted coat gives 50 to 100): LOOK at each picture for bare dark or plain cloth behind an edge.
Triangles with a second material (Noon Lion, Sporecap, Greenwood: the game's own cloth) are plain brown here: they do NOT use the chest's picture; painting them with it hides exactly what one looks for"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import json, os, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, "sets", "fine"), os.path.join(G, "release"), (gear_paths.WORK + "/py")]
import numpy as np, armsup as a, raster as r
from PIL import Image, ImageDraw
from scipy import ndimage as nd


def second(path):
    """True for the triangles that have the game's own material, in the order of armhole_check.worn()"""
    b = open(path, "rb").read(); n = int.from_bytes(b[12:16], "little"); J = json.loads(b[20:20 + n]); return np.concatenate([np.full(J["accessors"][p["indices"]]["count"] // 3, bool(p.get("material", 0))) for x in J["nodes"] if "mesh" in x and "skin" in x for p in J["meshes"][x["mesh"]]["primitives"]])


def pits(V, F, W, M, n=230, tall=.46, deep=.03, wide=.13):
    """-> [(cm2, number of the view, middle, direction)], 42 views an arm"""
    Q = a.f.bend(V, W, M); rest = V[F].mean(1)[:, 2]; s = n / tall; b = int(wide * s) | 1; out = []; body = np.flatnonzero(W[:, a.ac.ARMS].sum(1)[F].max(1) <= .3)
    for k, (m, d) in enumerate(a.eyes(M, 14)):
        I = a.picture(Q, F, m, d, n=n, tall=tall)[0]; J, Y, _ = a.picture(Q, F[body], m, d, n=n, tall=tall); z = np.where(J >= 0, 50 - Y, -1.); y, x = np.mgrid[:n, :n]; round_ = nd.grey_erosion(nd.grey_dilation(z, size=(b, b)), size=(b, b))
        p = (I >= 0) & (np.where(J >= 0, body[J], -2) == I) & (((y - n / 2) ** 2 + (x - n / 2) ** 2) / s ** 2 + z ** 2 < .16 ** 2) & (round_ - z > deep) & (rest[I] > 1.08) & (rest[I] < 1.40); L, q = nd.label(nd.binary_opening(p, np.ones((4, 4)))); out.append((float(np.bincount(L.ravel())[1:].max() / s ** 2 * 1e4) if q else 0., k, m, d))
    return out


def view(V, U, F, Q, im, two, d, at, tall=.5, n=360):
    return r.shot([(Q, F[~two], (U, im), 0.)] + ([(Q, F[two], "#5a4a3c", 0.)] if two.any() else []), d, at, tall, 2 * n, 2 * n, cull=True).convert("RGB").resize((n, n))


if __name__ == "__main__":
    C = []; M = a.ac.posed()
    for x in sys.argv[2:]:
        s, _, p = x.partition("="); p = p or G + "/sets/%s_f/glb/chest_rigged.glb" % s; im = np.asarray(Image.open(G + "/sets/%s_f/tex_src/chest/base_color.png" % s).convert("RGB")); V, U, F, W = a.ac.worn(p); two = second(p); Q = a.f.bend(V, W, M); P = pits(V, F, W, M); L = [max(q for q in P if q[1] // 42 == j) for j in (0, 1)]; print("%-18s left %5.1f  right %5.1f cm2%s" % (s, L[0][0], L[1][0], "  second material" if two.any() else ""), flush=True)
        for j, (v, _, m, d) in enumerate(L): t = view(V, U, F, Q, im, two, d, m); ImageDraw.Draw(t).text((5, 4), "%s %s %.0f cm2" % (s, ("left", "right")[j], v), fill=(255, 255, 0)); C.append(t)
    n = 360; o = Image.new("RGB", (n * 6, n * -(-len(C) // 6))); [o.paste(t, (i % 6 * n, i // 6 * n)) for i, t in enumerate(C)]; o.save(sys.argv[1], quality=88)
