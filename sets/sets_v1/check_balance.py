"""check_balance.py   Reads sets_v1_content.lua and the tables back against the game's exports (export_rare/items_all.tsv, export_perks/perk_names.tsv,
the item records of export_2026-12-22 and export_2026-12-23_armor). Writes nothing; ends with 1 when something is wrong.

  python gen_pack.py; python check_balance.py

- every recipe's materials exist in the game and none belongs to a later zone than the item (a name's T1 to T7 against the item's level)
- every enhancement exists, and a tiered one has the step of the item's level
- every game item that is copied exists; bows, staffs, wands, cloaks and the endgame's armour are of the item's tier
- no GUID, debug name or item name is used twice
- a table of the armour shares and the bars of each set beside the game's own sets of the same tier
"""
import csv, json, os, re, sys

import armour, balance, gen_pack

HERE = os.path.dirname(os.path.abspath(__file__)); GEAR = os.path.join(HERE, "..", "..")
GUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
SLOTS = ("Helmet", "Chest", "Arms", "Legs", "Boots")
lua = open(os.path.join(HERE, "sets_v1_content.lua"), encoding="utf-8").read()
ITEM = {l.split("\t")[0]: l.split("\t")[1] for l in open(os.path.join(GEAR, "export_rare", "items_all.tsv"), encoding="utf-8")}
BY = {n: g for g, n in ITEM.items()}
PERK = {l.rstrip("\n").split("\t")[1]: l.split("\t")[0] for l in open(os.path.join(GEAR, "export_perks", "perk_names.tsv"), encoding="utf-8")}
bad = []


def need(ok, what):
    if not ok: bad.append(what); print("   WRONG:", what)


def record(guid):
    """the armour shares of a game item, from its exported record"""
    if guid not in record.of:
        for d in ("export_2026-12-22", "export_2026-12-23_armor"):
            p = os.path.join(GEAR, d, "items", ITEM[guid] + ".txt")
            if os.path.exists(p):
                m = re.search(r'"armorSetup":\{"distribution":(\{[^}]*\})', open(p, encoding="utf-8").read()); s = json.loads(m[1]); record.of[guid] = (s["physical"], s["magical"]); break
        else: record.of[guid] = None
    return record.of[guid]


record.of = {}


def table(name):
    """MAT or PERK as the script has it when it is done: the first table, then our own names"""
    a = lua.index("local %s = {" % name)
    pairs = re.findall(r'\b(\w+) = "(%s)"' % GUID, lua[a:lua.index("\n}", a)]) + re.findall(r'^%s\.(\w+) = "(%s)"' % (name, GUID), lua, re.M)
    out = {}
    for k, g in pairs: need(out.setdefault(k, g) == g, "%s.%s has two GUIDs" % (name, k))
    return out


mats, perks = table("MAT"), table("PERK")
for k, g in perks.items(): need(g in PERK, "no such enhancement in the game: " + k)
for k, g in mats.items(): need(g in ITEM, "no such material in the game: " + k)
local = dict(re.findall(r'\b([A-Z][A-Z0-9_]+) = "(%s)"' % GUID, lua))
for names, values in re.findall(r'^local ([A-Z][A-Z0-9_, ]+) = ("%s"(?:, "%s")*)' % (GUID, GUID), lua, re.M):
    local.update(zip(names.split(", "), re.findall(GUID, values)))


def tier_of(name):
    m = re.search(r"_T(\d)(?:_|$)", name); return int(m[1]) if m else None


# ---- items and their recipes, as the script's rows have them ----
end = lua.index("the sets' Kindled pieces")                # they copy the rows before
rows, starts = [], [m.start() for m in re.finditer(r'\bdebug = "', lua[:end])] + [end]
for a, b in zip(starts, starts[1:]):
    s = lua[a:b]; get = lambda r, d=None: (re.search(r, s) or [0, d])[1]
    if not re.search(r"\binputs = \{", s): continue
    rows.append(dict(debug=get(r'debug = "([^"]+)"'), name=get(r'\bname = "([^"]+)"'), level=int(get(r"\blevel = (\d+)", 8)), clone=get(r'\bclone = "?([\w-]+)"?'), rarity=get(r'\brarity = "(\w+)"'),
                     perks=re.findall(r"PERK\.(\w+)", get(r"\bperks = \{([^}]*)\}", "")), inputs=re.findall(r'\{ ([\w.]+|"%s"), (\d+) \}' % GUID, get(r"\binputs = \{(.*)", ""))))
for m in re.finditer(r'add_throwable\(\w+, "\w+", "(\w+)", "([^"]+)",\s*"[^"]*",\s*[^\n]*?, 5, \{(.*)', lua):
    rows.append(dict(debug=m[1], name=m[2], level=47 if "BackAway" in m[1] else 8, clone=None, rarity=None, perks=[], inputs=re.findall(r'\{ ([\w.]+|"%s"), (\d+) \}' % GUID, m[3])))
step = {k: (b, s[balance.tier(l) - 1]) for b, s in balance.STEPS.items() for l in balance.LEVELS for k in [balance.perk(b, l)]}
for r in rows:
    t = balance.tier(r["level"]); need(r["inputs"], r["name"] + ": no recipe")
    for k, n in r["inputs"]:
        if k in ("G.ember.item", "SHROUD_CORE"): continue
        g = mats.get(k[4:]) if k.startswith("MAT.") else k.strip('"')
        if g not in ITEM: need(False, "%s: no such material %s" % (r["name"], k)); continue
        z = tier_of(ITEM[g]); need(z is not None, "%s: %s has no tier in its name" % (r["name"], ITEM[g]))
        need(z is None or z <= t, "%s (level %d) needs %s of a later zone" % (r["name"], r["level"], ITEM[g]))
    need(len(set(r["perks"])) in (0, 5), r["name"] + ": not five enhancements")
    for p in r["perks"]:
        need(p in perks, "%s: no enhancement %s" % (r["name"], p))
        if p in step: b, n = step[p]; need(PERK[perks[p]] == balance.STEPS[b][t - 1], "%s: %s is not the step of level %d" % (r["name"], n, r["level"]))
    if r["clone"]:
        g = local.get(r["clone"], r["clone"]); need(g in ITEM, "%s copies %s, which is not in the game" % (r["name"], r["clone"]))
        n = ITEM.get(g, ""); z = tier_of(n)
        if re.search("_2H_(Bow|Staff)|^Ring_", n): need(z == t, "%s (level %d) copies %s" % (r["name"], r["level"], n))
        if "_Wand_" in n and r["debug"] != "Weapon_Set_FallenStar": need(z == t, "%s (level %d) copies %s" % (r["name"], r["level"], n))
        if r["level"] == 47 and r["debug"].startswith("Armor_"): need(z == 7, "%s copies %s" % (r["name"], n))
    need(r["rarity"] in (None, balance.rarity(r["level"])), r["name"] + ": rarity")
for f in ("debug", "name"):
    seen = [r[f] for r in rows]; need(len(seen) == len(set(seen)), "%s used twice: %s" % (f, sorted({x for x in seen if seen.count(x) > 1})))
new = [g for r in re.findall(r'\bg = \{([^}]*)\}', lua) for g in re.findall(r'\b(?:item|name|desc|recipe) = "(%s)"' % GUID, r)] + re.findall(r'\b(?:item|desc|name_guid|recipe) = "(%s)"' % GUID, lua[lua.index("the sets' Kindled pieces"):])
need(len(new) == len(set(new)), "a GUID is used twice: %s" % sorted({g for g in new if new.count(g) > 1})[:5])
print("%d items with a recipe, %d materials, %d enhancements" % (len(rows), len(mats), len(perks)))

# ---- the armour beside the game's ----
print("\n%-22s%5s  %-17s%-5s  %s" % ("set", "level", "physical/magical", "bars", "the game's own of the tier: shares, bars of the tank set"))
BARS = {"sheets", "copper", "bronze", "iron", "steel", "silver", "gold", "celesthium"}
recipes = {}
for r in csv.DictReader(open(os.path.join(GEAR, "export_recipes", "recipes.csv"), encoding="utf-8")): recipes.setdefault(r["output"], r["inputs"])
for s, S in armour.SETS.items():
    level = S.get("level", 8); t = balance.tier(level); share = [0, 0]; bars = 0
    for p in S["pieces"]:
        v = record(local.get(p[3], p[3].strip('"')))
        if v is None: need(False, p[2] + ": the copied item's record is not exported"); continue
        share = [a + b * (.5 if S.get("work") else 1) for a, b in zip(share, v)]; bars += sum(n for m, n in p[6] if m in BARS)
    game = []
    for role in ("Warrior_Tank", "Warrior_DPS", "Ranger_Archer_DPS", "Mage_Wizard", "Mage_Healer"):
        v = [record(BY["Armor_T%d_%s_%s" % (t, role, x)]) for x in SLOTS if "Armor_T%d_%s_%s" % (t, role, x) in BY]
        if len(v) == 5 and all(v): game.append("%s %.2f/%.2f" % (role, sum(a for a, _ in v), sum(b for _, b in v)))
    n = sum(int(x) for p in SLOTS for x in re.findall(r"(?:Metal_Sheets|_Bars?) x(\d+)", recipes.get("Armor_T%d_%s_%s" % (t, "Warrior_Tank" if t > 1 else "Warrior_DPS", p), "")))
    print("%-22s%5d  %.2f/%.2f        %4d   %s, bars %d" % (S["name"], level, share[0], share[1], bars, ", ".join(game), n))
print("\n%s" % ("%d WRONG" % len(bad) if bad else "all good"))
sys.exit(1 if bad else 0)
