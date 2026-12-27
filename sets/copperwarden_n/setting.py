"""python copperwarden_n/setting.py: this hat's own settings for fine/paint.py, the file read again just before it is written"""
import json, os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fine", "settings.json"); mine = {"hat": dict(engrave=0, stitch=0, thread=0, folds=0, tool=None, old_metal=.9, even=0, dents=.5, scratches=.6, wear=.8, dirt=.5, lift=1.25)}
J = json.load(open(f, encoding="utf8"))
if J.get("copperwarden_n") != mine: J["copperwarden_n"] = mine; t = json.dumps(J, indent=1); open(f + ".cw", "w", encoding="utf8").write(t); os.replace(f + ".cw", f); print("SET")
