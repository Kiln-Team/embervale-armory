"""Paints the Moonjelly Tidesinger: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
DEEP = [(16, 22, 62), (30, 44, 102), (52, 76, 146), (96, 124, 184)]; VEIL = [(74, 40, 92), (124, 72, 138), (172, 116, 176), (214, 172, 212)]; HIDE = [(26, 24, 44), (46, 42, 70), (70, 64, 98), (104, 96, 130)]; CYAN = (.35, 1.10, 1.30)
B_ = [((190, 204, 220), .026, .040), ((226, 120, 186), .052, .060), ((120, 214, 228), .070, .076)]
def robe(r, s, border=B_):
    cloth(A, r, DEEP, s, 5.0, dirt=.12, fold=.08, border=border); ys, xs = box(r); h, w_, yy, xx, u, v = size(r); k = (smooth(v + .05 * noise(h, w_, 60, 40, s + 5), .55, .0) * .62)[..., None]; A.base[ys, xs] = A.base[ys, xs] * (1 - k) + (A.base[ys, xs].mean(-1, keepdims=True) * np.array([2.0, .95, 1.75]) + np.array([.10, .02, .08])) * k
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, VEIL, 10 + 9 * i, 5.0, dirt=.1)
    robe(p.M1, 20); jelly(A, p.M2, E, 30, power=.42); rim(A, p.S1); jelly(A, p.S2, E, 40, power=.46, canals=4); hide(A, p.S3, 50, HIDE); cloth(A, p.S4, VEIL, 60, 5.0, dirt=.12, fold=.08, border=B_[:2]); glow(A, p.S5, E, CYAN, 1.3, (.80, .95, 1.0), True)
elif kind is places.HEAD: robe(p.M1, 120, ()); jelly(A, p.M2, E, 130, power=.50); rim(A, p.S1); jelly(A, p.S2, E, 140, power=.52, canals=4); dark(A, p.S3); cloth(A, p.S4, VEIL, 150, 5.0, dirt=.1, fold=.06); glow(A, p.S5, E, CYAN, 1.7, (.80, .95, 1.0), True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, HIDE) if w != "legs" else cloth(A, r, VEIL, 210 + i, 5.0, dirt=.1)
    robe(p.M1, 220); jelly(A, p.M2, E, 230, power=.46); rim(A, p.S1); jelly(A, p.S2, E, 240, power=.50, canals=4); hide(A, p.S3, 250, HIDE); cloth(A, p.S4, VEIL, 260, 5.0, dirt=.12, fold=.08); glow(A, p.S5, E, CYAN, 1.3, (.80, .95, 1.0), True)
else:
    robe(p.M1, 320); jelly(A, p.M2, E, 330, power=.60) if w == "staff" else coral_(A, p.M2, E, 330, ((86, 22, 62), (164, 50, 112), (222, 110, 160), (250, 196, 214)), (1.2, .35, .8), .30)
    rim(A, p.S1); jelly(A, p.S2, E, 340, power=.58, canals=4); hide(A, p.S3, 350, HIDE); bone(A, p.S4, 360, ((70, 78, 90), (120, 130, 142), (168, 178, 186), (212, 220, 226))); glow(A, p.S5, E, CYAN, 1.6, (.80, .95, 1.0), True)
finish(A, E, OUT, "moonjelly " + w)
