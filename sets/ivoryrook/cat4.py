"""python cat4.py <out.jpg> <height> <png ...>: pictures side by side, for a quick look (paths from work/)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys
from PIL import Image
ME = os.path.dirname(os.path.abspath(__file__)); h = int(sys.argv[2]); a = [Image.open(os.path.join(ME, "work", n)).convert("RGB") for n in sys.argv[3:]]; a = [x.resize((x.width * h // x.height, h), Image.LANCZOS) for x in a]; m = Image.new("RGB", (sum(x.width for x in a), h)); x = 0
for i in a: m.paste(i, (x, 0)); x += i.width
m.save((gear_paths.WORK + "/ivoryrook/") + sys.argv[1], quality=90)
