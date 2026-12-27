"""Paints the gauntlets of emberforged."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
plated("emberforged", [(28, 18, 14), (50, 32, 23), (76, 50, 35), (108, 74, 52)], [(24, 20, 19), (42, 35, 32), (64, 54, 48), (92, 80, 70)], (176, 122, 66), [(116, 82, 58), (150, 112, 82)])
