"""python fine/cloak_before_after.py <out.png>: every changed cloak on its set's back, before above and after below (pictures of cloak_look.py)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys
from PIL import Image, ImageDraw
D = (gear_paths.WORK + "/helpers/cloaks/look/"); L = "amberback stonecoil glacierheart springjaw silverhart kintsugi eclipse sunlily lapis regent stormcrown mothoracle moonjelly lanternjaw aurora glasswing nightglass emberforged dunesting viper fenstalker tuskreaver".split()
n, w, h = 8, 350, 385; W = Image.new("RGB", (n * w, 6 * h + 60), (24, 24, 24)); d = ImageDraw.Draw(W)
for k, s in enumerate(L):
    x, y = k % n * w, k // n * (2 * h + 20)
    for j, e in enumerate(("_v2" if s in ("mothoracle", "tuskreaver") else "_f", "_cx")):
        f = D + s + e + ".png"
        if os.path.exists(f): W.paste(Image.open(f).convert("RGB").crop((90, 100, 790, 870)).resize((w, h), Image.LANCZOS), (x, y + j * h))
        d.text((x + 6, y + j * h + 4), s + (" before" if j == 0 else " after"), fill=(255, 255, 0), font_size=18, stroke_width=2, stroke_fill=(0, 0, 0))
W.save(sys.argv[1])
