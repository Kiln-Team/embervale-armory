"""python into_pack.py <folder with sets_v1's scripts> [-n]: the lines that bring the Lady of the Unlit Hour into the pack, each after the lines of its kind that are there (other sets' too). -n only says what is missing.
Running it twice changes nothing. The lines do nothing below GEAR_VERSION 0.26.0; the GUIDs it adds to kindled.json, menu_guids.json and bonus_guids.json are pack_guids.json's fixed ones."""
import json, os, re, sys
ME = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; DRY = "-n" in sys.argv; K = "unlithour"
LOAD = "import sys as _s; _s.path.insert(0, os.path.join(HERE, \"..\")); from unlithour import pack as unlithour      # the Lady of the Unlit Hour, from 0.26.0 on (../unlithour/pack.py)\n"
OTHER = re.compile(r"(if \w+\.ON: |import sys as _s; )")                      # another set's lines at the same place stay in front of ours
LINES = [                                                                     # file, the line it follows (its beginning), what is added
    ("armour.py", "HERE = os.path", LOAD),
    ("armour.py", "SETS.update(zone4.sets(WORK))", "if unlithour.ON: SETS.update(unlithour.sets(balance, endgame.COVER, endgame.MEDIUM))\n"),
    ("armour.py", 'BARE = ("regent"', "if unlithour.ON: BARE += (unlithour.KEY,)\n"),
    ("armour.py", "FINE = [s for s in", "if unlithour.ON: SOFT.append(unlithour.KEY); FINE.append(unlithour.KEY)      # its one version is the finished one, with a gown of cloth\n"),
    ("gen_pack.py", "HERE = os.path", LOAD),
    ("gen_pack.py", "WEAPONS += zone3.weapons", "if unlithour.ON: WEAPONS += unlithour.weapons(skinned, STAFF, STAFF_LOOK)\n"),
    ("gen_pack.py", 'for w in WEAPONS: w["clone"]', "if unlithour.ON: GUIDS.update(unlithour.GUIDS)\n"),
    ("menu.py", "HERE = os.path", LOAD),
    ("menu.py", "ORDER = [", "if unlithour.ON: ORDER.insert(ORDER.index(\"caster\") + 1, unlithour.KEY)\n"),
    ("bonus.py", "HERE = os.path", LOAD),
    ("bonus.py", "ROLE_OF = {", "if unlithour.ON: ROLE_OF[unlithour.KEY], ROLE[unlithour.KEY], balance.RING_OF[unlithour.KEY] = unlithour.KEY, unlithour.ROLE, unlithour.RING\n"),
]
INSIDE = [                                                                    # file, text once in it, what it becomes
    ("gen_pack.py", 'PERKS = {"ice"', 'if unlithour.ON: MATS = balance.merge(MATS, unlithour.MATS)\nPERKS = {"ice"'),
    ("gen_pack.py", 'def icon_dir(key):\n', 'def icon_dir(key):\n    if key in unlithour.GUIDS: return "../unlithour/icons/set_" + key\n'),
    ("armour.py", 'def icon_dir(k):\n', 'def icon_dir(k):\n    if k.startswith(unlithour.KEY + "_"): return "../unlithour/icons/" + k\n'),
    ("bonus.py", "\n\ndef power(key, level):", "\nif unlithour.ON: POWER[unlithour.KEY], LOOK[unlithour.KEY] = unlithour.POWER, unlithour.LOOK\n\n\ndef power(key, level):"),
]
END = [("armour.py", "unlithour.into_armour(globals())                    # the Lady of the Unlit Hour's second chest, for the female body\n")]                 # last lines
new = {}; missing = 0
def text(f): return new[f] if f in new else new.setdefault(f, open(os.path.join(D, f), encoding="utf-8").read())
for f, start, add in LINES:
    t = text(f)
    if add in t: continue
    L = t.splitlines(True); at = [i for i, l in enumerate(L) if l.startswith(start)]; assert len(at) == 1, (f, start, len(at)); i = at[0]
    while start.endswith("{") and L[i].count("{") != L[i].count("}") and "}" not in L[i][-3:]: i += 1      # a table over some lines
    while OTHER.match(L[i + 1]): i += 1
    L.insert(i + 1, add); new[f] = "".join(L); missing += 1
for f, old, now in INSIDE:
    t = text(f); mine = now.replace(old, "").strip("\n") if old in now else now
    if mine in t: continue
    assert t.count(old) == 1, (f, old, t.count(old)); new[f] = t.replace(old, now); missing += 1
for f, add in END:
    t = text(f)
    if add not in t: new[f] = t.rstrip("\n") + "\n\n\n" + add; missing += 1
P = json.load(open(os.path.join(ME, "pack_guids.json"), encoding="utf-8")); tables = []
for f, part in (("kindled.json", "kindled"), ("menu_guids.json", "menu"), ("bonus_guids.json", "bonus")):
    J = json.load(open(os.path.join(D, f), encoding="utf-8")); more = {k: v for k, v in P[part].items() if J.get(k) != v}; assert not any(k in J for k in more), (f, "holds other GUIDs", list(more))
    if more: missing += len(more); tables.append((f, dict(J, **more)))
print("%d lines and GUIDs %s" % (missing, "missing" if DRY else "added"))
if not DRY:
    for f, t in new.items(): open(os.path.join(D, f), "w", encoding="utf-8", newline="\n").write(t)
    for f, J in tables: json.dump(J, open(os.path.join(D, f), "w", encoding="utf-8", newline="\n"), indent=1)
