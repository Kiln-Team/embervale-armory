"""python flameguard2/sheet.py <piece> <px>: the four pictures of a piece side by side -> work/<piece>_sheet.png"""
import os, sys
from PIL import Image
g = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", ""); n = int(sys.argv[2]); s = Image.new("RGB", (2 * n, 2 * n))
for i, k in enumerate(("front", "tq", "side", "back")): s.paste(Image.open(g + "%s_%s.png" % (sys.argv[1], k)).convert("RGB").resize((n, n)), (i % 2 * n, i // 2 * n))
s.save(g + sys.argv[1] + "_sheet.png")
