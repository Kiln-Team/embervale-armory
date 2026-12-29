"""The sets' armour for gen_pack.py: five pieces and a cloak for each of the four sets. GUIDs are in
../<set>/guids.json: fixed, never reused."""
import json
import os
import re
import balance
import bonus as set_bonus

import zone3
import zone4
import zone5
import zone6, endgame

HERE = os.path.dirname(os.path.abspath(__file__))
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from duskswallow import pack as duskswallow      # the Dusk Swallow, from 0.26.0 on (../duskswallow/pack.py)
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from unlithour import pack as unlithour      # the Lady of the Unlit Hour, from 0.26.0 on (../unlithour/pack.py)
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from ivoryrook import pack as ivoryrook      # the Ivory Rook, from 0.26.0 on (../ivoryrook/pack.py)
D = "../../export_2026-12-23_armor/models/armor_w_ear_tank_01_"
CHEST_SRC, HEAD_SRC = "59783085-bfbd-40d9-b546-05d66f2f9204", "a3cfe6ce-757c-4a9a-ac61-2610cf3ed331"
DONOR = "4c5df886-5a06-4a86-a4a8-c4d26ccad2fa"               # a game material with an emissive image
SECOND = {"hands": "6004de66-93e5-4714-a172-e287fb387480", "feet": "201a5163-bc9b-48f2-b4b0-1285e5930d14", "legs": "201a5163-bc9b-48f2-b4b0-1285e5930d14"}
# trousers with a look of the game's: whose item picture shows that look (the item they copy may look different)
LOOK_OF = {"384fdbe5-5eff-415d-b443-8306eaa36ebd": "8be9dc44-ae09-48a0-96ca-3c66c231552f", "98df6951-3f67-40dc-9eca-db48a8307d2f": "33ce9ac0-0c63-4284-a433-3effd299a663",
           "0fb69562-8b02-44fd-bef9-4b3c755ba41c": "5b222104-595e-472d-a539-9780a5147b9c", "86fe1c75-5d41-4d79-99a2-78daecd31937": "ac748deb-2534-4abc-b248-45b85bb3c9a2"}
# the plain shirt under a robe or coat (undershirt.py) wears the cloth of another set's chest
UNDER = {"greenwood": "tuskreaver", "sporecap": "harvest"}

WORK = ["lumberjack", "mason", "prospector", "max_health", "stamina"]

# per set: the word of the texts, the trousers' game look, which pieces glow, the armour (key, debug name, name, the item
# it copies, text, perks, materials) and the cloak
SETS = {
    "noonlion": {
        "dir": "../noon_lion", "name": "Noon Lion", "head": "helm", "shown_level": 5,      # the game has no tank pieces in T1: these are T2's, their level line as on the zone's other armour
        "glow": ("helm", "chest", "hands", "feet"),
        "legs": "384fdbe5-5eff-415d-b443-8306eaa36ebd",      # the game's tank trousers, under fauld and greaves
        "pieces": [
            ("helm", "Armor_Set_NoonLionHelm", "Noon Lion Helm", '"9925a2bc-451a-4147-b28a-98c114eda76d"', "A lion's stare in steel, maned with the sun.",
             ["health_recharge", "armor_fire", "retaliation", "max_health", "stamina"], [("sheets", 2), ("fur", 1), ("nails", 4), ("resin", 2), ("charcoal", 3)]),
            ("chest", "Armor_Set_NoonLionCuirass", "Noon Lion Cuirass", '"67f4ed8f-2e15-444e-afc2-a3b0cd276c5a"', "A sun on the breast, a lion on each shoulder. Both look for a fight.",
             ["max_health", "armor_fire", "retaliation", "health_recharge", "veteran"], [("sheets", 3), ("fur", 5), ("cloth", 6), ("nails", 6), ("string", 4)]),
            ("hands", "Armor_Set_NoonLionGauntlets", "Noon Lion Gauntlets", '"e15c69bb-86ca-4546-945f-80aa9369163f"', "Rays of beaten metal stand up behind each fist.",
             ["max_health", "armor_cut", "retaliation", "heavy_handed", "power_parry"], [("sheets", 1), ("fur", 3), ("cloth", 2), ("nails", 4), ("string", 3)]),
            ("legs", "Armor_Set_NoonLionLeggings", "Noon Lion Leggings", '"50ca6bf7-fc2e-437e-8392-e5c52faa4385"', "Quilted, so that the plates above them do not bite.",
             ["max_health", "armor_cut", "retaliation", "health_recharge", "athlete"], [("sheets", 1), ("fur", 3), ("cloth", 4), ("string", 6), ("resin", 2)]),
            ("feet", "Armor_Set_NoonLionGreaves", "Noon Lion Greaves", '"d54dc09b-1a38-47c6-b936-ee786a2a94e0"', "Two more lions, for whoever has been knocked down.",
             ["health_recharge", "armor_fire", "retaliation", "max_health", "warriors_path"], [("sheets", 1), ("fur", 3), ("nails", 6), ("resin", 2), ("charcoal", 3)]),
        ],
        "cloak": ("Armor_Set_NoonLionCloak", "Noon Lion Cloak", "Red wool, a lion's mask in gold thread, and a hem that never quite stopped burning. Its clasp is worn like a ring.",
                  [("cloth", 6), ("string", 4), ("fur", 2)]),
    },
    "greenwood": {
        "dir": "../greenwood", "name": "Greenwood Stalker", "head": "hood", "glow": ("hood",),
        "legs": "98df6951-3f67-40dc-9eca-db48a8307d2f",      # the game's first archer trousers
        "masks": {"chest": "c893951e-6576-40f5-a190-5e170f54aca7"},                     # the garment covers the collar, the waist and the arms: none of the body under it
        "pieces": [
            ("hood", "Armor_Set_GreenwoodHood", "Greenwood Hood", '"06fb4ada-90f0-406d-a5c0-61a5358de435"', "The stag looks back at whoever hunts in its wood.",
             ["recharge_stamina", "armor_cut", "stamina", "fatal_precision", "puncture"], [("fur", 3), ("twigs", 12), ("string", 4), ("bones", 3)]),
            ("chest", "Armor_Set_GreenwoodCoat", "Greenwood Coat", '"d99e3278-bd46-4e16-862a-23ebea3649f7"', "Leaf over leaf, sewn on leather. Stand still, and there is nobody there.",
             ["stamina", "armor_blunt", "recharge_stamina", "ranger", "vitality_surge"], [("fur", 6), ("twigs", 20), ("string", 8), ("resin", 6)]),
            ("hands", "Armor_Set_GreenwoodBracers", "Greenwood Bracers", '"3497a9e7-bdc0-4743-8747-1a0d8509a78d"', "Living roots hold the leather. They tighten when the bow is drawn.",
             ["crit_chance_ranged", "armor_cut", "stamina", "recharge_stamina", "marksman"], [("fur", 2), ("twigs", 8), ("string", 4), ("resin", 2)]),
            ("legs", "Armor_Set_GreenwoodLeggings", "Greenwood Leggings", '"33ce9ac0-0c63-4284-a433-3effd299a663"', "Soft leather that makes no sound in dry leaves.",
             ["stamina", "armor_blunt", "sneak", "blessed_arrows", "swiftshot"], [("fur", 4), ("string", 6), ("resin", 2)]),
            ("feet", "Armor_Set_GreenwoodGreaves", "Greenwood Greaves", '"785adc95-e37f-433c-b6ea-162e22730135"', "Carved stags at the knee, for sure feet on roots and scree.",
             ["recharge_stamina", "armor_cut", "vs_wildlife", "stamina", "runner"], [("fur", 3), ("twigs", 8), ("string", 3), ("resin", 3)]),
        ],
        "cloak": ("Armor_Set_GreenwoodCloak", "Greenwood Cloak", "A fall of oak leaves that never wither all the way. Its clasp is worn like a ring.",
                  [("cloth", 4), ("twigs", 16), ("string", 6)]),
    },
    "wolfskin": {
        "dir": "../wolfskin", "name": "Wolfskin Berserker", "head": "pelt", "glow": ("pelt",),
        "legs": "0fb69562-8b02-44fd-bef9-4b3c755ba41c",      # the game's fur trousers
        # the body stays in sight: the hide masks of an open hood, the rags, the fur mitts and the fur trousers
        "masks": {"pelt": "d576b7e8-b4bd-472d-bd1a-ea91dd39cd1b", "chest": "69f38675-0753-4b10-b4a3-8ce9bf626129",
                  "hands": "507e9745-e068-41b3-be43-336383174dff", "legs": "5b222104-595e-472d-a539-9780a5147b9c"},
        "pieces": [
            ("pelt", "Armor_Set_WolfskinPelt", "Wolfskin Pelt", "HELMET", "Its jaws close over your brow. Its eyes have not gone out.",
             ["crit_chance", "armor_blunt", "health_recharge", "stamina", "blood_rage"], [("fur", 6), ("bones", 6), ("string", 4), ("resin", 2)]),
            ("chest", "Armor_Set_WolfskinVest", "Wolfskin Vest", "CHEST", "Hide, bone and belts. Armour enough for whoever strikes first.",
             ["crit_damage", "armor_cut", "max_health", "barbarians_path", "brute"], [("fur", 10), ("bones", 8), ("string", 6), ("scraps", 4)]),
            ("hands", "Armor_Set_WolfskinBracers", "Wolfskin Bracers", "ARMS", "Three claws on each arm, in case the axes are not enough.",
             ["merciless", "armor_cut", "stamina", "slasher", "heavy_handed"], [("fur", 4), ("bones", 6), ("string", 4), ("scraps", 2)]),
            ("legs", "Armor_Set_WolfskinLeggings", "Wolfskin Leggings", "LEGS", "Fur on the outside, scars on the inside.",
             ["max_health", "armor_blunt", "stamina", "vs_wildlife", "athlete"], [("fur", 8), ("string", 6), ("resin", 2)]),
            ("feet", "Armor_Set_WolfskinGreaves", "Wolfskin Greaves", "BOOTS", "Iron muzzles at the knee. They bite what you kneel on.",
             ["recharge_stamina", "armor_blunt", "stamina", "warriors_path", "runner"], [("fur", 5), ("bones", 6), ("scraps", 4), ("string", 4)]),
        ],
        "cloak": ("Armor_Set_WolfskinCloak", "Wolfskin Cloak", "The rest of the wolf. Its clasp is worn like a ring.",
                  [("fur", 10), ("string", 6), ("bones", 2)]),
    },
    "sporecap": {
        "dir": "../sporecap", "name": "Sporecap Seer", "head": "cap", "glow": ("cap", "chest", "hands", "feet"),
        "legs": "86fe1c75-5d41-4d79-99a2-78daecd31937",      # the game's first wizard trousers
        "masks": {"chest": "c893951e-6576-40f5-a190-5e170f54aca7"},                     # the garment covers the collar, the waist and the arms: none of the body under it
        "pieces": [
            ("cap", "Armor_Set_SporecapHat", "Sporecap Hat", '"43bd822b-734d-4830-b2e0-37c5b28872c3"', "It grew there. After a while it began to answer.",
             ["crit_chance_magic", "armor_fog", "max_mana", "shroud_filter", "healer"], [("spores", 6), ("mycelium", 4), ("cloth", 4), ("string", 4)]),
            ("chest", "Armor_Set_SporecapRobe", "Sporecap Robe", '"3f94668d-9e28-48b3-97e3-ff0bb828f759"', "Old linen, well watered. Do not wash it.",
             ["max_mana", "armor_blunt", "recharge_mana", "life_essences", "wizard"], [("cloth", 10), ("mycelium", 6), ("spores", 6), ("string", 6)]),
            ("hands", "Armor_Set_SporecapBracers", "Sporecap Bracers", '"00106bd2-9e3b-45e0-8370-1c225d4fdca4"', "The gills open when a spell is near.",
             ["crit_chance_magic", "armor_cut", "recharge_mana", "mana_currents", "quick_charge"], [("cloth", 4), ("mycelium", 3), ("spores", 4), ("string", 2)]),
            ("legs", "Armor_Set_SporecapLeggings", "Sporecap Leggings", '"ac748deb-2534-4abc-b248-45b85bb3c9a2"', "Damp at the knees, always.",
             ["max_mana", "armor_blunt", "stamina", "resist_poison", "dark_arts"], [("cloth", 6), ("mycelium", 3), ("string", 4)]),
            ("feet", "Armor_Set_SporecapGreaves", "Sporecap Greaves", '"37c7953e-1788-4c88-b45a-5c4ccc7406ee"', "Where they stand for long, something comes up.",
             ["recharge_mana", "armor_cut", "recharge_stamina", "shroud_resistance", "runner"], [("cloth", 4), ("mycelium", 3), ("spores", 3), ("string", 3)]),
        ],
        "cloak": ("Armor_Set_SporecapCloak", "Sporecap Cloak", "A veil of threads that is still growing. Its clasp is worn like a ring.",
                  [("cloth", 5), ("mycelium", 6), ("spores", 4)]),
    },
    # ---- zone 2: the Deep Woods
    "fenstalker": {
        "dir": "../fenstalker", "name": "Indigo Fen Stalker", "head": "hood", "glow": ("hood", "chest", "hands"), "level": 13,
        "pieces": [
            ("hood", "Armor_Set_FenstalkerHood", "Fen Stalker Hood", '"f9f5c495-e840-467b-8bc4-d0309bcd75c9"', "A crest of fen lizard scales, and a veil against the damp. Only the eyes are left to trust.",
             ["crit_chance_ranged", "armor_cut", "recharge_stamina", "stamina", "fatal_precision"], [("scales", 4), ("linen", 4), ("indigo", 3)]),
            ("chest", "Armor_Set_FenstalkerCoat", "Fen Stalker Coat", '"8269a027-8c1e-4515-b5e7-c89f24699291"', "Dyed the blue of deep water. The seams hold a little glow dust, for the way home.",
             ["stamina", "armor_blunt", "recharge_stamina", "ranger", "vitality_surge"], [("scales", 10), ("linen", 6), ("indigo", 8), ("copper", 2)]),
            ("hands", "Armor_Set_FenstalkerBracers", "Fen Stalker Bracers", '"456c0c6e-6353-4565-87fb-6332ff6da22a"', "Scale over scale down to the knuckles. Nothing catches on the string.",
             ["crit_chance_ranged", "armor_cut", "stamina", "recharge_stamina", "marksman"], [("scales", 5), ("linen", 2), ("indigo", 2)]),
            ("legs", "Armor_Set_FenstalkerTrousers", "Fen Stalker Trousers", '"4f4cb5f3-550a-49b0-bddb-11200092c639"', "Waxed linen, bound at the knee. They have been wet before.",
             ["stamina", "armor_blunt", "sneak", "blessed_arrows", "swiftshot"], [("scales", 5), ("linen", 6), ("indigo", 3)]),
            ("feet", "Armor_Set_FenstalkerBoots", "Fen Stalker Boots", '"4fa5df01-ae27-4646-90e4-897cb6f08f52"', "Wrapped so tightly that the mud gives them back.",
             ["recharge_stamina", "armor_cut", "vs_wildlife", "stamina", "runner"], [("scales", 4), ("linen", 4), ("copper", 1)]),
        ],
        "cloak": ("Armor_Set_FenstalkerCloak", "Fen Stalker Cloak", "Scales down to the knee, and a fin that rises when the wind does. Its clasp is worn like a ring.",
                  [("linen", 6), ("indigo", 6), ("scales", 2)]),
    },
    "copperwarden": {
        "dir": "../copperwarden", "name": "Copper Warden", "head": "hat", "glow": ("hat",), "work": .08, "rare": None, "level": 13,
        "legs": "98df6951-3f67-40dc-9eca-db48a8307d2f",
        "masks": {"hat": "d60d3c92-549f-4450-8feb-f3f7662bbaed", "chest": "c893951e-6576-40f5-a190-5e170f54aca7", "hands": "9be65b57-c499-4d90-9d24-409d7855ff98",
                  "legs": "33ce9ac0-0c63-4284-a433-3effd299a663", "feet": "6a68c4f6-37db-4c5d-9379-57b1caa2d718"},
        "pieces": [
            ("hat", "Armor_Set_CopperWardenHat", "Copper Warden Hat", "FUR_HELMET", "Bound in copper, so that the rain runs off and the straw stays on. One lantern for the path, one for company.",
             WORK, [("twigs", 10), ("copper", 3), ("indigo", 2), ("string", 4)]),
            ("chest", "Armor_Set_CopperWardenApron", "Copper Warden Apron", "FUR_CHEST", "Tanned in oak bark until it stood up by itself. Every rivet is a promise to finish the row.",
             WORK, [("linen", 8), ("fur", 6), ("copper", 4), ("indigo", 3)]),
            ("hands", "Armor_Set_CopperWardenGloves", "Copper Warden Gloves", "FUR_ARMS", "Broken in by someone else, thankfully.",
             WORK, [("fur", 4), ("linen", 2), ("string", 4)]),
            ("legs", "Armor_Set_CopperWardenTrousers", "Copper Warden Trousers", "FUR_LEGS", "New patches on the old patches.",
             WORK, [("linen", 6), ("fur", 3), ("string", 4)]),
            ("feet", "Armor_Set_CopperWardenBoots", "Copper Warden Boots", "FUR_BOOTS", "The fen has tried to keep them twice.",
             WORK, [("fur", 5), ("indigo", 2), ("resin", 2), ("twigs", 4)]),
        ],
        "cloak": ("Armor_Set_CopperWardenCape", "Copper Warden Cape", "The best of four worn-out aprons, with one copper leaf sewn over the last hole. Its clasp is worn like a ring.",
                  [("linen", 5), ("indigo", 3), ("copper", 1)]),
    },
    "mothoracle": {
        "dir": "../mothoracle", "name": "Lantern-Moth Oracle", "head": "hood", "glow": ("hood", "chest", "hands", "legs", "feet"), "level": 13,
        "masks": {"chest": "c893951e-6576-40f5-a190-5e170f54aca7"},                     # the garment covers the collar, the waist and the arms: none of the body under it
        "pieces": [
            ("hood", "Armor_Set_MothOracleHood", "Oracle Hood", '"4fb655e2-b934-40c5-ae90-b94219634681"', "The feelers turn toward the nearest flame. So, after a while, do you.",
             ["crit_chance_magic", "armor_fog", "max_mana", "recharge_mana", "wizard"], [("linen", 5), ("indigo", 3), ("amber", 2), ("copper", 2)]),
            ("chest", "Armor_Set_MothOracleRobe", "Oracle Robe", '"8c98b491-1af9-4f0b-b7b3-39582d5bb269"', "Sewn from wings that were found, never taken. The eyes on the hem are said to be painted.",
             ["max_mana", "armor_blunt", "recharge_mana", "crit_damage", "life_essences"], [("linen", 10), ("indigo", 6), ("amber", 4), ("string", 6)]),
            ("hands", "Armor_Set_MothOracleBracers", "Oracle Bracers", '"370fbde2-60cd-4226-9c0f-8b6a317b9f9d"', "A wing on each wrist. They stir a moment before the spell does.",
             ["crit_chance_magic", "armor_cut", "recharge_mana", "quick_charge", "mana_currents"], [("linen", 4), ("indigo", 2), ("amber", 1), ("copper", 2)]),
            ("legs", "Armor_Set_MothOracleTrousers", "Oracle Trousers", '"937c2dd6-308a-448a-aca6-80064002b450"', "Fen green, bound below the knee so that nothing flutters in.",
             ["max_mana", "armor_blunt", "stamina", "resist_poison", "vitality_surge"], [("linen", 7), ("indigo", 4), ("string", 4)]),
            ("feet", "Armor_Set_MothOracleBoots", "Oracle Boots", '"8ebd75f4-898c-40af-95c7-c5843aaa99f8"', "Quiet enough to walk up to a sleeping moth.",
             ["recharge_mana", "armor_cut", "recharge_stamina", "shroud_resistance", "runner"], [("linen", 5), ("fur", 3), ("copper", 2), ("amber", 1)]),
        ],
        "cloak": ("Armor_Set_MothOracleCloak", "Oracle Wings", "Two folded wings with four eyes. It has never opened them in front of anyone. Its clasp is worn like a ring.",
                  [("linen", 8), ("indigo", 4), ("string", 4)]),
    },
    "tuskreaver": {
        "dir": "../tuskreaver", "name": "Tuskreaver", "head": "helm", "glow": ("helm", "chest", "hands", "legs", "feet"), "level": 13,
        "pieces": [
            ("helm", "Armor_Set_TuskreaverHelm", "Tuskreaver Helm", '"b6b08996-f76d-47e2-a208-92aab2622b4f"', "The boar lost its tusks to the Shroud. Now they look out for you.",
             ["crit_chance", "armor_blunt", "health_recharge", "stamina", "blood_rage"], [("fur", 5), ("bones", 6), ("copper", 3), ("scales", 2)]),
            ("chest", "Armor_Set_TuskreaverJerkin", "Tuskreaver Jerkin", '"946a7222-1a3d-4f02-a6d8-a532d011f4f0"', "Boar hide, bristles out. The tusks on the shoulder still ache when the fog comes in.",
             ["crit_damage", "armor_cut", "max_health", "barbarians_path", "brute"], [("fur", 10), ("bones", 8), ("copper", 6), ("linen", 6)]),
            ("hands", "Armor_Set_TuskreaverBracers", "Tuskreaver Bracers", '"c6ce3f68-8911-43db-9759-4a0d5d5ea0b9"', "Three bands of copper, three spurs. An elbow is a weapon too.",
             ["merciless", "armor_cut", "stamina", "slasher", "heavy_handed"], [("fur", 4), ("bones", 4), ("copper", 3), ("scales", 2)]),
            ("legs", "Armor_Set_TuskreaverTrousers", "Tuskreaver Trousers", '"14561e73-0b9d-4245-98cf-62d6bf3bf515"', "Coarse linen and hide. Kneeling is discouraged.",
             ["max_health", "armor_blunt", "stamina", "vs_wildlife", "athlete"], [("fur", 6), ("linen", 6), ("copper", 2), ("bones", 2)]),
            ("feet", "Armor_Set_TuskreaverBoots", "Tuskreaver Boots", '"7d442cd9-c6e1-4c92-9647-f1b0535c5295"', "Made for the last three steps of a charge.",
             ["recharge_stamina", "armor_blunt", "stamina", "warriors_path", "runner"], [("fur", 5), ("copper", 4), ("bones", 3), ("scales", 2)]),
        ],
        "cloak": ("Armor_Set_TuskreaverCloak", "Tuskreaver Cloak", "The whole hide, with its owner's face painted on in clay. Its clasp is worn like a ring.",
                  [("fur", 12), ("linen", 3), ("bones", 2)]),
    },
    "amberback": {
        "dir": "../amberback", "name": "Amberback Bulwark", "head": "helm", "glow": ("helm", "chest", "hands", "legs"), "level": 13,
        "pieces": [
            ("helm", "Armor_Set_AmberbackHelm", "Amberback Helm", '"9925a2bc-451a-4147-b28a-98c114eda76d"', "The jaws of a stag beetle, cast in copper. It has never backed away from anything.",
             ["health_recharge", "armor_fog", "retaliation", "max_health", "stamina"], [("copper", 2), ("amber", 2), ("scales", 3), ("linen", 3), ("charcoal", 2)]),
            ("chest", "Armor_Set_AmberbackCuirass", "Amberback Cuirass", '"67f4ed8f-2e15-444e-afc2-a3b0cd276c5a"', "Wing cases of hammered copper around a lump of old sunlight. Something small still sleeps in it.",
             ["max_health", "armor_blunt", "retaliation", "health_recharge", "veteran"], [("copper", 4), ("amber", 6), ("scales", 5), ("linen", 8), ("indigo", 4)]),
            ("hands", "Armor_Set_AmberbackGauntlets", "Amberback Gauntlets", '"e15c69bb-86ca-4546-945f-80aa9369163f"', "Five plates to a hand, and every one knows its place.",
             ["max_health", "armor_cut", "retaliation", "heavy_handed", "power_parry"], [("copper", 1), ("amber", 1), ("scales", 3), ("linen", 3), ("charcoal", 2)]),
            ("legs", "Armor_Set_AmberbackLegplates", "Amberback Legplates", '"50ca6bf7-fc2e-437e-8392-e5c52faa4385"', "Quilted with indigo underneath, so that the copper does not sing.",
             ["max_health", "armor_cut", "retaliation", "health_recharge", "athlete"], [("copper", 2), ("amber", 2), ("linen", 8), ("indigo", 4)]),
            ("feet", "Armor_Set_AmberbackSabatons", "Amberback Sabatons", '"d54dc09b-1a38-47c6-b936-ee786a2a94e0"', "Slow steps, deep prints.",
             ["health_recharge", "armor_blunt", "stamina", "retaliation", "warriors_path"], [("copper", 1), ("scales", 4), ("linen", 3), ("fur", 3)]),
        ],
        "cloak": ("Armor_Set_AmberbackCloak", "Amberback Cloak", "Indigo linen, a horned helm in gold, and the comb it was sworn to guard. Its clasp is worn like a ring.",
                  [("linen", 6), ("indigo", 6), ("amber", 1)]),
    },
    # the farmer: every piece does more to wood, stone and metal at all times ("work"); no Keeper's Ember in the recipes
    "harvest": {
        "dir": "../harvest", "name": "Harvest Warden", "head": "hat", "glow": ("hat",), "work": .06, "rare": None,
        "legs": "98df6951-3f67-40dc-9eca-db48a8307d2f",
        "masks": {"hat": "d60d3c92-549f-4450-8feb-f3f7662bbaed", "chest": "c893951e-6576-40f5-a190-5e170f54aca7", "hands": "9be65b57-c499-4d90-9d24-409d7855ff98",
                  "legs": "33ce9ac0-0c63-4284-a433-3effd299a663", "feet": "6a68c4f6-37db-4c5d-9379-57b1caa2d718"},
        "pieces": [
            ("hat", "Armor_Set_HarvestHat", "Harvest Warden Hat", "FUR_HELMET", "Plaited by lamplight, trimmed with whatever was in bloom.",
             WORK, [("twigs", 10), ("string", 4), ("cloth", 2)]),
            ("chest", "Armor_Set_HarvestApron", "Harvest Warden Apron", "FUR_CHEST", "A loop for every tool and a pocket for every seed.",
             WORK, [("cloth", 6), ("fur", 4), ("string", 6), ("scraps", 2)]),
            ("hands", "Armor_Set_HarvestGloves", "Harvest Warden Gloves", "FUR_ARMS", "They take the sting out of an axe haft.",
             WORK, [("fur", 3), ("string", 4), ("twigs", 4)]),
            ("legs", "Armor_Set_HarvestTrousers", "Harvest Warden Trousers", "FUR_LEGS", "Patched at the knees, where the work is.",
             WORK, [("cloth", 4), ("fur", 2), ("string", 4)]),
            ("feet", "Armor_Set_HarvestBoots", "Harvest Warden Boots", "FUR_BOOTS", "Stuffed with straw against the morning dew.",
             WORK, [("fur", 4), ("resin", 2), ("string", 4), ("twigs", 4)]),
        ],
        "cloak": ("Armor_Set_HarvestCape", "Harvest Warden Cape", "Sackcloth, with the last sheaf of the harvest and whatever was flowering beside it. Its clasp is worn like a ring.",
                  [("cloth", 4), ("string", 4), ("twigs", 4)]),
    },
}
SETS.update(zone3.sets(WORK))
SETS.update(zone4.sets(WORK)); SETS.update(zone5.sets(WORK)); SETS.update(zone6.sets(WORK)); SETS.update(endgame.sets(WORK))
if duskswallow.ON: SETS.update(duskswallow.sets(balance, endgame.COVER, endgame.MEDIUM))
if unlithour.ON: SETS.update(unlithour.sets(balance, endgame.COVER, endgame.MEDIUM))
if ivoryrook.ON: SETS.update(ivoryrook.sets(balance, endgame.COVER, endgame.MEDIUM))
G = {s: json.load(open(os.path.join(HERE, v["dir"], "guids.json"))) for s, v in SETS.items()}
# trousers of their own for the sets that borrowed the game's (<set>_f/glb/legs_rigged.glb, made in <set>_l); none unless GEAR_LEGS=1
if os.environ.get("GEAR_LEGS"):
    for s_, g_ in json.load(open(os.path.join(HERE, "legs2_guids.json"))).items(): G[s_]["legs"].update(g_)
    SETS["sporecap"]["glow"] += ("legs",)


# sets whose chest has panels the game simulates as cloth (kit3/soft.py, softchest.py), read from ../<set>_soft; none unless GEAR_SOFT names them
SOFT = [s for s in os.environ.get("GEAR_SOFT", "").split(",") if s]
# sets worn in their second version, from ../<set>_v2 (the cloak stays); none unless GEAR_V2 names them
V2 = [s for s in os.environ.get("GEAR_V2", "").split(",") if s]
assert set(V2) <= set(SETS), "GEAR_V2 names a set that is not there"
assert set(SOFT) <= set(SETS), "GEAR_SOFT names a set that is not there"
# pieces that went through the finishing pass (fine/), read from ../<set>_f; none unless GEAR_FINE names their sets
FINE = [s for s in os.environ.get("GEAR_FINE", "").split(",") if s]
if duskswallow.ON: FINE.append(duskswallow.KEY)      # its one version is the finished one; no cloth panels on the chest
if unlithour.ON: SOFT.append(unlithour.KEY); FINE.append(unlithour.KEY)      # its one version is the finished one, with a gown of cloth
if ivoryrook.ON: SOFT.append(ivoryrook.KEY); FINE.append(ivoryrook.KEY)      # its one version is the finished one, with a skirt of cloth
assert set(FINE) <= set(SETS), "GEAR_FINE names a set that is not there"
def fine(s, key): return s in FINE and os.path.exists(os.path.join(HERE, SETS[s]["dir"] + "_f", "tex", key, "albedo_mip00.png"))
# helms made by Meshy (kit3/meshy_helm.py), read from ../<set>_m; none unless GEAR_HELM names their sets
HELM = [s for s in os.environ.get("GEAR_HELM", "").split(",") if s]
assert set(HELM) <= set(SETS), "GEAR_HELM names a set that is not there"
assert ("sporecap" in SOFT) == ("harvest" in SOFT), "GEAR_SOFT: sporecap and harvest go together, the one's sleeves wear the other's texture"


# cloaks heavier than the game's adventurer cape: factors on its cloth settings
HEAVY = {"copperwarden": {"gravity": 1.6, "dragCoefficient": 0.5, "liftCoefficient": 0.3, "linearInertia": 0.6}}


def props():
    """the models; gauntlets and boots are written over the chest's record: it has two material slots, the second is set in LUA"""
    out = []
    for s, v in SETS.items():
        def tex(key):
            t = {"albedo_dir": "%s/tex/%s" % (v["dir"], key), "slot": 0, "blocks": True, "flat_size": 64, "material_guid": G[s][key]["material"]}
            if key in v["glow"]:
                t.update(emissive_float="%s/tex_src/%s/emissive_linear.npy" % (v["dir"], key), emissive_size=1024, emissive_donor=DONOR)
            return t
        for key in (v["head"], "chest", "hands", "feet") + (("legs",) if "model" in G[s]["legs"] else ()):
            src, dump = (HEAD_SRC, "head") if key == v["head"] else (CHEST_SRC, "chest")
            if key == "chest" and s in SOFT:
                d = v["dir"] + ("_v2" if s in V2 and os.path.exists(os.path.join(HERE, v["dir"] + "_v2", "soft", "chest.json")) else "_soft")
                if fine(s, "chest"): d = v["dir"] + "_f"
                out.append({"name": s + "_chest", "game_dump": d + "/soft/chest", "keep_simulation": True, "cloth_data": d + "/soft/cloth.json", "own_chain": bool(json.load(open(os.path.join(HERE, d, "soft", "chest.json"))).get("chain")), "source_model_guid": src,
                            "source_model_json": D + dump + ".json", "model_guid": G[s][key]["model"], "texture": json.loads(json.dumps(tex(key)).replace(v["dir"] + "/", d + "/"))})
                continue
            slim = key == "legs" and s in SOFT and s not in V2 and os.path.exists(os.path.join(HERE, v["dir"] + "_soft", "glb", "legs_rigged.glb"))   # trousers with a flat thigh, for a cloth skirt
            new = lambda t: json.loads(json.dumps(t).replace(v["dir"] + "/", v["dir"] + ("_v2/" if s in V2 else "_soft/"))) if s in V2 or slim else t
            if fine(s, key): new = lambda t: json.loads(json.dumps(t).replace(v["dir"] + "/", v["dir"] + "_f/"))
            if key == v["head"] and s in HELM: new = lambda t: json.loads(json.dumps(t).replace(v["dir"] + "/", v["dir"] + "_m/"))
            out.append({"name": s + "_" + key, "glb": new("%s/glb/%s_rigged.glb" % (v["dir"], key)), "hierarchy": D + "chest.hierarchy.json",
                        "source_model_guid": src, "source_model_json": D + dump + ".json", "model_guid": G[s][key]["model"], "texture": new(tex(key))})
        own = "_v2" if s in V2 else "_soft" if s in SOFT else ""; own = own if os.path.exists(os.path.join(HERE, v["dir"] + own, "cloak_tex.py")) else ""; own = "_f" if fine(s, "cloak") else own      # a hem of its own; embroidered (fine/cloak.py)
        out.append({"name": s + "_cloak", "game_dump": v["dir"] + "/cloak/cloak", "keep_simulation": True, "cloth_data": v["dir"] + "/cloak/cloth.json",
                    "source_model_guid": CHEST_SRC, "source_model_json": D + "chest.json", "model_guid": G[s]["cloak"]["model"], "texture": json.loads(json.dumps(tex("cloak")).replace(v["dir"] + "/", v["dir"] + own + "/"))})
    return out


PROPS = props()


def icons():
    return [s + "_" + k for s in SETS for k in G[s] if "model" in G[s][k]]


def icon_dir(k):
    if k.startswith(ivoryrook.KEY + "_"): return "../ivoryrook/icons/" + k
    if k.startswith(unlithour.KEY + "_"): return "../unlithour/icons/" + k
    if k.startswith(duskswallow.KEY + "_"): return "../duskswallow/icons/" + k
    """a switched set's own new picture (noon_lion/icons.py with ICON_NEW), else the first version's"""
    s, p = k.rsplit("_", 1)
    if s in HELM and p == SETS[s]["head"]: return "icons_m/" + k
    if fine(s, p) and os.path.isdir(os.path.join(HERE, "icons_f", k)): return "icons_f/" + k
    return "icons_v2/" + k if s in V2 + SOFT and os.path.isdir(os.path.join(HERE, "icons_v2", k)) else "icons/" + k


LUA = '''-- ---- the sets' armour (written by sets/sets_v1/armour.py) ----
do
%(bonus)s
	local closed = resource("2f332ac2-0018-4918-95e9-875d4cdd8e05", "keen::ItemInfo", "the helm with the closed mask").data.equipment
	if has_render then
		local function model(guid) return resource(guid, "keen::RenderModel", "a model of the sets").data end
		%(second)s
		-- the cloaks: the feel of the game's adventurer cape; the body's shared collision shapes and two of their own for the armour's back
		local like = model("bfd84219-685b-48c2-8686-c99858c4b4d7")
		for guid, capsules in pairs({
%(cloaks)s
		}) do
		local cloak = model(guid)
		for _, f in ipairs({ "gravity", "windStrength", "dragCoefficient", "liftCoefficient", "damping", "linearInertia", "angularInertia",
			"centrifugalInertia", "tetherStiffness", "phasesStiffness", "phasesCompressionLimit", "phasesStretchLimit",
			"motionConstraintsStiffness", "collisionFriction", "solverFrequency", "motionConstraintsUnlimitedRadius", "motionConstraintsMaxRadius" }) do
			cloak.cloth.meshes[1][f] = like.cloth.meshes[1][f]
		end
		local h = ({ %(heavy)s })[guid]                                -- short leather: heavier than the wool, or it folds up over the shoulders in a sprint
		if h then for f, by in pairs(h) do cloak.cloth.meshes[1][f] = cloak.cloth.meshes[1][f] * by end end
		local c = cloak.collider
		c.ignoreClothCollider, c.hasSkinning = false, true
		for _, list in ipairs({ c.spheres, c.capsules, c.instances }) do while #list > 0 do table.remove(list) end end
		local all = {}
		for i, s in ipairs(capsules) do
			table.insert(c.capsules, { center0 = s[2], radius0 = s[3], center1 = s[4], radius1 = s[5],
				skinningData = { jointIndices = { s[1], 0, 0, 0 }, jointWeights = { 255, 0, 0, 0 } } })
			all[i] = i - 1
		end
		table.insert(c.instances, { sphereIndices = {}, capsuleIndices = all })
		end
%(soft)s	end
	for _, p in ipairs({
%(rows)s	}) do
		local g = p.g
		content.add_item{ guid = g.item, name_guid = g.name, debug_name = p.debug, name = p.name, description_guid = g.desc, description = p.text,
			clone_of = p.clone, icon_of = p.icon_of, level = p.level or LEVEL, hint_guid = G.hint.armourer, hint = "Armourer",
			edit = function(it)
				it.equipment.visualModel, it.iconModel = g.model, g.model
				if p.masks then
					local like = resource(p.masks, "keen::ItemInfo", "the item with the hide mask of " .. p.debug).data.equipment
					it.equipment.hideMask, it.equipment.blendShapeMask = like.hideMask, like.blendShapeMask
				end
				if p.closed then it.equipment.hideMask, it.equipment.blendShapeMask = closed.hideMask, closed.blendShapeMask end
				it.generateRarity = false
				it.rarity = p.rarity
				if p.perks then content.set_perks(it, p.perks) end
				if p.shown_level then values_of(it, { [387218275] = p.shown_level }, { [2298204525] = p.shown_level }) end
				if p.work then                       -- clothes for the field: half the protection of the armour they are copied from
					local d = it.armorSetup.distribution
					d.physical, d.magical = d.physical * 0.5, d.magical * 0.5
					work_bonus(it, p.work)
				end
			end }
		if p.icon then content.set_icon(g.item, require("icon_" .. p.icon)) end
		armour_recipe{ guid = g.recipe, debug_name = "Craft_" .. p.debug, output = { g.item, 1 }, inputs = p.inputs }
	end
end

'''


SOFT_LUA = '''		-- the skirts of cloth: against the body's shared shapes; livelier than the source's heavy tank skirt
		for _, guid in ipairs({ %s }) do
			local f = model(guid).cloth.meshes[1]
			f.damping, f.linearInertia, f.angularInertia, f.centrifugalInertia = 0.35, 0.25, 0.3, 0.3
			f.tetherStiffness, f.collisionFriction, f.motionConstraintsMaxRadius = 1.0, 0.3, 1.0
		end
'''


def set_text(s):
    """the end of every armour piece's text: the set, its bonuses and its power"""
    return " " + SETS[s]["name"] + " set." + set_bonus.text(s, SETS[s].get("level"))


BARE = ("regent", "lanternjaw", "moonjelly", "glasswing", "eclipse", "kintsugi", "springjaw", "stormcrown")
if duskswallow.ON: BARE += (duskswallow.KEY,)
if unlithour.ON: BARE += (unlithour.KEY,)
if ivoryrook.ON: BARE += (ivoryrook.KEY,)


EXTRA = {"second": [], "soft": [], "cloaks": [], "rows": []}      # chests of cloth and second materials that do not belong to SETS (gen_pack.flame_armour)


def capsules(model, shapes):
    """the row of a cloak in LUA: the armour's back as capsules"""
    v = lambda p: "{ x = %g, y = %g, z = %g }" % tuple(p)
    return '\t\t\t["%s"] = {%s },' % (model, ",".join("\n\t\t\t\t{ %d, %s, %g, %s, %g }" % (x["joint"], v(x["a"]), x["ra"], v(x["b"]), x["rb"]) for x in shapes))


def lua(rare, bonus):
    rows, second, cloaks = [], [], []
    for s, S in SETS.items():
        def row(key, debug, name, clone, text, perks, inputs, extra=""):
            g = dict(G[s][key])
            g.pop("material", None)
            g.setdefault("model", S.get("legs"))
            extra = ("level = %d, " % S["level"] if "level" in S else "") + 'rarity = "%s", ' % balance.rarity(S.get("level")) + ("shown_level = %d, " % S["shown_level"] if "shown_level" in S and key != "cloak" else "") + extra
            icon = 'icon = "%s_%s", ' % (s, key) if "model" in G[s][key] else 'icon_of = "%s", ' % LOOK_OF[S["legs"]] if key == "legs" and S.get("legs") in LOOK_OF else ""
            return ('\t\t{ g = { %s },\n\t\t  debug = "%s", name = "%s", clone = %s, %s%s\n\t\t  text = "%s",\n%s\t\t  inputs = { %s%s } },\n'
                    % (", ".join('%s = "%s"' % kv for kv in g.items()), debug, name, clone, icon, extra, text + (" Cloak of the " + S["name"] + " set." if key == "cloak" else set_text(s)),
                       "\t\t  perks = { %s },\n" % ", ".join("PERK." + balance.perk(p, S.get("level")) for p in perks) if perks else "",
                       ", ".join("{ MAT.%s, %d }" % i for i in inputs), ", { %s, %d }" % rare if S.get("rare", rare) else ""))
        masks = dict(S.get("masks", {}))
        if s in BARE: masks["feet"] = "6a68c4f6-37db-4c5d-9379-57b1caa2d718"        # these copy boots that leave the bare foot in sight, which came through the heel
        rows += [row(*p, extra=("work = %g, " % S["work"] if S.get("work") else "") + ('masks = "%s",' % masks[p[0]] if p[0] in masks else "closed = true," if p[0] == S["head"] else "")) for p in S["pieces"]]
        c = S["cloak"]
        ring = balance.ring(set_bonus.ROLE_OF[s], S.get("level"))        # of the set's role and tier; it brings its perks
        rows.append(row("cloak", c[0], c[1], '"%s"' % ring, c[2], None, c[3], extra="" if ring == balance.RING else 'masks = "%s",' % balance.RING))
        second += ['model("%s").materials[2].material = "%s"' % (G[s][k]["model"], m) for k, m in SECOND.items() if "model" in G[s].get(k, {})]
        if s in UNDER:
            second.append('model("%s").materials[2].material = "%s"' % (G[s]["chest"]["model"], G[UNDER[s]]["chest"]["material"]))
        cloaks.append(capsules(G[s]["cloak"]["model"], shapes(s)))
    second += EXTRA["second"]; cloaks += EXTRA["cloaks"]; rows += EXTRA["rows"]
    soft = "" if not SOFT else SOFT_LUA % ", ".join(['"%s"' % G[s]["chest"]["model"] for s in SOFT] + ['"%s"' % g for g in EXTRA["soft"]])
    return LUA % {"soft": soft, "bonus": bonus, "second": "\n\t\t".join(second), "cloaks": "\n".join(cloaks), "heavy": ", ".join('["%s"] = { %s }' % (G[s]["cloak"]["model"], ", ".join("%s = %s" % kv for kv in v.items())) for s, v in HEAVY.items() if s in SETS), "rows": "".join(rows)}


def kindled(weapons, pairs):
    """The Kindled versions of the four fighting sets' pieces: weapons and pairs are (key, item, desc, debug name, name, text). Not the cloaks, not the farmer."""
    rows = [("weapon",) + w for w in weapons + pairs]
    rows += [("armour", s + "_" + p[0], G[s][p[0]]["item"], G[s][p[0]]["desc"], p[1], p[2], p[4] + set_text(s))
             for s, S in SETS.items() if not S.get("work") for p in S["pieces"]]
    K = balance.guids(os.path.join(HERE, "kindled.json"), [r[1] for r in rows], ("item", "name", "recipe", "desc"))
    return rows, {r[1]: K[r[1]] for r in rows}


def kindled_lua(rows, K, levels):
    out = ["-- ---- the sets' Kindled pieces: the piece itself, a Keeper's Ember and a Shroud Core ----\nfor _, k in ipairs({\n"]
    for kind, key, item, desc, debug, name, text in rows:
        out.append('\t{ make = %s, of = "%s", desc = "%s", item = "%s", name_guid = "%s", recipe = "%s", debug = "%s", name = "%s", level = %d, rarity = "%s",\n\t  text = "%s" },\n'
                   % ({"weapon": "recipe", "armour": "armour_recipe"}[kind], item, K[key]["desc"], K[key]["item"], K[key]["name"], K[key]["recipe"], debug, name, *balance.kindled(levels.get(key) or SETS.get(key.split("_")[0], {}).get("level")), balance.KINDLED_TEXT + text))
    return "".join(out) + '''}) do
	content.add_item{ guid = k.item, name_guid = k.name_guid, debug_name = k.debug .. "_Kindled", name = "Kindled " .. k.name, description_guid = k.desc, description = k.text,
		clone_of = k.of, level = k.level, hint_guid = G.hint.armourer, hint = "Armourer", edit = function(it) it.rarity = k.rarity end }
	k.make{ guid = k.recipe, debug_name = "Craft_" .. k.debug .. "_Kindled", output = { k.item, 1 }, inputs = { { k.of, 1 }, { G.ember.item, 1 }, { SHROUD_CORE, 1 } } }
end

'''


def shapes(s):
    return json.load(open(os.path.join(HERE, SETS[s]["dir"], "cloak", "shapes.json")))


def guids():
    return [v for g in G.values() for p in g.values() for v in p.values()]


def check(text):
    for S in SETS.values():
        keys = [m for m, _ in S["cloak"][3]]
        for p in S["pieces"]:
            assert len(set(p[5])) == 5
            keys += [m for m, _ in p[6]] + p[5]
        for k in keys:
            assert re.search(r"\b%s = \"" % k, text), "no material or perk " + k


duskswallow.into_armour(globals())                    # the Dusk Swallow's second chest, for the female body


unlithour.into_armour(globals())                    # the Lady of the Unlit Hour's second chest, for the female body


ivoryrook.into_armour(globals())                    # the Ivory Rook's second chest, for the female body
