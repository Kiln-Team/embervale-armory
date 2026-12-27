"""Zone 4, the Kindlewastes: the rows of its five sets for gen_pack.py (WEAPONS) and armour.py (SETS), as in their tables (see zone3.py).
Weapon GUIDs: zone4_guids.json (made once, fixed, never reused); armour GUIDs: ../<set>/guids.json."""
import os
import balance
from balance import guids as _guids
HERE = os.path.dirname(os.path.abspath(__file__)); LEVEL = 23; COVER = "c893951e-6576-40f5-a190-5e170f54aca7"      # hides the body under the whole garment
# T5's: the first plain one; its two values are set to T4's in the row below
LIGHTNING_WAND = "5697f607-07ab-4766-b115-2763f84ad043"; LIGHTNING_WAND_LOOK = "df4eadba-757e-42b6-98c2-5b5a690c7b72"      # Weapon_T5_1H_Wand_02_Lightning: its cast and its own effect
MATS = {"iron": "b42561aa-3403-476d-ad32-525c96db6961",
        "padding": "23c9887f-8e96-47b4-a2d8-627cc91dae2c",
        "cotton": "60abd7d8-ca22-4f1a-aab7-5b868000ccfb",
        "cotton_blue": "91843e0e-ca35-40dc-80ab-2b88291bb6ef",
        "cotton_green": "cc85d8dd-faf1-48ac-ac57-18f0e91f95d0",
        "cotton_yellow": "a1120b78-0d65-4887-8c1f-168b5e12e7e1",
        "cotton_red": "a8d8c269-d97b-4ff6-8de2-2433828b4abc",
        "sunscale": "eeccdd59-6d9e-457c-bca5-af94e29d2b31",
        "lapis": "a3888566-0bea-4a9d-911d-cbc039d1a56b",
        "shroud_sand": "b3b235b7-2a0a-44b4-94b4-2d1abe909f2b",
        "fell_talon": "e2f2debe-e78b-44f6-8046-73d738905f64",
        "glass": "40588631-4cd2-43ef-86c9-55b389bef316",
        "saffron": "9efb8f48-1c60-48ac-bc78-8b4bd0103531",
        "black_powder": "b387a93c-29aa-4444-9092-179ecee2c780",
        "palm": "df571461-dc7b-4ea5-a4d4-d305106505bc",
        "desert_flower": "0730ef04-ab9a-4718-bc13-f10f9bc60408",
        "sulfur": "99bb8b93-9959-474f-8d9c-64c10cb1973d",
        "aloe": "5504ca4a-e042-479a-917a-09d4d4b8efc3"}


SETS = {
    "emberforged": {"dir": "../emberforged", "name": "Emberforged Bastion", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("helm", "Armor_Set_EmberforgedHelm", "Emberforged Helm", '"c1718bc0-8311-4a6f-a762-095f2ed49c11"', "A furnace with a face. Speak through the bars, and speak up.",
         ["health_recharge", "armor_fire", "retaliation", "max_health", "stamina"], [("iron", 3), ("padding", 2), ("sulfur", 4), ("leather", 3), ("charcoal", 4)]),
        ("chest", "Armor_Set_EmberforgedCuirass", "Emberforged Cuirass", '"f3f2b184-48d5-4c08-8d1a-3ce10bf14d89"', "The door is only for show. Please stop knocking.",
         ["max_health", "armor_fire", "retaliation", "health_recharge", "veteran"], [("iron", 6), ("padding", 5), ("sulfur", 8), ("cotton_red", 6), ("charcoal", 8)]),
        ("hands", "Armor_Set_EmberforgedGauntlets", "Emberforged Gauntlets", '"990d812e-0d6b-4c54-9d9a-2d5040f060da"', "They never quite cool down. Shake hands with your friends in winter only.",
         ["max_health", "armor_cut", "retaliation", "heavy_handed", "power_parry"], [("iron", 2), ("padding", 2), ("sulfur", 3), ("leather", 3), ("charcoal", 3)]),
        ("legs", "Armor_Set_EmberforgedLegplates", "Emberforged Legplates", '"31e5a68d-df86-43e1-9608-0151cb40b651"', "The vents are for the heat. The rivets are for the smith, who was paid by the rivet.",
         ["max_health", "armor_cut", "retaliation", "health_recharge", "athlete"], [("iron", 3), ("padding", 3), ("leather", 5), ("cotton_red", 3)]),
        ("feet", "Armor_Set_EmberforgedSabatons", "Emberforged Sabatons", '"dbaf9a42-56b2-40c5-9aa3-d4855ec57d16"', "Sand turns to glass under them, if you stand still long enough. You will.",
         ["health_recharge", "armor_blunt", "stamina", "retaliation", "warriors_path"], [("iron", 2), ("padding", 2), ("leather", 4), ("charcoal", 4)])],
        "cloak": ("Armor_Set_EmberforgedCloak", "Emberforged Cloak", "Soot at the top, coals at the hem. It smells of a smithy after rain. Its clasp is worn like a ring.", [("cotton_red", 8), ("black_powder", 2), ("leather", 2)])},
    "dunesting": {"dir": "../dunesting", "name": "Dunesting Reaver", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("helm", "Armor_Set_DunestingHelm", "Dunesting Helm", '"3c161c2c-5230-4201-8565-d85a293ccb63"', "Eight eyes in front and a tail above. Nobody has ever surprised the wearer twice.",
         ["crit_chance", "armor_blunt", "resist_poison", "stamina", "blood_rage"], [("fell_talon", 1), ("iron", 5), ("padding", 2), ("leather", 3)]),
        ("chest", "Armor_Set_DunestingCarapace", "Dunesting Carapace", '"0c434fd0-899c-4ca8-8f93-6eae6ffaa621"', "It grows no more, but it still creaks at the full moon.",
         ["crit_damage", "armor_cut", "max_health", "barbarians_path", "brute"], [("iron", 8), ("padding", 4), ("cotton_yellow", 10), ("leather", 8)]),
        ("hands", "Armor_Set_DunestingVambraces", "Dunesting Vambraces", '"5a8f13ee-1acc-4796-a723-2896a7079b99"', "Overlapping, like the shell they were. Sand gets in. Sand always gets in.",
         ["merciless", "armor_cut", "stamina", "slasher", "heavy_handed"], [("fell_talon", 2), ("iron", 4), ("leather", 4)]),
        ("legs", "Armor_Set_DunestingGreaves", "Dunesting Greaves", '"be454f72-7d8f-49df-bc17-eabcb06c1e63"', "For running down dunes at people who thought they were alone.",
         ["max_health", "armor_blunt", "stamina", "vs_wildlife", "athlete"], [("iron", 5), ("padding", 2), ("leather", 5), ("cotton_yellow", 4)]),
        ("feet", "Armor_Set_DunestingBoots", "Dunesting Boots", '"37fb646d-021a-412c-a9a1-57d6dfede18e"', "Shake them out every morning. Out of respect.",
         ["recharge_stamina", "armor_blunt", "stamina", "warriors_path", "runner"], [("iron", 3), ("leather", 6), ("cotton_yellow", 2)])],
        "cloak": ("Armor_Set_DunestingCloak", "Dunesting Cloak", "Saffron, and a scorpion sewn in gold. It is stitched on the outside so that it looks outward. Its clasp is worn like a ring.", [("cotton_yellow", 8), ("saffron", 3), ("leather", 2)])},
    "lapis": {"dir": "../lapis", "name": "Lapis Stargazer", "head": "hood", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("hood", "Armor_Set_StargazerHood", "Stargazer Hood", '"9c380b9d-6310-40ba-bfeb-ba146ca56a4c"', "The rings turn when the planets do. You will have to be patient.",
         ["crit_chance_magic", "armor_fog", "max_mana", "recharge_mana", "wizard"], [("cotton_blue", 6), ("lapis", 4), ("iron", 3), ("glass", 2)]),
        ("chest", "Armor_Set_StargazerRobe", "Stargazer Robe", '"d13c1fd2-25cf-48dd-b74b-2bd9da321770"', "Every star on it was counted. One was counted twice, and shines a little brighter for it.",
         ["max_mana", "armor_blunt", "recharge_mana", "crit_damage", "life_essences"], [("cotton_blue", 14), ("lapis", 8), ("cotton", 6), ("iron", 4)]),
        ("hands", "Armor_Set_StargazerBracers", "Stargazer Bracers", '"9682e118-61b5-40a6-a7c9-c6952a73e563"', "The signs on the back of the hand tell the hour. The hour is always late.",
         ["crit_chance_magic", "armor_cut", "recharge_mana", "quick_charge", "mana_currents"], [("cotton_blue", 4), ("lapis", 3), ("iron", 2)]),
        ("legs", "Armor_Set_StargazerTrousers", "Stargazer Trousers", '"083a4fcf-bd05-4b2c-a61d-6957803843da"', "Made for long nights on cold roofs.",
         ["max_mana", "armor_blunt", "stamina", "resist_poison", "vitality_surge"], [("cotton_blue", 10), ("lapis", 2), ("cotton", 4)]),
        ("feet", "Armor_Set_StargazerBoots", "Stargazer Boots", '"b5454e95-842b-4dc5-bbfc-f2ec2c887d1a"', "Astronomers fall into wells. These have a good grip.",
         ["recharge_mana", "armor_cut", "recharge_stamina", "shroud_resistance", "runner"], [("leather", 4), ("cotton_blue", 4), ("lapis", 2)])],
        "cloak": ("Armor_Set_StargazerCloak", "Stargazer Cloak", "A chart of the sky as it was the night the Shroud came. Three of the stars are no longer there. Its clasp is worn like a ring.", [("cotton_blue", 10), ("lapis", 2), ("glass", 2)])},
    "viper": {"dir": "../viper", "name": "Sunscale Viper", "head": "hood", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("hood", "Armor_Set_SunscaleHood", "Sunscale Hood", '"84ff3867-116c-48ec-aef9-c8a6ba33a199"', "The eye on the back is painted. That is what they say, the ones who came from behind.",
         ["crit_chance_ranged", "armor_cut", "recharge_stamina", "stamina", "fatal_precision"], [("sunscale", 8), ("cotton_green", 4), ("leather", 3), ("glass", 2)]),
        ("chest", "Armor_Set_SunscaleCoat", "Sunscale Coat", '"94404c05-250a-4b14-8c16-283c85391d16"', "The snake on the shoulder is brass. Do not tell it so.",
         ["stamina", "armor_blunt", "recharge_stamina", "ranger", "vitality_surge"], [("sunscale", 16), ("cotton_green", 8), ("leather", 6), ("iron", 4)]),
        ("hands", "Armor_Set_SunscaleBracers", "Sunscale Bracers", '"f218d9b0-ef38-49fd-b0a4-3e59d00a19c3"', "A coil for each arm. They tighten when you draw.",
         ["crit_chance_ranged", "armor_cut", "stamina", "recharge_stamina", "marksman"], [("sunscale", 6), ("leather", 4), ("iron", 2)]),
        ("legs", "Armor_Set_SunscaleLeggings", "Sunscale Leggings", '"cad0997d-e66d-417c-98f6-e03f6745611d"', "Warm from the sun long after it has set.",
         ["stamina", "armor_blunt", "sneak", "blessed_arrows", "swiftshot"], [("sunscale", 8), ("cotton_green", 6), ("leather", 4)]),
        ("feet", "Armor_Set_SunscaleBoots", "Sunscale Boots", '"3fd4b70c-296c-409d-bb38-5f6795c8d753"', "They leave one long track, not two.",
         ["recharge_stamina", "armor_cut", "vs_wildlife", "stamina", "runner"], [("sunscale", 6), ("leather", 5)])],
        "cloak": ("Armor_Set_SunscaleCloak", "Sunscale Cloak", "Woven in scales, in the pattern that means stay back. It moves a moment after you do. Its clasp is worn like a ring.", [("cotton_green", 8), ("sunscale", 6), ("leather", 2)])},
    "oasis": {"dir": "../oasis", "name": "Oasis Warden", "head": "hat", "level": LEVEL, "work": .12, "rare": None,
        "masks": {"hat": "d60d3c92-549f-4450-8feb-f3f7662bbaed", "chest": COVER, "hands": "9be65b57-c499-4d90-9d24-409d7855ff98", "legs": "33ce9ac0-0c63-4284-a433-3effd299a663", "feet": "6a68c4f6-37db-4c5d-9379-57b1caa2d718"},
        "pieces": [
        ("hat", "Armor_Set_OasisWardenTurban", "Oasis Warden Turban", "FUR_HELMET", "Eleven arm lengths of cotton and a sprig of palm. Whoever wears it is asked for water, and has some.",
         "WORK", [("cotton", 10), ("saffron", 3), ("palm", 2), ("glass", 1)]),
        ("chest", "Armor_Set_OasisWardenTunic", "Oasis Warden Tunic", "FUR_CHEST", "Water on the left, dates on the right. The apron has seen worse than you.",
         "WORK", [("cotton", 12), ("cotton_green", 5), ("leather", 4), ("saffron", 3)]),
        ("hands", "Armor_Set_OasisWardenGloves", "Oasis Warden Gloves", "FUR_ARMS", "For cactus, for rope, and for the camel nobody else will hold.",
         "WORK", [("leather", 4), ("cotton", 4)]),
        ("legs", "Armor_Set_OasisWardenTrousers", "Oasis Warden Trousers", "FUR_LEGS", "Wide enough for the wind to walk through.",
         "WORK", [("cotton", 10), ("leather", 2)]),
        ("feet", "Armor_Set_OasisWardenSandals", "Oasis Warden Sandals", "FUR_BOOTS", "Wrapped to the knee. The sand has given up on them.",
         "WORK", [("leather", 6), ("cotton", 4), ("palm", 2)])],
        "cloak": ("Armor_Set_OasisWardenCape", "Oasis Warden Cape", "Three palms, one pool, and enough shade for a story. Its clasp is worn like a ring.", [("cotton", 6), ("aloe", 2), ("saffron", 2)])},
}
GLOW = {"emberforged": ("helm", "chest", "hands", "legs", "feet"), "dunesting": ("helm", "chest"), "lapis": ("hood", "chest", "hands", "legs", "feet"), "viper": ("hood", "chest"), "oasis": ("hat", "chest")}


def sets(work):
    for s, S in SETS.items():
        S["glow"] = GLOW[s]; S["pieces"] = [p[:5] + (work if p[5] == "WORK" else p[5],) + p[6:] for p in S["pieces"]]
        _guids(os.path.join(HERE, S["dir"], "guids.json"), [p[0] for p in S["pieces"]] + ["cloak"], ("item", "name", "desc", "recipe", "model", "material"))
    return SETS


KEYS = ("furnacedoor", "anvilhammer", "stinger", "sandclaw", "orrery", "starwand", "viperbow", "fang"); FIELDS = ("item", "name", "desc", "recipe", "visual", "model", "material")
_G = _guids(os.path.join(HERE, "zone4_guids.json"), KEYS, FIELDS); GUIDS = {k: {f: _G[k][f] for f in FIELDS[:5]} for k in KEYS}


def weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK):
    m = lambda k, s, f: still("../%s/glb/%s.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    r = lambda k, s, f, stem, src: skinned(stem, src, "../%s/glb/%s_rigged.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    W = [
        dict(key="furnacedoor", debug="Weapon_Set_FurnaceDoor", name="Furnace Door", set="Emberforged Bastion", clone='"ad34082c-8fe9-406c-a3a9-b7178e72c129"', look="SHIELD_LOOK", text="Taken off its hinges, still lit. The baker has asked for it back.",
             model=m("furnacedoor", "emberforged", "shield"), edit="", perks=["retaliation", "armor_blunt", "armor_fire", "power_parry", "bash"], inputs=[("iron", 8), ("palm", 4), ("sulfur", 6), ("leather", 3), ("charcoal", 6)], icon="--tilt 0 --turn 20 --fill 0.94"),
        dict(key="anvilhammer", debug="Weapon_Set_LastShift", name="Last Shift", set="Emberforged Bastion", clone="MACE", look="MACE_LOOK", text="Half hammer, half anvil. It has made its last horseshoe.",
             model=m("anvilhammer", "emberforged", "hammer"), edit="s.physicalBluntDamage = 0.8; s.magicalFireDamage = 0.2", perks=["blunt", "fire", "stamina_on_hit", "vs_fell", "heavy_handed"], inputs=[("iron", 10), ("palm", 3), ("sulfur", 5), ("leather", 2)], icon="--fill 1.1"),
        dict(key="stinger", debug="Weapon_Set_LongSummer", name="The Long Summer", set="Dunesting Reaver", clone="HAMMER", look="HAMMER_LOOK", text="A tail with a handle. It curves toward whatever is warm.",
             model=m("stinger", "dunesting", "stinger"), edit="s.physicalBluntDamage = 0; s.physicalCutDamage = 0.7; s.physicalPierceDamage = 0.2; s.poisonDamage = 0.1; s.woodDamage = 13", perks=["cut", "poisons", "crit_damage", "titan_edge", "barbarians_path"], inputs=[("iron", 12), ("fell_talon", 1), ("palm", 4), ("leather", 4)], icon="--fill 1.0"),
        dict(key="sandclaw", debug="Weapon_Set_OtherHand", name="The Other Hand", set="Dunesting Reaver", clone="SWORD", look="SWORD_LOOK", text="The scorpion had two of these. It was very attached to both.",
             model=m("sandclaw", "dunesting", "claw"), edit="s.physicalCutDamage = 0.9; s.poisonDamage = 0.1", perks=["cut", "poisons", "merciless", "crit_damage", "health_leech"], inputs=[("iron", 7), ("fell_talon", 1), ("leather", 4)], icon="--fill 1.06"),
        dict(key="orrery", debug="Weapon_Set_Orrery", name="Orrery", set="Lapis Stargazer", clone='"%s"' % STAFF, look='"%s"' % STAFF_LOOK, text="The small one is us. Try not to shake it.",
             model=r("orrery", "lapis", "staff", "wpn_staff_01", "43c7c65e-3e1d-41a0-87c7-68a950622129"), edit="", perks=["mana_on_hit", "max_mana", "crit_chance_magic", "mana_currents", "blood_magic"], inputs=[("palm", 5), ("iron", 6), ("lapis", 8), ("glass", 3)], icon="--fill 1.0"),
        dict(key="starwand", debug="Weapon_Set_FallenStar", name="Fallen Star", set="Lapis Stargazer", clone='"%s"' % LIGHTNING_WAND, look='"%s"' % LIGHTNING_WAND_LOOK, text="It came down over the dunes one night. It has been trying to get back up ever since.",
             model=r("starwand", "lapis", "wand", "wpn_wand_01", "77940b81-9744-4e97-a0ce-33873ece5699"), edit='wand_values(it, 21, 10)', perks=["lightning", "mana_on_hit", "crit_chance_magic", "wand_mastery", "quick_charge"], inputs=[("palm", 2), ("iron", 3), ("lapis", 6), ("glass", 2)], icon="--fill 1.0"),
        dict(key="viperbow", debug="Weapon_Set_TwoMinds", name="Of Two Minds", set="Sunscale Viper", clone="BOW", look="BOW_LOOK", text="Two snakes that agree on nothing but the target.",
             model=r("viperbow", "viper", "bow", "wpn_bow_01", "cecf1fb9-dc4b-4493-a3c4-2a91479ce819"), edit="", perks=["pierce", "crit_chance_ranged", "poisons", "reaping", "marksman"], inputs=[("palm", 8), ("iron", 4), ("sunscale", 8), ("leather", 3)], icon="--fill 1.0"),
        dict(key="fang", debug="Weapon_Set_MilkTooth", name="Milk Tooth", set="Sunscale Viper", clone="SWORD", look="SWORD_LOOK", text="It fell out by itself. Imagine the ones that stayed in.",
             model=m("fang", "viper", "fang"), edit="d.dmgMod = 0.85; d.speedMod = 1.15; s.physicalCutDamage = 0.85; s.poisonDamage = 0.15", perks=["cut", "poisons", "crit_chance", "backstab", "sneak"], inputs=[("iron", 5), ("sunscale", 5), ("leather", 2)], icon="--fill 1.0")]
    return [dict(w, level=LEVEL) for w in W]
