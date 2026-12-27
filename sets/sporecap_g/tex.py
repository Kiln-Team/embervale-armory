"""Paints the Sporecap's gloves."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
c = opened("sporecap", "sporecap_b"); GREY = [(50, 46, 40), (78, 72, 62), (106, 99, 86), (142, 134, 118)]; DARK = [(40, 36, 32), (62, 57, 50), (86, 80, 70), (118, 111, 98)]; LINEN = [(104, 95, 78), (150, 139, 116), (186, 176, 152), (214, 206, 184)]; DUN = [(92, 82, 66), (134, 121, 99), (168, 155, 130), (198, 187, 163)]
two(GREY, DARK, 0, grain=1.2, rough=.8); folds(1); m = st(fbm(.010, 1, 3), .60, .72) * st(c.back, .1, .7) * .55; mix(m, ramp([(34, 74, 74), (60, 114, 110), (110, 160, 150), (170, 206, 190)], fbm(.003, 2, 2)), .85); c.h += m * .0003; worn([(150, 140, 122), (178, 168, 150)], .7); lay()


def linen(r, cols, seed):
    """a strip: u along it, v across; threads, folds that run along it, frayed edges"""
    u, v = uv2(r); y, x = _box(r); f = .6 * grain2(r, 5, 70, seed) + .4 * grain2(r, 2.2, 40, seed + 1); hh, ww = u.shape; w = (np.mgrid[0:hh, 0:ww].sum(0) % 2) - .5; e = np.minimum(v, 1 - v); k = .52 + .13 * f + .10 * w; col = ramp(cols, k) * (1 - .45 * st(.15 - e, 0, .15))[..., None]; put(r, col, f * .00013 + w * .00002, .93)
from glovepaint import _box
linen(B[0], LINEN, 1); linen(B[1], DUN, 4); u, v = uv2(B[2]); k = np.clip(1 - v + .03 * grain2(B[2], 26, 26, 5), 0, 1); ring = .5 + .5 * np.sin(k * 21 + .6 * grain2(B[2], 40, 14, 6)); col = ramp([(58, 70, 62), (72, 108, 102), (112, 146, 132), (170, 184, 158), (236, 230, 204)], np.clip(k * 1.05, 0, 1)) * (1 - .22 * ring)[..., None]; put(B[2], col, ring * .0004, .80, 0, np.array((.55, .9, .85)) * col ** 2.2 * (.0 + .16 * st(k, .80, 1))[..., None])
u, v = uv2(B[3]); g = np.abs(np.sin(u * 30 * np.pi)) ** 1.5; col = ramp([(120, 176, 166), (186, 226, 210), (232, 246, 230)], .3 + .6 * (1 - g)); put(B[3], col, -g * .0005, .7, 0, np.array((.12, 1.05, 1.25)) * (.22 * (1 - .6 * g))[..., None]); p_leather(B[4], DARK, 7, .8); p_leather(B[5], DUN, 8, .9); p_leather(B[6], LINEN, 9, .8)
save({"B0": "cloth", "B1": "cloth", "B2": "shell", "B3": "glow", "B4": "hide", "B5": "hide", "B6": "shell"})
