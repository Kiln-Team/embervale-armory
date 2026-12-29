"""python ivoryrook/sheet.py [view folder] [out]: the pictures of view.py on one sheet, at most 2600 px wide"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys
from PIL import Image, ImageDraw
D = sys.argv[1] if len(sys.argv) > 1 else "view"; OUT = sys.argv[2] if len(sys.argv) > 2 else "shapes.jpg"; R = (gear_paths.WORK + "/ivoryrook/")
ROWS = [("front", "back"), ("side0", "side1", "sidefar1", "bare"), ("head_front", "head_tq", "head_side", "head_back"), ("near0", "near1", "nearback1", "gate"), ("shoulder", "skirt", "feet", "hand"), ("shieldfront", "shieldside", "shieldback", "window", "hilt", "sword"), ("guard", "block"), ("heavy", "run"), ("crouch", "crouchback")]
NAMES = {"bare": "back, cloak hidden", "side0": "side, male body, common chest", "side1": "side, female body, female chest", "front": "front: male body with the common chest, female body with her own", "nearback1": "back, near", "gate": "gate at the breast", "near0": "common chest", "near1": "female chest", "sidefar1": "other side", "crouchback": "crouch, back"}; W = 2560; im = []; y = 0
for r in ROWS:
    q = []
    for n in r:
        try: q.append((n, Image.open(R + D + "/" + n + ".png").convert("RGB")))
        except FileNotFoundError: print("missing", n)
    if not q: continue
    h = min(int((W - 8 * (len(q) - 1)) / sum(i.width / i.height for _, i in q)), 960); x = 0
    for n, i in q: i = i.resize((int(i.width * h / i.height), h), Image.LANCZOS); im.append((x, y, i, NAMES.get(n, n.replace("_", " ")))); x += i.width + 8
    y += h + 8
S = Image.new("RGB", (W, y), (28, 28, 30)); d = ImageDraw.Draw(S)
for x, y, i, n in im: S.paste(i, (x, y)); d.text((x + 12, y + 10), n, fill=(240, 240, 240), font_size=22)
S.save(R + OUT, quality=88); print(S.size)
