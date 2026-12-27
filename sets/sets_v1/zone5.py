"""Zone 5, the Albaneve Summits: the rows of its five sets for gen_pack.py (WEAPONS) and armour.py (SETS), as in their tables (see zone4.py).
Weapon GUIDs: zone5_guids.json (made once, fixed, never reused); armour GUIDs: ../<set>/guids.json."""
import os
import balance
from balance import guids as _guids
HERE = os.path.dirname(os.path.abspath(__file__)); LEVEL = 33; COVER = "c893951e-6576-40f5-a190-5e170f54aca7"      # hides the body under the whole garment
ICE_WAND = "afd39958-e764-42e5-90c3-7ad161008508"; ICE_WAND_LOOK = "1b278f06-dafb-4697-9be8-f2c1f9d0e6ce"      # the game's ice wand: its cast and its own effect
MATS = {"steel": "f9d724e3-ca51-4f3c-b2ed-ceeab9ada2c5",
        "silver": "21bd958d-eb8a-4965-aaec-5709805ecf97",
        "silver_dust": "19de9ca7-885e-4d67-9494-17e218d0591b",
        "warm_padding": "8b094835-ef9e-4ecd-9d37-e06ad3600861",
        "wool": "872dbaf2-81a3-4689-86e0-3e00b8bfc278",
        "hard_leather": "c625e24f-3111-406a-b837-712909eed6f7",
        "obsidian": "c6283555-6ee3-4e53-91ac-280c316968a5",
        "amethyst": "d8fe3777-ae68-408c-b242-bee90a915731",
        "violet_fabric": "c256cb7f-792b-49d9-8614-567adf09aef2",
        "chitin": "3a3eeca3-ade8-4608-9fa1-b90026434fdb",
        "frozen_shroud": "a4a64c67-e8be-4064-90d8-8ab15f4fe12d",
        "gentian": "1779e65e-d4ff-41d7-af1c-2dbd26c0a242",
        "blackflower": "0002f740-86a7-4764-ad8e-06423588a054",
        "cyclops_eye": "8ac1d7f9-6c4a-4150-a9bd-9ca9e239325f",
        "pine": "432f909f-45c9-4e32-9773-d4708e927524",
        "giant_bones": "58cde38a-1410-4a93-9a0b-410c96878e56",
        "coal": "75475b1e-e17c-449c-8aef-28df15ae5e76"}


SETS = {
    "glacierheart": {"dir": "../glacierheart", "name": "Glacierheart Warden", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("helm", "Armor_Set_GlacierheartHelm", "Glacierheart Helm", '"669da047-d10c-47f1-845c-e94f7559d260"', "The crown was not forged. It grew, and nobody dared to stop it.",
         ["health_recharge", "armor_ice", "retaliation", "max_health", "stamina"], [('steel', 2), ('silver', 1), ('warm_padding', 2), ('frozen_shroud', 4), ('wool', 3)]),
        ("chest", "Armor_Set_GlacierheartCuirass", "Glacierheart Cuirass", '"3cda2f84-3332-4d77-a816-fe409a8636f1"', "Something under the ice still beats. It is slower than yours, and it will go on longer.",
         ["max_health", "armor_ice", "retaliation", "health_recharge", "veteran"], [('steel', 6), ('silver', 2), ('warm_padding', 5), ('frozen_shroud', 6), ('wool', 10)]),
        ("hands", "Armor_Set_GlacierheartGauntlets", "Glacierheart Gauntlets", '"2f885b17-1ea0-411c-b706-7f174ceb90ad"', "Do not lick them.",
         ["max_health", "armor_cut", "retaliation", "heavy_handed", "power_parry"], [('steel', 2), ('warm_padding', 2), ('wool', 4), ('hard_leather', 2)]),
        ("legs", "Armor_Set_GlacierheartLegplates", "Glacierheart Legplates", '"b189260c-3cc5-4935-a397-e223bae01bfa"', "They crack a little at every step. That is the ice. Probably.",
         ["max_health", "armor_cut", "retaliation", "health_recharge", "athlete"], [('steel', 3), ('warm_padding', 3), ('hard_leather', 5), ('wool', 4)]),
        ("feet", "Armor_Set_GlacierheartSabatons", "Glacierheart Sabatons", '"3d305e99-5bcb-4a51-9b17-f0b6687b5c1e"', "A glacier moves an arm's length a day, and nothing has ever stopped one.",
         ["health_recharge", "armor_ice", "stamina", "retaliation", "warriors_path"], [('steel', 2), ('warm_padding', 2), ('wool', 4), ('hard_leather', 2)])],
        "cloak": ("Armor_Set_GlacierheartCloak", "Glacierheart Cloak", "One snowflake, drawn large enough to see that it was never quite even. Its clasp is worn like a ring.", [("wool", 10), ("silver_dust", 3), ("hard_leather", 2)])},
    "nightglass": {"dir": "../nightglass", "name": "Nightglass Headsman", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("helm", "Armor_Set_NightglassHelm", "Nightglass Helm", '"1f893341-7487-42ee-bc31-644147ee9180"', "A crown somebody broke, and somebody else picked up.",
         ["crit_chance", "armor_blunt", "merciless", "stamina", "blood_rage"], [("obsidian", 6), ("steel", 4), ("violet_fabric", 4), ("hard_leather", 3)]),
        ("chest", "Armor_Set_NightglassHarness", "Nightglass Harness", '"3a43d788-618b-47c4-94c7-32065e902d14"', "Every flake was struck from the same stone. It has not forgiven the hammer.",
         ["crit_damage", "armor_cut", "max_health", "barbarians_path", "brute"], [("obsidian", 12), ("steel", 6), ("violet_fabric", 8), ("hard_leather", 8), ("cyclops_eye", 1)]),
        ("hands", "Armor_Set_NightglassBracers", "Nightglass Bracers", '"b5bb9a8b-d93b-4db3-8308-888945c9e74a"', "Sharp on the outside only. The first pair was not.",
         ["crit_damage", "armor_cut", "stamina", "slasher", "heavy_handed"], [("obsidian", 5), ("hard_leather", 5), ("steel", 2)]),
        ("legs", "Armor_Set_NightglassLeggings", "Nightglass Leggings", '"64cfbcf9-db44-436b-94ab-e046c01540c5"', "Sit down slowly.",
         ["max_health", "armor_blunt", "stamina", "vs_wildlife", "athlete"], [("obsidian", 6), ("hard_leather", 6), ("warm_padding", 2)]),
        ("feet", "Armor_Set_NightglassBoots", "Nightglass Boots", '"3956836f-3f3b-4776-92bc-65df39a6f7f2"', "People hear them coming, and use the time to think things over.",
         ["recharge_stamina", "armor_blunt", "stamina", "warriors_path", "runner"], [("obsidian", 4), ("hard_leather", 6), ("steel", 2)])],
        "cloak": ("Armor_Set_NightglassCloak", "Nightglass Cloak", "Violet glass growing up out of the dark, on both sides of one crack. Its clasp is worn like a ring.", [("violet_fabric", 8), ("obsidian", 2), ("hard_leather", 2)])},
    "aurora": {"dir": "../aurora", "name": "Aurora Cantor", "head": "hood", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("hood", "Armor_Set_CantorHood", "Cantor Hood", '"aef9df1e-582c-43b8-96e1-1bdb78ea1cd5"', "It has no mouth. The singing is done by the ice.",
         ["crit_chance_magic", "armor_ice", "max_mana", "recharge_mana", "wizard"], [("wool", 6), ("silver", 6), ("amethyst", 3), ("silver_dust", 3)]),
        ("chest", "Armor_Set_CantorRobe", "Cantor Robe", '"a19d59ec-25c6-4168-aadd-c283841fe402"', "In still weather the pipes on the shoulders play one note. Nobody agrees which.",
         ["max_mana", "armor_blunt", "recharge_mana", "crit_damage", "life_essences"], [("wool", 14), ("silver", 6), ("amethyst", 6), ("gentian", 4)]),
        ("hands", "Armor_Set_CantorSleeves", "Cantor Sleeves", '"d7782bc9-7184-4014-b353-d1df06330081"', "Wide enough to keep a hymn book in. Or a wand.",
         ["crit_chance_magic", "armor_cut", "recharge_mana", "quick_charge", "mana_currents"], [("wool", 5), ("silver", 3), ("amethyst", 2)]),
        ("legs", "Armor_Set_CantorTrousers", "Cantor Trousers", '"d4eca4fb-4b00-447b-af60-9b3909a08fbf"', "Two layers, because the high notes are cold.",
         ["max_mana", "armor_blunt", "stamina", "vitality_surge", "shroud_resistance"], [("wool", 10), ("silver", 2), ("warm_padding", 2)]),
        ("feet", "Armor_Set_CantorBoots", "Cantor Boots", '"a97b0227-8f4d-450d-9de8-0ba97777989d"', "They leave no prints when the lights are out. Nobody has been close enough to ask.",
         ["recharge_mana", "armor_cut", "recharge_stamina", "shroud_filter", "runner"], [("hard_leather", 4), ("wool", 4), ("silver", 2)])],
        "cloak": ("Armor_Set_CantorCloak", "Cantor Cloak", "The northern light, and under it the tune it was heard to. It can be sung, but not by one person. Its clasp is worn like a ring.", [("wool", 10), ("amethyst", 3), ("silver_dust", 4)])},
    "silverhart": {"dir": "../silverhart", "name": "Silverhart Strider", "head": "hood", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("hood", "Armor_Set_SilverhartHood", "Silverhart Hood", '"92de70e7-5692-440a-895b-3c81dc8cdf97"', "The ice on the antlers rings when you miss. Practise.",
         ["crit_chance_ranged", "armor_ice", "recharge_stamina", "stamina", "fatal_precision"], [("silver", 6), ("wool", 5), ("giant_bones", 3), ("hard_leather", 2)]),
        ("chest", "Armor_Set_SilverhartCoat", "Silverhart Coat", '"ca96a155-d72f-4539-bd48-c4da9c588350"', "Silver leaves on one shoulder, winter fur on the other. The wind has to choose.",
         ["stamina", "armor_blunt", "recharge_stamina", "ranger", "vitality_surge"], [("silver", 8), ("wool", 10), ("hard_leather", 8), ("giant_bones", 3)]),
        ("hands", "Armor_Set_SilverhartBracers", "Silverhart Bracers", '"67b9ef93-38e9-4969-bbff-855079d990db"', "Every leaf is a different tree. None of them grow this high up.",
         ["crit_chance_ranged", "armor_cut", "stamina", "recharge_stamina", "marksman"], [("silver", 4), ("hard_leather", 4), ("wool", 2)]),
        ("legs", "Armor_Set_SilverhartLeggings", "Silverhart Leggings", '"31edb68d-aa50-4c46-ad1e-25bc550f3f71"', "Cut for deep snow and short goodbyes.",
         ["stamina", "armor_blunt", "sneak", "blessed_arrows", "swiftshot"], [("silver", 4), ("hard_leather", 6), ("wool", 4)]),
        ("feet", "Armor_Set_SilverhartBoots", "Silverhart Boots", '"b64ccd93-49c6-4a1f-a330-79d378ba5a38"', "The tracks end in the middle of the field. That is the fun of them.",
         ["recharge_stamina", "armor_cut", "vs_wildlife", "stamina", "runner"], [("silver", 3), ("hard_leather", 5), ("wool", 3)])],
        "cloak": ("Armor_Set_SilverhartCloak", "Silverhart Cloak", "A stag in the ring of the moon, and the forest that waits for it below. Its clasp is worn like a ring.", [("wool", 10), ("silver_dust", 3), ("hard_leather", 2)])},
    "snowdrift": {"dir": "../snowdrift", "name": "Snowdrift Warden", "head": "hat", "level": LEVEL, "work": .14, "rare": None,
        "masks": {"hat": "d60d3c92-549f-4450-8feb-f3f7662bbaed", "chest": COVER, "hands": "9be65b57-c499-4d90-9d24-409d7855ff98", "legs": "33ce9ac0-0c63-4284-a433-3effd299a663", "feet": "6a68c4f6-37db-4c5d-9379-57b1caa2d718"},
        "pieces": [
        ("hat", "Armor_Set_SnowdriftCap", "Snowdrift Cap", "FUR_HELMET", "The bobble shows the others where to dig.",
         "WORK", [("wool", 8), ("hard_leather", 2), ("warm_padding", 1)]),
        ("chest", "Armor_Set_SnowdriftJersey", "Snowdrift Jersey", "FUR_CHEST", "Knitted by a grandmother. It does not matter whose.",
         "WORK", [("wool", 16), ("hard_leather", 5), ("warm_padding", 2), ("coal", 2)]),
        ("hands", "Armor_Set_SnowdriftGloves", "Snowdrift Gloves", "FUR_ARMS", "There was a string between them once.",
         "WORK", [("wool", 6), ("hard_leather", 2)]),
        ("legs", "Armor_Set_SnowdriftTrousers", "Snowdrift Trousers", "FUR_LEGS", "Patched at the knee, by someone who prays or weeds a great deal.",
         "WORK", [("wool", 10), ("hard_leather", 3)]),
        ("feet", "Armor_Set_SnowdriftBoots", "Snowdrift Boots", "FUR_BOOTS", "Felt, all the way through. You may take that as you like.",
         "WORK", [("wool", 8), ("hard_leather", 4)])],
        "cloak": ("Armor_Set_SnowdriftCape", "Snowdrift Cape", "Five roses in wool. It is the only garden up here. Its clasp is worn like a ring.", [("wool", 8), ("hard_leather", 2)])},
}
GLOW = {"glacierheart": ("helm", "chest", "hands", "legs", "feet"), "nightglass": ("helm", "chest", "hands", "legs", "feet"), "aurora": ("hood", "chest", "hands", "legs", "feet"), "silverhart": ("hood", "chest"), "snowdrift": ("chest",)}


def sets(work):
    for s, S in SETS.items():
        S["glow"] = GLOW[s]; S["pieces"] = [p[:5] + (work if p[5] == "WORK" else p[5],) + p[6:] for p in S["pieces"]]
        _guids(os.path.join(HERE, S["dir"], "guids.json"), [p[0] for p in S["pieces"]] + ["cloak"], ("item", "name", "desc", "recipe", "model", "material"))
    return SETS


KEYS = ("icewall", "icemace", "glassaxe", "glasssword", "chimestaff", "tuningfork", "antlerbow", "stagknife"); FIELDS = ("item", "name", "desc", "recipe", "visual", "model", "material")
_G = _guids(os.path.join(HERE, "zone5_guids.json"), KEYS, FIELDS); GUIDS = {k: {f: _G[k][f] for f in FIELDS[:5]} for k in KEYS}


def weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK):
    m = lambda k, s, f: still("../%s/glb/%s.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    r = lambda k, s, f, stem, src: skinned(stem, src, "../%s/glb/%s_rigged.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    W = [
        dict(key='icewall', debug='Weapon_Set_SomethingBelow', name='Something Below', set='Glacierheart Warden', clone='"87ffe27f-8cc8-4d05-a0d3-008bcc4b1e08"', look='SHIELD_LOOK', text='It was there when the ice was cut. Nobody has wanted to thaw it and ask.',
             model=m("icewall", "glacierheart", "shield"), edit='', perks=['retaliation', 'armor_blunt', 'armor_ice', 'power_parry', 'bash'], inputs=[('steel', 7), ('pine', 4), ('frozen_shroud', 6), ('silver', 2), ('hard_leather', 3)], icon='--tilt 0 --turn 20 --fill 0.94'),
        dict(key='icemace', debug='Weapon_Set_FirstFrost', name='First Frost', set='Glacierheart Warden', clone='MACE', look='MACE_LOOK', text='Cold hands, warm heart. This is the other way round.',
             model=m("icemace", "glacierheart", "mace"), edit='s.physicalBluntDamage = 0.8; s.magicalIceDamage = 0.2', perks=['blunt', 'ice', 'stamina_on_hit', 'vs_fell', 'heavy_handed'], inputs=[('steel', 10), ('silver', 3), ('frozen_shroud', 3), ('hard_leather', 2)], icon='--fill 1.1'),
        dict(key='glassaxe', debug='Weapon_Set_LastWord', name='Last Word', set='Nightglass Headsman', clone='HAMMER', look='HAMMER_LOOK', text='It has ended every argument it was brought to.',
             model=m("glassaxe", "nightglass", "axe"), edit='s.physicalBluntDamage = 0; s.physicalCutDamage = 1.0; s.woodDamage = 14', perks=['cut', 'crit_damage', 'merciless', 'titan_edge', 'barbarians_path'], inputs=[('obsidian', 12), ('steel', 8), ('pine', 4), ('cyclops_eye', 1), ('hard_leather', 4)], icon='--fill 1.0'),
        dict(key='glasssword', debug='Weapon_Set_SevenYears', name='Seven Years', set='Nightglass Headsman', clone='SWORD', look='SWORD_LOOK', text='Breaking it is seven years of bad luck. Being hit by it is over much sooner.',
             model=m("glasssword", "nightglass", "sword"), edit='s.physicalCutDamage = 1.0', perks=['cut', 'crit_chance', 'merciless', 'crit_damage', 'health_leech'], inputs=[('obsidian', 8), ('steel', 5), ('amethyst', 2), ('hard_leather', 3)], icon='--fill 1.0'),
        dict(key='chimestaff', debug='Weapon_Set_Evensong', name='Evensong', set='Aurora Cantor', clone='"%s"' % STAFF, look='"%s"' % STAFF_LOOK, text='A crescent that caught the light one night and would not let it down.',
             model=r("chimestaff", "aurora", "staff", "wpn_staff_01", "43c7c65e-3e1d-41a0-87c7-68a950622129"), edit='', perks=['mana_on_hit', 'max_mana', 'crit_chance_magic', 'mana_currents', 'blood_magic'], inputs=[('pine', 5), ('silver', 8), ('amethyst', 6), ('silver_dust', 3)], icon='--fill 1.0'),
        dict(key='tuningfork', debug='Weapon_Set_PerfectPitch', name='Perfect Pitch', set='Aurora Cantor', clone=balance.wand("ice", LEVEL), look='"%s"' % ICE_WAND_LOOK, text='Strike it once and everything in the room is in tune, or in pieces.',
             model=r("tuningfork", "aurora", "wand", "wpn_wand_01", "77940b81-9744-4e97-a0ce-33873ece5699"), edit='', perks=['ice', 'mana_on_hit', 'crit_chance_magic', 'wand_mastery', 'quick_charge'], inputs=[('silver', 5), ('amethyst', 4), ('frozen_shroud', 2), ('pine', 1)], icon='--fill 1.0'),
        dict(key='antlerbow', debug='Weapon_Set_TwelveTines', name='Twelve Tines', set='Silverhart Strider', clone='BOW', look='BOW_LOOK', text='The stag shed them in spring and has not asked for them back.',
             model=r("antlerbow", "silverhart", "bow", "wpn_bow_01", "cecf1fb9-dc4b-4493-a3c4-2a91479ce819"), edit='', perks=['pierce', 'crit_chance_ranged', 'ice', 'reaping', 'marksman'], inputs=[('pine', 6), ('giant_bones', 6), ('silver', 5), ('hard_leather', 3)], icon='--fill 1.0'),
        dict(key='stagknife', debug='Weapon_Set_Silverleaf', name='Silverleaf', set='Silverhart Strider', clone='SWORD', look='SWORD_LOOK', text='It falls as quietly as the other kind.',
             model=m("stagknife", "silverhart", "knife"), edit='d.dmgMod = 0.85; d.speedMod = 1.15; s.physicalCutDamage = 0.9; s.magicalIceDamage = 0.1', perks=['cut', 'ice', 'crit_chance', 'backstab', 'sneak'], inputs=[('silver', 5), ('giant_bones', 2), ('hard_leather', 2)], icon='--fill 1.0')]
    return [dict(w, level=LEVEL) for w in W]
