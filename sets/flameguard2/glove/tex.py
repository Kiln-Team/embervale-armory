"""Paints the Flameguard's gauntlets (after make.py)."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "..", "lapis_g"))
import glovepaint as gp
from glovepaint import *  # noqa
gp.opened = lambda s, src=None: start(ME, os.path.join(ME, "cuff"), os.path.join(ME, "cuff", "work", "hands_kinds.json"))
plated("flameguard2", [(28, 18, 13), (52, 33, 22), (80, 52, 34), (110, 75, 50)], [(24, 20, 19), (42, 35, 32), (64, 54, 48), (92, 80, 70)], (150, 104, 60), [(116, 82, 58), (150, 112, 82)])
