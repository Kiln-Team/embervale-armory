"""Paints the Copper Warden's boots and gloves: tex.py feet|hands -> tex_src/<piece>/*.png, emissive_linear.npy (as copperwarden_b/tex.py, with steel and pale wood for the small tools where the straw was)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
DARK = [(34, 23, 17), (58, 39, 28), (82, 57, 41), (112, 82, 60)]; BOOT = [(46, 29, 20), (78, 50, 34), (108, 72, 49), (146, 104, 74)]; COPPER = [(72, 32, 18), (136, 66, 38), (190, 104, 64), (232, 158, 112)]
for i, r in enumerate((p.L_A, p.L_B)): hide(A, r, 410 + i, DARK if w == "feet" else [(50, 41, 33), (84, 70, 57), (114, 97, 80), (148, 129, 108)])
if w == "hands": hide(A, p.L_B, 411, [(36, 24, 17), (60, 41, 29), (84, 59, 42), (110, 80, 58)])
hide(A, p.L_SOLE, 412, [(34, 24, 17), (56, 40, 28), (78, 57, 40), (100, 76, 54)]); hide(A, p.M1, 420, BOOT); cloth(A, p.M2, [(88, 92, 92), (122, 128, 128), (150, 156, 154), (178, 182, 176)], 430, 5.0, .30, .05)
metal(A, p.S1, 440, .1, .1, COPPER, green=.35, dents=.5, rough=.34); cloth(A, p.S2, [(26, 34, 62), (40, 52, 88), (56, 72, 112), (82, 100, 140)], 450, 5.0, .2, border=[((186, 108, 68), .15, .19), ((206, 190, 158), .23, .245)])
x0, y0, x1, y1 = p.S3; TW, ST = (x0, y0, x0 + .17, y1), (x0 + .19, y0, x1, y1)
c, n = streaks(TW, [(84, 62, 42), (122, 94, 66), (156, 126, 92), (184, 158, 122)], 41, 1.2, 6, .24); yy = size(TW)[2]; A.set(TW, c, .3 * n + .5 * np.sin(yy * .9 + n), .88)
ym = (y0 + y1) / 2; STEEL, WOOD = (x0 + .19, ym + .005, x1, y1), (x0 + .19, y0, x1, ym - .005)
metal(A, STEEL, 442, .05, .04, [(54, 56, 58), (98, 101, 104), (146, 149, 151), (196, 198, 198)], [(58, 38, 26), (92, 58, 36), (118, 76, 46), (140, 96, 60)], .30, .4, rough=.36)
c, n = streaks(WOOD, [(108, 70, 38), (150, 104, 62), (184, 136, 88), (208, 166, 116)], 42, 1.4, 24, .26); A.set(WOOD, c, .5 * n, .58)
h, W, yy, xx, u, v = size(p.S4); c, n = streaks(p.S4, [(40, 27, 18), (70, 48, 32), (100, 70, 47), (130, 96, 66)], 43, 1.6, 30, .26); g = np.exp(-((v * 4 % 1 - .5) / .08) ** 2); A.set(p.S4, c * (1 - .35 * g)[..., None], .7 * n - 1.2 * g, .74)
hide(A, p.S5, 460, [(44, 27, 18), (74, 46, 30), (104, 68, 45), (138, 96, 66)])
finish(A, E, OUT, "copperwarden " + w)
