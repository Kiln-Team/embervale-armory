"""python viper_n/cards.py: the pictures of cards.sh on one sheet, $GEAR_WORK/round_n/chests_all.jpg"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os
from PIL import Image, ImageDraw, ImageFont
L = "noonlion greenwood wolfskin sporecap eclipse stonecoil emberforged regent glacierheart tuskreaver silverhart mothoracle springjaw fenstalker amberback kintsugi stormcrown lapis viper nightglass aurora sunlily dunewalker dunesting lanternjaw moonjelly glasswing steppewarden oasis snowdrift lilypad harvest copperwarden bonepicker flameguard2".split(); n, c = 7, 520; o = Image.new("RGB", (n * c, 5 * c)); d = ImageDraw.Draw(o); f = ImageFont.truetype("arial.ttf", 26)
for i, s in enumerate(L):
    p = (gear_paths.WORK + "/scratch/round_n/cards/%s_card.png") % s
    if os.path.exists(p): o.paste(Image.open(p).convert("RGB").resize((c, c), Image.LANCZOS), (i % n * c, i // n * c))
    else: print("missing", s)
    d.text((i % n * c + 8, i // n * c + 6), s, (255, 255, 255), f)
o.save((gear_paths.WORK + "/round_n/chests_all.jpg"), quality=92)
