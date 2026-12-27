"""motion.py <out folder>: cloaks and robes at rest, 0.5 s into a 1.6 s glide, and just after it; one row a set (motion.jpg)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import os, sys, time
D = (gear_paths.ROOT + "/dresser"); sys.path.insert(0, D)
out = sys.argv[1]; sys.argv = ["fast.py", out, "none"]
src = open(os.path.join(D, "fast.py"), encoding="utf-8").read().split('con("/creative time noon")')[0]
exec(compile(src.replace("__file__", repr(os.path.join(D, "fast.py"))), "fast", "exec"))
from PIL import Image
sets = ["NoonLion", "Cantor", "Stargazer", "Glacierheart", "Tidesinger", "Springjaw"]; W = 330; sheet = Image.new("RGB", (4 * W, len(sets) * W))
lines = {l.split()[1]: l.split() for l in open(os.path.join(D, "portraits.txt"), encoding="utf-8") if l.strip()}
con("/creative time noon"); con("/hold none 3 4")
for r, s in enumerate(sets):
    z, p, l, c, w = lines[s]
    con("/pose at %s 335" % AT); con("/dress " + " ".join("Armor_Set_%s%s" % (p, x) for x in l.split(",")) + " Ring0=Armor_Set_%s%s" % (p, c)); con("/cam 90 6 3.4 1.0"); time.sleep(3.5)
    full("m_%s_0" % s)
    for i, wait in ((1, .5), (2, 1.1)):
        con("/pose at %s 335" % AT); time.sleep(1.6); con("/pose slide 0 4 40 40"); time.sleep(wait); full("m_%s_%d" % (s, i)); time.sleep(1)
    con("/pose at %s 335" % AT); time.sleep(1.2); con("/pose slide 0 4 40 40"); time.sleep(1.75); full("m_%s_3" % s); time.sleep(.8)
    for i in range(4):
        im = Image.open(os.path.join(out, "b_m_%s_%d.png" % (s, i))).convert("RGB"); h = int(im.height * .88); x = (im.width - h) // 2
        sheet.paste(im.crop((x, 0, x + h, h)).resize((W, W), Image.LANCZOS), (i * W, r * W))
    print(s, flush=True)
con("/pose at %s 335" % AT); sheet.save(os.path.join(out, "motion.jpg"), quality=90)
