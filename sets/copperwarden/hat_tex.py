"""Paints the Copper Warden hat's atlas from nothing: plaited straw, sackcloth, rope, wheat, iron, ember. -> tex_src/hat/*.png + emissive_linear.npy
  python hat_tex.py        (make_hat.py afterwards bakes the shade into it)"""
import os
import numpy as np
from PIL import Image
from hat_shape import *  # noqa
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex_src", "hat")
rng = np.random.default_rng(34)
base = np.zeros((N, N, 3)); height = np.zeros((N, N)); rough = np.full((N, N), .85); metal = np.zeros((N, N)); emis = np.zeros((N, N, 3), dtype=np.float32)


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


# ---- straw: rows of flat plait sewn round and round, each row a braid of flat stalks
ys, xs = box(STRAW); h, w = ys.stop - ys.start, xs.stop - xs.start
yy, xx = np.mgrid[0:h, 0:w]
t = (yy + .5) / h; rad, _ = profile(t[:, 0]); s = t * LENGTH; ang = (xx + .5) / w
PLAIT = .0135
row = np.floor(s / PLAIT + ang).astype(int); f = s / PLAIT + ang - row          # one long spiral, as a real hat is sewn
r_row = np.interp((row + .5) * PLAIT, np.linspace(0, LENGTH, h), rad)
count = np.maximum(np.round(2 * np.pi * r_row / .0125), 6)
p = ang * count + rng.random(4000)[row % 4000]
half = f < .5; g = np.where(half, f * 2, (1 - f) * 2)                            # two leaning halves meet in the middle: a braid
q = p + np.where(half, 0, .5) + g * .85
k = np.floor(q); fq = q - k
stalk = 1 - np.abs(fq * 2 - 1) ** 3.0
sid = ((k * 7919 + row * 104729 + half * 15485863).astype(np.int64)) % 100003
tone = rng.random(100003)[sid]
fibre = noise(h, w, .6, 5, 1) * .5 + noise(h, w, .5, 14, 2) * .5
edge = np.minimum(f, 1 - f)
ht = stalk * .8 + .5 * (1 - (np.abs(f - .5) * 2) ** 4) + .10 * fibre * stalk
c = ramp(.16 + .62 * tone + .06 * fibre, [(66, 50, 30), (104, 80, 48), (138, 110, 68), (164, 136, 90), (182, 158, 112)])
c *= (.50 + .50 * smooth(stalk, .05, .8))[..., None] * (.62 + .38 * smooth(edge, 0, .10))[..., None]
big = noise(h, w, 26, 60, 3)
dirt = np.clip(.5 + .35 * big, 0, 1)
band = np.exp(-((s - .245) / .030) ** 2)                                          # sweat and damp above and below the band
brim = smooth(t, EDGE - .085, EDGE - .004)
under = smooth(t, EDGE - .002, EDGE + .01)
dark = np.clip(.38 * dirt * smooth(t, .1, .5) + .45 * band * (.6 + .4 * dirt) + .35 * brim * (.5 + .5 * dirt), 0, .75)
c = c * (1 - dark[..., None] * np.array([.55, .66, .80])) * (1 - .28 * under)[..., None]
base[ys, xs] = c; height[ys, xs] = ht * 1.35; rough[ys, xs] = .74 + .10 * dirt - .08 * stalk

# ---- the neckerchief: a soft weave dyed madder red, a cream check, washed out where it folds
ys, xs = box(SACK); h, w = ys.stop - ys.start, xs.stop - xs.start
yy, xx = np.mgrid[0:h, 0:w]; u, v = (xx + .5) / w, (yy + .5) / h
P = 5.0
a, b = (xx + noise(h, w, 40, 40, 5) * 2) / P, (yy + noise(h, w, 40, 40, 6) * 2) / P
wa, we = np.abs(np.sin(np.pi * a)), np.abs(np.sin(np.pi * b))
over = ((np.floor(a) + np.floor(b)) % 2) > 0
ta, tb = rng.random(4000)[np.floor(a).astype(int)], rng.random(4000)[np.floor(b).astype(int) + 900]
ht = np.where(over, wa, we)
STEP = 12                                                                         # threads from one line of the check to the next
line = lambda q: (np.floor(q) % STEP < 2) * 1.0 + (np.floor(q) % STEP == 4) * .8
cream = np.where(over, line(a), line(b))
red = ramp(.45 + .30 * (np.where(over, ta, tb) - .5) + .12 * noise(h, w, 50, 50, 8), [(24, 28, 62), (38, 48, 98), (58, 74, 132), (90, 108, 164)])
pale = ramp(.6 + .3 * (np.where(over, ta, tb) - .5), [(150, 128, 98), (190, 168, 134), (214, 196, 164)])
c = red * (1 - cream)[..., None] + pale * cream[..., None]
c *= (.62 + .38 * smooth(ht, .1, .7))[..., None]
wash = np.clip(.5 + .4 * noise(h, w, 30, 18, 9), 0, 1); c = c * (1 - .16 * wash)[..., None] + np.array([.40, .46, .58]) * (.16 * wash)[..., None]
seam = np.exp(-((v - .030) / .004) ** 2); c *= (1 - .35 * seam)[..., None]; ht = ht - 1.2 * seam
base[ys, xs] = c; height[ys, xs] = ht * .55; rough[ys, xs] = .90

# ---- the small things
def strip(r, cols, seed, sy, sx, amp=.25, mid=.5):
    ys, xs = box(r); h, w = ys.stop - ys.start, xs.stop - xs.start
    n = noise(h, w, sy, sx, seed, False)
    return ys, xs, h, w, n, ramp(mid + amp * n, cols)


ys, xs, h, w, n, c = strip(ROPE, [(66, 48, 30), (112, 86, 54), (150, 121, 80), (182, 154, 108)], 40, .8, 5)
yy, xx = np.mgrid[0:h, 0:w]
base[ys, xs] = c; height[ys, xs] = .5 * n * .5 + .5 * np.sin(yy * .9 + n); rough[ys, xs] = .9
ys, xs, h, w, n, c = strip(WHEAT, [(122, 82, 28), (176, 128, 50), (208, 164, 78), (226, 192, 112)], 41, 7, .8, .22)
yy, xx = np.mgrid[0:h, 0:w]
base[ys, xs] = c * (.62 + .38 * smooth(yy / h, 0, .5))[..., None]; height[ys, xs] = .4 * n; rough[ys, xs] = .62
ys, xs, h, w, n, c = strip(IRON, [(74, 34, 22), (140, 68, 40), (190, 104, 62), (218, 140, 92)], 42, 4, 4, .20)
base[ys, xs] = c; height[ys, xs] = .5 * n; rough[ys, xs] = .42 + .1 * np.clip(n, -1, 1); metal[ys, xs] = .85
ys, xs, h, w, n, c = strip(EMBER, [(255, 150, 40), (255, 190, 80), (255, 226, 150)], 43, 10, 10)
base[ys, xs] = (.30, .14, .04); emis[ys, xs] = 2.4 * np.array([1.0, .46, .10]) * np.clip(1 + .35 * n, .3, 1.8)[..., None]; rough[ys, xs] = .4
ys, xs, h, w, n, c = strip(STRAND, [(106, 78, 40), (158, 124, 68), (196, 164, 104), (214, 190, 138)], 44, 1.2, 16, .28)
base[ys, xs] = c; height[ys, xs] = .5 * n; rough[ys, xs] = .74

for r, cols, seed in ((PETAL, [(176, 178, 120), (226, 222, 204), (242, 240, 230)], 45), (BLUE, [(56, 52, 110), (74, 92, 172), (112, 138, 206)], 46), (LEAF, [(62, 82, 34), (92, 116, 50), (124, 144, 72)], 47)):
    ys, xs, h, w, n, c = strip(r, cols, seed, 9, .9, .16)
    yy, xx = np.mgrid[0:h, 0:w]; base[ys, xs] = ramp(.12 + .8 * smooth(yy / h, 0, .35) + .16 * n, cols); height[ys, xs] = .35 * n; rough[ys, xs] = .7

gy, gx = np.gradient(gaussian_filter(height, .6)); K = 1.9
nx, ny = -gx * K, -gy * K; l = np.sqrt(nx * nx + ny * ny + 1)
normal = np.stack([nx / l, ny / l, 1 / l], -1) * .5 + .5


def save(a, name):
    a = np.repeat(a[..., None], 3, -1) if a.ndim == 2 else a
    Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))


for n_, a in (("base_painted", base), ("base_color", base), ("normal", normal), ("roughness", rough), ("metallic", metal), ("emissive", np.clip(emis, 0, 1) ** (1 / 2.2))):
    save(a, n_)
np.save(os.path.join(OUT, "emissive_linear.npy"), emis)
print("TEX ok", base.reshape(-1, 3).mean(0).round(3))
