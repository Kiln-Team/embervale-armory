"""Paints the Glacierheart Bulwark's gauntlets."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
c = opened("glacierheart"); HIDE = [(24, 31, 44), (40, 51, 70), (62, 76, 100), (96, 114, 140)]; UNDER = [(34, 36, 42), (56, 59, 66), (84, 88, 96), (122, 126, 134)]
two(HIDE, UNDER, 0, grain=1.1, rough=.62); folds(1.0); seams((150, 172, 196)); worn([(112, 130, 154), (150, 166, 186)], .7); lay()
p_leather(B[0], HIDE, 4, .55); p_leather(B[1], HIDE, 5, .55)
save({"B0": "hide", "B1": "hide"})
