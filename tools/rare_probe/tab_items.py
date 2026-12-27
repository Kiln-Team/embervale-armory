# Tabulates the rarity-related fields of every dumped item record. Usage: python tab_items.py <items dir> <out tsv>
import json, os, re, sys
d, out = sys.argv[1], sys.argv[2]
rows = []
keys = None
for f in sorted(os.listdir(d)):
    lines = open(os.path.join(d, f), encoding="utf-8", errors="replace").read().split("\n", 1)
    try:
        j = json.loads(re.sub(r"MappedVariantValue: [0-9a-fA-F]+", "0", lines[1]))
    except Exception as e:
        rows.append([f, "PARSE_ERR " + str(e)[:60]]); continue
    if keys is None:
        keys = list(j.keys())
        open(out + ".keys.txt", "w").write("\n".join(keys))
    def g(k): return json.dumps(j.get(k), separators=(",", ":"))
    rows.append([f[:-4], lines[0], g("debugName"), g("rarity"), g("generateRarity"), g("disableRarityGeneration"),
                 g("itemLevelRange"), g("flags"), g("tags"), g("perkReferences"), g("randomLootStackRange"), g("isLootable") ])
open(out, "w", encoding="utf-8").write("\n".join("\t".join(r) for r in rows))
print(len(rows))
