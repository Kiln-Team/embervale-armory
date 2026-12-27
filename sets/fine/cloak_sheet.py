"""python fine/cloak_sheet.py <out.png> <pictures' height> <picture> ...: pictures side by side, the name on each"""
import os, sys
from PIL import Image, ImageDraw
o, h, F_ = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = [Image.open(f).convert("RGB") for f in F_]; I = [i.resize((i.width * h // i.height, h), Image.LANCZOS) for i in I]; n = min(len(I), max(1, 2400 // max(i.width for i in I))); w = max(i.width for i in I); W = Image.new("RGB", (n * w, (len(I) + n - 1) // n * h), (30, 30, 30)); d = ImageDraw.Draw(W)
for k, (i, f) in enumerate(zip(I, F_)): W.paste(i, (k % n * w, k // n * h)); d.text((k % n * w + 6, k // n * h + 4), os.path.basename(f)[:-4] if "hang" not in f else f.replace("\\", "/").split("/")[-3], fill=(255, 255, 0), font_size=20)
W.save(o)
