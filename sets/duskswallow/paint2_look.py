"""Silk and Steel's sets for a judgement: python paint2_look.py <out> <Set> ... : a Studio game job. Both bodies: the art review's views (tq near back far) with cloak, no weapon, 480x720; the man at night (tq back); the weapon in the hand near by. Sheets <Set>.jpg"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys, time
O = sys.argv[1]; S = sys.argv[2:]; sys.argv = ["x", O]; sys.path.insert(0, (gear_paths.ROOT + "/dresser")); os.makedirs(O, exist_ok=True)
import studio_run as r
from PIL import Image
V = dict(tq=(35, 3.7, 1.5), near=(12, 1.6, 1.95), back=("back", 3.7, 1.5), far=(160, 4.5, 1.2, 12))
def shot(n, v, *cam):
    r.cam(*cam); time.sleep(.3); f = r.film("p2_%s_%s" % (n, v))[0]; w = f.height * 2 // 3; c = (f.width - w) // 2; g = f.crop((c, 0, c + w, f.height)); g.save("%s/%s_%s.jpg" % (O, n, v), quality=94); return g
def sheet(name, rows): m = Image.new("RGB", (480 * max(map(len, rows)), 720 * len(rows))); [m.paste(p, (480 * i, 720 * j)) for j, q in enumerate(rows) for i, p in enumerate(q)]; m.save("%s/%s.jpg" % (O, name), quality=92)
for s in S:
    rows = []
    for b in ("male", "female"):
        r.con("/body %s classic" % b); time.sleep(3); r.st("stage", *r.SPOT); r.st("dress", "Shield=none", bad=False); r.dress(s); time.sleep(3); rows.append([shot(s + "_" + b, v, *c) for v, c in V.items()])
    r.con("/body male classic"); time.sleep(3); r.st("stage", *r.SPOT); r.st("light", "0"); time.sleep(3); n_ = [shot(s + "_night", v, *V[v]) for v in ("tq", "back")]; r.st("light", "12"); time.sleep(2)
    w = r.LINES[s][4] if len(r.LINES[s]) > 4 else None
    if w: r.hand("Weapon_Set_" + w); n_ += [shot(s + "_weapon", "tq", *V["tq"]), shot(s + "_weapon", "hand", -30, 1.9, 1.3)]
    rows.append(n_); sheet(s, rows); print("ok", s, flush=True)
r.con("/body back")
