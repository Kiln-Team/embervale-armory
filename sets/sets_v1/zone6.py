"""Zone 6, the Veilwater Basin: the rows of its five sets for gen_pack.py (WEAPONS) and armour.py (SETS), as in their tables (see zone5.py).
Weapon GUIDs: zone6_guids.json (made once, fixed, never reused); armour GUIDs: ../<set>/guids.json."""
import os
import balance
from balance import guids as _guids
HERE = os.path.dirname(os.path.abspath(__file__)); LEVEL = 43; COVER = "c893951e-6576-40f5-a190-5e170f54aca7"      # hides the body under the whole garment
LIGHTNING_WAND = "5697f607-07ab-4766-b115-2763f84ad043"; LIGHTNING_WAND_LOOK = "df4eadba-757e-42b6-98c2-5b5a690c7b72"      # the game's lightning wand: its cast, its bolt and its own effect
MATS = {"steel": "f9d724e3-ca51-4f3c-b2ed-ceeab9ada2c5",
        "gold": "4effdf27-6e85-42c9-b946-b5669bb3c816",
        "gold_dust": "48e486e8-406a-47c0-b972-e64ffff5cc2d",
        "aquamarine": "a433ccca-7d3c-45d5-9767-5c2a217e1bbc",
        "pearl": "6b3eb3d4-49fc-4ab1-8ab3-2fe5851292e3",
        "nacre": "1e182425-a89f-4e93-bb17-489b11ff9d29",
        "reptile_leather": "074af61a-7bb8-4612-8df4-3ef1006cab74",
        "lizard_scales": "37294ea9-5c13-492a-a5a5-d88d331eb6bb",
        "lizard_teeth": "a374541e-dbae-4acb-9f50-2813241c53b2",
        "lizard_claws": "1728ccce-554d-4f34-ba16-cf0c0a41fd29",
        "fish_teeth": "31aeb195-12dc-4c02-9919-8b7d0e9a1ae5",
        "fish_bones": "5a05aae2-3f44-4561-a6e2-1bd5e5b1ffbb",
        "electric_organ": "0ab8581d-7db0-450a-b70e-5ad2db6a268b",
        "bristles": "c9f5722c-b3a1-40e4-8bf9-0582a459ab6f",
        "palm_leaves": "5b587ad5-8b63-4041-8a6f-90f72eb7ae5a",
        "reed": "2800f707-8a8d-4b66-bfac-447c800983a6",
        "bamboo": "4fbdd564-096b-4c56-be91-7b684196d425",
        "tropical": "bb19e0b5-a468-4fb7-b7d8-f17bafb1332b",
        "orange_fabric": "9b17dbd6-24ca-4c15-ab24-4de9b59e227a",
        "wisteria": "d3101bc3-ca07-4ee3-a315-f30244d19e18",
        "daylily": "24a0a8e7-d912-4fc7-b37c-19487d4d8746",
        "gleam_root": "e39e09fb-0de1-4f01-a381-660175552c4b",
        "shroud_heart": "048076d6-ee60-4869-a219-dcc76448d806"}


SETS = {
    "regent": {"dir": "../regent", "name": "Drowned Regent", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ('helm', "Armor_Set_RegentCrown", "Regent Crown", '"b835584e-7dc6-444d-9212-27bd4ba9498e"', "The palace sank. The crown did not think that was a reason to stop.",
         ["health_recharge", "armor_blunt", "retaliation", "max_health", "stamina"], [('gold', 2), ('steel', 2), ('nacre', 4), ('pearl', 3), ('reptile_leather', 2)]),
        ('chest', "Armor_Set_RegentCuirass", "Regent Cuirass", '"09fc5ec2-cb5d-4443-9e34-2fc25db38cff"', "There is a pearl where the heart was. It took a long time to grow over it.",
         ["max_health", "armor_blunt", "retaliation", "health_recharge", "veteran"], [('gold', 4), ('steel', 3), ('nacre', 8), ('pearl', 4), ('reptile_leather', 8)]),
        ('hands', "Armor_Set_RegentGauntlets", "Regent Gauntlets", '"49848886-ecf9-48c9-966c-85b86af3885d"', "The coral lets go if you ask in the old language. Nobody speaks it.",
         ["max_health", "armor_cut", "retaliation", "heavy_handed", "power_parry"], [('gold', 1), ('steel', 2), ('nacre', 3), ('reptile_leather', 3)]),
        ('legs', "Armor_Set_RegentLegplates", "Regent Legplates", '"3c84d38f-cd2e-4807-861d-52e28e7aeb3f"', "Barnacles count as decorations at court.",
         ["max_health", "armor_cut", "retaliation", "health_recharge", "athlete"], [('gold', 1), ('steel', 2), ('reptile_leather', 6), ('palm_leaves', 6)]),
        ('feet', "Armor_Set_RegentSabatons", "Regent Sabatons", '"85c7bc9a-4a5c-40ee-95e1-05e8d03a2380"', "They have walked every step of the way up.",
         ["health_recharge", "armor_fog", "stamina", "retaliation", "warriors_path"], [('gold', 1), ('steel', 2), ('nacre', 3), ('reptile_leather', 3)])],
        "cloak": ("Armor_Set_RegentMantle", "Regent Mantle", "Red coral, a string of pearls let go, and the waves closing over both. Its clasp is worn like a ring.", [('palm_leaves', 10), ('gold_dust', 4), ('pearl', 2)])},
    "lanternjaw": {"dir": "../lanternjaw", "name": "Lanternjaw Reaver", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ('helm', "Armor_Set_LanternjawHelm", "Lanternjaw Helm", '"8adbdbb9-8455-499c-a131-27c014f4504e"', "Follow the light. That is what the light is for.",
         ["crit_chance", "armor_blunt", "merciless", "stamina", "blood_rage"], [('lizard_scales', 8), ('fish_teeth', 8), ('reptile_leather', 4), ('aquamarine', 2)]),
        ('chest', "Armor_Set_LanternjawHarness", "Lanternjaw Harness", '"c2b96965-ac17-4360-b740-a651e2006506"', "Wet when it was made, and it has never quite dried.",
         ["crit_damage", "armor_cut", "max_health", "barbarians_path", "brute"], [('lizard_scales', 14), ('reptile_leather', 10), ('steel', 6), ('fish_teeth', 10), ('shroud_heart', 1)]),
        ('hands', "Armor_Set_LanternjawClaws", "Lanternjaw Claws", '"6f58b794-598f-48d1-a44c-57e528315606"', "Shake hands from a distance.",
         ["crit_damage", "armor_cut", "stamina", "slasher", "heavy_handed"], [('lizard_scales', 5), ('reptile_leather', 4), ('lizard_claws', 4)]),
        ('legs', "Armor_Set_LanternjawLeggings", "Lanternjaw Leggings", '"13c441d1-96b8-419f-bca7-fbe1c4664f5d"', "The small lights are for company.",
         ["max_health", "armor_blunt", "stamina", "vs_wildlife", "athlete"], [('lizard_scales', 7), ('reptile_leather', 6), ('steel', 2)]),
        ('feet', "Armor_Set_LanternjawBoots", "Lanternjaw Boots", '"5c3b0bf7-4e63-4ec9-a7b7-bf279c409bc2"', "Good on wet rock. Better on whoever is lying on it.",
         ["recharge_stamina", "armor_blunt", "stamina", "warriors_path", "runner"], [('lizard_scales', 4), ('reptile_leather', 5), ('fish_teeth', 4)])],
        "cloak": ("Armor_Set_LanternjawCloak", "Lanternjaw Cloak", "Something very large, drawn from memory by someone who swam faster. Its clasp is worn like a ring.", [('reptile_leather', 8), ('gleam_root', 4), ('fish_bones', 3)])},
    "moonjelly": {"dir": "../moonjelly", "name": "Moonjelly Tidesinger", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ('helm', "Armor_Set_TidesingerBell", "Tidesinger Bell", '"357ba04e-0504-4e3f-9fcb-b21aa49ec57c"', "It has no brain of its own. It says it does not miss one.",
         ["crit_chance_magic", "armor_blunt", "max_mana", "recharge_mana", "wizard"], [('wisteria', 6), ('aquamarine', 4), ('nacre', 3), ('gleam_root', 4)]),
        ('chest', "Armor_Set_TidesingerRobe", "Tidesinger Robe", '"786c9da6-f332-4c79-bf4c-c5487c634723"', "The colours come and go with the tide, also inland.",
         ["max_mana", "armor_blunt", "recharge_mana", "crit_damage", "life_essences"], [('palm_leaves', 14), ('wisteria', 8), ('aquamarine', 6), ('pearl', 4)]),
        ('hands', "Armor_Set_TidesingerSleeves", "Tidesinger Sleeves", '"fe18548a-bfc6-4c95-8bf6-d187e57459f3"', "They sting only strangers.",
         ["crit_chance_magic", "armor_cut", "recharge_mana", "quick_charge", "mana_currents"], [('palm_leaves', 6), ('wisteria', 4), ('aquamarine', 2)]),
        ('legs', "Armor_Set_TidesingerTrousers", "Tidesinger Trousers", '"65ef80a8-f2a6-428b-93bf-a29b1a9f036b"', "Cut for someone who mostly floats.",
         ["max_mana", "armor_blunt", "stamina", "vitality_surge", "shroud_resistance"], [('palm_leaves', 9), ('wisteria', 4), ('gold', 2)]),
        ('feet', "Armor_Set_TidesingerSlippers", "Tidesinger Slippers", '"dc559217-4382-44e1-b132-87f13c48a03a"', "For walking along the bottom and looking up.",
         ["recharge_mana", "armor_cut", "recharge_stamina", "shroud_filter", "runner"], [('reptile_leather', 4), ('palm_leaves', 4), ('aquamarine', 2)])],
        "cloak": ("Armor_Set_TidesingerCloak", "Tidesinger Cloak", "One long song, and all the threads it trails behind it. Its clasp is worn like a ring.", [('palm_leaves', 10), ('wisteria', 6), ('pearl', 2)])},
    "glasswing": {"dir": "../glasswing", "name": "Glasswing Skirmisher", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ('helm', "Armor_Set_GlasswingHelm", "Glasswing Helm", '"c557edb9-3200-445a-adb3-a4f563a4fc52"', "It sees everything thirty thousand times. You still only have the one arrow.",
         ["crit_chance_ranged", "armor_cut", "recharge_stamina", "stamina", "fatal_precision"], [('gold', 3), ('lizard_scales', 5), ('aquamarine', 4), ('bamboo', 3)]),
        ('chest', "Armor_Set_GlasswingHarness", "Glasswing Harness", '"a357d5d7-df99-469b-aa39-82648c571371"', "The wings do not carry you. They only make you sure that they might.",
         ["stamina", "armor_blunt", "recharge_stamina", "ranger", "vitality_surge"], [('bamboo', 10), ('lizard_scales', 8), ('reptile_leather', 6), ('aquamarine', 4), ('gold', 4)]),
        ('hands', "Armor_Set_GlasswingBracers", "Glasswing Bracers", '"0055651f-7165-4d2c-848a-4ec93f9c6ef7"', "Four wings on the back, two on the arms. The tailor was paid by the wing.",
         ["crit_chance_ranged", "armor_cut", "stamina", "recharge_stamina", "marksman"], [('bamboo', 4), ('reptile_leather', 4), ('lizard_scales', 3)]),
        ('legs', "Armor_Set_GlasswingLeggings", "Glasswing Leggings", '"d0848ea7-c405-46dc-ad3c-bdfda4f2809d"', "Bamboo bends. That is the whole lesson.",
         ["stamina", "armor_blunt", "sneak", "blessed_arrows", "swiftshot"], [('bamboo', 6), ('reptile_leather', 5), ('palm_leaves', 4)]),
        ('feet', "Armor_Set_GlasswingBoots", "Glasswing Boots", '"249fbeff-c753-4604-ac78-6cf1a4d9994e"', "They hardly touch the water.",
         ["recharge_stamina", "armor_cut", "vs_wildlife", "stamina", "runner"], [('bamboo', 3), ('reptile_leather', 5), ('lizard_scales', 3)])],
        "cloak": ("Armor_Set_GlasswingCloak", "Glasswing Cloak", "One summer over the reeds, which for its kind is a lifetime. Its clasp is worn like a ring.", [('reed', 10), ('gold_dust', 3), ('reptile_leather', 2)])},
    "lilypad": {"dir": "../lilypad", "name": "Lilypad Warden", "head": "hat", "level": LEVEL, "work": .16, "rare": None,
        "masks": {"hat": "d60d3c92-549f-4450-8feb-f3f7662bbaed", "chest": COVER, "hands": "9be65b57-c499-4d90-9d24-409d7855ff98", "legs": "33ce9ac0-0c63-4284-a433-3effd299a663", "feet": "6a68c4f6-37db-4c5d-9379-57b1caa2d718"},
        "pieces": [
        ('hat', "Armor_Set_LilypadHat", "Lilypad Hat", "FUR_HELMET", "The frog came with it and would like to be consulted.",
         "WORK", [('palm_leaves', 8), ('daylily', 4), ('reptile_leather', 1)]),
        ('chest', "Armor_Set_LilypadJacket", "Lilypad Jacket", "FUR_CHEST", "Reed on the outside, cotton on the inside, rain on the way.",
         "WORK", [('palm_leaves', 14), ('reed', 12), ('bamboo', 3), ('reptile_leather', 3)]),
        ('hands', "Armor_Set_LilypadGloves", "Lilypad Gloves", "FUR_ARMS", "For pulling things out of ponds that want to stay there.",
         "WORK", [('palm_leaves', 5), ('reptile_leather', 3)]),
        ('legs', "Armor_Set_LilypadTrousers", "Lilypad Trousers", "FUR_LEGS", "Rolled up in spring and never rolled down again.",
         "WORK", [('palm_leaves', 9), ('reptile_leather', 3)]),
        ('feet', "Armor_Set_LilypadWaders", "Lilypad Waders", "FUR_BOOTS", "Dry on the inside until the moment they are not.",
         "WORK", [('reptile_leather', 6), ('palm_leaves', 4)])],
        "cloak": ("Armor_Set_LilypadCape", "Lilypad Cape", "A whole pond in thread, and one frog. The frog has noticed. Its clasp is worn like a ring.", [("reed", 8), ("palm_leaves", 4)])},
}
GLOW = {"regent": ("helm", "chest", "hands", "legs", "feet"), "lanternjaw": ("helm", "chest", "hands", "legs", "feet"), "moonjelly": ("helm", "chest", "hands", "legs", "feet"), "glasswing": ("helm", "chest", "hands", "legs", "feet"), "lilypad": ("hat", "chest")}


def sets(work):
    for s, S in SETS.items():
        S["glow"] = GLOW[s]; S["pieces"] = [p[:5] + (work if p[5] == "WORK" else p[5],) + p[6:] for p in S["pieces"]]
        _guids(os.path.join(HERE, S["dir"], "guids.json"), [p[0] for p in S["pieces"]] + ["cloak"], ("item", "name", "desc", "recipe", "model", "material"))
    return SETS


KEYS = ("clamshield", "anchormace", "sawfish", "gaff", "jellystaff", "coralwand", "wingbow", "darner"); FIELDS = ("item", "name", "desc", "recipe", "visual", "model", "material")
_G = _guids(os.path.join(HERE, "zone6_guids.json"), KEYS, FIELDS); GUIDS = {k: {f: _G[k][f] for f in FIELDS[:5]} for k in KEYS}


def weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK):
    m = lambda k, s, f: still("../%s/glb/%s.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    r = lambda k, s, f, stem, src: skinned(stem, src, "../%s/glb/%s_rigged.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    W = [
        dict(key='clamshield', debug='Weapon_Set_ShutTheDoor', name='Shut the Door', set='Drowned Regent', clone='"c968578c-c398-40f4-9dcc-7445be4a7217"', look='SHIELD_LOOK', text='Half of a door that opened once every hundred years. The other half is still waiting.',
             model=m("clamshield", "regent", "shield"), edit='', perks=['retaliation', 'armor_blunt', 'armor_cut', 'power_parry', 'bash'], inputs=[('nacre', 12), ('gold', 3), ('steel', 5), ('pearl', 3), ('reptile_leather', 3)], icon='--tilt 0 --turn 20 --fill 0.94'),
        dict(key='anchormace', debug='Weapon_Set_HoldFast', name='Hold Fast', set='Drowned Regent', clone='MACE', look='MACE_LOOK', text='The ship is gone. The anchor held.',
             model=m("anchormace", "regent", "mace"), edit='', perks=['blunt', 'stamina_on_hit', 'vs_fell', 'health_on_hit', 'heavy_handed'], inputs=[('steel', 9), ('gold', 5), ('nacre', 2), ('reptile_leather', 2)], icon='--fill 1.05'),
        dict(key='sawfish', debug='Weapon_Set_LongMeal', name='Long Meal', set='Lanternjaw Reaver', clone='HAMMER', look='HAMMER_LOOK', text='It does not cut so much as chew.',
             model=m("sawfish", "lanternjaw", "sawfish"), edit='s.physicalBluntDamage = 0; s.physicalCutDamage = 1.0; s.woodDamage = 15', perks=['cut', 'crit_damage', 'merciless', 'titan_edge', 'barbarians_path'], inputs=[('fish_bones', 10), ('fish_teeth', 14), ('steel', 6), ('reptile_leather', 4), ('shroud_heart', 1)], icon='--fill 1.0'),
        dict(key='gaff', debug='Weapon_Set_Landlubber', name='Landlubber', set='Lanternjaw Reaver', clone='SWORD', look='SWORD_LOOK', text='Named for what is usually on the end of it.',
             model=m("gaff", "lanternjaw", "gaff"), edit='s.physicalCutDamage = 1.0', perks=['cut', 'crit_chance', 'merciless', 'crit_damage', 'health_leech'], inputs=[('steel', 7), ('fish_teeth', 6), ('gold', 3), ('reptile_leather', 3)], icon='--fill 1.0'),
        dict(key='jellystaff', debug='Weapon_Set_SlowMoon', name='Slow Moon', set='Moonjelly Tidesinger', clone='"%s"' % STAFF, look='"%s"' % STAFF_LOOK, text='It was caught, says the staff. It got on, says the jelly.',
             model=r("jellystaff", "moonjelly", "staff", "wpn_staff_01", "43c7c65e-3e1d-41a0-87c7-68a950622129"), edit='', perks=['mana_on_hit', 'max_mana', 'crit_chance_magic', 'mana_currents', 'blood_magic'], inputs=[('bamboo', 5), ('gold', 6), ('aquamarine', 6), ('wisteria', 4)], icon='--fill 1.0'),
        dict(key='coralwand', debug='Weapon_Set_TouchNothing', name='Touch Nothing', set='Moonjelly Tidesinger', clone=balance.wand("lightning", LEVEL), look='"%s"' % LIGHTNING_WAND_LOOK, text='Good advice for anyone who dives. Better advice for anyone near this.',
             model=r("coralwand", "moonjelly", "wand", "wpn_wand_01", "77940b81-9744-4e97-a0ce-33873ece5699"), edit='', perks=['lightning', 'mana_on_hit', 'crit_chance_magic', 'wand_mastery', 'quick_charge'], inputs=[('nacre', 3), ('pearl', 2), ('electric_organ', 2), ('gold', 3)], icon='--fill 1.0'),
        dict(key='wingbow', debug='Weapon_Set_MayflySeason', name='Mayfly Season', set='Glasswing Skirmisher', clone='BOW', look='BOW_LOOK', text='It is short. Make it count.',
             model=r("wingbow", "glasswing", "bow", "wpn_bow_01", "cecf1fb9-dc4b-4493-a3c4-2a91479ce819"), edit='', perks=['pierce', 'crit_chance_ranged', 'poisons', 'reaping', 'marksman'], inputs=[('bamboo', 10), ('aquamarine', 4), ('gold', 4), ('reptile_leather', 3)], icon='--fill 1.0'),
        dict(key='darner', debug='Weapon_Set_DarningNeedle', name='Darning Needle', set='Glasswing Skirmisher', clone='SWORD', look='SWORD_LOOK', text='It sews up the mouths of liars, the children say. It has never been that patient.',
             model=m("darner", "glasswing", "knife"), edit='d.dmgMod = 0.85; d.speedMod = 1.15; s.physicalCutDamage = 1.0', perks=['cut', 'poisons', 'crit_chance', 'backstab', 'sneak'], inputs=[('gold', 4), ('lizard_scales', 4), ('bamboo', 2), ('aquamarine', 1)], icon='--fill 1.0')]
    return [dict(w, level=LEVEL) for w in W]
