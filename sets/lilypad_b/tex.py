"""Paints the Lilypad Warden's boots and gloves: tex.py feet|hands -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
WAX = [(40, 44, 30), (64, 68, 46), (90, 94, 64), (122, 124, 88)]; HIDE = [(44, 30, 20), (72, 50, 33), (102, 74, 50), (134, 102, 72)]; TANH = [(86, 62, 40), (126, 94, 62), (160, 124, 84), (190, 154, 112)]; LINEN = [(120, 104, 76), (164, 146, 110), (200, 184, 146), (228, 216, 184)]; ROSE = [(150, 70, 104), (208, 118, 148), (238, 176, 192), (252, 226, 228)]; LEAF = [(28, 58, 26), (52, 98, 42), (88, 140, 62), (146, 188, 98)]
def waxed(r, s): hide(A, r, s, WAX, grain=.45); h, W, yy, xx, u, v = size(r); ys, xs = box(r); q = smooth(noise(h, W, 60, 26, s + 5), .2, 1.4)[..., None] * .22; A.base[ys, xs] = np.clip(A.base[ys, xs] * (1 - q) + np.array([.62, .62, .46]) * q, 0, 1)
if w == "hands": hide(A, p.L_A, 711, TANH); waxed(p.L_B, 712); waxed(p.L_SOLE, 713)
else: waxed(p.L_A, 711); waxed(p.L_B, 712); hide(A, p.L_SOLE, 713, HIDE)
cloth(A, p.M1, LINEN, 714, 6.0, .15, border=(((44, 68, 116), .05, .10), ((44, 68, 116), .13, .15)))
c, n = streaks(p.M2, [(112, 98, 66), (154, 138, 98), (188, 172, 130), (214, 200, 162)], 41, 1.2, 6, .24); yy = size(p.M2)[2]; A.set(p.M2, c, .3 * n + .5 * np.sin(yy * .9 + n), .88)
rim(A, p.S1, [(80, 56, 26), (138, 102, 48), (190, 150, 80), (226, 194, 124)]); h, W, yy, xx, u, v = size(p.S2); f = noise(h, W, 60, 1.6, 715); A.set(p.S2, ramp(np.clip(1.02 - .75 * smooth(v, .15, 1.0) + .05 * f, 0, 1), ROSE), .35 * f, .52)
x0, y0, x1, y1 = p.S3; HD, CK = (x0, y0, x0 + .17, y1), (x0 + .19, y0, x1, y1); hide(A, HD, 716, HIDE)
h, W, yy, xx, u, v = size(CK); a, b, d = noise(h, W, 2.2, 2.2, 717), noise(h, W, 9, 7, 718), smooth(noise(h, W, 3.0, 2.0, 719), 1.3, 2.1); A.set(CK, ramp(np.clip(.55 + .10 * a + .10 * b, 0, 1), [(120, 80, 46), (168, 122, 76), (202, 160, 110), (226, 192, 146)]) * (1 - .55 * d)[..., None], .4 * a - 1.4 * d, .92)
h, W, yy, xx, u, v = size(p.S4); big, mid = noise(h, W, 60, 50, 720), noise(h, W, 14, 14, 721); vein = np.exp(-((1 - np.abs((u * 12 + .10 * mid) % 1 - .5) * 2) / .06) ** 2); c = ramp(np.clip(.42 + .16 * big + .10 * mid + .12 * v, 0, 1), LEAF); k = vein[..., None]; A.set(p.S4, c * (1 - .55 * k) + np.array([.72, .80, .46]) * .55 * k, 1.4 * vein + .5 * mid, .34)
c, n = streaks(p.S5, [(180, 120, 30), (220, 164, 50), (242, 200, 90), (252, 226, 140)], 42, 1.4, 9, .26); A.set(p.S5, c, .5 * n, .7)
finish(A, E, OUT, "lilypad " + w)
