"""python viper_n/sheet.py <out.jpg> <size> <set:old_view[,...]> ... : pictures put side by side, one row an argument"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys
from PIL import Image
out, px = sys.argv[1], int(sys.argv[2]); R = [(a.split(":")[0], a.split(":")[1].split(",")) for a in sys.argv[3:]]; s = Image.new("RGB", (px * max(len(r) for _, r in R), px * len(R)))
for j, (n, r) in enumerate(R):
    for i, v in enumerate(r): s.paste(Image.open((gear_paths.WORK + "/scratch/round_n/%s/%s.png") % (n, v)).convert("RGB").resize((px, px), Image.LANCZOS), (i * px, j * px))
s.save(out, quality=92)
