"""Paints the Sunlily Augur: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (1.6, .95, .26); BASE = (1, .88, .55); kind = places.of(w)
CREAM = [(120, 106, 82), (172, 156, 126), (208, 194, 164), (232, 222, 198)]; SAFF = [(104, 54, 14), (158, 92, 26), (198, 130, 46), (226, 168, 82)]; LEAFG = [(124, 82, 28), (186, 136, 54), (226, 182, 92), (248, 222, 150)]; GP = [(96, 60, 30), (128, 84, 40), (150, 108, 58), (170, 130, 80)]
hemc = ((206, 160, 74), .05, .085), ((206, 160, 74), .10, .112), ((158, 92, 26), .125, .16), ((206, 160, 74), .172, .182)
def leaf(r, s, wide=.12, tall=.24): metal(A, r, s, wide, tall, LEAFG, GP, .45, .35, (-.30, -.15, 0, .15, .30), .30)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, CREAM, 10 + 9 * i, 4.4, dirt=.25)
    cloth(A, p.M1, CREAM, 20, 4.4, dirt=.25, fold=.05, border=hemc); cloth(A, p.M2, SAFF, 30, 4.4, dirt=.3, fold=.06, border=hemc[:2]); rim(A, p.S1, LEAFG, .30); leaf(p.S2, 40); hide(A, p.S3, 62, stitch=True); cloth(A, p.S4, SAFF, 70, 4.4, stripes=(((226, 186, 104), .06, .12), ((226, 186, 104), .88, .94))); glow(A, p.S5, E, LIGHT, 1.7, BASE)
elif kind is places.HEAD: cloth(A, p.M1, CREAM, 120, 4.2, dirt=.15, fold=.05); leaf(p.M2, 130, .10, .30); rim(A, p.S1, LEAFG, .30); cloth(A, p.S2, SAFF, 140, 4.2, dirt=.2); dark(A, p.S3); metal(A, p.S4, 150, .2, .2, LEAFG, GP, .4, .35, (), .28); glow(A, p.S5, E, LIGHT, 2.1, BASE)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, CREAM if i < 2 else SAFF, 210 + i, 4.4, dirt=.3) if w != "feet" else hide(A, r, 220 + i, [(92, 66, 38), (134, 102, 62), (170, 136, 90), (198, 168, 122)])
    leaf(p.M1, 230, .16, .2); cloth(A, p.M2, CREAM, 240, 4.4, dirt=.25, border=hemc); rim(A, p.S1, LEAFG, .30); leaf(p.S2, 250); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, SAFF, 270, 4.4); glow(A, p.S5, E, LIGHT, 1.7, BASE)
else:
    leaf(p.M1, 320, .12, .26); metal(A, p.M2, 330, .10, .30, LEAFG, GP, .4, .4, (), .30); rim(A, p.S1, LEAFG, .30); wood_(A, p.S2, ((94, 74, 52), (134, 110, 80), (168, 144, 110), (194, 172, 140))); hide(A, p.S3, 350, [(92, 50, 20), (134, 80, 36), (170, 112, 58), (196, 144, 86)]); metal(A, p.S4, 340, .06, .3, [(34, 52, 30), (62, 88, 48), (98, 126, 72), (142, 164, 104)], PATINA, .5, .4, (-.2, .2), .42); glow(A, p.S5, E, LIGHT, 2.2, BASE, even=w == "wand")
finish(A, E, OUT, "sunlily " + w)
