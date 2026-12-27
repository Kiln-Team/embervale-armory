"""Paints the Greenwood's gloves."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
c = opened("greenwood", "greenwood_b"); HIDE = [(46, 34, 22), (74, 55, 36), (102, 77, 51), (134, 106, 74)]; DARK = [(30, 23, 16), (50, 38, 26), (72, 55, 38), (100, 78, 54)]; LEAF = [(32, 42, 20), (56, 72, 32), (86, 104, 48), (124, 140, 74)]; MOSS = [(42, 46, 26), (68, 76, 42), (98, 108, 60), (134, 142, 86)]; FALL = [(62, 32, 14), (112, 60, 26), (156, 92, 42), (190, 130, 70)]; VINE = [(44, 32, 21), (80, 60, 40), (118, 92, 62), (152, 124, 88)]
two(HIDE, DARK, 0, grain=1.4, rough=.78); w = np.abs(noise(.0060, 1, (1, .28, 1)) - .5); q = st(.10 - w, 0, .08) * st(c.back, .1, .5); c.h -= q * .00024; c.col *= (1 - .15 * q)[:, None]         # the grain of bark pressed into the leather
folds(1); seams((150, 138, 90)); worn([(136, 108, 76), (164, 136, 100)], .8); gathered(.010); lay()
p_flow(B[0], LEAF[1:], LEAF[:3], 1, 6, .55, 0, 0, .0006, .32); p_flow(B[1], MOSS[1:], MOSS[:3], 4, 6, .60, 0, 0, .0006, .32); p_flow(B[6], FALL[1:], FALL[:3], 7, 6, .60, 0, 0, .0006, .32)
u, v = uv2(B[2]); g = grain2(B[2], 1.6, 30, 3); put(B[2], ramp(VINE, .5 + .18 * g), g * .0002, .8); p_leather(B[3], DARK, 5, .7, 1.4); p_leather(B[4], [(40, 44, 24), (62, 68, 36), (88, 94, 52), (120, 124, 76)], 6, .72, 1.3); p_leather(B[5], [(58, 44, 28), (92, 72, 46), (126, 102, 68), (160, 134, 94)], 8); p_gem(B[7], [(60, 78, 20), (112, 136, 40), (168, 186, 74), (220, 228, 140)], 9, .10, .4, .4)
save({"B0": "plume", "B1": "plume", "B6": "plume", "B2": "set", "B3": "hide", "B4": "hide", "B5": "hide", "B7": "glow"})
