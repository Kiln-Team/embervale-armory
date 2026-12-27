"""Paints the Dunesting Reaver: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (1.35, .70, .030); BASE = (1, .68, .10); kind = places.of(w)
SAFF = [(112, 58, 12), (166, 96, 22), (206, 134, 42), (232, 172, 80)]; TAN = [(66, 44, 26), (104, 74, 46), (142, 106, 68), (172, 134, 92)]


def chitin(r, s, wd, tl, cols, rough=.24):
    """shell: dark, smooth, amber where the light comes through, fine growth lines across and pores"""
    h, w_, yy, xx, u, v = size(r); px, py = w_ / wd, h / tl; n = lambda f, k, a=1.0: noise(h, w_, max(f * py, .5), max(f * a * px, .5), s + k); big, mid, fine = n(.030, 0), n(.007, 1, 2.5), n(.0010, 2, 6); pore = smooth(n(.0013, 3), 1.5, 2.3)
    amber = smooth(.55 * big + .35 * mid + .9 * (v - .62), .0, .9); c = ramp(np.clip(.28 + .55 * amber + .06 * mid + .05 * fine, 0, 1), cols); ln = np.sin(v * tl / .006 * np.pi + 1.2 * mid + big); A.set(r, c * (1 - .45 * pore)[..., None] * (.92 + .08 * ln)[..., None], .5 * ln + .5 * fine - 1.2 * pore, np.clip(rough + .06 * mid + .3 * pore, .12, .9), .15)


DARK_ = [(14, 10, 8), (38, 22, 12), (96, 48, 16), (186, 104, 34)]; AMB = [(34, 18, 9), (92, 46, 15), (166, 90, 28), (226, 152, 66)]
def tips(r, s): bone(A, r, s, ((186, 118, 44), (92, 50, 20), (36, 22, 14), (18, 13, 10)))
BR = [(74, 46, 18), (132, 88, 34), (184, 134, 60), (224, 180, 100)]
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, TAN, 10 + 9 * i, 4.6)
    chitin(p.M1, 20, .44, .44, DARK_); chitin(p.M2, 30, .28, .40, AMB); rim(A, p.S1, BR); tips(p.S2, 40); hide(A, p.S3, 62, stitch=True); cloth(A, p.S4, SAFF, 70, 4.6, border=[((70, 34, 14), .06, .10), ((70, 34, 14), .13, .15)]); glow(A, p.S5, E, LIGHT, 1.5, BASE)
elif kind is places.HEAD: chitin(p.M1, 120, .36, .30, DARK_); chitin(p.M2, 130, .30, .24, AMB); rim(A, p.S1, BR); tips(p.S2, 140); dark(A, p.S3); cloth(A, p.S4, SAFF, 150, 4.6); glow(A, p.S5, E, LIGHT, 1.7, BASE, True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, TAN, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i)
    chitin(p.M1, 230, .26, .26, DARK_); chitin(p.M2, 240, .20, .26, AMB); rim(A, p.S1, BR); tips(p.S2, 250); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, SAFF, 270, 4.6); glow(A, p.S5, E, LIGHT, 1.5, BASE)
else: big = w == "stinger"; chitin(p.M1, 320, .08, .9 if big else .4, DARK_); chitin(p.M2, 330, .10, 1.2 if big else .6, AMB); rim(A, p.S1, BR); tips(p.S2, 340); hide(A, p.S3, 350); cloth(A, p.S4, SAFF, 360, 4.6); glow(A, p.S5, E, LIGHT, 1.7, BASE, True)
finish(A, E, OUT, "dunesting " + w)
