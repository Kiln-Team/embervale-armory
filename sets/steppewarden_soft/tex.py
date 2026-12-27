"""Paints the Steppe Warden: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
from paint3 import *  # noqa
import hat_profile as H
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
LINEN = [(134, 124, 104), (178, 166, 142), (208, 198, 174), (230, 222, 202)]; RED = [(70, 22, 14), (118, 42, 24), (158, 66, 38), (192, 100, 62)]; TAN = [(62, 42, 26), (102, 72, 46), (140, 104, 70), (174, 138, 98)]; SACK = [(88, 68, 42), (134, 108, 70), (170, 142, 98), (200, 174, 128)]; HAWK = [(70, 48, 30), (112, 80, 50), (150, 114, 76), (182, 148, 106)]
cream = (222, 208, 176); red = (150, 60, 36)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, LINEN, 10 + 9 * i, 4.8, dirt=.5)
    cloth(A, p.M1, LINEN, 20, 4.8, dirt=.6, fold=.05, border=((red, .05, .065), (red, .08, .11), (red, .125, .14))); hide(A, p.M2, 30, TAN, stitch=True); metal(A, p.S1, 40, .2, .2, dents=.6); cloth(A, p.S2, RED, 50, 4.8, stripes=((cream, .08, .12), (cream, .88, .92))); hide(A, p.S3, 62, stitch=True); cloth(A, p.S4, SACK, 70, 8, dirt=.3); wood_(A, p.S5, ((70, 48, 28), (110, 80, 50), (150, 114, 76), (180, 146, 104)))
elif kind is places.HEAD: straw(A, p.M1, None, 120, H.LENGTH, .0135, lambda t: H.at(t)[0]); cloth(A, p.M2, RED, 130, 4.8, dirt=0, border=((cream, .04, .055), (cream, .075, .083)), stripes=((cream, .20, .206), (cream, .40, .406), (cream, .60, .606), (cream, .80, .806))); metal(A, p.S1, 150, .1, .1, GOLD, dents=.5); cloth(A, p.S2, RED, 140, 4.8, stripes=((cream, .10, .15), (cream, .85, .90))); hide(A, p.S3, 160); plume(A, p.S4, 150, HAWK, bars=5, barcol=(44, 28, 18)); glow(A, p.S5, E, (2.0, .95, .28), 2.3, (1, .8, .45), even=True)
else:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, LINEN, 210 + i, 4.8, dirt=.55) if w == "legs" and i < 2 else hide(A, r, 220 + i, TAN)
    hide(A, p.M1, 230, stitch=True); cloth(A, p.M2, SACK, 240, 8); metal(A, p.S1, 245, .2, .2, dents=.6); cloth(A, p.S2, RED, 250, 4.8, stripes=((cream, .10, .15), (cream, .85, .90))); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, LINEN, 270, 4.8); wood_(A, p.S5, ((70, 48, 28), (110, 80, 50), (150, 114, 76), (180, 146, 104)))
finish(A, E, OUT, "steppewarden " + w)
