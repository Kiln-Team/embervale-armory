"""Where each material lies in the first layout (x0, y0, x1, y1) of the round N weapons. paint_n.py reads the material of a surface from it."""
NAMES = ["EDGE", "SHELL", "JOINT", "GLOW", "BRASS", "HORN", "HIDE", "SASH", "SASH2", "CORD", "ICE", "RIBBON", "SILVER", "BIRCH", "GEM", "LAME"]
KIND = {n: (.01 + .25 * (i % 4), .01 + .25 * (i // 4), .24 + .25 * (i % 4), .24 + .25 * (i // 4)) for i, n in enumerate(NAMES)}
