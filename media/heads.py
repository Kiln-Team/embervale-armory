"""heads.py <out>: the page's wide header (1920x480) and the thumbnail for Nexus and YouTube (1280x720): one set of each zone beside each other, cut from the GIFs' takes"""
import glob, io, os, subprocess, sys
from PIL import Image, ImageDraw
import montage as M
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); HERO = "NoonLion Tuskreaver Sunlily Emberforged Glacierheart Tidesinger Stormcrown".split()


def still(s):
    f = glob.glob(M.BETA + "/gifs/g*_%s.mp4" % s)[0]; p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "0.6", "-i", f, "-frames:v", "1", "-vf", "eq=contrast=1.06:gamma=1.14:saturation=1.12", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGBA")


def strip(name, w, h, heroes, top, tall, lines, slant):
    """slices with slanted edges; top, tall: the part of the take's height that shows"""
    im = Image.new("RGBA", (w, h)); n = len(heroes); cw = w / n; q = h / tall
    for i, s in enumerate(heroes):
        a = still(s).resize((int(1920 * q), int(1080 * q)), Image.LANCZOS); x = int((i + .5) * cw - a.width / 2); lay = Image.new("RGBA", (w, h)); lay.paste(a, (x, -int(top * q))); m = Image.new("L", (w * 2, h * 2), 0)
        L, R = i * cw, (i + 1) * cw; L = L if i else -slant * 2; R = R if i < n - 1 else w + slant * 2; ImageDraw.Draw(m).polygon([(2 * (L + slant), 0), (2 * (R + slant), 0), (2 * (R - slant), 2 * h), (2 * (L - slant), 2 * h)], fill=255); im.paste(lay, (0, 0), m.resize((w, h), Image.LANCZOS))
    d = ImageDraw.Draw(im)
    for i in range(1, n): d.line([(i * cw + slant, 0), (i * cw - slant, h)], fill=(232, 190, 110, 255), width=3)
    shade = Image.new("L", (1, h)); [shade.putpixel((0, y), int(200 * max(0, (y / h - .55) / .45) ** 1.2)) for y in range(h)]; dark = Image.new("RGBA", (w, h), (8, 5, 3, 255)); dark.putalpha(shade.resize((w, h))); im.alpha_composite(dark); d = ImageDraw.Draw(im)
    for y, t, size, col in lines: M.text(d, (w // 2, y), t, M.font(size, 700), col, "ms")
    f = "%s/%s.jpg" % (OUT, name); im.convert("RGB").save(f, quality=93); print(f, os.path.getsize(f) // 1024, "KB")


strip("header_1920x480", 1920, 480, HERO, 92, 520, [(400, "Embervale Armory", 92, M.GOLD), (450, "35 armour sets  \u2022  more than 60 weapons", 34, M.WHITE)], 22)
strip("thumbnail_1280x720", 1280, 720, ["Emberforged", "Tidesinger", "Glacierheart", "Stormcrown"], 120, 760, [(620, "Embervale Armory", 104, M.GOLD), (684, "35 armour sets for Enshrouded", 42, M.WHITE)], 30)
