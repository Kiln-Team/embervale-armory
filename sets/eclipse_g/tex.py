"""Paints the Eclipse Duelist's gauntlets."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
c = opened("eclipse"); HIDE = [(20, 18, 20), (36, 32, 34), (56, 50, 50), (84, 76, 72)]; UNDER = [(26, 21, 18), (44, 36, 31), (66, 55, 47), (94, 80, 68)]
two(HIDE, UNDER, 0, grain=1.1, rough=.62); folds(1.0); seams((150, 116, 62)); worn([(96, 86, 78), (128, 116, 104)], .7); lay()
p_leather(B[0], HIDE, 4, .55); p_leather(B[1], HIDE, 5, .55)
save({"B0": "hide", "B1": "hide"})
