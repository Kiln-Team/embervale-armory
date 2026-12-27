"""Paints the gauntlets of stonecoil."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
plated("stonecoil", [(34, 27, 20), (58, 47, 35), (86, 71, 53), (118, 100, 77)], [(38, 42, 34), (62, 67, 54), (92, 98, 80), (126, 132, 110)], (196, 160, 98), [(124, 104, 80), (156, 134, 106)])
