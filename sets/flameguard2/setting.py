"""python flameguard2/setting.py: puts the Flameguard's entry into fine/settings.json (read and written in one go: others write in it too)"""
import json, os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fine", "settings.json"); J = json.load(open(f, encoding="utf8"))
new = {"all": {"inlay": [.66, .42, .19], "inlay_light": 0, "lift": 1.35, "old_metal": .50, "dents": 2.0, "gloss": -.05, "wear": 1.15, "stitch": .6, "tool": "knot", "tool_size": .1}, "chest": {"cutout": ["torn", .055, .045]}, "helm": {"old_metal": 1.0, "dents": 2.6}, "feet": {"old_metal": .9, "dents": 2.4}, "legs": {"old_metal": .8}, "hands": {"border_from": .0195}}
if J.get("flameguard2") != new: J["flameguard2"] = new; open(f + ".fg.tmp", "w", newline="\n").write(json.dumps(J, indent=1)); os.replace(f + ".fg.tmp", f); print("SETTINGS flameguard2")
