"""The split tail's picture: black silk with soft folds, a band of dusk red along the hem, copper cord between and along every edge. -> tex_src/cloak here and in ../duskswallow_f"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa
import cloak3 as K
Q_ = np.linspace(0, 1, 200); LEN = lambda s: np.interp(s, Q_, np.convolve(np.pad(np.interp(Q_, [0, .15, .40, .62, .80, .90, 1], [.24, .29, .47, .70, .93, .80, .62]), 2, "edge"), np.ones(5) / 5, "valid"))      # as tails.py cuts it
s = np.abs(u - .5) * 2; L = LEN(s); WIDE = .27; side = np.minimum(1 - s, s) * WIDE
sys.path.insert(0, (gear_paths.WORK + "/py"))
from scipy.spatial import cKDTree
from scipy.ndimage import zoom
def near(line): n = 512; g = (np.arange(n) + .5) / n; a, b = np.meshgrid(np.abs(g - .5) * 2, g); d = cKDTree(line).query(np.stack([a * WIDE, b * LEN(a)], -1).reshape(-1, 2))[0].reshape(n, n); k = s.shape[0] // n; return zoom(d, s.shape[0] / n, order=1, mode="nearest", grid_mode=True)
q_ = np.linspace(0, 1, 3000); hem = near(np.stack([q_ * WIDE, LEN(q_)], -1)); edge_ = np.minimum(hem, side)      # metres from the hem and from the nearest edge, measured on the cloth
BAND = .050; t_ = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); cord = lambda d, r: np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))


X_, Y_ = u * 2 * WIDE, v * L                                          # metres on the cloth, across and down
def feathers():
    """rows of long feathers one over the other, woven tone on tone: 0..1 tone, height"""
    W, R, LONG = .046, .074, .118; tone = np.zeros_like(u); hh = np.zeros_like(u); done = np.zeros(u.shape, bool)
    for back in (0, 1):                                              # the upper feather lies over the roots of the row below
        r = np.floor(Y_ / R) - 1 + back; x = X_ / W + .5 * (r % 2); q = (x - np.floor(x) - .5) * 2; k = (Y_ - r * R) / LONG; w = np.where(k < .55, 1., np.sqrt(np.clip(1 - ((k - .55) / .45) ** 2, 0, 1)) * .90 + .10 * np.clip((1 - k) / .45, 0, 1)); on = (k < 1) & (np.abs(q) <= w) & ~done
        e = np.clip((w - np.abs(q)) / .16, 0, 1) * np.clip((1 - k) / .06, 0, 1); barb = .5 + .5 * np.sin((Y_ / .0058 - np.abs(q) * 2.4) * 2 * np.pi); shaft = np.exp(-(q / .05) ** 2); rim = np.exp(-((e - .45) / .28) ** 2); tone = np.where(on, .22 + .30 * k + .20 * (barb - .5) + .42 * rim - .25 * (e < .06) + .26 * shaft, tone); hh = np.where(on, .80 * e + .40 * barb + .50 * shaft, hh); done |= on
    return np.clip(tone, 0, 1), hh


def own(col, h):
    f, fh = feathers(); k = np.clip(f + .16 * noise(40, 5) - .06, 0, 1)[..., None]; dark = np.array([.050, .054, .074]) * (1 - k) + np.array([.128, .142, .205]) * k; g = np.clip(.45 + .35 * noise(9, 6), 0, 1)[..., None]; red = np.array([.210, .042, .040]) * (1 - g) + np.array([.370, .085, .075]) * g; b = t_(hem, BAND + .001, BAND - .001)[..., None]; c = dark * (1 - b) + red * (.70 + .30 * h[..., None]) * b
    a = np.maximum(cord(edge_ - .0050, .0036), cord(hem - BAND, .0030) * (side > .004)); tw = .80 + .20 * np.sin((u * WIDE * 2 + v * L) * 2 * np.pi / .0052); c = c * (1 - .5 * t_(np.minimum(np.abs(edge_ - .0050), np.abs(hem - BAND)), .0085, .0030))[..., None]; m = (a > .05).astype(float)[..., None]; c = c * (1 - m) + np.array([.66, .39, .26]) * (tw * (.55 + .45 * a))[..., None] * m; hb = fh * (1 - b[..., 0]) + .35 * h * b[..., 0]; own.shine = (1 - b[..., 0]) * (1 - m[..., 0]); return c, hb * (1 - a) + 2.6 * a, None


def finish(d):
    """satin where it is dark (a little like the feathers' metal), and hanging folds in the normals: four a flap, soft at the belt, deeper below"""
    small = lambda q: np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), "L").resize((S, S), Image.BOX), float) / 255; w = small(own.shine); png = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(d, n)); png(np.repeat((.62 * w)[..., None], 3, 2), "metallic.png"); png(np.repeat((.84 - .34 * w)[..., None], 3, 2), "roughness.png")
    g = (np.arange(S) + .5) / S; uu, vv = np.meshgrid(g, g); ss = np.abs(uu - .5) * 2; sg = np.sign(uu - .5); p = ss + .035 * np.sin(vv * 5 + sg) ; slope = np.zeros_like(p)
    for c, r, dep in ((.14, .055, .8), (.36, .075, 1.), (.60, .070, .9), (.82, .060, 1.)): x = (p - c) / r; slope += dep * -x * np.exp(-.5 * x * x) * 1.65 * .42
    slope *= sg * t_(vv, .02, .40); f = os.path.join(d, "normal.png"); n = np.asarray(Image.open(f).convert("RGB"), float) / 255 * 2 - 1; n[..., :2] *= 1 + .5 * w[..., None]; n[..., 0] -= slope * np.maximum(n[..., 2], .3); n /= np.linalg.norm(n, axis=-1, keepdims=True); png(n * .5 + .5, "normal.png")


def draw(line, dot): pass
if __name__ == "__main__":
    cloak(ME, (.09, .09, .115), (.15, .15, .19), (.66, .39, .26), draw, seed=427, notches=(), fringe=0, dirt=.03, edge=2., own=own); d = os.path.join(ME, "tex_src", "cloak"); finish(d)
    import shutil
    o = os.path.join(ME, "..", "duskswallow_f", "tex_src", "cloak"); os.makedirs(o, exist_ok=True); [shutil.copy(os.path.join(d, x), o) for x in os.listdir(d)]; print("TEX tail ok")
