"""python duskswallow/sheet.py: the painted set on one sheet, both bodies, with the poses -> $GEAR_WORK/duskswallow/painted.jpg"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
from PIL import Image, ImageDraw, ImageFont
V = (gear_paths.WORK + "/duskswallow/view_f/"); F = lambda n: ImageFont.truetype("georgia.ttf", n); O = lambda n: Image.open(V + n + ".png").convert("RGB")
def row(names, H, crop={}):
    a = []
    for n in names: x = O(n); c = crop.get(n); x = x.crop((int(c[0] * x.width), int(c[1] * x.height), int(c[2] * x.width), int(c[3] * x.height))) if c else x; a.append(x.resize((int(x.width * H / x.height), H), Image.LANCZOS))
    m = Image.new("RGB", (sum(x.width for x in a) + 6 * (len(a) - 1), H), (30, 32, 36)); x_ = 0
    for x in a: m.paste(x, (x_, 0)); x_ += x.width + 6
    return m
full = (.03, .10, .97, .99); side = (.05, .10, .95, .99); P = (.02, .06, .94, .97)
R = [row(["front", "back", "side0", "side1"], 1100, {"front": full, "back": full, "side0": side, "side1": side}), row(["near", "nearback"], 760), row(["head_front", "head_tq", "head_side", "head_back", "hilt_a", "hilt_b"], 560), row(["guardout", "heavy", "run"], 900, {k: P for k in ("guardout", "heavy", "run")}), row(["crouch", "glide", "turn"], 900, {k: P for k in ("crouch", "glide", "turn")})]
T = ["Front, back, side: left the chest for everybody, right the one for the female body; both wear the same pictures", "Nearer", "Helm and hilt", "Guard (sword arm 16 degrees further out than the house pose), heavy blow, run", "Crouch, glider, head turned 68 degrees"]; W = max(r.width for r in R)
R = [r.resize((W, int(r.height * W / r.width)), Image.LANCZOS) for r in R]; m = Image.new("RGB", (W, 90 + sum(r.height + 46 for r in R)), (30, 32, 36)); d = ImageDraw.Draw(m); d.text((24, 18), "Dusk Swallow: painted, with poses", font=F(44), fill=(238, 220, 160)); y = 90
for r, t in zip(R, T): d.text((24, y + 6), t, font=F(26), fill=(215, 215, 215)); m.paste(r, (0, y + 46)); y += r.height + 46
m = m.resize((2600, int(m.height * 2600 / m.width)), Image.LANCZOS); m.save((gear_paths.WORK + "/duskswallow/painted.jpg"), quality=90); print(m.size)
