"""Paints the Fenstalker's gloves."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
c = opened("fenstalker"); SKIN = [(16, 36, 46), (30, 60, 72), (50, 90, 100), (92, 138, 140)]; DARK = [(18, 26, 30), (32, 46, 50), (50, 68, 70), (78, 98, 98)]; STRAP = [(38, 26, 20), (66, 46, 34), (98, 70, 50), (134, 100, 74)]; BR = [(74, 56, 28), (124, 98, 50), (176, 144, 82), (218, 190, 124)]
two(SKIN, DARK, 0, grain=1.2, rough=.52); q = np.hypot(np.mod(c.s / .0052 + .5 * (np.floor(c.a / .5) % 2), 1) - .5, np.mod(c.a / .5, 1) - .5); m = (c.f >= 0) * st(c.back, .2, .5) * st(q, .40, .52); c.h -= m * .00025; c.col *= (1 - .28 * m)[:, None]       # eel skin: small scales pressed into the fingers
ends = np.max([(c.f == i) * st(c.s, F.L[-1] * .62, F.L[-1] * .98) for i, F in enumerate(D.F)], 0); mix(ends * .8, ramp(DARK, .2 + .4 * fbm(.01, 4)), .40); folds(1); seams((140, 172, 160)); worn([(110, 156, 156), (150, 190, 182)], .7); gathered(.012); lay()


def scale(r, cols, seed):
    u, v = uv2(r); x = (u - .5) * 2; d = np.hypot(x * .55, (v - 1.05) * 1.0); ring = np.sin(d * 24 + .4 * grain2(r, 30, 30, seed)); k = .10 + .78 * np.clip(d / 1.05, 0, 1) ** 1.3 + .06 * grain2(r, 30, 20, seed + 1); col = ramp(cols, k) * (1 + .07 * ring)[..., None]; e = np.clip(st(1 - v, .84, .96) + st(np.abs(x), .84, .98) * .6, 0, 1)[..., None] * .45; put(r, col * (1 - e) + np.array((206, 236, 226)) / 255 * e, ring * .00022, .27 + .06 * ring, .25)
scale(B[0], [(16, 44, 66), (34, 92, 120), (74, 152, 170), (162, 214, 206)], 1); scale(B[1], [(18, 38, 72), (40, 76, 126), (76, 126, 168), (150, 196, 206)], 2); p_metal(B[2], BR, 3); p_leather(B[3], DARK, 4, .55); p_leather(B[4], STRAP, 5, .62); p_edge(B[4], (150, 118, 84), .16, .03); p_leather(B[7], [(12, 22, 28), (24, 38, 44), (40, 58, 62), (66, 88, 90)], 6)
u, v = uv2(B[5]); fr = np.array([(150, 48, 20), (208, 88, 32), (238, 146, 62), (252, 206, 128)]); k = np.clip(1 - v + .08 * grain2(B[5], 20, 5, 7), 0, 1); s = np.abs(np.sin(u * 21 * np.pi)) ** 6; put(B[5], ramp(fr, k * .9) * (1 - .22 * s)[..., None] * (1 - .45 * st(v, .75, 1))[..., None], -s * .0003, .5, 0, ramp(fr, k) ** 2.2 * .06)
u, v = uv2(B[6]); k = np.clip(.95 * (1 - v) + .1 * grain2(B[6], 16, 5, 8), 0, 1); put(B[6], ramp([(28, 60, 72), (60, 100, 104), (170, 110, 66), (226, 140, 66)], k), -np.abs(np.sin(u * 7 * np.pi)) ** 8 * .0003, .5)
save({"B0": "set", "B1": "set", "B2": "rim", "B3": "hide", "B4": "hide", "B5": "wing", "B6": "wing", "B7": "hide"})
