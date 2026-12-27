"""python legs_l/sheet.py <out.jpg> <px> <stem ...>: a row per stem, a column per picture that fits it"""
import glob, sys
from PIL import Image
o, px, S = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; R = [sorted(glob.glob(s + "*.png"), key=lambda f: [f.find(k) >= 0 for k in ("_back", "_near", "_tq", "_front")]) for s in S]; im = Image.new("RGB", (px * max(map(len, R)), px * len(R)))
for i, r in enumerate(R):
    for j, f in enumerate(r): im.paste(Image.open(f).convert("RGB").resize((px, px), Image.LANCZOS), (j * px, i * px))
im.save(o, quality=90)
