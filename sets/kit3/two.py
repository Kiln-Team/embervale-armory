"""python: a set's pieces on two sheets: two.py <set> <piece> <view> ... -> <set>/work/a.png"""
import os, sys
from PIL import Image
g = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", sys.argv[1], "work"); L = list(zip(sys.argv[2::2], sys.argv[3::2])); c = 4 if len(L) > 6 else 3; s = Image.new("RGB", (c * 520, (len(L) + c - 1) // c * 520))
for i, (k, v) in enumerate(L): im = Image.open(os.path.join(g, "%s_%s.png" % (k, v))).convert("RGB"); w, h = im.size; im = im if k in ("staff", "wand", "axe", "sword", "mace", "shield", "bow", "knife") else im.crop((int(w * .1), int(h * .1), int(w * .9), int(h * .9))); s.paste(im.resize((520, 520)), (i % c * 520, i // c * 520))
s.save(os.path.join(g, "a.png"))
