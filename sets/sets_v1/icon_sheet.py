"""icons_sheet.png: every set weapon's icon at 256 on the dark of an item slot, with its name, and at 64 beside it."""
import os
from PIL import Image, ImageDraw, ImageFont
import gen_pack
W, H, COLS = 300, 330, 5
rows = -(-len(gen_pack.WEAPONS) // COLS)
sheet = Image.new("RGB", (W * COLS, H * rows), (40, 37, 34))
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("arial.ttf", 18)
for i, w in enumerate(gen_pack.WEAPONS):
    x, y = (i % COLS) * W, (i // COLS) * H
    big = Image.open(os.path.join("icons", w["key"], "albedo_mip00.png")).convert("RGBA")
    small = Image.open(os.path.join("icons", w["key"], "albedo_mip02.png")).convert("RGBA")
    sheet.paste(big, (x + 10, y + 8), big)
    sheet.paste(small, (x + 232, y + 200), small)
    draw.text((x + 12, y + 272), w["name"], fill=(235, 225, 205), font=font)
    draw.text((x + 12, y + 296), w["set"], fill=(160, 150, 130), font=font)
    a = big.getchannel("A")
    edge = max(a.crop(b).getextrema()[1] for b in ((0, 0, 256, 1), (0, 255, 256, 256), (0, 0, 1, 256), (255, 0, 256, 256)))
    print("%-9s box %s%s" % (w["key"], a.getbbox(), "  TOUCHES THE EDGE" if edge > 8 else ""))
sheet.save("icons_sheet.png")
