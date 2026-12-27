"""python legs_l/settings_add.py: writes the trousers' own entries (<set>_l) into fine/settings.json; everything else there stays as it is read in the same moment"""
import json, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fine", "settings.json")
S = {"harvest_l": dict(stitch=0, thread=.0040, folds=.35, tool=None), "copperwarden_l": dict(stitch=0, thread=.0040, folds=.35, tool=None),
     "noon_lion_l": dict(stitch=0, thread=.0040, folds=.25, inlay=[.95, .7, .28], inlay_light=.05, etch="scroll", etch_size=.11, etch_tone=.45, etch_gold=.75, lift=1.15),
     "greenwood_l": dict(folds=.35, tool=None, dirt=.8), "wolfskin_l": dict(folds=.35, tool=None, fur_tone=1.0), "steppewarden_l": dict(stitch=0, thread=.0046, folds=.35, tool="sun", tool_size=.12), "oasis_l": dict(stitch=0, thread=.0036, folds=.35), "snowdrift_l": dict(stitch=0, thread=None, folds=.2, tool="snow"), "lilypad_l": dict(stitch=0, thread=.0032, folds=.35, dirt=.7),
     "sporecap_l": dict(stitch=0, thread=.0040, folds=.35, dirt=.8)}
t = open(F, encoding="utf-8", newline="").read(); j = json.loads(t); j.update({k: {"all": v} for k, v in S.items()}); n = json.dumps(j, indent=1)
if n != t.strip(): open(F, "w", encoding="utf-8", newline="").write(n + t[len(t.rstrip()):]); print("SETTINGS written")
