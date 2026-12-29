"""A set in motion on both bodies, seen for a judgement: python mesh2_move.py <out> <Set> <weapon>: a Studio game job. Running (behind, in front), three cuts from behind and one from the front, crouching from three sides and sneaking from behind. -> <out>/<Set>_move_<body>.jpg"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys, time
O, S, WPN = sys.argv[1:4]; sys.argv = ["x", O]; sys.path.insert(0, (gear_paths.ROOT + "/dresser")); os.makedirs(O, exist_ok=True)
import studio_run as r
from PIL import Image
def cut(f): w = f.height * 3 // 4; c = (f.width - w) // 2; return f.crop((c, 0, c + w, f.height)).resize((480, 640), Image.LANCZOS)
for b in ("male", "female"):
    rows = []; get = lambda n, k, t: [cut(f) for f in r.film("m2_%s_%s" % (b, n), k, t)]
    r.con("/body %s classic" % b); time.sleep(3); r.st("stage", *r.SPOT); r.st("dress", "Shield=none", bad=False); r.dress(S); r.hand(WPN)
    for v in ("back", "front"): r.st("stage", *r.SPOT); r.st("follow", v, "--dist", 2.8, "--height", 1.0, "--turning"); r.st("input", "Sprint", 0, 1); rows.append(get("run_" + v, 5, 2.0)); r.st("input", "off")
    for v in (200, 40): r.st("stage", *r.SPOT); r.cam(v, 3.2, 1.6); r.st("input", "PrimaryAttack"); rows.append(get("cut%d" % v, 5, 2.4)); r.st("input", "off"); time.sleep(1.5)
    r.st("stage", *r.SPOT); r.st("input", "Sneak", 0, 0); time.sleep(1.5); q = []
    for v in (25, -80, 200): r.cam(v, 2.8, 1.2); time.sleep(.4); q += get("crouch%d" % v, 1, .3)
    r.st("input", "off"); time.sleep(.6); r.st("follow", "back", "--dist", 2.6, "--height", .9, "--turning"); r.st("input", "Sneak", 0, 1); q += get("sneak", 2, 1.4); r.st("input", "off"); rows.append(q)
    r.st("input", "Sneak", 0, 0); time.sleep(.3); r.st("input", "off"); m = Image.new("RGB", (480 * 5, 640 * len(rows))); [m.paste(p, (480 * i, 640 * j)) for j, x in enumerate(rows) for i, p in enumerate(x)]; m.save("%s/%s_move_%s.jpg" % (O, S, b), quality=90); print("ok", b, flush=True)
r.con("/body back")
