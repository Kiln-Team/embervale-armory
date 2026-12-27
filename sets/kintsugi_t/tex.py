"""Paints the Kintsugi Saint: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
LINEN = [(168, 156, 134), (204, 194, 172), (230, 222, 202), (246, 240, 224)]; OCHRE = [(18, 32, 78), (30, 54, 118), (52, 86, 158), (106, 142, 200)]; HIDE = [(66, 44, 30), (100, 70, 46), (136, 100, 68), (172, 134, 98)]; SUN = (1.5, .86, .20)
ROSE = [(96, 14, 26), (156, 28, 44), (206, 62, 74), (240, 142, 140)]; LEAF = [(24, 44, 22), (44, 76, 34), (76, 112, 52), (128, 158, 88)]
def seams(): metal(A, p.S5, 90, .2, .2, [(150, 96, 26), (206, 146, 48), (240, 188, 84), (255, 226, 150)], [(110, 74, 30), (150, 104, 44), (190, 140, 70), (220, 170, 100)], .1, .1, (), .20); emit(p.S5, E, np.array(SUN) * .30 * np.ones(size(p.S5)[:2] + (1,)))
def grow(r, cols, s, vein=.0): h, W, yy, xx, u, v = size(r); q = np.clip(.40 + .40 * (1 - v) + .10 * noise(h, W, 20, 20, s) + .07 * noise(h, W, 2, 8, s + 1) - .10 * np.abs(u - .5), 0, 1); A.set(r, ramp(q, cols), .4 * noise(h, W, 2, 10, s + 2), .62, 0)
B_ = [((56, 92, 164), .020, .034), ((214, 160, 74), .046, .054), ((56, 92, 164), .070, .110)]
if kind is places.CHEST:
    cloth(A, p.TORSO, LINEN, 10, 5.0, dirt=.12, border=B_); [cloth(A, r, LINEN, 19 + 9 * i, 5.0, dirt=.12) for i, r in enumerate((p.SLEEVE_L, p.SLEEVE_R))]
    porcelain(A, p.M1, E, 20, paint=.7, scale=1.7); porcelain(A, p.M2, E, 30, scale=1.7); rim(A, p.S1); grow(p.S2, ROSE, 40); cloth(A, p.S3, OCHRE, 50, 5.0, dirt=.12); hem(A, p.S3, E, "cracks", (236, 186, 92), (236, 228, 208), (1.5, 1.02, .38), False, 3, 51, 0.55, 0.7); grow(p.S4, LEAF, 60); seams()
elif kind is places.HEAD: porcelain(A, p.M1, E, 120, paint=.0, cracks=.0); porcelain(A, p.M2, E, 130, cracks=.4, scale=2.8); rim(A, p.S1); grow(p.S2, ROSE, 140); dark(A, p.S3); grow(p.S4, LEAF, 150); seams()
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, HIDE) if w != "legs" else cloth(A, r, LINEN, 210 + i, 5.0, dirt=.2)
    porcelain(A, p.M1, E, 220, paint=.5); porcelain(A, p.M2, E, 230, scale=1.5); rim(A, p.S1); grow(p.S2, ROSE, 240); hide(A, p.S3, 250, HIDE); grow(p.S4, LEAF, 260); seams()
else: porcelain(A, p.M1, E, 320, cracks=0 if w == "shield" else .6, scale=2.2 if w == "shield" else 1.5); porcelain(A, p.M2, E, 330); rim(A, p.S1); grow(p.S2, ROSE, 340); hide(A, p.S3, 350, HIDE); grow(p.S4, LEAF, 360) if w == "shield" else hide(A, p.S4, 360, [(44, 28, 20), (72, 46, 32), (104, 70, 48), (140, 100, 70)]); seams()
finish(A, E, OUT, "kintsugi " + w)
