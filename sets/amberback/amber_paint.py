"""numpy: the Amberback set's materials: hammered copper with verdigris, brass rims, quilted linen, amber that glows. Sizes in metres, so that a
short lame and a tall plate get the same dents."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "harvest"))
from kit_paint import *  # noqa


def copper(A, r, seed, ribs=(), wide=.27, tall=.30, edge=.16):
    """v runs from the plate's top (1) to its lower edge (0): polished on the crown, verdigris in the grooves and along the lower edge"""
    h, w, yy, xx, u, v = size(r); px, py = w / wide, h / tall; n = lambda s, k, a=1.0: noise(h, w, max(s * py, .5), max(s * a * px, .5), seed + k)
    big, mid, fine, dent = n(.018, 0), n(.0036, 1), n(.0007, 2), n(.0030, 3); pits = smooth(n(.0010, 4), 1.6, 2.4)
    groove = sum((np.exp(-((u - .5 - s) * wide / .0018) ** 2) for s in ribs), np.zeros((h, w)))
    c = ramp(.50 + .13 * big + .07 * mid + .03 * fine + .10 * (v - .5), [(66, 32, 22), (122, 62, 40), (172, 94, 60), (212, 138, 94)])
    low = v * tall; green = np.clip(.9 * groove + .85 * smooth(low + .004 * mid, .016, .001) + .5 * smooth(np.abs(u - .5), .45, .5) + .75 * smooth(.6 * big + .5 * mid, .5, 1.4) + .7 * pits, 0, 1) * np.clip(.75 + .25 * fine, 0, 1)
    vg = ramp(.5 + .2 * mid + .12 * fine, [(30, 68, 62), (56, 110, 98), (96, 150, 132), (142, 186, 166)])
    scr = smooth(n(.0003, 5, 24) + .3 * mid, 2.3, 3.2); c = c * (1 - .3 * scr)[..., None] + np.array([.92, .68, .50]) * (.3 * scr)[..., None]
    A.set(r, c * (1 - .82 * green)[..., None] + vg * (.82 * green)[..., None], 1.1 * dent - 3.0 * groove - .8 * pits, np.clip(.36 + .05 * mid + .45 * green, .2, .95), 1 - .85 * green)


def rim(A, r):
    c, n = streaks(r, [(84, 54, 28), (140, 96, 48), (190, 142, 78), (224, 184, 116)], 40, 3, 10, .22); A.set(r, c, .5 * n, .36, .95)


def quilt(A, r, seed, P=62):
    c, ht = weave(r, [(26, 32, 52), (42, 52, 80), (60, 72, 104), (82, 94, 124)], 4.5, seed, .3, .7); h, w, yy, xx, u, v = size(r)
    a, b = np.abs((xx + yy) / P % 1 - .5), np.abs((xx - yy) / P % 1 - .5); line = np.exp(-((.5 - np.maximum(a, b)) / .05) ** 2)
    A.set(r, c * (1 - .45 * line)[..., None], ht * .4 - 2.2 * line, .92)


def strap(A, r):
    c, ht, ro = leather(r, [(40, 24, 15), (70, 44, 28), (98, 64, 42), (130, 90, 60)], 62); h, w, yy, xx, u, v = size(r)
    for at in (.1, .9): c, ht = seam(c, ht, (u - at) * w, along=yy, pitch=15, width=2.0)
    A.set(r, c, ht, ro)


def amber(A, r, E, power=1.0):
    """a lump of amber; writes its glow into E (1024 x 1024 x 3, rows from the bottom as in the atlas)"""
    h, w, yy, xx, u, v = size(r); k = noise(h, w, 50, 40, 50) + .4 * noise(h, w, 12, 12, 51); core = np.exp(-(((u - .5) / .34) ** 2 + ((v - .5) / .34) ** 2))
    crack = np.exp(-(noise(h, w, 34, 34, 52) / .05) ** 2) * .6; c = ramp(.45 + .16 * k + .25 * core, [(92, 34, 6), (178, 84, 14), (232, 142, 34), (255, 206, 104)])
    A.set(r, c * (1 - .3 * crack)[..., None], .4 * k - .8 * crack, .14, 0); ys, xs = [slice(s.start // 2, s.stop // 2) for s in box(r)]
    g = (np.array([2.6, 1.05, .16]) * power * (.22 + .9 * core + .10 * np.clip(k, -1, 2))[..., None])[::2, ::2]; E[ys, xs] = g[: ys.stop - ys.start, : xs.stop - xs.start]


def finish(A, out, E=None):
    A.save(out, 1.9); np.save(os.path.join(out, "emissive_linear.npy"), np.zeros((1024, 1024, 3), np.float32) if E is None else E)
