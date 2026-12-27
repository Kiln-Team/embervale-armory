"""Paints the Springjaw Trapper: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
TAR = [(34, 26, 21), (60, 46, 37), (90, 70, 56), (128, 102, 82)]; CANVAS = [(92, 74, 50), (136, 112, 78), (176, 150, 108), (212, 188, 146)]; STRAP = [(64, 34, 20), (98, 54, 32), (134, 80, 48), (172, 114, 72)]; WOOL = [(66, 58, 50), (94, 84, 72), (124, 112, 96), (156, 144, 124)]; EMBER = (2.4, .70, .12); TOOTH = [(96, 92, 88), (142, 138, 132), (186, 182, 174), (228, 224, 216)]
def tooth(r, s): metal(A, r, s, .3, .3, TOOTH, [(74, 44, 26), (112, 70, 42), (150, 104, 68), (180, 138, 98)], .3, .2, (), .25)
def iron(r, s): rust(A, r, E, s)
def ember(r): coals(A, r, E, 7, (2.6, .60, .07), .60, 1.7)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, WOOL, 10 + 9 * i, 6.0, dirt=.3)
    iron(p.M1, 20); cloth(A, p.M2, CANVAS, 30, 5.2, dirt=.95, fold=.08, border=[((120, 52, 24), .035, .075)]); iron(p.S1, 35); tooth(p.S2, 40); hide(A, p.S3, 50, STRAP); hide(A, p.S4, 60, TAR); ember(p.S5)
elif kind is places.HEAD: iron(p.M1, 120); iron(p.M2, 130); iron(p.S1, 135); tooth(p.S2, 140); dark(A, p.S3); hide(A, p.S4, 150, TAR); ember(p.S5)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, TAR) if w != "legs" else cloth(A, r, WOOL, 210 + i, 6.0, dirt=.35)
    iron(p.M1, 220); iron(p.M2, 230); iron(p.S1, 235); tooth(p.S2, 240); hide(A, p.S3, 250, STRAP); hide(A, p.S4, 260, TAR); ember(p.S5)
else: iron(p.M1, 320); iron(p.M2, 330); iron(p.S1, 335); tooth(p.S2, 340); hide(A, p.S3, 350, STRAP); hide(A, p.S4, 360, TAR); ember(p.S5)
finish(A, E, OUT, "springjaw " + w)
