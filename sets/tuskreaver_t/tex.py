"""Paints the Tuskreaver's second version: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w); LIGHT = (1.25, .30, 2.5); BASE = (.80, .55, 1.0)
COPPER = [(70, 30, 18), (124, 58, 34), (176, 92, 54), (224, 146, 98)]; VERD = [(40, 78, 66), (70, 118, 100), (112, 158, 136), (160, 196, 172)]; BRASS = [(82, 58, 26), (134, 98, 46), (186, 146, 78), (228, 196, 128)]
RED = [(66, 18, 12), (112, 34, 20), (156, 58, 32), (196, 94, 56)]; HAIR = ((44, 28, 18), (84, 56, 36), (128, 90, 58), (172, 130, 88)); HIDE = [(34, 22, 15), (62, 41, 28), (92, 64, 44), (126, 92, 66)]; WRAP = [(58, 46, 36), (92, 76, 58), (128, 108, 84), (164, 142, 112)]
B_ = [((214, 178, 118), .035, .060), ((214, 178, 118), .085, .095)]


def tusk(r, seed=80, power=1.0):
    """v = 1 at the root, 0 at the tip: old ivory, violet and black towards the root, light in the cracks"""
    h, W, yy, xx, u, v = size(r); n = noise(h, W, 70, 5, seed); g = noise(h, W, 26, 26, seed + 1); sick = smooth(v + .10 * g, .50, .98); rings = np.sin(2 * np.pi * (v * 11 + .3 * g))
    c = ramp(.66 + .10 * n + .08 * g + .05 * rings, [(112, 86, 56), (170, 142, 100), (216, 194, 150), (244, 232, 200)]); s = ramp(.42 + .16 * n + .14 * g, [(22, 14, 26), (52, 34, 58), (96, 66, 98), (150, 116, 142)]); c = c * (1 - sick)[..., None] + s * sick[..., None]
    f = noise(h, W, 44, 15, seed + 2) + .35 * noise(h, W, 9, 7, seed + 3); m = smooth(v + .16 * g, .52, .82); crack = np.exp(-(f / .070) ** 2) * m; halo = np.exp(-(f / .30) ** 2) * m
    A.set(r, c * (1 - .75 * crack)[..., None] + np.array([.62, .30, .86]) * (.75 * crack)[..., None], .9 * n + .5 * rings - 2.4 * crack, .36 + .2 * sick); emit(r, E, np.array(LIGHT) * (power * (crack + .10 * halo))[..., None])


def cop(r, s, wd, tl): metal(A, r, s, wd, tl, COPPER, VERD, .42, 1.0, rough=.36)


if kind is places.CHEST:
    hide(A, p.TORSO, 10, HIDE, 1.0); [cloth(A, r, WRAP, 20 + 9 * i, 4.6, dirt=.7) for i, r in enumerate((p.SLEEVE_L, p.SLEEVE_R))]
    cop(p.M1, 30, .44, .44); cloth(A, p.M2, RED, 40, 4.8, dirt=.35, fold=.08); hem(A, p.M2, E, "teeth", (232, 214, 176), (74, 30, 22), LIGHT, False, 3, 41, 0.34, 0.5); rim(A, p.S1, BRASS, .34); bone(A, p.S2, 50); hide(A, p.S3, 62, HIDE, stitch=True); pelt(A, p.S4, 70, HAIR); tusk(p.S5)
elif kind is places.HEAD: cop(p.M1, 120, .50, .32); hide(A, p.M2, 130, HIDE, 1.1); rim(A, p.S1, BRASS, .34); glow(A, p.S2, E, LIGHT, 1.7, BASE, True); dark(A, p.S3); pelt(A, p.S4, 150, HAIR); tusk(p.S5)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, WRAP, 210 + i, 4.6, dirt=.7) if w == "legs" and i < 2 else hide(A, r, 220 + i, HIDE)
    cop(p.M1, 230, .26, .26); cloth(A, p.M2, RED, 240, 4.8, dirt=.7); rim(A, p.S1, BRASS, .34); bone(A, p.S2, 250); hide(A, p.S3, 262, HIDE, stitch=True); pelt(A, p.S4, 270, HAIR); tusk(p.S5)
finish(A, E, OUT, "tuskreaver v2 " + w)
