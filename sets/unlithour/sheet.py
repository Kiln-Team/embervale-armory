"""python sheet.py: the pictures of view/ (and view/bare, without the cloak) on one sheet, labelled"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
from PIL import Image, ImageDraw, ImageFont
E = (gear_paths.WORK + "/unlithour/"); W = 2560; F = ImageFont.truetype("arial.ttf", 24); T = ImageFont.truetype("arialbd.ttf", 34)
ROWS = [[("front", "front: common chest left, female chest right"), ("back", "back, with the cloak item"), ("side0", "side, common"), ("side1", "side, female")],
    [("head_front", "helm"), ("head_tq", ""), ("head_side", ""), ("head_back", ""), ("face", "mask")],
    [("collar", "collar"), ("lace", "bodice, female"), ("sleeve", "sleeve"), ("sleeve2", "sleeve, arm raised"), ("staff", "staff")],
    [("guard", "guard"), ("run", "run"), ("cast", "cast")],
    [("bare/back", "back, cloak hidden"), ("turn", "head turned 68 degrees"), ("crouch", "crouch"), ("hem", "hem and boots")]]
out = []
for r in ROWS:
    a = [Image.open(E + "view/%s.png" % n).convert("RGB") for n, _ in r]; h = int((W - 6 * (len(a) - 1)) / sum(x.width / x.height for x in a)); m = Image.new("RGB", (W, h), (24, 24, 28)); x = 0
    for i, (_, t) in zip(a, r): w = round(i.width * h / i.height); m.paste(i.resize((w, h), Image.LANCZOS), (x, 0)); ImageDraw.Draw(m).text((x + 12, h - 38), t, (245, 245, 250), F); x += w + 6
    out.append(m)
s = Image.new("RGB", (W, 62 + sum(m.height + 6 for m in out)), (24, 24, 28)); ImageDraw.Draw(s).text((14, 12), "Lady of the Unlit Hour: shapes, plain colours", (245, 245, 250), T); y = 62
for m in out: s.paste(m, (0, y)); y += m.height + 6
s.save(E + "shapes.jpg", quality=90); print(s.size)
