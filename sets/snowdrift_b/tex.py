"""Paints the Snowdrift Warden's boots and mittens: tex.py feet|hands -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
RED, CREAM, BLUE = (158, 44, 38), (232, 222, 200), (58, 92, 128); Y1 = (RED, CREAM, BLUE); SKIN = [(74, 48, 30), (118, 80, 50), (156, 114, 76), (188, 148, 106)]; FELT = [(84, 82, 79), (116, 113, 108), (146, 142, 135), (176, 171, 162)]; HIDE = [(52, 32, 20), (86, 56, 36), (122, 84, 56), (156, 114, 80)]
r_ = rose()
def felt(r, s, cols=FELT): h, W, yy, xx, u, v = size(r); n, big = noise(h, W, 1.6, 1.6, s), noise(h, W, 40, 40, s + 1); fib = noise(h, W, 3, 3, s + 2) + noise(h, W, 6, 5, s + 3); A.set(r, ramp(np.clip(.52 + .10 * big + .07 * n + .06 * fib, 0, 1), cols), .5 * n + .5 * fib, .95)
if w == "hands":
    knit(A, p.L_A, Y1, 210, 46, 76); knit(A, p.L_B, Y1, 211, 46, 76)
    C = np.zeros((40, 48), int); C[1] = 1; C[3, ::2] = 2; C[5] = 1; x0 = 24 - 8; C[9:26, x0:x0 + 17] = r_; C[17, 24] = 2; C[8:27, [13, 35]] = 1; C[29] = 1; C[31, ::2] = 1       # row 0 at the wrist: bands, the star on the back between two lines
    for i in range(48):
        if i < 13 or i > 35: C[8:27:2, i] = np.where((np.arange(10) + i) % 2 == 0, 1, 0)       # the palm: seeds
    for i in range(48): k = abs(i % 12 - 6); C[33 + k // 2, i] = 1
    knit(A, p.M1, Y1, 212, 48, 40, C, dirt=.08); K_ = np.zeros((14, 24), int); K_[2] = 1; K_[4, ::2] = 2; K_[6] = 1; K_[9, ::4] = K_[8, 2::4] = 1; K_[11] = 1; q = np.arange(24)
    for i in q: K_[7 + (abs(i % 8 - 4)) // 1 % 5, i] = 1
    knit(A, p.S2, (CREAM, RED, BLUE), 213, 36, 26, K_[:13], dirt=.05)
else:
    felt(p.L_A, 214); felt(p.L_B, 215); C = np.zeros((21, 28), int); C[0] = 2; C[2] = 0; x0 = 14 - 8; C[2:19, x0:x0 + 17] = r_; C[10, 14] = 2; C[20] = 2
    for i in range(28):
        if i < 5 or i > 23: k = min(i, 27 - i); C[10 - (4 - k), i] = C[10 + (4 - k), i] = 1
    knit(A, p.M1, Y1, 216, 28, 21, C, dirt=.08); c, n = streaks(p.S2, [(150, 138, 116), (190, 178, 154), (218, 208, 186), (238, 230, 212)], 41, 1.2, 6, .24); A.set(p.S2, c, .5 * n, .9)
hide(A, p.L_SOLE, 217, HIDE); hide(A, p.M2, 218, SKIN if w == "hands" else [(66, 40, 24), (106, 68, 42), (142, 98, 62), (176, 132, 90)]); rim(A, p.S1, [(80, 56, 26), (138, 102, 48), (190, 150, 78), (226, 194, 124)]); hide(A, p.S3, 219, HIDE); pelt(A, p.S4, 220, ((168, 158, 140), (208, 200, 184), (234, 228, 214), (250, 246, 236)))
c, n = streaks(p.S5, [(96, 24, 20), (140, 38, 32), (172, 56, 46), (200, 88, 74)], 42, 1.4, 9, .26); A.set(p.S5, c, .8 * n, .92)
finish(A, E, OUT, "snowdrift " + w)
