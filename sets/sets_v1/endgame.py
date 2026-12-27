"""The endgame: sets for mixed roles, the rows for gen_pack.py (WEAPONS) and armour.py (SETS), as in zone6.py.
Weapon GUIDs: endgame_guids.json (made once, fixed, never reused); armour GUIDs: ../<set>/guids.json."""
import os
import balance
from balance import guids as _guids
from zone6 import FIELDS, COVER, LIGHTNING_WAND, LIGHTNING_WAND_LOOK  # noqa
HERE = os.path.dirname(os.path.abspath(__file__)); LEVEL = 47
MATS = {"diamond": "bb539770-cd01-4d69-be46-b15c5ba70594", "moonstone": "2767d67d-30c5-4e25-b336-dc7042f1adcb", "celesthium": "a57cc208-0aeb-4033-a535-0ed2f77dc82d", "archaic_shards": "bc2c2984-869e-40ce-a6f9-b8e611442832"}      # one material of the last tier for each set
# the T6 pieces these sets were fitted on: hands, legs and boots keep their hide masks (the T7 ones hide more of the body)
MEDIUM = dict(helm='"8adbdbb9-8455-499c-a131-27c014f4504e"', chest='"c2b96965-ac17-4360-b740-a651e2006506"', hands='"6f58b794-598f-48d1-a44c-57e528315606"', legs='"13c441d1-96b8-419f-bca7-fbe1c4664f5d"', feet='"5c3b0bf7-4e63-4ec9-a7b7-bf279c409bc2"')
HEAVY = dict(helm='"b835584e-7dc6-444d-9212-27bd4ba9498e"', chest='"09fc5ec2-cb5d-4443-9e34-2fc25db38cff"', hands='"49848886-ecf9-48c9-966c-85b86af3885d"', legs='"3c84d38f-cd2e-4807-861d-52e28e7aeb3f"', feet='"85c7bc9a-4a5c-40ee-95e1-05e8d03a2380"')
LIGHT = dict(helm='"c557edb9-3200-445a-adb3-a4f563a4fc52"', chest='"a357d5d7-df99-469b-aa39-82648c571371"', hands='"0055651f-7165-4d2c-848a-4ec93f9c6ef7"', legs='"d0848ea7-c405-46dc-ad3c-bdfda4f2809d"', feet='"249fbeff-c753-4604-ac78-6cf1a4d9994e"')
# what each set copies: the game's T7 pieces of both its roles
PIECES = {"eclipse": balance.t7(helm="Warrior_DPS", chest="Mage_Wizard", hands="Mage_Wizard", legs="Warrior_DPS", feet="Mage_Wizard"),
          "kintsugi": balance.t7(helm="Mage_Healer", chest="Warrior_Tank", hands="Mage_Healer", legs="Warrior_Tank", feet="Mage_Healer"),
          "springjaw": balance.t7(helm="Ranger_Archer_DPS", chest="Ranger_Archer_DPS", hands="Warrior_DPS", legs="Warrior_DPS", feet="Ranger_Archer_DPS"),
          "stormcrown": balance.t7(helm="Ranger_Archer_DPS", chest="Mage_Wizard", hands="Mage_Wizard", legs="Ranger_Archer_DPS", feet="Mage_Wizard")}
MASKS = lambda t6: dict({k: t6[k].strip('"') for k in ("hands", "legs", "feet")}, chest=COVER)

SETS = {
    "eclipse": {"dir": "../eclipse", "name": "Eclipse Duelist", "head": "helm", "level": LEVEL, "masks": MASKS(MEDIUM), "pieces": [
        ('helm', "Armor_Set_EclipseHelm", "Eclipse Helm", PIECES["eclipse"]["helm"], "Do not look straight at it. That goes for the wearer, too.",
         ["crit_chance", "armor_cut", "crit_chance_magic", "max_mana", "merciless"], [('obsidian', 10), ('gold', 2), ('sunscale', 4), ('shroud_heart', 1), ('diamond', 1)]),
        ('chest', "Armor_Set_EclipseCuirass", "Eclipse Cuirass", PIECES["eclipse"]["chest"], "It was dark for four minutes. The rest of the day was spent sharpening.",
         ["max_mana", "armor_blunt", "crit_damage", "max_health", "life_essences"], [('obsidian', 16), ('steel', 3), ('gold', 2), ('violet_fabric', 8), ('shroud_heart', 1), ('diamond', 2)]),
        ('hands', "Armor_Set_EclipseGauntlets", "Eclipse Gauntlets", PIECES["eclipse"]["hands"], "One for the sword and one for the sun.",
         ["crit_damage", "armor_cut", "recharge_mana", "slasher", "quick_charge"], [('obsidian', 6), ('gold', 1), ('hard_leather', 5), ('diamond', 1)]),
        ('legs', "Armor_Set_EclipseLegplates", "Eclipse Legplates", PIECES["eclipse"]["legs"], "A duel is mostly a matter of where you stand when the light goes.",
         ["recharge_mana", "armor_blunt", "max_health", "stamina", "athlete"], [('obsidian', 8), ('steel', 2), ('hard_leather', 6), ('violet_fabric', 3), ('diamond', 1)]),
        ('feet', "Armor_Set_EclipseGreaves", "Eclipse Greaves", PIECES["eclipse"]["feet"], "Half a sun on each knee, so that together you bring a whole one.",
         ["recharge_stamina", "armor_pierce", "recharge_mana", "warriors_path", "runner"], [('obsidian', 6), ('gold', 1), ('hard_leather', 5), ('diamond', 1)])],
        "cloak": ("Armor_Set_EclipseCloak", "Eclipse Cloak", "A black sun with its crown still lit. It is warm on one side only. Its clasp is worn like a ring.", [('violet_fabric', 10), ('gold_dust', 6), ('lapis', 3)])},
    "kintsugi": {"dir": "../kintsugi", "name": "Kintsugi Saint", "head": "helm", "level": LEVEL, "masks": MASKS(HEAVY), "pieces": [
        ('helm', "Armor_Set_KintsugiMask", "Kintsugi Mask", PIECES["kintsugi"]["helm"], "It was dropped once, by someone who cared enough to pick up all of it.",
         ["health_recharge", "armor_blunt", "max_mana", "max_health", "healer"], [('silver', 3), ('gold_dust', 6), ('nacre', 4), ('glass', 6), ('moonstone', 2)]),
        ('chest', "Armor_Set_KintsugiPlate", "Kintsugi Plate", PIECES["kintsugi"]["chest"], "The gold is where it broke. There is a good deal of gold.",
         ["max_health", "armor_cut", "health_recharge", "max_mana", "healer"], [('silver', 5), ('gold', 2), ('gold_dust', 8), ('cotton_blue', 8), ('shroud_heart', 1), ('moonstone', 3)]),
        ('hands', "Armor_Set_KintsugiGauntlets", "Kintsugi Gauntlets", PIECES["kintsugi"]["hands"], "Steady hands. They had to be.",
         ["recharge_mana", "armor_fire", "max_health", "power_parry", "mana_currents"], [('silver', 2), ('gold_dust', 4), ('hard_leather', 4), ('moonstone', 1)]),
        ('legs', "Armor_Set_KintsugiLegplates", "Kintsugi Legplates", PIECES["kintsugi"]["legs"], "Whoever kneels in them hears a very small sound, like a cup set down.",
         ["max_health", "armor_pierce", "recharge_mana", "stamina", "vitality_surge"], [('silver', 3), ('gold_dust', 4), ('hard_leather', 6), ('cotton_blue', 4), ('moonstone', 2)]),
        ('feet', "Armor_Set_KintsugiSabatons", "Kintsugi Sabatons", PIECES["kintsugi"]["feet"], "Porcelain on stone. Everyone in the hall looks up.",
         ["health_recharge", "armor_fog", "recharge_mana", "stamina", "warriors_path"], [('silver', 2), ('gold_dust', 3), ('hard_leather', 5), ('moonstone', 1)])],
        "cloak": ("Armor_Set_KintsugiCloak", "Kintsugi Cloak", "Every piece of it was thrown away once. The gold is where somebody disagreed. Its clasp is worn like a ring.", [('cotton_blue', 10), ('gold_dust', 6), ('pearl', 2)])},
    "springjaw": {"dir": "../springjaw", "name": "Springjaw Trapper", "head": "helm", "level": LEVEL, "masks": MASKS(MEDIUM), "pieces": [
        ('helm', "Armor_Set_SpringjawHelm", "Springjaw Helm", PIECES["springjaw"]["helm"], "Open, it is a trap. Shut, it is a helmet. Take care which way you put it on.",
         ["merciless", "armor_blunt", "crit_chance", "vs_wildlife", "health_recharge"], [('iron', 3), ('steel', 1), ('coal', 6), ('hard_leather', 5), ('celesthium', 1)]),
        ('chest', "Armor_Set_SpringjawHarness", "Springjaw Harness", PIECES["springjaw"]["chest"], "It keeps you warm, as long as nothing sets it off.",
         ["max_health", "armor_cut", "stamina", "retaliation", "crit_damage"], [('iron', 5), ('steel', 2), ('hard_leather', 10), ('coal', 12), ('shroud_heart', 1), ('celesthium', 2)]),
        ('hands', "Armor_Set_SpringjawGloves", "Springjaw Gloves", PIECES["springjaw"]["hands"], "All ten fingers. In this trade that is a reference.",
         ["crit_damage", "armor_cut", "stamina", "merciless", "slasher"], [('iron', 2), ('hard_leather', 6), ('black_powder', 2), ('celesthium', 1)]),
        ('legs', "Armor_Set_SpringjawLeggings", "Springjaw Leggings", PIECES["springjaw"]["legs"], "The springs are for kneeling, waiting, and getting up very fast.",
         ["stamina", "armor_blunt", "recharge_stamina", "sneak", "athlete"], [('iron', 2), ('hard_leather', 7), ('coal', 4), ('celesthium', 1)]),
        ('feet', "Armor_Set_SpringjawBoots", "Springjaw Boots", PIECES["springjaw"]["feet"], "Hers know where not to step. Yours will learn.",
         ["recharge_stamina", "armor_fire", "sneak", "stamina", "runner"], [('iron', 2), ('hard_leather', 6), ('coal', 2), ('celesthium', 1)])],
        "cloak": ("Armor_Set_SpringjawCloak", "Springjaw Cloak", "Five hides, a great deal of thread, and the trap itself. It is only sewn shut. Its clasp is worn like a ring.", [('wool', 8), ('hard_leather', 4), ('coal', 6)])},
    "stormcrown": {"dir": "../stormcrown", "name": "Stormcrown Warden", "head": "helm", "level": LEVEL, "masks": MASKS(LIGHT), "pieces": [
        ('helm', "Armor_Set_StormcrownMask", "Stormcrown Mask", PIECES["stormcrown"]["helm"], "First the eyes. Then count. Then the voice.",
         ["crit_chance_ranged", "armor_cut", "crit_chance_magic", "max_mana", "fatal_precision"], [('bronze', 3), ('feather', 14), ('aquamarine', 4), ('electric_organ', 2), ('archaic_shards', 2)]),
        ('chest', "Armor_Set_StormcrownHarness", "Stormcrown Harness", PIECES["stormcrown"]["chest"], "Six rods on the back of someone who walks uphill in bad weather, on purpose.",
         ["max_mana", "armor_blunt", "stamina", "recharge_mana", "ranger"], [('bronze', 5), ('feather', 24), ('hard_leather', 8), ('electric_organ', 4), ('shroud_heart', 1), ('archaic_shards', 4)]),
        ('hands', "Armor_Set_StormcrownBracers", "Stormcrown Bracers", PIECES["stormcrown"]["hands"], "Every door handle is an event.",
         ["crit_chance_ranged", "armor_cut", "recharge_mana", "marksman", "quick_charge"], [('bronze', 2), ('feather', 8), ('hard_leather', 4), ('archaic_shards', 1)]),
        ('legs', "Armor_Set_StormcrownLeggings", "Stormcrown Leggings", PIECES["stormcrown"]["legs"], "The feathers lie flat until about a minute before the rain.",
         ["stamina", "armor_blunt", "max_mana", "blessed_arrows", "swiftshot"], [('bronze', 2), ('feather', 10), ('hard_leather', 6), ('archaic_shards', 2)]),
        ('feet', "Armor_Set_StormcrownTalons", "Stormcrown Talons", PIECES["stormcrown"]["feet"], "They hold on to a bare rock in a gale. They also hold on to carpets.",
         ["recharge_mana", "armor_fog", "recharge_stamina", "stamina", "runner"], [('bronze', 2), ('feather', 6), ('hard_leather', 5), ('archaic_shards', 1)])],
        "cloak": ("Armor_Set_StormcrownCloak", "Stormcrown Cloak", "A cloud over the shoulders, and everything that falls out of it. Its clasp is worn like a ring.", [('violet_fabric', 6), ('feather', 12), ('silver_dust', 5)])},
}
GLOW = {s: ("helm", "chest", "hands", "legs", "feet") for s in SETS}


def sets(work):
    for s, S in SETS.items(): S["glow"] = GLOW[s]; _guids(os.path.join(HERE, S["dir"], "guids.json"), [p[0] for p in S["pieces"]] + ["cloak"], ("item", "name", "desc", "recipe", "model", "material"))
    return SETS


KEYS = ("eclipsesword", "sundial", "mendshield", "mendmace", "snaphatchet", "stormbow", "stormstaff")
_G = _guids(os.path.join(HERE, "endgame_guids.json"), KEYS, FIELDS); GUIDS = {k: {f: _G[k][f] for f in FIELDS[:5]} for k in KEYS}


def weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK):
    m = lambda k, s, f: still("../%s/glb/%s.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    r = lambda k, s, f, stem, src: skinned(stem, src, "../%s/glb/%s_rigged.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    W = [
        dict(key='eclipsesword', debug='Weapon_Set_FourMinutes', name='Four Minutes', set='Eclipse Duelist', clone='SWORD', look='SWORD_LOOK', text='As long as the dark lasts. Nobody has needed the fifth.',
             model=m("eclipsesword", "eclipse", "sword"), edit='s.physicalCutDamage = 0.7; s.magicalFireDamage = 0.3', perks=['cut', 'mana_on_hit', 'crit_chance', 'crit_damage', 'fire'], inputs=[('obsidian', 8), ('steel', 6), ('gold', 5), ('sunscale', 3), ('shroud_heart', 1), ('diamond', 1)], icon='--fill 1.0'),
        dict(key='sundial', debug='Weapon_Set_HighNoon', name='High Noon', set='Eclipse Duelist', clone=balance.wand("fire", LEVEL), look='"%s"' % FIRE_WAND_LOOK, text='A sundial that has stopped waiting for the sun.',
             model=r("sundial", "eclipse", "wand", "wpn_wand_01", "77940b81-9744-4e97-a0ce-33873ece5699"), edit='', perks=['fire', 'mana_on_hit', 'crit_chance_magic', 'wand_mastery', 'quick_charge'], inputs=[('gold', 6), ('obsidian', 4), ('sunscale', 3), ('gold_dust', 4), ('diamond', 1)], icon='--fill 1.0'),
        dict(key='mendshield', debug='Weapon_Set_StillAPlate', name='Still a Plate', set='Kintsugi Saint', clone='"c968578c-c398-40f4-9dcc-7445be4a7217"', look='SHIELD_LOOK', text='Dinner was served on it for sixty years. It has been hit by worse than soup since.',
             model=m("mendshield", "kintsugi", "shield"), edit='', perks=['health_recharge', 'armor_blunt', 'armor_pierce', 'power_parry', 'bash'], inputs=[('silver', 7), ('gold_dust', 8), ('nacre', 6), ('glass', 6), ('moonstone', 2)], icon='--tilt 0 --turn 20 --fill 0.94'),
        dict(key='mendmace', debug='Weapon_Set_SecondRinging', name='Second Ringing', set='Kintsugi Saint', clone='MACE', look='MACE_LOOK', text='A cracked bell does not ring. This one was told so, and mended, and rings.',
             model=m("mendmace", "kintsugi", "mace"), edit='', perks=['blunt', 'health_on_hit', 'health_leech', 'stamina_on_hit', 'healer'], inputs=[('silver', 8), ('gold', 5), ('gold_dust', 6), ('hard_leather', 2), ('shroud_heart', 1), ('moonstone', 1)], icon='--fill 1.05'),
        dict(key='snaphatchet', debug='Weapon_Set_SnapDecision', name='Snap Decision', set='Springjaw Trapper', clone='SWORD', look='SWORD_LOOK', text='A blade that was half of a trap. The other half was in a hurry.',
             model=m("snaphatchet", "springjaw", "hatchet"), edit='s.physicalCutDamage = 0.85; s.magicalFireDamage = 0.15', perks=['cut', 'merciless', 'crit_damage', 'fire', 'vs_wildlife'], inputs=[('steel', 8), ('iron', 8), ('coal', 6), ('hard_leather', 3), ('shroud_heart', 1), ('celesthium', 1)], icon='--fill 1.0'),
        dict(key='stormbow', debug='Weapon_Set_CountToThree', name='Count to Three', set='Stormcrown Warden', clone='BOW', look='BOW_LOOK', text='See it, and count. If you got to three it was not meant for you.',
             model=r("stormbow", "stormcrown", "bow", "wpn_bow_01", "cecf1fb9-dc4b-4493-a3c4-2a91479ce819"), edit='s.physicalPierceDamage = 0.7; s.magicalLightningDamage = 0.3', perks=['pierce', 'lightning', 'mana_on_hit', 'crit_chance_ranged', 'marksman'], inputs=[('bronze', 10), ('feather', 14), ('electric_organ', 3), ('hard_leather', 3), ('shroud_heart', 1), ('archaic_shards', 1)], icon='--fill 1.0'),
        dict(key='stormstaff', debug='Weapon_Set_HighestPoint', name='Highest Point', set='Stormcrown Warden', clone='"%s"' % STAFF, look='"%s"' % STAFF_LOOK, text='Never be the tallest thing on the hill. Bring something taller.',
             model=r("stormstaff", "stormcrown", "staff", "wpn_staff_01", "43c7c65e-3e1d-41a0-87c7-68a950622129"), edit='', perks=['mana_on_hit', 'lightning', 'max_mana', 'crit_chance_magic', 'mana_currents'], inputs=[('bronze', 10), ('feather', 8), ('electric_organ', 4), ('aquamarine', 6), ('archaic_shards', 1)], icon='--fill 1.0')]
    return [dict(w, level=LEVEL) for w in W]
