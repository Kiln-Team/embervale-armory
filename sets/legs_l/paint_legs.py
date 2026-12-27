"""numpy: the painter's half of the trousers (legs_l/legs3.py makes the shapes): where on the leg each texel of L_A lies, and what is painted by place."""
import os, sys
ME_L = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME_L, os.path.join(ME_L, "..", "kit3"), os.path.join(ME_L, "..", "harvest")]
from paint3 import *  # noqa
from legplaces import Z0, Z1


def leg(r):
    """-> a (0 front, + inner side, pi back), z (metres) of each texel of L_A, and a noise maker: n(metres, seed)"""
    h, w, yy, xx, u, v = size(r); a = ((u - .04) / .92 - .5) * TAU_; z = Z0 + (Z1 - Z0) * v; return a, z, lambda s, k, st=1.0: noise(h, w, max(s / (Z1 - Z0) * h, .5), max(s * st / .50 * w, .5), k)


def over(A, r, k, col, amount=1.0, keep=.5):
    """a colour laid over the cloth where k says; keep = how much of the cloth's own light and dark stays"""
    ys, xs = box(r); b = A.base[ys, xs]; k = np.clip(k * amount, 0, 1)[..., None]; lum = b.mean(-1, keepdims=True); lum = lum / max(float(np.median(lum)), 1e-3); A.base[ys, xs] = b * (1 - k) + np.array(col) / 255 * (1 - keep + keep * lum) * k


def times(A, r, f): ys, xs = box(r); A.base[ys, xs] = np.clip(A.base[ys, xs] * np.asarray(f)[..., None], 0, 1)


def spot(a, z, a0, z0, ra, rz): return np.exp(-(((np.mod(a - a0 + np.pi, TAU_) - np.pi) / ra) ** 2 + ((z - z0) / rz) ** 2))


def worn(A, r, pale=(196, 182, 150), mud=(74, 56, 38), knee=.55, power=1.0, hem=.52):
    """years of kneeling: pale at the knee, the seat and down the front of the thigh; mud thrown up from below; dark where it creases behind the knee"""
    a, z, n = leg(r); m, f = n(.03, 901), n(.008, 902); k = (spot(a, z, 0, knee, .75, .07) + .55 * spot(a, z, 0, .68, .5, .12) + .5 * spot(a, z, np.pi, .92, .8, .08)) * np.clip(.65 + .35 * m + .15 * f, 0, 1.4)
    over(A, r, k, pale, .42 * power, .8); over(A, r, smooth(z + .030 * m + .010 * f, hem, hem - .11), mud, .55 * power, .5); over(A, r, spot(a, z, np.pi, .56, .9, .05) * np.clip(.7 + .4 * m, 0, 1), mud, .30 * power, .6); times(A, r, 1 + .07 * m + .04 * n(.10, 903))
