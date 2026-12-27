"""Compares what stage_check.sh read back from the patched data with gen_pack.py's table; decodes each item's icon from
its game texture blocks (BC7) into <out>/icons_from_data.png. python check_readback.py <log dir>"""
import io
import json
import os
import re
import struct
import sys

from PIL import Image, ImageChops, ImageStat

import armour
import balance
import gen_pack as g
import pairs

out = sys.argv[1]
lua = open("sets_v1_content.lua", encoding="utf-8").read()
perk = {k: v for k, v in re.findall(r'(\w+) = "([0-9a-f-]{36})"', lua[lua.index("local PERK"):lua.index("-- the game's records")])}
perk.update(g.PERKS); perk.update(balance.perks(perk))
names = {l.split("\t")[1]: l.split("\t")[0] for l in open("../../export_perks/perk_names.tsv", encoding="utf-8")}
sheet = Image.new("RGB", (264 * 5, 264 * 3), (40, 37, 34))
bad = 0


def need(ok, what):
    global bad
    if not ok:
        bad += 1
        print("   WRONG:", what)


for i, w in enumerate(g.WEAPONS):
    k, G = w["key"], g.GUIDS[w["key"]]
    r = {}
    for l in open(os.path.join(out, "items", k + ".txt"), encoding="utf-8"):
        a, _, b = l.rstrip("\n").partition("\t")
        r[a] = b
    print("%s: %s | %s" % (r.get("debugName"), r.get("name"), r.get("description")))
    need(r["debugName"] == w["debug"] and r["name"] == w["name"] and w["set"] in r["description"], "name or text")
    need(r["source"] == "Armourer" and r["rarity"] == balance.rarity(w.get("level")) and r["generateRarity"] == "false", "source or rarity")
    need(json.loads(r["level"]) == {"minLevel": w.get("level", 8), "maxLevel": w.get("level", 8)}, "level " + r["level"])
    need(json.loads(r["perks"]) == [perk[balance.perk(p, w.get("level"))] for p in w["perks"]], "perks")
    need(r["registry"] == "1" and r["knowledge"] == "true" and r["model"] == "there", "registry, knowledge or model")
    need(r["iconModel"] == w["model"]["model_guid"] == r.get("lookModel") and r["visualEntity"] == G["visual"], "model or look")
    d = json.loads(r["damage"])
    print("   damage x%.3g speed x%.3g %s block %s" % (d["dmgMod"], d["speedMod"], {a: round(v, 3) for a, v in d["distribution"].items() if v}, json.loads(r["block"])["quality"]))
    print("   perks", ", ".join(names[p] for p in json.loads(r["perks"])))
    print("   recipe", r.get("recipe"))
    need(r["recipes"] == "1" and "47a383d8-7133-46de-a6b0-b8013e9848b0" in r["recipe"] and "menu nil" not in r["recipe"]
         and "MISSING" not in r["recipe"] and r["recipe"].count(" x") == len(w["inputs"]) + 1, "recipe")
    icon, clone = json.loads(r["icon"]), json.loads(r["cloneIcon"])
    need(icon["data"]["hash"] != clone["data"]["hash"], "the icon is still the source item's")
    need(icon["format"].startswith("BC7") and icon["levelCount"] == 9 and icon["size"] == {"x": 256, "y": 256}, "icon record")
    raw = open(os.path.join(out, "icons", k + ".bin"), "rb").read()
    need(len(raw) == 87408, "icon bytes %d" % len(raw))
    dds = (b"DDS " + struct.pack("<7I44x", 124, 0x1007, 256, 256, 65536, 0, 1) + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0)
           + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + struct.pack("<5I", 98, 3, 0, 1, 0) + raw[:65536])
    im = Image.open(io.BytesIO(dds)).convert("RGBA")
    want = Image.open(os.path.join("icons", k, "albedo_mip00.png")).convert("RGBA")
    black = Image.new("RGBA", (256, 256), (0, 0, 0, 255))
    diff = ImageStat.Stat(ImageChops.difference(Image.alpha_composite(black, im), Image.alpha_composite(black, want)).convert("RGB")).mean
    print("   icon: own picture in the data, mean difference to the render %.2f of 255" % max(diff))
    need(max(diff) < 3, "the icon differs from the render")
    sheet.paste(im, (264 * (i % 5) + 4, 264 * (i // 5) + 4), im)
for s, S, k, G in [(s, S, k, armour.G[s][k]) for s, S in armour.SETS.items() for k in armour.G[s]]:
    table, shapes = {p[0]: p for p in S["pieces"]}, armour.shapes(s)
    r = dict(l.rstrip("\n").split("\t", 1) for l in open(os.path.join(out, "items", "%s_%s.txt" % (s, k)), encoding="utf-8") if "\t" in l)
    print("%s: %s | %s | %s" % (r.get("debugName"), r.get("name"), r.get("recipe"), r.get("description")))
    need(r.get("debugName", "").startswith("Armor_Set_") and (S["name"] + " set") in r["description"], "name or text")
    need(r["source"] == "Armourer" and r["rarity"] == balance.rarity(S.get("level")) and r["generateRarity"] == "false", "source or rarity")
    need(json.loads(r["level"]) == {"minLevel": S.get("level", 8), "maxLevel": S.get("level", 8)}, "level " + r["level"])
    need(r["registry"] == "1" and r["knowledge"] == "true", "registry or knowledge")
    need(r["visualModel"] == r["iconModel"] == G.get("model", S.get("legs")) and "materials" in r, "the look")
    need(r["recipes"] == "1" and "47a383d8-7133-46de-a6b0-b8013e9848b0" in r["recipe"] and "menu nil" not in r["recipe"] and "MISSING" not in r["recipe"], "recipe")
    if k in table:
        need(json.loads(r["perks"]) == [perk[balance.perk(p, S.get("level"))] for p in table[k][5]], "perks")
    if "material" in G:
        mats = r["materials"].split(" ")
        need(mats[0] == G["material"], "the material " + r["materials"])
        need(k not in armour.SECOND or mats[1] == armour.SECOND[k], "the second material")
    if k == "cloak":
        c = json.loads(r["collider"])
        print("   collider", r["collider"])
        need(c["ignoreClothCollider"] is False and c["hasSkinning"] is True and not c["spheres"] and r["clothMeshes"] == "1", "cloth or collider flags")
        need([(x["skinningData"]["jointIndices"][0], round(x["radius0"], 3), round(x["center0"]["y"], 3)) for x in c["capsules"]]
             == [(x["joint"], x["ra"], x["a"][1]) for x in shapes], "the cloak's shapes")
        need([x["capsuleIndices"] for x in c["instances"]] == [list(range(len(shapes)))], "the shapes' instance")
rows, K = armour.kindled(*g.kindled_sources())
for kind, key, item, desc, debug, name, text in rows:
    r, plain = [dict(l.rstrip("\n").split("\t", 1) for l in open(os.path.join(out, "items", n + ".txt"), encoding="utf-8") if "\t" in l) if os.path.exists(os.path.join(out, "items", n + ".txt")) else {}
                for n in (key + "_kindled", key)]
    if not (r.get("debugName") == debug + "_Kindled" and r.get("name") == "Kindled " + name and r.get("description") == balance.KINDLED_TEXT + text and r.get("rarity") == "Epic"):
        print("KINDLED", key, {f: r.get(f) for f in ("debugName", "name", "description", "rarity", "item")})
        need(False, "name, text or rarity")
    need(r.get("registry") == "1" and r.get("knowledge") == "true" and r.get("model") == "there", key + ": registry, knowledge or model")
    need(r.get("recipes") == "1" and (debug + " x1") in r["recipe"] and "KeepersEmber x2" in r["recipe"] and "MISSING" not in r["recipe"] and "menu nil" not in r["recipe"], key + ": recipe")
    if plain:
        need(all(r.get(f) == plain.get(f) for f in ("perks", "damage", "visualModel", "visualEntity", "hideMask", "level")), key + ": differs from the plain piece")
print("KINDLED: %d pieces read back" % len(rows))
sheet.save(os.path.join(out, "icons_from_data.png"))
bad += pairs.check(out)
print("READBACK: %d weapons, %d pairs and thrown items, %d armour pieces, %d wrong" % (len(g.WEAPONS), len(pairs.KEYS), sum(map(len, armour.G.values())), bad))
sys.exit(1 if bad else 0)
