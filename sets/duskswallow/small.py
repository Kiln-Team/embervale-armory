"""The few scipy functions the shapes need, in numpy: Blender's Python has no scipy."""
import numpy as np


def _pad(a, r, ax, mode): w = [(0, 0)] * a.ndim; w[ax] = (r, r); return np.pad(a, w, "wrap" if mode == "wrap" else "edge")
def _each(x, n): return tuple(x) if isinstance(x, (tuple, list)) else (x,) * n


def gaussian_filter(a, s, mode="nearest"):
    a = np.asarray(a, float)
    for ax, (q, m) in enumerate(zip(_each(s, a.ndim), _each(mode, a.ndim))):
        if q <= 0: continue
        r = min(int(4 * q + .5), a.shape[ax] - 1); k = np.exp(-.5 * (np.arange(-r, r + 1) / q) ** 2); k /= k.sum(); a = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), ax, _pad(a, r, ax, m))
    return a


def maximum_filter(a, n, mode="nearest"):
    a = np.asarray(a, float)
    for ax, (q, m) in enumerate(zip(_each(n, a.ndim), _each(mode, a.ndim))): r = q // 2; b = _pad(a, r, ax, m); a = np.max([np.take(b, np.arange(i, i + a.shape[ax]), ax) for i in range(2 * r + 1)], 0)
    return a


def map_coordinates(a, at, order=1):
    i, j = (np.clip(np.asarray(x, float), 0, n - 1) for x, n in zip(at, a.shape)); i, j = np.broadcast_arrays(i, j); i0, j0 = np.minimum(i.astype(int), a.shape[0] - 2), np.minimum(j.astype(int), a.shape[1] - 2); f, g = i - i0, j - j0; return (a[i0, j0] * (1 - f) + a[i0 + 1, j0] * f) * (1 - g) + (a[i0, j0 + 1] * (1 - f) + a[i0 + 1, j0 + 1] * f) * g


def pchip(x, X, Y):
    """a curve through the points that never overshoots them (Fritsch and Carlson)"""
    X, Y = np.asarray(X, float), np.asarray(Y, float); h = np.diff(X); d = np.diff(Y) / h; m = np.zeros(len(X)); m[0], m[-1] = d[0], d[-1]; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; same = d[:-1] * d[1:] > 0; m[1:-1][same] = ((w1 + w2)[same]) / (w1[same] / d[:-1][same] + w2[same] / d[1:][same])
    x = np.clip(np.asarray(x, float), X[0], X[-1]); i = np.clip(np.searchsorted(X, x, "right") - 1, 0, len(h) - 1); t = (x - X[i]) / h[i]; return Y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i] * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h[i] * t * t * (t - 1)
