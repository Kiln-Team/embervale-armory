"""numpy: what the Copper Warden's painters share: noise, colour ramps, weaves, leather, rope, wood, iron, and the saving."""
import os
import numpy as np
N = 2048
rng = np.random.default_rng(34)


def smooth(x, a, b):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gaussian_filter(a, sigma, mode="nearest"):
    """a gaussian blur, one axis after the other; mode "wrap" goes round the edge"""
    sig = sigma if isinstance(sigma, tuple) else (sigma, sigma)
    md = mode if isinstance(mode, tuple) else (mode, mode)
    for ax in (0, 1):
        n = a.shape[ax]; pad = 0 if md[ax] == "wrap" else min(int(4 * sig[ax]) + 1, n - 1)
        b = np.pad(a, [(pad, pad) if i == ax else (0, 0) for i in (0, 1)], "edge")
        f = np.exp(-2 * (np.pi * sig[ax] * np.fft.rfftfreq(b.shape[ax])) ** 2)
        b = np.fft.irfft(np.fft.rfft(b, axis=ax) * (f[:, None] if ax == 0 else f), n=b.shape[ax], axis=ax)
        a = b[pad:pad + n] if ax == 0 else b[:, pad:pad + n]
    return a


def noise(h, w, sy, sx, seed, wrap=True):
    a = gaussian_filter(np.random.default_rng(seed).normal(size=(h, w)), (sy, sx), mode=("nearest", "wrap" if wrap else "nearest"))
    return a / a.std()


def box(r):
    return slice(int(r[1] * N), int(r[3] * N)), slice(int(r[0] * N), int(r[2] * N))


def ramp(t, cols):
    t = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); f = (t - i)[..., None]
    c = np.array(cols, dtype=float) / 255
    return c[i] * (1 - f) + c[i + 1] * f


class Atlas:
    def __init__(self):
        self.base, self.height, self.rough, self.metal = np.zeros((N, N, 3)), np.zeros((N, N)), np.full((N, N), .85), np.zeros((N, N))
        self.emis = np.zeros((N, N, 3), dtype=np.float32)

    def set(self, r, c, ht, rough, metal=0):
        ys, xs = box(r); self.base[ys, xs], self.height[ys, xs], self.rough[ys, xs], self.metal[ys, xs] = c, ht, rough, metal

    def save(self, out, bump=1.9):
        from PIL import Image
        os.makedirs(out, exist_ok=True)
        gy, gx = np.gradient(gaussian_filter(self.height, .6)); nx, ny = -gx * bump, -gy * bump; l = np.sqrt(nx * nx + ny * ny + 1)
        for n, a in (("base_painted", self.base), ("base_color", self.base), ("normal", np.stack([nx / l, ny / l, 1 / l], -1) * .5 + .5), ("roughness", self.rough), ("metallic", self.metal)):
            a = np.repeat(a[..., None], 3, -1) if a.ndim == 2 else a
            Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, n + ".png"))


def size(r):
    ys, xs = box(r); h, w = ys.stop - ys.start, xs.stop - xs.start
    yy, xx = np.mgrid[0:h, 0:w]; return h, w, yy, xx, (xx + .5) / w, (yy + .5) / h


def weave(r, cols, pitch=5.0, seed=5, contrast=.3, dark=.62):
    """plain woven cloth -> colour, height, over (warp on top), warp and weft numbers"""
    h, w, yy, xx, u, v = size(r); q = np.random.default_rng(seed)
    a, b = (xx + noise(h, w, 40, 40, seed) * 2) / pitch, (yy + noise(h, w, 40, 40, seed + 1) * 2) / pitch
    over = ((np.floor(a) + np.floor(b)) % 2) > 0; ta, tb = q.random(5000)[np.floor(a).astype(int)], q.random(5000)[np.floor(b).astype(int) + 900]
    ht = np.where(over, np.abs(np.sin(np.pi * a)), np.abs(np.sin(np.pi * b)))
    c = ramp(.5 + contrast * (np.where(over, ta, tb) - .5) + .12 * noise(h, w, 60, 60, seed + 2), cols) * (dark + (1 - dark) * smooth(ht, .1, .7))[..., None]
    return c, ht


def leather(r, cols, seed=60, grain=1.0):
    """hide: a net of fine cracks between grains, scuffs, darker with use"""
    h, w, yy, xx, u, v = size(r)
    n = noise(h, w, 2.2, 2.2, seed) + .6 * noise(h, w, 1.1, 1.1, seed + 1); cr = np.exp(-(noise(h, w, 3.0, 3.0, seed + 2) / .16) ** 2)
    big, mid = noise(h, w, 70, 60, seed + 3), noise(h, w, 14, 10, seed + 4)
    c = ramp(.46 + .15 * big + .08 * mid + .022 * n, cols) * (1 - .15 * cr)[..., None]
    sc = smooth(noise(h, w, 1.0, 16, seed + 5) + .5 * mid, 2.2, 3.4); c = c * (1 - .4 * sc)[..., None] + np.array([.62, .47, .33]) * (.4 * sc)[..., None]
    return c, (.22 * n - .7 * cr) * .34 * grain, np.clip(.62 + .08 * mid - .06 * big, .4, .9)


def seam(c, ht, d, thread=(.74, .64, .46), pitch=11.0, along=None, width=1.6):
    """a row of stitches where d (pixels from the line) is 0; along = pixels along the line"""
    on = smooth(np.abs(d), width + .8, width - .4) * smooth(np.abs((along / pitch) % 1 - .5), .36, .26)
    grv = np.exp(-(d / (width * 2.2)) ** 2); c = c * (1 - .40 * grv)[..., None]
    return c * (1 - on)[..., None] + np.array(thread) * on[..., None], ht - .8 * grv + 1.4 * on


def streaks(r, cols, seed, sy, sx, amp=.25, mid=.5):
    h, w = size(r)[:2]; n = noise(h, w, sy, sx, seed, False); return ramp(mid + amp * n, cols), n


def rope_(A, r):
    c, n = streaks(r, [(66, 48, 30), (112, 86, 54), (150, 121, 80), (182, 154, 108)], 40, .8, 5); yy = size(r)[2]; A.set(r, c, .25 * n + .5 * np.sin(yy * .9 + n), .9)


def iron_(A, r):
    c, n = streaks(r, [(74, 34, 22), (140, 68, 40), (190, 104, 62), (218, 140, 92)], 42, 4, 4, .20); g = smooth(noise(*size(r)[:2], 7, 7, 91, False), .9, 2.0)[..., None] * .7; c = c * (1 - g) + np.array([.30, .50, .42]) * g; A.set(r, c, .5 * n, .42 + .1 * np.clip(n, -1, 1) + .3 * g[..., 0], .85 * (1 - g[..., 0]))


def wood_(A, r, cols=((74, 48, 28), (116, 78, 46), (150, 106, 66), (172, 130, 86))):
    c, n = streaks(r, list(cols), 48, 22, 1.4, .24); A.set(r, c, .5 * n, .62)


def wheat_(A, r):
    c, n = streaks(r, [(122, 82, 28), (176, 128, 50), (208, 164, 78), (226, 192, 112)], 41, 7, .8, .22); v = size(r)[5]; A.set(r, c * (.62 + .38 * smooth(v, 0, .5))[..., None], .4 * n, .62)


def strand_(A, r):
    c, n = streaks(r, [(106, 78, 40), (158, 124, 68), (196, 164, 104), (214, 190, 138)], 44, 1.2, 16, .28); A.set(r, c, .5 * n, .74)
