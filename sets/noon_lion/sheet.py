import sys
from PIL import Image
p = sys.argv[1]
rows = [["front_day", "tq_day", "side_day", "back_day"], ["low_day", "front_dark", "tq_dark", "low_dark"]]
s = Image.new("RGB", (2000, 1000))
for r, row in enumerate(rows):
    for c, n in enumerate(row):
        s.paste(Image.open("work/%s_%s.png" % (p, n)).convert("RGB").resize((500, 500)), (c * 500, r * 500))
s.save(p + "_sheet.png")
