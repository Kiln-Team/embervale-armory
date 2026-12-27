"""python fine/sheet.py <out.png> <piece> <set ...>: the finished pieces side by side, a row a set: front, three-quarter, near, back; COLS sets a row"""
import os, sys
from PIL import Image, ImageDraw
out, p, N = sys.argv[1], sys.argv[2], sys.argv[3:]; C = int(os.environ.get("COLS", 2)); Z = int(os.environ.get("SIZE", 330)); V = os.environ.get("VIEWS", "tq near back").split(); s = Image.new("RGB", (C * Z * len(V), -(-len(N) // C) * Z)); d = ImageDraw.Draw(s)
for i, n in enumerate(N):
    for j, v in enumerate(V):
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", n + "_f", "work", "%s_look_0_%s.png" % (p, v)); x, y = (i % C * len(V) + j) * Z, i // C * Z
        if os.path.exists(f): s.paste(Image.open(f).convert("RGB").resize((Z, Z), Image.LANCZOS), (x, y))
        else: d.text((x + 20, y + 100), "none", fill=(255, 0, 0))
    d.text((i % C * len(V) * Z + 6, i // C * Z + 5), n, fill=(255, 255, 0))
s.save(out)
