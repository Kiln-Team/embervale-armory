"""probe_grid.py <work/key folder> [step_m]: draws a labelled metre grid on every picture named in views.json
(orthographic pictures of make_weapons.py), written as <name>_grid.png. Labels are weapon-frame coordinates."""
import json, os, sys
from PIL import Image, ImageDraw
folder = sys.argv[1]
views = json.load(open(os.path.join(folder, "views.json")))
only = sys.argv[3:] 
for name, v in views.items():
    if only and not any(o in name for o in only):
        continue
    p = os.path.join(folder, name)
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert("RGB")
    W, H = im.size
    hm = v["height"]; wm = hm * W / H
    step = float(sys.argv[2]) if len(sys.argv) > 2 and float(sys.argv[2]) > 0 else (0.1 if hm > 0.6 else 0.05 if hm > 0.3 else 0.02 if hm > 0.12 else 0.01)
    r, u, c = v["right"], v["up"], v["center"]
    ar = max(range(3), key=lambda i: abs(r[i])); au = max(range(3), key=lambda i: abs(u[i]))
    d = ImageDraw.Draw(im)
    # vertical lines: constant coordinate along the right axis
    c_r = sum(c[i] * r[i] for i in range(3)); c_u = sum(c[i] * u[i] for i in range(3))
    import math
    k = math.ceil((c_r - wm / 2) / step)
    while k * step <= c_r + wm / 2:
        x = (k * step - c_r) / wm * W + W / 2
        d.line([(x, 0), (x, H)], fill=(255, 0, 255) if k == 0 else (0, 160, 255), width=1)
        d.text((x + 2, 2), "%s%+.2f" % ("xyz"[ar], k * step * (1 if r[ar] > 0 else -1)), fill=(0, 0, 160))
        k += 1
    k = math.ceil((c_u - hm / 2) / step)
    while k * step <= c_u + hm / 2:
        y = H / 2 - (k * step - c_u) / hm * H
        d.line([(0, y), (W, y)], fill=(255, 0, 255) if k == 0 else (0, 160, 255), width=1)
        d.text((2, y + 2), "%s%+.2f" % ("xyz"[au], k * step * (1 if u[au] > 0 else -1)), fill=(0, 0, 160))
        k += 1
    im.save(os.path.join(folder, name.replace(".png", "_grid.png")))
