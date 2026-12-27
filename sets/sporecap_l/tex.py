"""Paints the Sporecap Seer's leggings: tex.py legs"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from paint_legs import *  # noqa
A, E, p, OUT = start(ME, "legs"); LINEN = [(98, 92, 78), (140, 132, 112), (174, 166, 144), (204, 196, 174)]; TEAL = [(16, 62, 70), (38, 118, 124), (88, 176, 174), (176, 226, 216)]
cloth(A, p.L_A, LINEN, 11, 4.6, dirt=.05); a, z, n = leg(p.L_A); m, f = n(.028, 5), n(.007, 6); over(A, p.L_A, smooth(z + .030 * m + .008 * f, .74, .58), (64, 72, 62), .62, .6); e = z + .030 * m + .008 * f - .705; over(A, p.L_A, np.exp(-(e / .006) ** 2), (58, 64, 52), .55, .6)       # the damp has climbed to the thigh and left its line
over(A, p.L_A, smooth(n(.012, 7) + .6 * m, 1.5, 2.3) * smooth(z, .88, .66), (50, 128, 122), .6, .5); times(A, p.L_A, 1 + .06 * m); cloth(A, p.L_B, LINEN, 12, 4.6); cloth(A, p.L_SOLE, LINEN, 13, 4.6)
h, w, yy, xx, u, v = size(p.M1); big, fib = noise(h, w, 40, 40, 21), noise(h, w, 30, 1.5, 22); c = ramp(np.clip(.40 + .10 * big + .07 * fib + .42 * smooth(v, .38, .03) - .22 * smooth(v, .7, 1), 0, 1), TEAL); g = .5 + .5 * np.sin(u * w / 6.0 + .5 * fib); A.set(p.M1, c * (.72 + .28 * g)[..., None], 1.2 * g + .4 * fib, .58); emit(p.M1, E, np.array((.10, .70, .75)) * (.22 + 1.0 * smooth(v, .45, .03) + .18 * g)[..., None])          # they glow as the rest of the set does
cloth(A, p.M2, [(84, 84, 72), (120, 118, 102), (152, 148, 130), (180, 176, 156)], 31, 4.6, dirt=.3)
c, n2 = streaks(p.S1, [(96, 178, 172), (140, 208, 200), (186, 230, 222), (220, 244, 236)], 40, 3, 10, .22); A.set(p.S1, c, .5 * n2, .5); emit(p.S1, E, np.broadcast_to(np.array((.20, 1.05, 1.10)), c.shape)); hide(A, p.S2, 41); c, n2 = streaks(p.S3, [(52, 38, 26), (88, 66, 44), (126, 98, 66), (160, 130, 92)], 50, 2, 9, .25); A.set(p.S3, c, .7 * n2, .85)
cloth(A, p.S4, [(106, 100, 84), (146, 138, 118), (178, 170, 148), (206, 198, 176)], 42, 4.6, dirt=.35); cloth(A, p.S5, LINEN, 43, 4.6); finish(A, E, OUT, "sporecap leggings")
