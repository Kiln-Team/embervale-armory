"""The weapon pairs (one weapon in each hand) and the thrown items of the sets, from ../pairs_throw_trial (game run 30):
its Lua block without the spinning hatchet, whose effect still drew the game's chakram. The pairs and the hatchet wear the
materials of the single weapons (made earlier in the pack), so they bring no textures. GUIDs: ../pairs_throw_trial/guids.json."""
import json
import os
import re

import balance

HERE = os.path.dirname(os.path.abspath(__file__))
T = "../pairs_throw_trial"
G = json.load(open(os.path.join(HERE, T, "guids.json"), encoding="utf-8"))
DAGGER = {"source_model_guid": "f735679c-e440-44a9-a68f-3fcf7611d445", "source_model_json": "../../export_chain/models/wpn_dagger_t7_common_01.json"}
KEYS = ("pair_axe", "pair_sickle", "pair_fenfang", "pair_kukri", "pair_fang", "pair_leaf", "pair_darner", "pair_jaw", "hatchet_plain", "seed", "jawtrap")
ITEMS = {"pair_axe": "Weapon_Set_HowlerAxes", "pair_sickle": "Weapon_Set_ThornmotherClaws", "pair_fenfang": "Weapon_Set_FenFangs", "pair_kukri": "Weapon_Set_Sandbites", "pair_fang": "Weapon_Set_MilkTeeth", "pair_leaf": "Weapon_Set_Silverleaves", "pair_darner": "Weapon_Set_MendedPair",
         "hatchet_plain": "Weapon_Set_AntlerHatchets", "seed": "Weapon_Set_StranglerSeed", "pair_jaw": "Weapon_Set_UpperAndLower", "jawtrap": "Weapon_Set_BackAwaySlowly"}
LEVELS = {"pair_fenfang": 13, "pair_kukri": 18, "pair_fang": 23, "pair_leaf": 33, "pair_darner": 43, "pair_jaw": 47, "jawtrap": 47}                               # the others are of the first zone
ICONS = {"pair_jaw": "pair_jaw", "throw_jawtrap": "throw_jawtrap", "pair_darner": "pair_darner", "pair_leaf": "pair_leaf", "pair_fang": "pair_fang", "pair_kukri": "pair_kukri", "pair_fenfang": "pair_fenfang", "pair_axe": "pair_axe", "pair_sickle": "pair_sickle", "throw_hatchet": "throw_hatchet", "throw_seed": "throw_seed"}


# pairs and the trap made again from finished weapons (make_fine.py), when GEAR_FINE names the set the weapon belongs to: a finished weapon's picture has a layout of its own
FINE = {"fenfang": "fenstalker", "kukri": "dunewalker", "darner": "glasswing", "stagknife": "silverhart", "fang": "viper", "snaphatchet": "springjaw", "jawtrap": "springjaw"}


def fine(stem):
    return FINE.get(stem, "-") in os.environ.get("GEAR_FINE", "").split(",")


def icon(k, v):
    stem = {"pair_jaw": "snaphatchet", "pair_leaf": "stagknife", "throw_jawtrap": "jawtrap"}.get(k, k.replace("pair_", ""))
    return T + ("/icons_f/" if fine(stem) else "/icons/") + v


def props(materials):
    """materials: the single weapons' material GUIDs by key."""
    def prop(name, glb, model, **more):
        return {"name": "set_" + name, "glb": T + "/glb/%s.glb" % glb, **DAGGER, "model_guid": model, "keep_origin": True, "scale": 1.0, "material": 0, **more}
    swing = [x.split(":")[0] for x in os.environ.get("GEAR_SWING", "").split(",")]

    def glb(name, key):                                     # the swinging single weapon has its picture elsewhere (kit3/pair_uv.py)
        if fine(key):
            return name + "_f"
        return name + ("_swing" if "set_" + key in swing else "")

    def wears(key):
        return {"materials": {"0": materials[key]}}
    out = [prop(k + "_" + h, glb("%s_%s" % (s, h), s), G[k]["model_" + h], **wears(s)) for k, s in (("pair_axe", "axe"), ("pair_sickle", "sickle"), ("pair_fenfang", "fenfang"), ("pair_kukri", "kukri"), ("pair_fang", "fang"), ("pair_leaf", "stagknife"), ("pair_darner", "darner"), ("pair_jaw", "snaphatchet")) for h in "rl"]
    out.append(prop("throw_hatchet", glb("hatchet", "hatchet"), G["hatchet"]["model"], **wears("hatchet")))
    out.append(prop("throw_jawtrap", glb("jawtrap", "jawtrap"), G["jawtrap"]["model"], texture={
        "albedo_dir": "../springjaw/tex/trap", "slot": 0, "blocks": True, "flat_size": 64, "material_guid": G["jawtrap"]["material"],
        "emissive_float": "../springjaw/tex_src/trap/emissive_linear.npy", "emissive_size": 1024}))
    out.append(prop("throw_seed", "seed", G["seed"]["model"], texture={
        "albedo_dir": T + "/tex/seed", "slot": 0, "blocks": True, "flat_size": 64, "material_guid": G["seed"]["material"],
        "emissive_float": T + "/tex_src/seed/emissive_linear.npy", "emissive_size": 1024}))
    return out


def guids():
    used = [v for k in KEYS for n, v in G[k].items() if not (k.startswith("pair_") and n == "material")]
    return used + [G["hatchet"]["model"]]


def lua():
    with open(os.path.join(HERE, T, "pairs_block.lua"), encoding="utf-8") as f:
        s = f.read()

    def cut(start, end):
        nonlocal s
        a, b = s.index(start), s.index(end)
        assert a < b
        s = s[:a] + s[b:]

    def change(old, new):
        nonlocal s
        assert s.count(old) == 1, (s.count(old), old)
        s = s.replace(old, new)

    cut("\tif not loader.is_server and has_render then", "\tlocal N = P.hatchet_plain\n")
    cut("\t-- the hatchet: the scrap arrow's flight", "\tlocal H = P.hatchet\n")
    cut("\t-- what the stage check reads", "\tfor _, k in ipairs({ \"pair_axe\"")
    change("-- ---- PAIRS AND THROW TRIAL (the one addition to the Embervale script; pairs_block.lua through gen_pack.py) ----",
           "-- ---- weapon pairs and thrown items (written by sets/sets_v1/pairs.py) ----")
    change('it.rarity = "Uncommon"', 'it.rarity = t.rarity')
    change('{ "pair_axe", "pair_sickle", "hatchet", "hatchet_plain", "seed" }', '{ "pair_axe", "pair_sickle", "pair_fenfang", "pair_kukri", "pair_fang", "pair_leaf", "pair_darner", "pair_jaw", "hatchet_plain", "seed", "jawtrap" }')
    change("\t}) do\n\t\tlocal g = t.g\n", '''		{ g = P.pair_fenfang, icon = "pair_fenfang", debug = "Weapon_Set_FenFangs", name = "Fen Fangs", level = 13,
		  text = "Two lizards, one shadow. Weapon of the Indigo Fen Stalker set.",
		  perks = { PERK.cut, PERK.poisons, PERK.vs_wildlife, PERK.backstab, PERK.sneak },
		  inputs = { { MAT.copper, 6 }, { MAT.scales, 5 }, { MAT.indigo, 3 }, { MAT.linen, 3 } } },
		{ g = P.pair_kukri, icon = "pair_kukri", debug = "Weapon_Set_Sandbites", name = "Sandbites", level = 18,
		  text = "One for the wind and one for the shade. Weapon of the Dunewalker set.",
		  perks = { PERK.cut, PERK.crit_chance, PERK.vs_wildlife, PERK.backstab, PERK.sneak },
		  inputs = { { MAT.bronze, 9 }, { MAT.leather, 4 }, { MAT.feather, 4 }, { MAT.hardwood, 2 } } },
		{ g = P.pair_fang, icon = "pair_fang", debug = "Weapon_Set_MilkTeeth", name = "Milk Teeth", level = 23,
		  text = "One on each side, as it was in the snake. Weapon of the Sunscale Viper set.",
		  perks = { PERK.cut, PERK.poisons, PERK.crit_chance, PERK.backstab, PERK.sneak },
		  inputs = { { MAT.iron, 9 }, { MAT.sunscale, 9 }, { MAT.leather, 4 } } },
		{ g = P.pair_leaf, icon = "pair_leaf", debug = "Weapon_Set_Silverleaves", name = "Silverleaves", level = 33,
		  text = "The last two on the tree. Weapon of the Silverhart Strider set.",
		  perks = { PERK.cut, PERK.ice, PERK.crit_chance, PERK.backstab, PERK.sneak },
		  inputs = { { MAT.silver, 9 }, { MAT.giant_bones, 4 }, { MAT.hard_leather, 4 } } },
		{ g = P.pair_darner, icon = "pair_darner", debug = "Weapon_Set_MendedPair", name = "Mended Pair", level = 43,
		  text = "One goes in, the other comes out. Weapon of the Glasswing Skirmisher set.",
		  perks = { PERK.cut, PERK.poisons, PERK.crit_chance, PERK.backstab, PERK.sneak },
		  inputs = { { MAT.gold, 7 }, { MAT.lizard_scales, 7 }, { MAT.bamboo, 4 } } },
		{ g = P.pair_jaw, icon = "pair_jaw", debug = "Weapon_Set_UpperAndLower", name = "Upper and Lower", level = 47,
		  text = "Two jaws. You are the spring. Weapon of the Springjaw Trapper set.",
		  perks = { PERK.cut, PERK.merciless, PERK.crit_damage, PERK.backstab, PERK.fire },
		  inputs = { { MAT.steel, 12 }, { MAT.iron, 12 }, { MAT.coal, 8 }, { MAT.hard_leather, 4 }, { MAT.shroud_heart, 1 }, { MAT.celesthium, 1 } } },
	}) do
		local g = t.g
''')
    change('clone_of = "a133d701-838b-4bdc-a6ff-4ec8e9269b6b", level = LEVEL', 'clone_of = "a133d701-838b-4bdc-a6ff-4ec8e9269b6b", level = t.level or LEVEL')
    change("\tfor _, k in ipairs({ \"pair_axe\"", '''	-- the spring trap: the same flight; where it lands it goes off like the game's fire grenade, a little wider
	local J = P.jawtrap
	need_model(J.model, "the spring trap")
	local blaze = copy("db90c8c5-d23a-499f-873f-bac1db5ebbe6", J.zone, "Zone_Set_JawTrap")
	local tints = part(blaze, "VfxParametersTemplateComponent").parameters.data
	assert(tints[8] == 4294915124, "the fire grenade's colours changed")
	tints[8] = 4279259391                                         -- its blue foot in the orange of coals
	local trap = copy("4ed1f87a-71a5-4a7d-a083-b3a97222f400", J.projectile, "Projectile_Set_JawTrap")
	part(trap, "ModelResource").model = J.model
	part(trap, "VfxComponentResource").vfx = "58415bf9-6b60-4f31-bec0-105a0f763fc4"
	config(trap, "6f531c86-b497-4dd6-b8c0-19ae368ee786").value = J.zone
	config(trap, "a4707919-5d68-4be0-80f5-f7751f33909e").value = J.zone
	add_throwable(J, "throw_jawtrap", "Weapon_Set_BackAwaySlowly", "Back Away Slowly",
		"Throw it, then do what it is called. Where it lands it snaps shut and spits its coals over everyone close by. Trap of the Springjaw Trapper set.",
		J.projectile, { 0, 4, 20 }, 5, { { MAT.iron, 6 }, { MAT.coal, 4 }, { MAT.black_powder, 2 } },
		function(it)
			it.itemLevelRange.minLevel, it.itemLevelRange.maxLevel = 47, 47
			local d = it.damageSetup                                      -- the snowball it is copied from does no damage; these are the fire grenade's shares
			d.isSet, d.speedMod, d.dmgMod, d.distribution.magicalFireDamage, d.distribution.woodDamage = true, 1, 1.2, 1, 10
		end)

	for _, k in ipairs({ "pair_axe"''')
    for a, b in (("Weapon_Pair_HowlerAxes", ITEMS["pair_axe"]), ("Weapon_Pair_ThornmotherClaws", ITEMS["pair_sickle"]),
                 ("Weapon_Throw_AntlerHatchet_Plain", ITEMS["hatchet_plain"]), ("Weapon_Throw_StranglerSeed", ITEMS["seed"]),
                 ("Howler Axes (trial)", "Howler Axes"), ("Thornmother Claws (trial)", "Thornmother Claws"),
                 ("Antler Hatchets, no spin (trial)", "Antler Throwing Hatchets"), ("Strangler Seeds (trial)", "Strangler Seeds"),
                 ("Test piece: two wolf-headed hand axes, one in each hand, swung as a pair of daggers.",
                  "One howls, the other answers. Weapon of the Wolfskin Berserker set."),
                 ("Test piece: two thorned sickles, one in each hand, swung as a pair of daggers.",
                  "Two thorns from the same root. Weapon of the Greenwood Stalker set."),
                 ("Test piece: the throwing hatchets drawn the plain way, edge first. For when the spinning ones cannot be seen.",
                  "Light enough to throw, cheap enough to lose. Weapon of the Greenwood Stalker set."),
                 ("Test piece: a seed pod to throw. Where it lands, vines burst out and hold every enemy near it for a few seconds.",
                  "Throw it and step back. Where it lands, roots burst out and hold every enemy close by. Trap of the Greenwood Stalker set.")):
        change(a, b)
    s = s.replace("PAIRS TRIAL", "PAIRS").replace("pairs trial:", "embervale armory:").replace("_Trial_", "_Set_")
    assert "rial" not in s.replace("material", "").replace("Material", ""), "a trial name is left"
    start, end = s.index("{ g = P.pair_axe"), s.index("local g = t.g")
    parts = re.split(r"(?=\{ g = P\.pair_)", s[start:end])                 # every pair: its perks' steps, its rarity, and the Ember its single weapon costs too
    for i, p in enumerate(parts):
        if not p: continue
        level = int((re.search(r"level = (\d+)", p) or [0, 8])[1])
        p, n = re.subn(r"PERK\.(\w+)", lambda m: "PERK." + balance.perk(m[1], level), p); assert n == 5
        p, n = re.subn(r"perks = ", 'rarity = "%s", perks = ' % balance.rarity(level), p); assert n == 1
        p, n = re.subn(r"(inputs = \{.*\}) \} \},", r"\1, { G.ember.item, 1 } } },", p); assert n == 1, p
        parts[i] = p
    s = s[:start] + "".join(parts) + s[end:]
    table = "{ " + ", ".join("%s = { %s }" % (k, ", ".join('%s = "%s"' % i for i in G[k].items() if i[0] != "vfx")) for k in KEYS + ("hatchet",)) + " }"
    change("@GUIDS@", table)
    return s


def check(folder):
    """Reads the PAIRS lines a patch run printed. Returns the number of wrong ones."""
    import re
    text = "".join(open(os.path.join(folder, n), encoding="utf-8", errors="replace").read() for n in os.listdir(folder) if n.endswith((".txt", ".log", ".out")))
    bad = 0
    for k in KEYS:
        m = re.search(r"PAIRS %s level %d-%d stack (\d+) look (\S+) flies (\S+)" % (ITEMS[k], LEVELS.get(k, 8), LEVELS.get(k, 8)), text)
        good = bool(m) and (m[2] == G[k]["visual"] if k.startswith("pair_") else m[3] == G[k]["projectile"] and m[1] == "50")
        if not good:
            bad += 1
            print("   WRONG:", ITEMS[k], m and m.groups())
    return bad
