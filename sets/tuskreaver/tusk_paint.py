"""numpy: the Tuskreaver's materials: coarse boar hide, bristles, tusks with a sick violet light in their cracks; copper and rims are the Amberback's."""
import os, sys
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_H, "..", "amberback"), os.path.join(_H, "..", "harvest")]
from amber_paint import *  # noqa
HAIR = [(16, 11, 9), (36, 25, 19), (62, 44, 32), (98, 74, 54), (138, 112, 86)]


def hide(A, r, seed, wide, tall, long=.034, cols=HAIR):
    """short coarse hair lying downwards (v falls) in clumps, dark at the roots; wide, tall = the metres this place covers"""
    h, w, yy, xx, u, v = size(r); px, py = w / wide, h / tall; n = lambda sy, sx, k: noise(h, w, max(sy * py, .6), max(sx * px, .6), seed + k)
    lean = n(.06, .06, 0) * .010 * px; X = xx + lean * np.sin(yy / (.05 * py)); ix = np.clip(X.astype(int), 0, w - 1); hair = n(long * .5, .0009, 1)[np.arange(h)[:, None], ix]; fine = n(long * .3, .0004, 2)
    clump = np.zeros((h, w))
    for q, (lane, ln) in enumerate(((.0030, 1.0), (.0052, 1.35), (.0021, .7))):                  # three coats of tufts, each lane with a phase of its own
        ph = np.random.default_rng(seed + 4 + q).random(8192)[(X / (lane * px)).astype(int) % 8192]; c_ = np.abs((X / (lane * px)) % 1 - .5) * 2; f = ((v * tall / (long * ln)) + ph + .10 * c_ ** 2) % 1; clump += (1 - smooth(f, .50, 1.0)) * (1 - .35 * c_ ** 3) / 3
    big = n(.05, .05, 5); k = .16 + .13 * hair + .05 * fine + .12 * big + .34 * clump
    A.set(r, ramp(k, cols) * (.58 + .42 * clump)[..., None], 1.3 * hair + .5 * fine + 1.1 * clump, .88)


def bristle(A, r, seed=70):
    h, w, yy, xx, u, v = size(r); n = noise(h, w, 60, 1.4, seed); A.set(r, ramp(.24 + .12 * n + .42 * np.clip(1 - v, 0, 1) ** 2, [(12, 9, 9), (30, 22, 20), (62, 46, 38), (122, 96, 74)]), n, .8)


def tusk(A, r, E, seed=80, power=1.0):
    """v = 1 at the root, 0 at the tip: old ivory, black and violet towards the root, with glowing cracks"""
    h, w, yy, xx, u, v = size(r); n = noise(h, w, 70, 5, seed); g = noise(h, w, 26, 26, seed + 1); sick = smooth(v + .10 * g, .30, .85); ring = np.sin(2 * np.pi * (v * 13 + .3 * g))
    c = ramp(.62 + .10 * n + .08 * g + .04 * ring, [(96, 74, 50), (150, 124, 88), (198, 176, 136), (230, 216, 182)]); s = ramp(.40 + .16 * n + .14 * g, [(16, 11, 18), (38, 26, 40), (72, 50, 70), (120, 92, 108)]); c = c * (1 - sick)[..., None] + s * sick[..., None]
    f = noise(h, w, 44, 15, seed + 2) + .35 * noise(h, w, 9, 7, seed + 3); crack = np.exp(-(f / .070) ** 2) * smooth(v + .16 * g, .26, .62); halo = np.exp(-(f / .30) ** 2) * smooth(v + .16 * g, .30, .70)
    A.set(r, c * (1 - .75 * crack)[..., None] + np.array([.62, .30, .86]) * (.75 * crack)[..., None], .9 * n + .5 * ring - 2.6 * crack, .38 + .25 * sick)
    ys, xs = [slice(q.start // 2, q.stop // 2) for q in box(r)]; e = (np.array([1.25, .30, 2.5]) * power * (crack + .10 * halo)[..., None])[::2, ::2]; E[ys, xs] = e[: ys.stop - ys.start, : xs.stop - xs.start]


def bandstrap(A, r):
    c, ht, ro = leather(r, [(20, 13, 10), (40, 26, 19), (64, 43, 31), (94, 67, 48)], 62); h, w, yy, xx, u, v = size(r)
    for at in (.1, .9): c, ht = seam(c, ht, (u - at) * w, along=yy, pitch=15, width=2.0)
    A.set(r, c, ht, ro)


def wrapcloth(A, r, seed, pitch=4.6):
    c, ht = weave(r, [(34, 28, 24), (62, 52, 44), (92, 79, 66), (124, 108, 90)], pitch, seed, .34, .6); h, w, yy, xx, u, v = size(r); d = np.clip(.4 + .5 * noise(h, w, 40, 40, seed + 9), 0, 1); A.set(r, c * (1 - .45 * d)[..., None], ht * .5, .92)
