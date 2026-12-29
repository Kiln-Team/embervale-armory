"""Paints the Dusk Swallow's base pictures: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy      (paint.py works on them afterwards)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
import layout                                                         # first: it puts this set's places into kit3's lists
from paint3 import *  # noqa
w = sys.argv[1]; A, E, _, OUT = start(ME, w); p = NS(**layout.of(w)); layout.write(w, ME); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
LAC = [(44, 43, 46), (52, 51, 55), (59, 58, 63), (70, 69, 76)]; INK = [(36, 37, 42), (40, 42, 52), (44, 48, 64), (54, 60, 84)]; COP = [(118, 66, 42), (158, 94, 62), (188, 118, 80), (222, 156, 114)]; IRON = [(40, 38, 40), (52, 50, 53), (64, 62, 66), (84, 82, 88)]
SILK = [(18, 18, 22), (25, 25, 31), (33, 33, 41), (46, 46, 56)]; HIDE_ = [(20, 17, 18), (31, 27, 27), (43, 37, 36), (64, 55, 53)]; STEEL = [(128, 134, 144), (160, 167, 178), (188, 195, 205), (222, 227, 234)]


def flat(r, cols, s, rough, met=1.):
    """a calm surface: one tone with long, soft clouds"""
    h, W, yy, xx, u, v = size(r); n = noise(h, W, 150, 150, s); A.set(r, ramp(np.clip(.5 + .13 * n, 0, 1), cols), 0 * u, rough + .03 * n, met)


def vane(r, seed, cols=INK, rough=.34):
    """a feather: v along it (1 at its root), u across: fine barbs that run out from the shaft to the tip, two or three of them parted, the shaft smooth. The blue lies along the shaft, the borders go black"""
    h, W, yy, xx, u, v = size(r); x = np.abs(u - .5) * 2; n, m = noise(h, W, 90, 60, seed), noise(h, W, 26, 6, seed + 1); q = v * 34 + x * 5.2 + .10 * m; barb = .5 + .5 * np.sin(q * 2 * np.pi); g = np.random.default_rng(seed + 2); part_ = np.zeros_like(u)
    for v0, s, L in ((.30, 1, .9), (.52, -1, .75), (.66, 1, .55)): d = (v - v0) * 34 + (x - 1) * 5.2; part_ = np.maximum(part_, np.exp(-(d / .30) ** 2) * st(x, 1 - L, 1.) * ((u - .5) * s > 0))
    k = np.clip(.60 - .50 * st(x, .10, .95) + .10 * n + .10 * (barb - .5) * st(x, .06, .16), 0, 1); c = ramp(k, cols); sh = np.exp(-(x / .055) ** 2); c = c * (1 - .45 * part_)[..., None] * (1 + .10 * sh)[..., None]; A.set(r, c, .42 * barb * st(x, .06, .18) - 1.5 * part_ + 1.0 * sh, np.clip(rough + .05 * n + .07 * (barb - .5), .15, .8), 1.)


def silk(r, seed, cols=SILK, quilt=0.):
    """black cloth with a fine twill; quilt: rows of stitches that hold a padding"""
    cloth(A, r, cols, seed, 4.6, dirt=.12, fold=.06)
    if quilt: h, W, yy, xx, u, v = size(r); ys, xs = box(r); a, b = np.mod(u * quilt + v * quilt * 1.35, 1) - .5, np.mod(u * quilt - v * quilt * 1.35, 1) - .5; d = np.minimum(np.abs(a), np.abs(b)); k = np.exp(-(d / .055) ** 2); A.height[ys, xs] += 5.0 * np.sqrt(np.clip(d, 0, .5)) ; A.base[ys, xs] = A.base[ys, xs] * (1 - .40 * k)[..., None]


def blade(r):
    """u across (its ridge in the middle), v along (1 at the hilt): bright ground flats, a dark fuller, a line of copper in it near the hilt"""
    h, W, yy, xx, u, v = size(r); x = np.abs(u - .5) * 2; n, f = noise(h, W, 160, 40, 41), noise(h, W, 3, 60, 42); c = ramp(np.clip(.52 + .10 * n + .05 * f, 0, 1), STEEL); g = st(x, .20, .12)[..., None]; c = c * (1 - g) + ramp(np.clip(.4 + .1 * n, 0, 1), IRON) * g; cu = (st(x, .07, .04) * st(v, .60, .64))[..., None]; c = c * (1 - cu) + np.array(COP[2]) / 255. * cu if c.max() <= 1.01 else c * (1 - cu) + np.array(COP[2]) * cu; A.set(r, c, .05 * f, np.clip(.22 + .16 * g[..., 0] + .03 * n, .12, .8), 1.)


def glows(r): h, W, yy, xx, u, v = size(r); c = np.exp(-((v - .5) / .20) ** 2)[..., None]; A.set(r, np.array([.70, .22, .05]) * (1 - c) + np.array([1., .62, .22]) * c, 0 * u, .3); emit(r, E, np.array([1.55, .42, .055]) * (.55 + .45 * c) + np.array([.6, .42, .16]) * c ** 2)
def pearl_(r): h, W, yy, xx, u, v = size(r); n = noise(h, W, 50, 50, 77); A.set(r, ramp(np.clip(.6 + .12 * n + .2 * (v - .5), 0, 1), [(150, 128, 122), (196, 178, 168), (222, 208, 198), (240, 230, 224)]), 0 * u, .18)


flat(p.S1, COP, 85, .28); flat(p.S2, IRON, 95, .42); hide(A, p.S3, 50, HIDE_); flat(p.COP, COP, 86, .30); glows(p.S5); pearl_(p.PEARL)
if w != "rapier": flat(p.M1, LAC, 20, .27)
vane(p.M2, 31)
if w == "chest": silk(p.TORSO, 210, quilt=9.); [silk(r, 211 + i) for i, r in enumerate((p.SLEEVE_L, p.SLEEVE_R))]; silk(p.S4, 60)
elif w == "helm": flat(p.BEAK, [(36, 34, 36), (44, 42, 44), (52, 50, 52), (66, 63, 66)], 21, .24); silk(p.S4, 131)
elif w in ("hands", "legs", "feet"): [hide(A, r, 210 + i, HIDE_) for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE))]; silk(p.S4, 61); (silk(p.L_A, 210) if w == "legs" else None)
else: blade(p.BLADE); flat(p.M1, LAC, 22, .27); hide(A, p.S4, 340, HIDE_)
finish(A, E, OUT, "duskswallow " + w)
