"""Paints the Fen Stalker's second version: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w); LIGHT = (.30, 1.05, 1.25); BASE = (.55, .90, .95)
INDIGO = [(20, 34, 74), (36, 62, 120), (62, 98, 164), (108, 150, 204)]; SKIN = [(18, 40, 62), (32, 74, 98), (62, 122, 138), (132, 186, 178)]; LINEN = [(84, 92, 90), (124, 134, 128), (164, 172, 162), (204, 208, 194)]; BRASS = [(74, 56, 28), (124, 98, 50), (176, 144, 82), (218, 190, 124)]; STRAP = [(38, 26, 20), (66, 46, 34), (98, 70, 50), (134, 100, 74)]
FRILL = ((150, 48, 20), (208, 88, 32), (238, 146, 62), (252, 206, 128)); B_ = [((130, 226, 232), .030, .050), ((130, 226, 232), .075, .083)]


def horn(r, seed):
    """one large scale, v = 1 at its root: growth rings, a pale worn tip"""
    h, W, yy, xx, u, v = size(r); n = noise(h, W, 5, 40, seed); rings = np.sin(2 * np.pi * (v * 9 + 4.4 * (u - .5) ** 2 + .15 * n)); tip = smooth(v + .05 * n, .42, .02)
    A.set(r, ramp(.40 + .08 * rings + .10 * noise(h, W, 40, 30, seed + 1) + .34 * tip, [(20, 38, 62), (40, 76, 102), (82, 128, 140), (178, 200, 180), (236, 234, 200)]), 1.2 * rings + .5 * n, .40 + .10 * tip)


def frill(r, s): wing(A, r, E, s, FRILL, (1.5, .50, .10), .30, .8)
def skin_(r, s, nx, ny): scales(A, r, s, SKIN, nx, ny, sheen=(.36, .66, .70), rough=.36)


if kind is places.CHEST:
    skin_(p.TORSO, 10, 26, 26); [cloth(A, r, INDIGO, 20 + 9 * i, 4.6) for i, r in enumerate((p.SLEEVE_L, p.SLEEVE_R))]
    frill(p.M1, 30); cloth(A, p.M2, INDIGO, 40, 4.8, dirt=.5, fold=.08, border=B_); rim(A, p.S1, BRASS, .34); horn(p.S2, 50); hide(A, p.S3, 62, STRAP, stitch=True); skin_(p.S4, 70, 16, 13); glow(A, p.S5, E, LIGHT, 1.7, BASE, True)
elif kind is places.HEAD: skin_(p.M1, 120, 18, 14); cloth(A, p.M2, INDIGO, 130, 4.8, fold=.08, border=B_); rim(A, p.S1, BRASS, .34); cloth(A, p.S2, LINEN, 140, 4.8, fold=.08); dark(A, p.S3); horn(p.S4, 150); glow(A, p.S5, E, LIGHT, 2.0, BASE, True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, INDIGO, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i, STRAP)
    skin_(p.M1, 230, 14, 14); frill(p.M2, 240); rim(A, p.S1, BRASS, .34); cloth(A, p.S2, LINEN, 250, 4.6); hide(A, p.S3, 262, STRAP, stitch=True); horn(p.S4, 270); glow(A, p.S5, E, LIGHT, 1.7, BASE, True)
finish(A, E, OUT, "fenstalker v2 " + w)
