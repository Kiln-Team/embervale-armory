"""Paints the gauntlets of kintsugi."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
plated("kintsugi", [(22, 30, 66), (36, 48, 98), (54, 70, 130), (86, 106, 166)], [(30, 34, 54), (48, 54, 80), (70, 78, 106), (100, 108, 136)], (216, 178, 98), [(112, 130, 176), (150, 164, 198)])
