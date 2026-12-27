"""python limbs_n/setting6.py: the finishing pass's settings for trousers and boots of the six sets' <set>_n; other keys stay"""
import json, os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fine", "settings.json"); t = open(f, encoding="utf8", newline="").read(); J = json.loads(t)
for s in ("aurora", "moonjelly", "amberback", "dunesting", "emberforged", "viper"):
    b = {k: v for k, v in J[s]["all"].items() if not k.startswith("brocade") and k != "hem"}; k = J.setdefault(s + "_n", {})
    for q in ("legs", "feet"): k[q] = dict(b, stitch=0, folds=.35, thread=.0026 if q == "legs" else .0030)
n = json.dumps(J, indent=1); open(f + ".ln", "w", encoding="utf8", newline="").write(n + t[len(t.rstrip()):]); os.replace(f + ".ln", f); print("SET")
