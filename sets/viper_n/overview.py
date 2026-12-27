"""python viper_n/overview.py <set> <view,view,view,view>: $GEAR_WORK/round_n/<set>_n.jpg, old above new"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys
from PIL import Image, ImageDraw, ImageFont
s, V = sys.argv[1], sys.argv[2].split(","); o = Image.new("RGB", (3600, 1800)); d = ImageDraw.Draw(o); f = ImageFont.truetype("arial.ttf", 36)
for j, w in enumerate(("old", "new")):
    for i, v in enumerate(V): o.paste(Image.open((gear_paths.WORK + "/scratch/round_n/%s/%s_%s.png") % (s, w, v)).convert("RGB").resize((900, 900), Image.LANCZOS), (i * 900, j * 900)); d.text((i * 900 + 12, j * 900 + 10), w, (255, 255, 255), f)
o.save((gear_paths.WORK + "/round_n/%s_n.jpg") % s, quality=92)
