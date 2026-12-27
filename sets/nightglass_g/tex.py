"""Paints the Nightglass's gloves."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
c = opened("nightglass"); HIDE = [(20, 17, 24), (36, 31, 42), (56, 49, 64), (86, 76, 96)]; UNDER = [(14, 12, 18), (26, 22, 32), (42, 36, 50), (64, 56, 76)]; STEEL = [(40, 38, 46), (74, 70, 82), (116, 112, 124), (172, 168, 178)]
two(HIDE, UNDER, 0, grain=1.3, rough=.64); w = np.abs(noise(.026, 1, (1, .4, 1)) - .5); on = (c.f < 0) * st(c.n[:, 2], .3, .8) * st(c.t, -.108, -.090) * (1 - st(c.t, -.030, -.014)); crack = .8 * on * st(.010 - w, 0, .013); mix(crack, (150, 86, 232), .4); c.h -= crack * .0007; c.e = c.e + crack[:, None] * np.array((.38, .12, .95), np.float32) * .45 + (on * st(.040 - w, 0, .04))[:, None] * np.array((.05, .015, .12), np.float32); folds(1.1); seams((112, 98, 134)); worn([(92, 82, 104), (124, 112, 138)], .9); gathered(.012); lay()


def glass(r, seed, power=1.0):
    """volcanic glass: black, violet where it is thin, with the bows of its breaking"""
    u, v = uv2(r); q = grain2(r, 60, 40, seed); bow = np.sin((np.hypot(u - .2, v * 2 - .3) * 26 + q * 1.5)); thin = st(1 - v, .55, 1.0) * .55 + .16 * np.clip(grain2(r, 34, 20, seed + 1), 0, 2) * power; streak = np.exp(-(grain2(r, 70, 5, seed + 2) / .16) ** 2) * .25 * power; k = np.clip(thin + streak, 0, 1); col = ramp([(24, 20, 34), (52, 36, 82), (98, 58, 154), (164, 114, 224)], k); put(r, col, bow * .00003, .13 + .05 * np.abs(bow), .10, col ** 2.2 * .10 * k[..., None])
glass(B[0], 1); glass(B[6], 5, 1.7); glass(B[1], 9, .8); p_metal(B[2], STEEL, 3, .36, 1.2); p_leather(B[3], UNDER, 4, .5); p_leather(B[4], HIDE, 5, .55); p_gem(B[5], [(70, 28, 130), (120, 62, 204), (170, 110, 246), (222, 184, 255)], 6, .55, .14)
save({"B0": "ice", "B1": "ice", "B6": "ice", "B2": "rim", "B3": "hide", "B4": "hide", "B5": "glow"})
