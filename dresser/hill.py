"""hill.py <out folder> spots | sets <Set ...>: the armour on a mountain top, screen parts hidden; five views a set -> hill_<Set>.jpg"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import os, sys, time
D = (gear_paths.ROOT + "/dresser"); sys.path.insert(0, D)
MINE = sys.argv[1], sys.argv[2], sys.argv[3:]; sys.argv = ["fast.py", sys.argv[1], "none"]
exec(compile(open(os.path.join(D, "fast.py"), encoding="utf-8").read().split('con("/creative time noon")')[0].replace("__file__", repr(os.path.join(D, "fast.py"))), "fast", "exec"))
out, what, names = MINE
from PIL import Image
lines = {l.split()[1]: l.split() for l in open(os.path.join(D, "portraits.txt"), encoding="utf-8") if l.strip()}
YAW = float(os.environ.get("YAW", "0"))
def wear(s):
    z, p, l, c, w = lines[s]; con(("/dress " + " ".join("Armor_Set_%s%s" % (p, x) for x in l.split(",")) + " Ring0=Armor_Set_%s%s" % (p, c)).replace("Armor_Set_Flameguard", "Armor_Flameguard_")); con("/hold none 3 4")
# name, camera's yaw from the character's front, pitch, distance, height
V = (("front", 35, 6, 3.1, .95), ("side", 270, 6, 3.1, .95), ("back", 215, 6, 3.1, .95), ("neck", 30, 4, 1.35, 1.55), ("nape", 205, 10, 1.35, 1.55))
con("/hudoff on"); con("/creative time noon")
if what == "spots":
    for i, a in enumerate(names):
        con("/pose at %s %s" % (a.replace(",", " "), YAW)); time.sleep(14); wear("NoonLion"); time.sleep(3)
        for j, y in enumerate((0, 90, 180, 270)): con("/cam %d 6 3.4 1.0" % y); time.sleep(1.2); full("spot%d_%d" % (i, j))
else:
    for s in names:
        wear(s); time.sleep(3.3); T = []
        for n, y, p, d, h in V:
            con("/cam %d %s %s %s" % ((y + YAW + 180) % 360, p, d, h)); time.sleep(1.1); full("h_%s_%s" % (s, n)); im = Image.open(os.path.join(out, "b_h_%s_%s.png" % (s, n))).convert("RGB"); w = int(im.height * .72); T.append(im.crop(((im.width - w) // 2, 0, (im.width + w) // 2, im.height)))
        sh = Image.new("RGB", (sum(t.width for t in T), T[0].height)); x = 0
        for t in T: sh.paste(t, (x, 0)); x += t.width
        sh.save(os.path.join(out, "hill_%s.jpg" % s), quality=92); print(s, flush=True)
