"""python strip.py <out.jpg> <height> <view ...>: pictures of view/ side by side, for a quick look"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys
from PIL import Image
a = [Image.open((gear_paths.WORK + "/unlithour/%s.png") % (n if "/" in n else "view_f/" + n)).convert("RGB") for n in sys.argv[3:]]; h = int(sys.argv[2]); a = [x.resize((x.width * h // x.height, h), Image.LANCZOS) for x in a]; m = Image.new("RGB", (sum(x.width for x in a), h)); x = 0
for i in a: m.paste(i, (x, 0)); x += i.width
m.save((gear_paths.WORK + "/unlithour/") + sys.argv[1], quality=88)
