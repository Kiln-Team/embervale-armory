"""Paints the gauntlets of stormcrown."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
plated("stormcrown", [(24, 28, 44), (40, 47, 72), (62, 72, 104), (92, 104, 140)], [(34, 30, 34), (54, 48, 52), (80, 72, 76), (116, 106, 108)], (206, 156, 88), [(106, 118, 150), (140, 152, 182)])
