"""The two overview sheets: every weapon's hero picture side by side, lit (weapons_trial_light.png) and its glow
alone in the dark (weapons_trial_dark.png). Each cell is 520 x 760 with the weapon's name and length under it; the
weapons are NOT at one common scale (a 0.5 m knife and a 1.65 m greataxe each fill their cell).
python overview.py"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ["shield", "pick", "greataxe", "falchion", "flail", "staff", "wand", "knife", "bow", "sickle", "hatchet"]
NAMES = {"shield": "Zenith Sun (shield)", "pick": "Zenith Talon (war pick)", "greataxe": "Twin Howler (greataxe)",
         "falchion": "Fang-Back (falchion)", "flail": "Caged Ember (flail)", "staff": "Veiled Lady (staff)",
         "wand": "Spore Vial (wand)", "knife": "Gill Hook (knife)", "bow": "Heartwood Stag (bow)",
         "sickle": "Thornmother Claw (sickle)", "hatchet": "Antler Hatchet"}
CW, CH, COLS = 520, 760, 6
try:
    font = ImageFont.truetype("arial.ttf", 22)
except OSError:
    font = ImageFont.load_default()
for tag, bg, fg in (("light", (225, 225, 225), (20, 20, 20)), ("dark", (8, 8, 10), (200, 200, 200))):
    rows = (len(KEYS) + COLS - 1) // COLS
    sheet = Image.new("RGB", (CW * COLS, (CH + 40) * rows), bg)
    d = ImageDraw.Draw(sheet)
    for i, k in enumerate(KEYS):
        im = Image.open(os.path.join(HERE, "work", k, "%s_hero.png" % tag)).convert("RGB")
        s = min(CW / im.width, CH / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        x, y = (i % COLS) * CW, (i // COLS) * (CH + 40)
        sheet.paste(im, (x + (CW - im.width) // 2, y + (CH - im.height) // 2))
        with open(os.path.join(HERE, "work", k, "facts.json")) as f:
            facts = json.load(f)
        d.text((x + 10, y + CH + 6), "%s  %.2f m" % (NAMES[k], facts["length"]), fill=fg, font=font)
    out = os.path.join(HERE, "weapons_trial_%s.png" % tag)
    sheet.save(out)
    print(out, sheet.size)
