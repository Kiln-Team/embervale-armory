"""python steppewarden_n/hat_tex.py: paints the Steppe Warden's rider's hat (white felt with sewn-on ram's horns, a woven band, fur, a hawk's feather) into the right half of a picture, the present hat's
(scarf, neck cloth, lantern) in the left -> steppewarden_n/tex_src/hat (4096 x 2048)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, sys
ME = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(ME, ".."); sys.path[:0] = [ME, os.path.join(SETS, "kit3"), (gear_paths.WORK + "/py")]
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from paint3 import *  # noqa
from hat_places import *  # noqa
PREV = os.path.join(SETS, "steppewarden_f"); KEPT = os.path.join(PREV, "work", "hat_before"); OLD = os.path.join(KEPT if os.path.isdir(KEPT) else PREV, "tex_src", "hat"); OUT, TMP = os.path.join(ME, "tex_src", "hat"), (gear_paths.WORK + "/scratch/round_n/steppewarden/tex"); os.makedirs(OUT, exist_ok=True); A = Atlas(); T = 2 * np.pi
RED, DEEP, CREAM, OCHRE, DARK = (np.array(x) for x in ((.47, .120, .080), (.26, .058, .046), (.78, .71, .57), (.68, .43, .17), (.125, .080, .062)))      # the blanket's own wools
# ---- felt: matted white wool. u = round the head (0 = behind), v = height
h, w, yy, xx, u, v = size(FELT); n = lambda sy, sx, k: noise(h, w, sy, sx, 900 + k); fib = np.zeros((h, w))
for i, a in enumerate((0, .8, 1.6, 2.4)):
    q = np.random.default_rng(910 + i).normal(size=(h, w)); o = np.zeros((h, w))
    for s in range(-7, 8): o += np.roll(q, (int(round(np.sin(a) * s)), int(round(np.cos(a) * s))), (0, 1))
    fib = np.maximum(fib, o / 15 ** .5)
fib = (fib - fib.mean()) / fib.std(); big, mid, small = n(80, 80, 1), n(22, 22, 2), n(4, 4, 3); c = ramp(.52 + .10 * big + .06 * mid + .04 * small + .045 * fib, [(128, 112, 88), (176, 161, 134), (207, 195, 170), (228, 219, 199)]); ht = .50 * fib + .22 * small + .35 * mid
z = -.014 + v * .276; C = np.array(CROWN); r = np.interp(z, C[::-1, 1], C[::-1, 0]); a = (u - .5) * T                                       # a = 0 in front
k4 = np.mod(a + np.pi / 4, np.pi / 2) - np.pi / 4; X, Y = k4 * r, z                                                                      # metres from the middle of each of the four panels
smoke = smooth(z, .10, -.01) * np.clip(.6 + .5 * mid, 0, 1); c = c * (1 - .28 * smoke)[..., None] + np.array([.40, .30, .19]) * (.20 * smoke)[..., None]; c = c * (1 - .10 * smooth(n(9, 9, 5), 1.1, 2.3))[..., None]
def stroke(P, W):
    """the distance to a line that grows from W[0] to W[-1] half as wide, less than 0 inside"""
    P = np.array(P); t = np.linspace(0, len(P) - 1, 60); from_ = [np.interp(t, range(len(P)), P[:, i]) for i in (0, 1)]
    for _ in range(6): from_ = [np.r_[f[0], .25 * f[:-2] + .5 * f[1:-1] + .25 * f[2:], f[-1]] for f in from_]
    W = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(W)), W); d = np.full(X.shape, 9.)
    for x, y, q in zip(*from_, W): d = np.minimum(d, np.hypot(np.abs(X) - x, Y - y) - q)                                                  # both sides at once
    return d
def horn(cx, cy, R, a0, turns, W, up=1):
    q = np.linspace(0, 1, 26); f = R * (1 - .72 * q); g = a0 + turns * T * q; return stroke(np.stack([cx + f * np.cos(g), cy + up * f * np.sin(g)], 1), W)
# a ram's horns: a stem from the band, one great pair of curls, a smaller pair turned the other way over it, a rhomb on top
D = stroke([(0, .098), (0, .176)], [.0052, .0040, .0030]); D = np.minimum(D, horn(.0200, .1330, .0172, np.pi * 1.02, -1.18, [.0056, .0050, .0034, .0016])); D = np.minimum(D, horn(.0118, .1690, .0098, np.pi * .98, 1.05, [.0036, .0032, .0022, .0012])); D = np.minimum(D, stroke([(0, .112), (.0130, .1035), (.0270, .1025)], [.0044, .0040, .0014]))
D = np.minimum(D, (np.abs(X) / .0082 + np.abs(Y - .1905) / .0122 - 1) * .0068); D = D + .0004 * mid * .5
inn = smooth(D, .0004, -.0004); rim_ = np.exp(-((D + .0002) / .0011) ** 2); lift_ = np.sqrt(np.clip(-D / .0022, 0, 1)); wool = RED * (1 + .10 * big + .08 * small + .10 * fib)[..., None]; c = c * (1 - .38 * np.exp(-(np.clip(D, 0, 1) / .0028) ** 2))[..., None]; c = c * (1 - inn)[..., None] + wool * inn[..., None]
th = np.arctan2(Y - .14, X) * .03 + (X + Y); tw = .5 + .5 * np.sin((X * 1.0 + Y * 1.0) * T / .0026); c = c * (1 - rim_)[..., None] + (OCHRE * (.66 + .5 * tw)[..., None]) * rim_[..., None]; ht = ht + 7 * lift_ * inn + (6 + 2 * tw) * rim_                                       # its edge corded in ochre
# a little sun low between the panels' stems is left to the band; the seams between the panels: the felt drawn in under the braid
sd = (np.pi / 4 - np.abs(k4)) * r; pull = np.exp(-(sd / .0075) ** 2); c = c * (1 - .30 * pull)[..., None]; ht = ht - 5 * pull; pk = np.exp(-((sd - .0078) / .0009) ** 2) * (np.mod(Y, .0070) < .0042); c = c * (1 - .8 * pk)[..., None] + RED * (.8 * pk)[..., None]; ht = ht + 3 * pk
A.set(FELT, np.clip(c, 0, 1), ht, .94)
# ---- the band, thread by thread in the blanket's pattern: dark, ochre, stepped rhombs of red and cream, ochre, dark
h, w, yy, xx, u, v = size(BAND); NU, NV = 440, 22; j, i = np.floor(u * NU), np.floor(v * NV); q = np.minimum(i, NV - 1 - i); col = np.broadcast_to(RED, (h, w, 3)).copy(); per = np.abs(np.mod(j, 22) - 10.5); y = np.abs(i - 10.5)
rh = per + np.floor(y) * 1.5 < 9.5; core = per + np.floor(y) * 1.5 < 4.5
for on, k in ((rh, CREAM), (core, RED), (q < 5, OCHRE), (q < 4, DARK), (q < 3, CREAM), ((q < 3) & (np.mod(j, 4) < 2), RED), (q < 1, DARK)): col[on] = k
fu, fv = np.abs(np.sin(np.pi * u * NU)), np.abs(np.sin(np.pi * v * NV)); over = np.mod(i + j, 2) < 1; f = np.where(over, fu ** .6, fv ** .6 * .75); rr = np.random.default_rng(930).random(8192)[(i * 131 + j * 17).astype(int) % 8192]; A.set(BAND, np.clip(col * ((.62 + .42 * f) * (.90 + .2 * rr))[..., None], 0, 1), 2.6 * f + .3 * noise(h, w, 2, 2, 931), .92)
# ---- fur: a dark ground and long guard hairs with russet tips
SABLE = [(26, 17, 12), (52, 33, 22), (84, 54, 34), (124, 84, 54)]; pelt(A, FUR, 940, SABLE, .05); pelt(A, TUFT, 942, [(34, 22, 15), (70, 44, 28), (116, 75, 46), (172, 122, 78)], .60)
for i, (R_, k) in enumerate(((RED_, RED), (OCHRE_, OCHRE), (CREAM_, CREAM), (DARK_, DARK))): k = k * 255; c, q = streaks(R_, [k * .55, k * .85, k * 1.05, np.minimum(k * 1.3, 250)], 950 + i, 1.3, 7, .24); A.set(R_, c, .45 * q, .90)
pelt(A, HAIR, 960, [(84, 20, 14), (132, 34, 22), (168, 52, 34), (200, 84, 58)], .30); metal(A, BRONZE, 965, .06, .10, green=.35, dents=.5, rough=.34)
plume(A, PLUME, 970, [(96, 70, 46), (150, 116, 80), (196, 164, 122), (226, 202, 164)], bars=6, barcol=(46, 29, 19), tip=[(34, 22, 16), (56, 37, 26), (80, 55, 38), (104, 74, 52)])
A.save(TMP, 1.9)
for f in ("base_color", "base_painted", "normal", "roughness", "metallic"):
    g = os.path.join(OLD, f + ".png"); g = g if os.path.exists(g) else os.path.join(OLD, "base_color.png"); a, b = Image.open(g).convert("RGB").resize((2048, 2048), Image.LANCZOS), Image.open(os.path.join(TMP, f + ".png")).convert("RGB"); o = Image.new("RGB", (4096, 2048)); o.paste(a, (0, 0)); o.paste(b, (2048, 0)); o.save(os.path.join(OUT, f + ".png"))
e = np.load(os.path.join(OLD, "emissive_linear.npy")); np.save(os.path.join(OUT, "emissive_linear.npy"), np.concatenate([e, np.zeros_like(e)], 1)); W = os.path.join(SETS, "steppewarden_n_f", "work"); os.makedirs(W, exist_ok=True)
json.dump({**KINDS, "OLD": "old", "_places": {"OLD": [0, 0, .5, 1], **{k: [.5 + r[0] / 2, r[1], .5 + r[2] / 2, r[3]] for k, r in ALL.items()}}}, open(os.path.join(W, "hat_kinds.json"), "w")); print("TEX hat ok", e.shape)
