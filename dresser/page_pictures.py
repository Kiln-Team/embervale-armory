"""python page_pictures.py <folder with fast.py's b_pf_*.png and b_pb_*.png>: the page's row of sets and row of cloaks for each zone -> $GEAR_WORK/page-pictures"""
import os, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(os.environ.get("GEAR_WORK", os.path.join(H, "..", "work")), "page-pictures"); os.makedirs(O, exist_ok=True); D = sys.argv[1]; w, h = 565, 790
L = [a.split()[:2] for a in open(os.path.join(H, "portraits.txt")) if a.strip()]
for z in "1234567":
    K = [p for q, p in L if q == z]
    for k, t in (("sets", "pf"), ("cloaks", "pb")):
        s = Image.new("RGB", (len(K) * w, h))
        for i, p in enumerate(K): s.paste(Image.open(os.path.join(D, "b_%s_%s.png" % (t, p))).convert("RGB").crop((960 - w // 2, 140, 960 - w // 2 + w, 140 + h)), (i * w, 0))
        s.save(os.path.join(O, "%s_%s.jpg" % ("endgame" if z == "7" else "zone" + z, k)), quality=92)
