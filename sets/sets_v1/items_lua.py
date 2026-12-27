"""Prints the readback mod's items.lua: each weapon's key, item GUID and the GUID of the game item it copies."""
import re

import armour
import gen_pack as g

lua = open("sets_v1_content.lua", encoding="utf-8").read()
locals_ = {}
for line in re.findall(r'^local [A-Z_, ]+ = "[^\n]*', lua, re.M):
    left, right = line[6:].split(" = ", 1)
    locals_.update(zip((n.strip() for n in left.split(",")), re.findall(r'"([0-9a-f-]{36})"', right)))
rows, K = armour.kindled(*g.kindled_sources())
print("return { " + ", ".join('{ key = "%s", item = "%s", clone = "%s" }' % (
    w["key"], g.GUIDS[w["key"]]["item"], w["clone"].strip('"') if w["clone"].startswith('"') else locals_[w["clone"]])
    for w in g.WEAPONS) + ", " + ", ".join('{ key = "%s_%s", item = "%s", clone = "%s" }' % (
        s, k, armour.G[s][k]["item"], c.strip('"') if c.startswith('"') else locals_[c])
    for s, S in armour.SETS.items() for k, c in [(p[0], p[3]) for p in S["pieces"]] + [("cloak", '"%s"' % armour.RING)]) + "".join(
    ', { key = "%s_kindled", item = "%s", clone = "%s" }' % (r[1], K[r[1]]["item"], r[2]) for r in rows) + " }")
