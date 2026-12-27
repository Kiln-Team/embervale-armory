"""Where each material lies in the first layout (x0, y0, x1, y1). smith.py reads the material of a surface from it."""
NAMES = ["IRON", "BLADE", "BRONZE", "OAK", "LEATHER", "CORD", "EMBER", "PLANK", "STEEL", "HOTBLADE", "BAR", "HIDE"]
KIND = {n: (.01 + .25 * (i % 4), .01 + .33 * (i // 4), .24 + .25 * (i % 4), .32 + .33 * (i // 4)) for i, n in enumerate(NAMES)}
