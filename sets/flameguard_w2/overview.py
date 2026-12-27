"""python overview.py <out.png>: old above new, the eight weapons side by side (three-quarter view), and their heads near"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); N = [("falchion", "Keeper's Falchion"), ("sickle", "Ashen Sickle"), ("morning_star", "Cinder Star"), ("scythe", "Pyre Scythe"), ("war_pick", "Delver's War Pick"), ("shield", "Warden's Roundshield"), ("bow", "Kindling Bow"), ("flail", "Flamekeeper's Flail")]
n = 420; S = Image.new("RGB", (n * 8, n * 4 + 36), (30, 30, 30)); D = ImageDraw.Draw(S); f = ImageFont.truetype("arial.ttf", 22)
for i, (k, t) in enumerate(N):
    D.text((i * n + 10, 6), t, font=f, fill=(235, 235, 235))
    for j, (d, v) in enumerate((("work/old/look", "front"), ("look", "front"), ("work/old/look", "near"), ("look", "near"))): S.paste(Image.open(os.path.join(H, d, "%s_0_%s.png" % (k, v))).convert("RGB").resize((n, n), Image.LANCZOS), (i * n, 36 + j * n)); D.text((i * n + 10, 40 + j * n), "old" if j % 2 == 0 else "new", font=f, fill=(255, 190, 120))
S.save(sys.argv[1])
