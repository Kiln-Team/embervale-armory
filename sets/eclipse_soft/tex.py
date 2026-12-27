"""Paints the Eclipse Duelist: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
GOLDS = [(96, 66, 24), (164, 120, 48), (218, 172, 82), (252, 222, 146)]; NIGHT = [(14, 13, 18), (26, 24, 32), (44, 40, 50), (76, 70, 80)]; IVORY = [(140, 128, 108), (186, 174, 150), (222, 212, 188), (246, 238, 218)]; HIDE = [(20, 18, 20), (36, 32, 34), (56, 50, 50), (84, 76, 72)]; SUN = (1.55, 1.12, .46)
def gold(r, s): metal(A, r, s, .25, .25, GOLDS, [(70, 46, 20), (110, 78, 36), (150, 110, 56), (190, 150, 90)], .25, .3, (), .22)
B_ = [((226, 178, 88), .024, .040), ((226, 178, 88), .056, .062), ((226, 178, 88), .110, .116)]
def night(r, s):
    cloth(A, r, NIGHT, s, 5.0, dirt=.08, fold=.08, border=B_); ys, xs = box(r); h, W, yy, xx, u, v = size(r); rng = np.random.default_rng(s); q = np.zeros((h, W)); y0, x0 = yy - yy.min(), xx - xx.min()
    for a, b, k in zip(rng.random(60) * h, rng.random(60) * W, rng.random(60)): q = np.maximum(q, np.exp(-(np.hypot(y0 - a, x0 - b) / (1.2 + 1.8 * k ** 3)) ** 2))
    q = q * (v > .14); A.base[ys, xs] = A.base[ys, xs] * (1 - q[..., None]) + np.array([.95, .80, .50]) * q[..., None]; emit(r, E, np.array(SUN) * (.5 * q)[..., None])
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, [(18, 16, 24), (32, 28, 42), (50, 44, 64), (78, 70, 96)], 10 + 9 * i, 5.0, dirt=.12)
    void(A, p.M1, E, 20); gold(p.M2, 30); rim(A, p.S1); gold(p.S2, 40); cloth(A, p.S3, IVORY, 50, 5.0, dirt=.15); night(p.S4, 60); glow(A, p.S5, E, SUN, 1.5, (1.0, .93, .74), True)
elif kind is places.HEAD: void(A, p.M1, E, 120, power=.5, cracks=.6); gold(p.M2, 130); rim(A, p.S1); gold(p.S2, 140); dark(A, p.S3); night(p.S4, 150); glow(A, p.S5, E, SUN, 2.0, (1.0, .93, .74), True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, HIDE) if w != "legs" else cloth(A, r, [(18, 16, 24), (32, 28, 42), (50, 44, 64), (78, 70, 96)], 210 + i, 5.0, dirt=.2)
    void(A, p.M1, E, 220); gold(p.M2, 230); rim(A, p.S1); gold(p.S2, 240); hide(A, p.S3, 250, HIDE); night(p.S4, 260); glow(A, p.S5, E, SUN, 1.5, (1.0, .93, .74), True)
else: void(A, p.M1, E, 320, power=.8, scale=.7); gold(p.M2, 330); rim(A, p.S1); gold(p.S2, 340); hide(A, p.S3, 350, HIDE); hide(A, p.S4, 360, HIDE); glow(A, p.S5, E, SUN, 1.8, (1.0, .93, .74), True)
finish(A, E, OUT, "eclipse " + w)
