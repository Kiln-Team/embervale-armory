"""Paints the gauntlets of glasswing."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
plated("glasswing", [(12, 38, 28), (22, 62, 45), (36, 88, 64), (60, 122, 92)], [(34, 28, 22), (58, 48, 38), (88, 74, 58), (120, 103, 82)], (210, 174, 90), [(78, 134, 106), (112, 164, 136)])
