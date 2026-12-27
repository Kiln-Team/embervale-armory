import os, sys
from PIL import Image
g = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "flameguard2_f", "work", sys.argv[1] + "_look_0_"); I = [Image.open(g + k + ".png").convert("RGB") for k in ("front", "tq", "near", "back")]; n = 800; s = Image.new("RGB", (2 * n, 2 * n)); print([i.size for i in I])
for i, m in enumerate(I): m.thumbnail((n, n)); s.paste(m, (i % 2 * n, i // 2 * n))
s.save(g[:-7] + "_look.png")
