"""cards.py <takes> <out folder>: a page picture of every armour set, front, side and back beside each other, cut from the ring's takes (1920x1080)"""
import io, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageEnhance
import montage as M
from full import ALL as EVERY
ZONES = sys.argv[3].split(",") if len(sys.argv) > 3 else None; ALL = [x for x in EVERY if not ZONES or str(x[0]) in ZONES]      # cards.py <takes> <out> 8: one zone only, the numbers stay
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W = M.weapon_names(); HELD = {r.split()[1]: r.split()[4] for r in open(os.path.join(M.D, "..", "dresser", "portraits.txt"), encoding="utf-8") if r.strip()}


def still(f, t):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "%.2f" % t, "-i", f, "-frames:v", "1", "-vf", "eq=contrast=1.04:gamma=1.14:saturation=1.08", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGBA")


def card(x):
    z, i, s = x; f = "%s/z%d_%d_%s.mp4" % (SRC, z, i, s); ts = [4.1, 2.25, .35] if i % 2 == 0 else [.35, 2.25, 4.1]      # even sets turn from the back to the front, odd ones the other way
    im = Image.new("RGBA", (1920, 1080)); d = ImageDraw.Draw(im)
    for n, t in enumerate(ts): im.paste(still(f, t).crop((640, 0, 1280, 1080)), (640 * n, 0))
    for n in (1, 2): d.rectangle((640 * n - 2, 0, 640 * n + 1, 1080), fill=(20, 16, 12, 255))
    name, role = M.NAMES[s].split("|"); w = W.get(HELD[s], ""); M.text(d, (60, 1000), name, M.font(64), M.GOLD); M.text(d, (62, 1046), role + ("   \u2022   " + w if w else ""), M.font(32, 400), M.WHITE)
    M.text(d, (1860, 1046), M.ZONES[z][0], M.font(32, 400), M.WHITE, "rs"); im.convert("RGB").save("%s/%02d_%s.jpg" % (OUT, EVERY.index(x) + 1, s), quality=92)


with ThreadPoolExecutor(4) as p: list(p.map(card, ALL))
ims = [Image.open("%s/%02d_%s.jpg" % (OUT, EVERY.index(x) + 1, x[2])).resize((384, 216)) for k, x in enumerate(ALL)]; sh = Image.new("RGB", (5 * 384, -(-len(ALL) // 5) * 216))
for k, im in enumerate(ims): sh.paste(im, (k % 5 * 384, k // 5 * 216))
sh.save(OUT + "/../cards_sheet%s.jpg" % ("_" + "_".join(ZONES) if ZONES else "")); print(len(ims), "cards")
