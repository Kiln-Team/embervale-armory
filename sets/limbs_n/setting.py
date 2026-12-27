"""python limbs_n/setting.py: the finishing pass's settings for the trousers and boots of <set>_n; fine/settings.json is read again just before it is written, other keys stay"""
import json, os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fine", "settings.json"); t = open(f, encoding="utf8", newline="").read(); J = json.loads(t); G = dict(stitch=0, folds=.35)
S = {"dunewalker": (dict(G, thread=.0028, tool="plume", tool_size=.12, inlay=[.2, .52, .5]), dict(G, thread=.0036, tool="plume", tool_size=.10, inlay=[.2, .52, .5], etch="chevron", etch_size=.09, etch_tone=.45)),
     "sunlily": (dict(G, thread=.0025, folds=.4, inlay=[.98, .8, .4], tool="fern"), dict(G, thread=.0034, inlay=[.98, .8, .4], tool="fern", tool_size=.10)),
     "lapis": (dict(G, thread=.0025, inlay=[.96, .78, .38], tool="star"), dict(G, thread=.0032, inlay=[.96, .78, .38], tool="star", tool_size=.11)),
     "glasswing": (dict(G, thread=.0027, inlay=[.9, .78, .36], tool="plume", tool_size=.11, etch="fern", etch_size=.10, etch_tone=.4), dict(G, thread=.0036, inlay=[.9, .78, .36], tool="plume", tool_size=.10, etch="fern", etch_size=.10, etch_tone=.4))}
for s, (l, b) in S.items(): k = J.setdefault(s + "_n", {}); print(s, "had", list(k)); k["legs"], k["feet"] = l, b
n = json.dumps(J, indent=1); open(f + ".ln", "w", encoding="utf8", newline="").write(n + t[len(t.rstrip()):]); os.replace(f + ".ln", f); print("SET")
