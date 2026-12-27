"""numpy: the Indigo Fen Stalker's materials: dyed reptile leather, linen, horn scales, old brass, seams of glow dust."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "harvest"))
from kit_paint import *  # noqa
INDIGO = [(14, 20, 38), (26, 38, 66), (42, 62, 98), (70, 96, 132)]; MOSS = [(24, 34, 30), (40, 58, 50), (64, 88, 74), (104, 126, 102)]


def reptile(A, r, seed, wide, tall, scale=.011, cols=INDIGO):
    """hide with small pointed scales in offset rows; wide, tall = the metres this place covers, scale = the width of one"""
    h, w, yy, xx, u, v = size(r); wob = noise(h, w, 50, 50, seed) * .25; big = noise(h, w, 90, 70, seed + 1); p = scale * (1 + .0 * big); X, Y = u * wide / p + wob, v * tall / (p * .72) + wob
    row = np.floor(Y); X2 = X + .5 * (row % 2); col = np.floor(X2); fx, fy = X2 - col - .5, Y - row; q = np.random.default_rng(seed + 2).random((997, 991)); tint = q[(row.astype(int)) % 997, col.astype(int) % 991]
    d = np.sqrt((fx * 1.75) ** 2 + ((fy - .45) * 1.35) ** 2); dome = np.clip(1 - d ** 2.4, 0, 1); keel = np.exp(-(fx / .07) ** 2) * dome; wear = smooth(noise(h, w, 24, 24, seed + 3) + .8 * dome, 1.1, 2.4)
    c = ramp(.36 + .30 * (tint - .5) + .14 * big + .22 * dome, cols) * (.38 + .62 * smooth(dome, .0, .45))[..., None]; c = c * (1 - .28 * wear)[..., None] + np.array([.44, .47, .44]) * (.28 * wear)[..., None]
    A.set(r, c, 3.0 * dome + .8 * keel, np.clip(.62 - .20 * dome + .1 * tint, .3, .9), 0)


def linen(A, r, cols, seed, pitch=5.0, border=0):
    c, ht = weave(r, cols, pitch, seed, .32, .62); h, w, yy, xx, u, v = size(r); dirt = smooth(v, .22, 0) * np.clip(.6 + .5 * noise(h, w, 20, 20, seed + 7), 0, 1); A.set(r, c * (1 - .45 * dirt)[..., None], ht * .5, .9)


def horn(A, r, seed=80):
    """one large scale, v = 1 at its root: growth rings, a pale worn tip"""
    h, w, yy, xx, u, v = size(r); n = noise(h, w, 5, 40, seed); ring = np.sin(2 * np.pi * (v * 9 + 1.1 * (u - .5) ** 2 * 4 + .15 * n)); tip = smooth(v + .05 * n, .38, .02)
    c = ramp(.40 + .08 * ring + .10 * noise(h, w, 40, 30, seed + 1) + .30 * tip, [(16, 24, 40), (32, 52, 74), (62, 94, 110), (150, 170, 156), (206, 206, 176)]); A.set(r, c, 1.2 * ring + .5 * n, .42 + .10 * tip)


def brass(A, r): c, n = streaks(r, [(66, 52, 28), (112, 90, 48), (158, 130, 74), (196, 170, 108)], 40, 5, 5, .22); A.set(r, c, .6 * n, .45, .9)


def strap(A, r):
    c, ht, ro = leather(r, [(24, 18, 16), (44, 33, 28), (68, 52, 42), (96, 76, 60)], 62); h, w, yy, xx, u, v = size(r)
    for at in (.1, .9): c, ht = seam(c, ht, (u - at) * w, along=yy, pitch=15, width=2.0)
    A.set(r, c, ht, ro)


def glow(A, r, E, col=(.30, 1.05, 1.25), power=1.6):
    """a cord soaked in glow dust: brighter in the middle, in uneven grains"""
    h, w, yy, xx, u, v = size(r); g = noise(h, w, 2.5, 5, 90); k = np.clip(.75 + .3 * noise(h, w, 9, 24, 91), .3, 1.5) * np.exp(-((v - .5) / .34) ** 2); A.set(r, np.array([.55, .86, .90]) * (.55 + .45 * np.clip(k, 0, 1))[..., None], g, .7)
    ys, xs = [slice(s.start // 2, s.stop // 2) for s in box(r)]; e = (np.array(col) * power * (k * (1 + .25 * np.clip(g, -1, 2)))[..., None])[::2, ::2]; E[ys, xs] = e[: ys.stop - ys.start, : xs.stop - xs.start]


def finish(A, out, E=None): A.save(out, 1.9); np.save(os.path.join(out, "emissive_linear.npy"), np.zeros((1024, 1024, 3), np.float32) if E is None else E)
