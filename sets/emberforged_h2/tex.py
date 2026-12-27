"""Paints the Emberforged Bastion: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (1.75, .36, .035); BASE = (1, .50, .15); kind = places.of(w)
IRON = [(34, 33, 34), (66, 63, 62), (100, 95, 91), (146, 139, 131)]; RUST = [(34, 20, 14), (70, 38, 22), (112, 62, 34), (146, 90, 52)]; BRASS = [(92, 58, 24), (160, 108, 44), (208, 154, 74), (240, 200, 120)]; HIDE = [(30, 18, 13), (56, 33, 22), (84, 52, 34), (112, 74, 50)]; EMBER = [(84, 20, 10), (142, 38, 16), (190, 66, 26), (222, 108, 50)]
def iron(r, s, wd, tl, d=.8): metal(A, r, s, wd, tl, IRON, RUST, .55, d, rough=.42)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, EMBER, 10 + 9 * i, 4.6)
    iron(p.M1, 20, .44, .44); hide(A, p.M2, 30, HIDE, 1.0, True); rim(A, p.S1, BRASS); iron(p.S2, 40, .10, .10, .5); hide(A, p.S3, 62, stitch=True); cloth(A, p.S4, EMBER, 70, 4.6); hem(A, p.S4, E, "flames", (226, 168, 78), (40, 24, 20), LIGHT, True, 3, 71, 0.42, 1.0); coals(A, p.S5, E, 77, power=1.25, scale=1.1)
elif kind is places.HEAD: iron(p.M1, 120, .50, .32); iron(p.M2, 130, .2, .2); metal(A, p.S1, 135, .25, .12, BRASS, RUST, .5, .3, (), .32); iron(p.S2, 140, .10, .10, .5); dark(A, p.S3); hide(A, p.S4, 150, HIDE); glow(A, p.S5, E, LIGHT, 1.8, BASE, True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, EMBER, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i, HIDE)
    iron(p.M1, 230, .26, .26); hide(A, p.M2, 240, HIDE); rim(A, p.S1, BRASS); iron(p.S2, 250, .10, .10, .5); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, EMBER, 270, 4.6); glow(A, p.S5, E, LIGHT, 1.7, BASE, True)
elif w == "shield": iron(p.M1, 320, .9, 1.1, .7); iron(p.M2, 330, .3, .3); rim(A, p.S1, BRASS); iron(p.S2, 340, .2, .2, .5); hide(A, p.S3, 350); wood_(A, p.S4, ((30, 20, 14), (56, 37, 24), (82, 56, 37), (106, 77, 52))); glow(A, p.S5, E, LIGHT, 1.8, BASE, True)
else: iron(p.M1, 420, .16, .20, .7); iron(p.M2, 430, .10, .06, .6); rim(A, p.S1, BRASS); iron(p.S2, 440, .06, .10, .5); hide(A, p.S3, 450, HIDE); cloth(A, p.S4, EMBER, 460, 4.6); glow(A, p.S5, E, LIGHT, 2.0, BASE, True)
finish(A, E, OUT, "emberforged " + w)
