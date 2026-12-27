"""python sheet.py <out.png> <picture stem> [stem ...]: one row a stem (<stem>_0_front.png, _tq, _near, _back as fine/look.py writes them); before above after"""
import sys
from PIL import Image
K = sys.argv[2:]; n = 500; S = Image.new("RGB", (4 * n, n * len(K)))
for i, k in enumerate(K):
    for j, v in enumerate(("front", "tq", "near", "back")): S.paste(Image.open("%s_0_%s.png" % (k, v)).convert("RGB").resize((n, n), Image.LANCZOS), (j * n, i * n))
S.save(sys.argv[1])
