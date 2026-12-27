"""fast.py <out folder> portraits <zone ...> | powers <set ...> | parts <feet,hands,neck> <Set ...>: every set from the front and the back, and every set power, by one program that stays open.
The game runs with gear-dresser; no keys. Writes b_pf_<Set>.png, b_pb_<Set>.png, b_po_<set>_1..3.png."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import glob, os, shutil, sys, time
sys.path.insert(0, gear_paths.KILN_TESTS); import kb
G = (gear_paths.GAME + "/kiln/state/devbridge-screens"); H = os.path.dirname(os.path.abspath(__file__)); out, what, names = sys.argv[1], sys.argv[2], sys.argv[3:]
AT = os.environ.get("AT", "3742.25 843.5 1421.25")


def con(text):
    r = kb.ask("console", {"text": text}); o = " ".join(map(str, r.get("output") or [])); low = o.lower()
    if "error" in low or "unknown" in low or r.get("error"): print("  ?", text, "->", o[:200], r.get("error"), flush=True)


def full(name):
    old = set(os.listdir(G)); kb.ask("screenshot", {"max_width": 1920}); new = [f for f in os.listdir(G) if f not in old]
    f = os.path.join(G, new[0]) if new else max(glob.glob(os.path.join(G, "*")), key=os.path.getmtime); shutil.copy(f, os.path.join(out, "b_%s.png" % name))


con("/creative time noon"); t0 = time.time()
if what == "portraits":
    for line in open(os.path.join(H, "portraits.txt"), encoding="utf-8"):
        z, p, l, c, w = line.split()
        if z not in names: continue
        con("/dress " + " ".join("Armor_Set_%s%s" % (p, x) for x in l.split(",")) + " Ring0=Armor_Set_%s%s" % (p, c)); con("/hold none 3 4" if w == "-" else "/hold Weapon_Set_%s 3 4" % w)
        con("/pose at %s 335" % AT); con("/cam 180 5 2.9 .95"); time.sleep(3.4); full("pf_" + p)
        con("/pose turn 165"); con("/cam 180 5 2.9 .95"); time.sleep(1.6); full("pb_" + p); print(p, "%.0f s" % (time.time() - t0), flush=True)
elif what == "parts":                                       # parts <feet,hands,neck> <Set as in portraits.txt ...>: close by, from two sides
    SHOT = {"feet": (("f", 215, 10, 1.3, .22), ("b", 40, 10, 1.3, .22)), "hands": (("f", 250, 5, 1.3, .85), ("b", 60, 5, 1.3, .85)), "neck": (("f", 215, 8, 1.3, 1.55), ("b", 25, 12, 1.3, 1.55))}
    con("/pose at %s 335" % AT); con("/hold none 3 4"); want = {x.lower() for x in names[1:]}
    for line in open(os.path.join(H, "portraits.txt"), encoding="utf-8"):
        z, s, l, c, w = line.split()
        if want and s.lower() not in want: continue
        con("/dress " + " ".join("Armor_Set_%s%s" % (s, x) for x in l.split(",")) + " Ring0=Armor_Set_%s%s" % (s, c)); time.sleep(3)
        for part in names[0].split(","):
            for side, yaw, pitch, dist, height in SHOT[part]: con("/cam %s %s %s %s" % (yaw, pitch, dist, height)); time.sleep(.8); full("%s_%s_%s" % (part, s, side))
        print(s, "%.0f s" % (time.time() - t0), flush=True)
elif what == "weapons":                                     # item names without Weapon_Set_
    con("/pose at %s 335" % AT)
    for w in names:
        con("/hold Weapon_Set_%s 3 4" % w); con("/cam 215 6 2.0 1.2"); time.sleep(2.4); full("w_" + w); print(w, "%.0f s" % (time.time() - t0), flush=True)
else:
    con("/cam 180 12 5.5 1.0")
    for k in names:
        for i, at in enumerate(map(float, os.environ.get("TIMES", ".1 .45 1").split())):            # a picture takes two seconds: the effect starts anew for each
            con("/gearfx power " + k); time.sleep(at); full("po%s_%s_%d" % (os.environ.get("TAG", ""), k, i + 1)); time.sleep(.6)
        print(k, "%.1f s" % (time.time() - t0), flush=True)
