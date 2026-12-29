"""python unlithour/painted_sheet.py: the painted set on one sheet, both bodies, with the poses -> $GEAR_WORK/unlithour/painted.jpg"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
from PIL import Image, ImageDraw, ImageFont
V = (gear_paths.WORK + "/unlithour/view_f/"); F = lambda n: ImageFont.truetype("georgia.ttf", n); O = lambda n: Image.open(V + n + ".png").convert("RGB")


def row(names, H, crop=None):
    a = []
    for n in names: x = O(n); c = (crop or {}).get(n); x = x.crop((int(c[0] * x.width), int(c[1] * x.height), int(c[2] * x.width), int(c[3] * x.height))) if c else x; a.append(x.resize((int(x.width * H / x.height), H), Image.LANCZOS))
    m = Image.new("RGB", (sum(x.width for x in a) + 6 * (len(a) - 1), H), (30, 32, 36)); x_ = 0
    for x in a: m.paste(x, (x_, 0)); x_ += x.width + 6
    return m


full = (.0, .07, 1, .99); P = (.0, .06, 1, .98)
R = [("Front and back: left the chest for everybody, right the one for the female body; both wear the same pictures", row(["front", "back"], 1100, {k: full for k in ("front", "back")})),
     ("Side, and the back without the cloak", row(["side0", "side1", "back_nocloak"], 1000, {"back_nocloak": full})),
     ("Nearer", row(["near", "nearback"], 760)),
     ("Mask, hennin, collar", row(["face", "head_side", "head_back", "collar"], 640)),
     ("Lacing, bell sleeve, hem, candle staff", row(["lace", "sleeve", "hem", "staff"], 640)),
     ("Guard (staff arm a little further out than the house pose), run, cast", row(["guard", "run", "cast"], 900, {k: P for k in ("guard", "run", "cast")})),
     ("Crouch, looking up, head turned 68 degrees. The cloth is our own reckoning, not the game's", row(["crouch", "lookup", "turn"], 900, {k: P for k in ("crouch", "lookup", "turn")}))]
W = 2600; R = [(t, r.resize((W, int(r.height * W / r.width)), Image.LANCZOS)) for t, r in R]; m = Image.new("RGB", (W, 90 + sum(r.height + 46 for _, r in R)), (30, 32, 36)); d = ImageDraw.Draw(m); d.text((24, 18), "Lady of the Unlit Hour: painted, with poses", font=F(44), fill=(238, 220, 160)); y = 90
for t, r in R: d.text((24, y + 6), t, font=F(26), fill=(215, 215, 215)); m.paste(r, (0, y + 46)); y += r.height + 46
m.save((gear_paths.WORK + "/unlithour/painted.jpg"), quality=90); print(m.size)
