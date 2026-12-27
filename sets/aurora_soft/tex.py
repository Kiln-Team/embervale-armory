"""Paints the Aurora Cantor: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
WHITE = [(118, 128, 142), (166, 176, 188), (204, 211, 219), (232, 236, 240)]; PALE = [(58, 84, 108), (88, 120, 146), (124, 156, 180), (166, 194, 212)]; NIGHT = [(12, 28, 48), (20, 46, 72), (34, 70, 100), (58, 104, 134)]; SILVER = [(98, 104, 114), (152, 160, 170), (200, 208, 216), (238, 243, 247)]; HIDE = [(34, 40, 50), (56, 64, 78), (82, 92, 108), (116, 128, 144)]
B_ = [((104, 138, 166), .030, .055), ((196, 206, 214), .065, .072), ((104, 138, 166), .085, .092)]
def robe(r, s, dirt=.22): cloth(A, r, WHITE, s, 4.4, dirt=dirt, fold=.07, border=B_)
def pipes(r, s): ice(A, r, E, s, power=.45, light=(.12, .80, 1.0), deep=.35, frost=.35)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, PALE, 10 + 9 * i, 4.4, dirt=.2)
    robe(p.M1, 20); lit_cloth(A, p.M2, E, NIGHT, 30, power=1.0); rim(A, p.S1, SILVER, .26); pipes(p.S2, 40); hide(A, p.S3, 62, HIDE); cloth(A, p.S4, PALE, 70, 4.4, dirt=.3, fold=.06, border=[((214, 222, 230), .05, .08)]); aurora(A, p.S5, E, 80)
elif kind is places.HEAD: robe(p.M1, 120, .12); metal(A, p.M2, 130, .26, .26, [(168, 176, 186), (200, 207, 215), (224, 229, 235), (244, 247, 250)], PALE, .16, .08, rough=.36); A.metal[box(p.M2)] *= .45; rim(A, p.S1, SILVER, .26); pipes(p.S2, 140); dark(A, p.S3); cloth(A, p.S4, PALE, 150, 4.4); aurora(A, p.S5, E, 160, 1.3)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, PALE, 210 + i, 4.4, dirt=.3) if w != "feet" else hide(A, r, 220 + i, HIDE)
    robe(p.M1, 230); lit_cloth(A, p.M2, E, NIGHT, 240, power=1.0); rim(A, p.S1, SILVER, .26); pipes(p.S2, 250); hide(A, p.S3, 262, HIDE); cloth(A, p.S4, PALE, 270, 4.4); aurora(A, p.S5, E, 280)
else: metal(A, p.M1, 320, .16, .16, SILVER, NIGHT, .3, .3, (), .22); robe(p.M2, 330); rim(A, p.S1, SILVER, .26); pipes(p.S2, 340); hide(A, p.S3, 350, HIDE); wood_(A, p.S4, ((150, 158, 166), (182, 190, 197), (206, 212, 218), (228, 232, 236))); aurora(A, p.S5, E, 360, 1.5)
finish(A, E, OUT, "aurora " + w)
