"""Paints the Oasis Warden's boots and gloves: tex.py feet|hands -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (.12, .62, 1.10); BASE = (.35, .80, .95)
WHITE = [(142, 134, 116), (186, 178, 158), (216, 210, 192), (236, 232, 218)]; SAFF = [(118, 62, 14), (172, 104, 28), (212, 144, 52), (236, 182, 92)]; TAN = [(80, 48, 28), (124, 80, 48), (160, 110, 70), (192, 146, 102)]; DK = [(48, 30, 19), (78, 50, 32), (106, 72, 47), (136, 98, 66)]; SAND = [(120, 96, 66), (160, 132, 94), (190, 164, 124), (214, 192, 154)]; TEAL = (40, 112, 116); saff = (206, 136, 44)
hide(A, p.L_A, 611, SAND) if w == "hands" else cloth(A, p.L_A, WHITE, 611, 6.0, .2)
hide(A, p.L_B, 612, TAN) if w == "hands" else hide(A, p.L_B, 612, SAND)
hide(A, p.L_SOLE, 613, DK); hide(A, p.M1, 614, TAN)
h, W, yy, xx, u, v = size(p.M2); q = np.abs(np.sin(np.pi * (u * 16 + v * 2.0))) ; c, n = streaks(p.M2, [(112, 86, 50), (158, 128, 82), (192, 164, 114), (218, 196, 150)], 41, 1.4, 9, .26); A.set(p.M2, c * (.45 + .55 * q ** .6)[..., None], 2.4 * q + .5 * n, .9)
rim(A, p.S1); cloth(A, p.S2, SAFF, 615, 6.0, .1); hide(A, p.S3, 616, DK)
cloth(A, p.S4, WHITE, 617, 6.0, .1, stripes=((TEAL, .07, .17), (saff, .21, .245), (TEAL, .86, .93)))
glow(A, p.S5, E, LIGHT, 1.5, BASE, True); finish(A, E, OUT, "oasis " + w)
