"""python copperwarden_n/hat_tex.py: paints the Copper Warden's felt hat into the right half of a picture, the present hat's (scarf, neck cloth, lantern) in the left -> copperwarden_n/tex_src/hat (4096 x 2048)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, sys
ME = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(ME, ".."); sys.path[:0] = [os.path.join(SETS, "kit3"), ME]
import numpy as np
from PIL import Image
from paint3 import *  # noqa
from hat_places import *  # noqa
OLD, OUT, TMP = os.path.join(SETS, "copperwarden_f", "work", "hat_before", "tex_src", "hat"), os.path.join(ME, "tex_src", "hat"), (gear_paths.WORK + "/scratch/round_n/copperwarden/tex"); os.makedirs(OUT, exist_ok=True); A = Atlas()
CU = [(92, 42, 26), (168, 86, 52), (220, 130, 84), (248, 190, 144)]; T = 2 * np.pi
# ---- felt: matted wool, no weave: short fibres in all directions, soft lumps, rubbed pale where hands take it, dark with sweat by the band. u = round the head (0 = behind), v = 0 inside under the brim .. 1 the top
h, w, yy, xx, u, v = size(FELT); n = lambda sy, sx, k: noise(h, w, sy, sx, 700 + k); fib = np.zeros((h, w))
for i, a in enumerate((0, .8, 1.6, 2.4)):                              # fibres: noise drawn out along four directions
    q = np.random.default_rng(710 + i).normal(size=(h, w)); k = 7; o = np.zeros((h, w))
    for s in range(-k, k + 1): o += np.roll(q, (int(round(np.sin(a) * s)), int(round(np.cos(a) * s))), (0, 1))
    fib = np.maximum(fib, o / (2 * k + 1) ** .5)
fib = (fib - fib.mean()) / fib.std(); big, mid, small = n(80, 80, 1), n(22, 22, 2), n(4, 4, 3)
c = ramp(.46 + .12 * big + .06 * mid + .05 * small + .055 * fib, [(32, 41, 54), (54, 68, 86), (78, 95, 114), (120, 135, 149)])
felt_v = lambda z0, z1: smooth(v, z0, z0 + .03) * smooth(v, z1, z1 - .03)
worn = np.clip(.45 * smooth(n(30, 46, 4), .7, 2.4) + .8 * smooth(v, .93, 1.0) * np.clip(.6 + .4 * mid, 0, 1), 0, 1); c = c * (1 - .42 * worn)[..., None] + np.array([.56, .60, .61]) * (.42 * worn)[..., None]
c = c * (1 - .10 * smooth(n(9, 9, 5), 1.0, 2.2))[..., None]; stain = smooth(n(50, 70, 6), 1.0, 1.5) * smooth(n(50, 70, 6), 2.0, 1.55); c = c * (1 - .07 * stain)[..., None]
dust = smooth(.6 * n(40, 60, 7) + .4 * small, .8, 2.2); c = c * (1 - .14 * dust)[..., None] + np.array([.48, .42, .32]) * (.14 * dust)[..., None]; A.set(FELT, c, .50 * fib + .22 * small + .35 * mid, .93)
# ---- the band: beaten copper, a rope between two lines, a row of small leaves driven up from behind
metal(A, BAND, 720, .75, .034, CU, green=.30, dents=.35, rough=.32); h, w, yy, xx, u, v = size(BAND); ys, xs = box(BAND); s = u * 30; f = (s - np.floor(s) - .5) * 2; y = (v - .5) * 2
half = np.where(np.abs(y) < .60, np.sin(np.pi * np.clip((y + .60) / 1.2, 0, 1) ** .8), 0) * .62; lean = f - .28 * y; leaf = smooth(half - np.abs(lean), .0, .09); rib = np.exp(-(lean / .055) ** 2) * leaf; vein = np.exp(-(((y - .55 * np.abs(lean)) * 5.5 % 1 - .5) / .16) ** 2) * leaf
bead = np.sin(u * 30 * 5 * np.pi) ** 2 * np.exp(-((np.abs(y) - .76) / .075) ** 2); line = np.exp(-((np.abs(y) - .90) / .03) ** 2); up = leaf * (.75 + .25 * np.sqrt(np.clip(half - np.abs(lean), 0, 1) / .44)); ht = 9 * up - 3.0 * vein + 4 * rib + 6 * bead - 4 * line; k = np.clip(.72 + .34 * up + .30 * bead - .20 * vein - .35 * line - .25 * np.exp(-((half - np.abs(lean)) / .04) ** 2) * (np.abs(y) < .6), .3, 1.3)
A.base[ys, xs] *= k[..., None]; A.height[ys, xs] = A.height[ys, xs] * .4 + ht
# ---- the leather round the brim's edge, the thread, the little copper things, the nuts' husks
hide(A, STRIP, 730, [(48, 30, 20), (84, 53, 35), (118, 78, 52), (158, 112, 78)]); c, q = streaks(THREAD, [(120, 98, 66), (164, 138, 98), (196, 172, 130), (220, 200, 160)], 41, 1.2, 6, .24); A.set(THREAD, c, .4 * q, .85)
metal(A, COPPER, 740, .06, .06, CU, green=.45, dents=.6, rough=.32); c, q = streaks(HUSK, [(58, 36, 20), (98, 64, 36), (138, 98, 58), (178, 138, 92)], 42, 2, 5, .3); A.set(HUSK, c, 1.4 * q, .85)
# ---- leaves: u = across (0 .. 1), v = 1 at the stalk .. 0 at the tip; the veins as in the mesh
def leaf_(r, cols, seed, copper=False):
    h, w, yy, xx, u, v = size(r); x, t = (u - .5) * 2, 1 - v; z = (t - np.abs(x) * .30) * VEINS * 1.15; d = np.abs(z - np.round(z)); vein = np.exp(-(d / .055) ** 2) * smooth(np.abs(x), 1, .8); rib = np.exp(-(x / (.045 - .025 * t)) ** 2); n1, n2, n3 = noise(h, w, 26, 26, seed), noise(h, w, 7, 7, seed + 1), noise(h, w, 1.5, 1.5, seed + 2); net = smooth(np.abs(noise(h, w, 3.2, 3.2, seed + 3)), .22, 0)
    if copper: metal(A, r, seed, .075, .075, CU, green=.75, dents=1.2, rough=.32); ys, xs = box(r); A.base[ys, xs] *= (.86 + .30 * np.maximum(vein, rib) - .22 * d * 2 + .10)[..., None]; A.height[ys, xs] += 5 * np.maximum(vein, rib); return
    c = ramp(np.clip(.50 + .17 * n1 + .05 * n2 + .20 * smooth(np.abs(x), .4, 1) * np.clip(n1, -1, 1) + .10 * (d - .25), 0, 1), cols); brown = smooth(np.abs(x) + .35 * n2 + .6 * smooth(t, .75, 1), .95, 1.5); c = c * (1 - .55 * brown)[..., None] + np.array([.22, .11, .05]) * (.55 * brown)[..., None]
    c = c * (1 - .16 * net)[..., None] + np.array(cols[-1]) / 255 * (.34 * np.maximum(vein * .8, rib))[..., None]; spot = smooth(n2, 1.9, 2.6); c = c * (1 - .5 * spot)[..., None]; A.set(r, np.clip(c, 0, 1), 3.0 * np.maximum(vein, rib) + .5 * n3 - .8 * net, .62)
leaf_(LEAVES[0], [(120, 38, 22), (184, 68, 32), (222, 106, 48), (242, 158, 88)], 750); leaf_(LEAVES[1], [(150, 78, 28), (212, 124, 42), (238, 168, 66), (250, 206, 120)], 760); leaf_(LEAVES[2], [(92, 28, 28), (142, 46, 38), (184, 76, 54), (216, 128, 94)], 770); leaf_(COPPER_LEAF, None, 780, True)
A.save(TMP, 1.9)
for f in ("base_color", "base_painted", "normal", "roughness", "metallic"):
    a, b = Image.open(os.path.join(OLD, f + ".png")).convert("RGB").resize((2048, 2048), Image.LANCZOS), Image.open(os.path.join(TMP, f + ".png")).convert("RGB"); o = Image.new("RGB", (4096, 2048)); o.paste(a, (0, 0)); o.paste(b, (2048, 0)); o.save(os.path.join(OUT, f + ".png"))
e = np.load(os.path.join(OLD, "emissive_linear.npy")); np.save(os.path.join(OUT, "emissive_linear.npy"), np.concatenate([e, np.zeros_like(e)], 1)); W = os.path.join(SETS, "copperwarden_n_f", "work"); os.makedirs(W, exist_ok=True)
json.dump({**KINDS, "OLD": "old", "_places": {"OLD": [0, 0, .5, 1], **{k: [.5 + r[0] / 2, r[1], .5 + r[2] / 2, r[3]] for k, r in ALL.items()}}}, open(os.path.join(W, "hat_kinds.json"), "w")); print("TEX hat ok", e.shape)
