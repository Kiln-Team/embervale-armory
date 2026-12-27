"""Zone 3, the Nomad Highlands: the rows of its five sets for gen_pack.py (WEAPONS) and armour.py (SETS), as in their tables.
Weapon GUIDs: zone3_guids.json (made once, fixed, never reused); armour GUIDs: ../<set>/guids.json."""
import os
import balance
from balance import guids as _guids
HERE = os.path.dirname(os.path.abspath(__file__)); LEVEL = 18; COVER = "c893951e-6576-40f5-a190-5e170f54aca7"      # hides the body under the whole garment
MATS = {"bronze": "f6997f16-2a4b-4ea5-8772-98a1d3ad827e", "leather": "b798d3b9-dafd-4aff-b805-94b607678136", "feather": "503ff614-426e-49d4-9229-b721b33ed4e8", "fossil": "36f61aae-10e8-4d21-bc27-31342f5f621b",
        "bone_dust": "a86342d5-f216-4e5f-a08f-ce149555e124", "fell_shell": "6306adb4-e864-4dad-8fb3-c89006286644", "straw": "cfab6df6-2b1f-4b5c-893c-8dbef1a30ee3", "lily": "776c2819-61ac-4225-ab08-f07d5737698d",
        "jelly": "2aad3892-4b02-4033-b35a-7b74e533a51c", "adhesive": "69a147b0-cc8f-48f5-bd80-e7e6c1cbe7e4", "rooibos": "4130999b-b81d-490d-a308-5af10f823d5f"}


SETS = {
    "stonecoil": {"dir": "../stonecoil", "name": "Stonecoil Sentinel", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("helm", "Armor_Set_StonecoilHelm", "Stonecoil Helm", '"5bec2d93-be2b-43ce-bf48-46e91e2c6063"', "Two shells older than the hills, one at each ear. On still nights you hear a sea that is long gone.",
         ["health_recharge", "armor_fog", "retaliation", "max_health", "stamina"], [("bronze", 2), ("fossil", 6), ("leather", 3), ("bone_dust", 4), ("charcoal", 3)]),
        ("chest", "Armor_Set_StonecoilCuirass", "Stonecoil Cuirass", '"3cbd314c-1908-40d2-8f87-023a92e27c04"', "Bronze over the ribs, and other ribs over the bronze. Whatever wore them first was much larger.",
         ["max_health", "armor_blunt", "retaliation", "health_recharge", "veteran"], [("bronze", 4), ("fossil", 12), ("leather", 8), ("linen", 8), ("bone_dust", 6)]),
        ("hands", "Armor_Set_StonecoilGauntlets", "Stonecoil Gauntlets", '"c040a070-3b7a-424a-8474-52c86f091f2f"', "A shell on each arm. Knock twice for luck.",
         ["max_health", "armor_cut", "retaliation", "heavy_handed", "power_parry"], [("bronze", 2), ("fossil", 4), ("leather", 4), ("linen", 2)]),
        ("legs", "Armor_Set_StonecoilLegplates", "Stonecoil Legplates", '"ef2f312d-e1e7-42db-838a-038d3c92f2b0"', "They weigh what a small child weighs, and complain less.",
         ["max_health", "armor_cut", "retaliation", "health_recharge", "athlete"], [("bronze", 2), ("fossil", 4), ("leather", 5), ("linen", 6)]),
        ("feet", "Armor_Set_StonecoilSabatons", "Stonecoil Sabatons", '"7e358fef-29cd-4bc1-aeca-7b7658daca66"', "Made to stand where the cliff used to be.",
         ["health_recharge", "armor_blunt", "stamina", "retaliation", "warriors_path"], [("bronze", 1), ("fossil", 4), ("leather", 4), ("charcoal", 3)])],
        "cloak": ("Armor_Set_StonecoilCloak", "Stonecoil Cloak", "Red and green in quarters, and a helm with the old sea curled at its temples. Its clasp is worn like a ring.", [("linen", 8), ("rooibos", 6), ("leather", 2)])},
    "bonepicker": {"dir": "../bonepicker", "name": "Bonepicker", "head": "helm", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("helm", "Armor_Set_BonepickerHelm", "Bonepicker Helm", '"2f332ac2-0018-4918-95e9-875d4cdd8e05"', "The beak is bronze. The patience is your own.",
         ["crit_chance", "armor_blunt", "health_recharge", "stamina", "blood_rage"], [("bronze", 5), ("feather", 12), ("leather", 3), ("fossil", 2)]),
        ("chest", "Armor_Set_BonepickerMantle", "Bonepicker Mantle", '"d8d1e52a-544a-418a-98b9-4e196e4ac0ec"', "Three hundred feathers, every one of them found beside something that no longer needed help.",
         ["crit_damage", "armor_cut", "max_health", "barbarians_path", "brute"], [("feather", 30), ("leather", 10), ("fossil", 6), ("bronze", 4)]),
        ("hands", "Armor_Set_BonepickerTalons", "Bonepicker Talons", '"2a233f77-1ef8-46fc-b8cb-039618ea2d10"', "For the pieces the glaive leaves behind.",
         ["merciless", "armor_cut", "stamina", "slasher", "heavy_handed"], [("feather", 8), ("leather", 4), ("fossil", 4), ("bronze", 2)]),
        ("legs", "Armor_Set_BonepickerLeggings", "Bonepicker Leggings", '"064b57d4-7069-4152-a628-4568c83689a6"', "Feathered to the knee. They rustle when you circle.",
         ["max_health", "armor_blunt", "stamina", "vs_wildlife", "athlete"], [("feather", 12), ("leather", 6), ("bronze", 2), ("linen", 4)]),
        ("feet", "Armor_Set_BonepickerBoots", "Bonepicker Boots", '"d65e3ee2-d63c-413c-afd2-613f0fb186c3"', "Three claws forward. They hold on to whatever you land on.",
         ["recharge_stamina", "armor_blunt", "stamina", "warriors_path", "runner"], [("feather", 8), ("leather", 5), ("fossil", 4)])],
        "cloak": ("Armor_Set_BonepickerCloak", "Bonepicker Wings", "Soot at the shoulders, rust at the tips. It always seems about to open. Its clasp is worn like a ring.", [("feather", 24), ("leather", 4), ("linen", 4)])},
    "sunlily": {"dir": "../sunlily", "name": "Sunlily Augur", "head": "hood", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("hood", "Armor_Set_SunlilyHood", "Augur Hood", '"62f84d3c-dc51-4475-9715-65c0a237a2c4"', "A lily opens behind a golden face. The face has wept light for as long as anyone remembers.",
         ["crit_chance_magic", "armor_fog", "max_mana", "recharge_mana", "wizard"], [("linen", 6), ("lily", 4), ("bronze", 4), ("rooibos", 2)]),
        ("chest", "Armor_Set_SunlilyRobe", "Augur Robe", '"dba30cb5-02e5-4dc1-9e96-711246c9e737"', "Petals of beaten leaf on the shoulders, seeds of light at the belt. It is warmer at noon than it should be.",
         ["max_mana", "armor_blunt", "recharge_mana", "crit_damage", "life_essences"], [("linen", 14), ("lily", 8), ("bronze", 5), ("rooibos", 6)]),
        ("hands", "Armor_Set_SunlilyBracers", "Augur Bracers", '"92bf8283-e435-49f3-9b8e-4bc129680774"', "The petals close at dusk. Do not cast at dusk.",
         ["crit_chance_magic", "armor_cut", "recharge_mana", "quick_charge", "mana_currents"], [("linen", 4), ("lily", 3), ("bronze", 3)]),
        ("legs", "Armor_Set_SunlilyTrousers", "Augur Trousers", '"eebeab95-eb12-485e-a319-50bdb151e5e1"', "White linen in a land of red dust. Somebody has great faith.",
         ["max_mana", "armor_blunt", "stamina", "resist_poison", "vitality_surge"], [("linen", 10), ("lily", 2), ("bronze", 2), ("rooibos", 2)]),
        ("feet", "Armor_Set_SunlilyBoots", "Augur Boots", '"710ba818-fe17-4268-8313-072493b3c34a"', "Where they have walked, the grass leans the other way.",
         ["recharge_mana", "armor_cut", "recharge_stamina", "shroud_resistance", "runner"], [("leather", 4), ("linen", 4), ("lily", 2), ("bronze", 2)])],
        "cloak": ("Armor_Set_SunlilyCloak", "Augur Cloak", "Petal over petal, saffron all the way down. It closes a little at night. Its clasp is worn like a ring.", [("linen", 10), ("lily", 3), ("rooibos", 6)])},
    "dunewalker": {"dir": "../dunewalker", "name": "Dunewalker", "head": "hood", "level": LEVEL, "masks": {"chest": COVER}, "pieces": [
        ("hood", "Armor_Set_DunewalkerMask", "Dunewalker Mask", '"c65c0e52-a9a5-4413-8dee-61d3ed55400b"', "Six turns of cloth and a sheet of bronze. The sand may have the rest.",
         ["crit_chance_ranged", "armor_cut", "recharge_stamina", "stamina", "fatal_precision"], [("linen", 6), ("bronze", 3), ("feather", 4), ("rooibos", 2)]),
        ("chest", "Armor_Set_DunewalkerCoat", "Dunewalker Coat", '"97497fd9-5f45-47c9-a309-7c29d80526c9"', "A hawk's wing on the bow arm, bronze on the other. Wrap it tight before the wind turns.",
         ["stamina", "armor_blunt", "recharge_stamina", "ranger", "vitality_surge"], [("linen", 10), ("feather", 14), ("leather", 6), ("bronze", 4), ("rooibos", 4)]),
        ("hands", "Armor_Set_DunewalkerBracers", "Dunewalker Bracers", '"a48c636b-df44-432e-96e4-96143e9515d6"', "The string has written on the bronze for years. It is nearly a sentence.",
         ["crit_chance_ranged", "armor_cut", "stamina", "recharge_stamina", "marksman"], [("leather", 4), ("bronze", 2), ("feather", 4), ("linen", 2)]),
        ("legs", "Armor_Set_DunewalkerTrousers", "Dunewalker Trousers", '"7ed803af-6484-4343-ae46-15c87bcb7019"', "Loose where it is hot, bound where there are thorns.",
         ["stamina", "armor_blunt", "sneak", "blessed_arrows", "swiftshot"], [("linen", 8), ("leather", 4), ("bronze", 2)]),
        ("feet", "Armor_Set_DunewalkerBoots", "Dunewalker Boots", '"ca13a5d1-eb7a-4afd-a0b2-5001860bb99f"', "They leave no tracks by morning. Nothing does, out there.",
         ["recharge_stamina", "armor_cut", "vs_wildlife", "stamina", "runner"], [("leather", 5), ("linen", 4), ("bronze", 2)])],
        "cloak": ("Armor_Set_DunewalkerCloak", "Dunewalker Cloak", "A hawk in pale thread over its own feathers. It is always about to turn. Its clasp is worn like a ring.", [("linen", 8), ("rooibos", 4), ("feather", 4)])},
    "steppewarden": {"dir": "../steppewarden", "name": "Steppe Warden", "head": "hat", "work": .10, "rare": None, "level": LEVEL,
        "masks": {"hat": "d60d3c92-549f-4450-8feb-f3f7662bbaed", "chest": COVER, "hands": "9be65b57-c499-4d90-9d24-409d7855ff98", "legs": "33ce9ac0-0c63-4284-a433-3effd299a663", "feet": "6a68c4f6-37db-4c5d-9379-57b1caa2d718"},
        "pieces": [
        ("hat", "Armor_Set_SteppeWardenHat", "Steppe Warden Hat", "FUR_HELMET", "Shade enough for two and a dog. The lanterns are for the walk home.", "WORK", [("straw", 16), ("bronze", 3), ("feather", 4), ("rooibos", 2)]),
        ("chest", "Armor_Set_SteppeWardenApron", "Steppe Warden Apron", "FUR_CHEST", "Seed on the right, cord on the left, and a sickle where you cannot sit on it.", "WORK", [("linen", 10), ("leather", 6), ("bronze", 2), ("rooibos", 3)]),
        ("hands", "Armor_Set_SteppeWardenGloves", "Steppe Warden Gloves", "FUR_ARMS", "Steppe grass cuts. These do not mind.", "WORK", [("leather", 4), ("linen", 3), ("bronze", 1)]),
        ("legs", "Armor_Set_SteppeWardenTrousers", "Steppe Warden Trousers", "FUR_LEGS", "Leather at the knees, for whoever talks to beans.", "WORK", [("linen", 8), ("leather", 4)]),
        ("feet", "Armor_Set_SteppeWardenBoots", "Steppe Warden Boots", "FUR_BOOTS", "Bound to the calf, so that the field stays in the field.", "WORK", [("leather", 6), ("linen", 4), ("straw", 6)])],
        "cloak": ("Armor_Set_SteppeWardenCape", "Steppe Warden Cape", "Woven on a loom that fits a saddle. The horse on it only ever runs home. Its clasp is worn like a ring.", [("linen", 6), ("rooibos", 3), ("straw", 4)])},
}
GLOW = {"stonecoil": ("helm", "chest", "hands", "legs", "feet"), "bonepicker": ("helm", "chest", "hands", "legs", "feet"), "sunlily": ("hood", "chest", "hands", "feet"), "dunewalker": ("hood", "hands"), "steppewarden": ("hat",)}


def sets(work):
    for s, S in SETS.items():
        S["glow"] = GLOW[s]; S["pieces"] = [p[:5] + (work if p[5] == "WORK" else p[5],) + p[6:] for p in S["pieces"]]
        _guids(os.path.join(HERE, S["dir"], "guids.json"), [p[0] for p in S["pieces"]] + ["cloak"], ("item", "name", "desc", "recipe", "model", "material"))
    return SETS


KEYS = ("coilshield", "coilmace", "glaive", "khopesh", "lilystaff", "lilywand", "dunebow", "kukri"); FIELDS = ("item", "name", "desc", "recipe", "visual", "model", "material")
_G = _guids(os.path.join(HERE, "zone3_guids.json"), KEYS, FIELDS); GUIDS = {k: {f: _G[k][f] for f in FIELDS[:5]} for k in KEYS}


def weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK):
    m = lambda k, s, f: still("../%s/glb/%s.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    r = lambda k, s, f, stem, src: skinned(stem, src, "../%s/glb/%s_rigged.glb" % (s, f), "../%s/tex/%s" % (s, f), _G[k]["model"], _G[k]["material"])
    W = [
        dict(key="coilshield", debug="Weapon_Set_OldSea", name="The Old Sea", set="Stonecoil Sentinel", clone='"0b3b5da3-302b-4d1d-951c-e634ccf069f8"', look="SHIELD_LOOK", text="A whole shell on a bronze door. Its colours move when nobody is looking.",
             model=m("coilshield", "stonecoil", "shield"), edit="", perks=["retaliation", "armor_blunt", "armor_pierce", "power_parry", "bash"], inputs=[("bronze", 6), ("hardwood", 6), ("fossil", 10), ("leather", 4)], icon="--tilt 0 --turn 20 --fill 0.94"),
        dict(key="coilmace", debug="Weapon_Set_CagedHeart", name="Caged Heart", set="Stonecoil Sentinel", clone="MACE", look="MACE_LOOK", text="Fossil ribs around something that still gives light. It beats when it hits.",
             model=m("coilmace", "stonecoil", "mace"), edit="s.physicalBluntDamage = 0.85; s.poisonDamage = 0.15", perks=["blunt", "stamina_on_hit", "vs_fell", "health_on_hit", "heavy_handed"], inputs=[("bronze", 6), ("hardwood", 3), ("fossil", 8), ("leather", 2)], icon="--fill 1.1"),
        dict(key="glaive", debug="Weapon_Set_CarrionWing", name="Carrion Wing", set="Bonepicker", clone="HAMMER", look="HAMMER_LOOK", text="A wing of bronze on a long shaft. It comes down in circles.",
             model=m("glaive", "bonepicker", "glaive"), edit="s.physicalBluntDamage = 0; s.physicalCutDamage = 0.9; s.physicalPierceDamage = 0.1; s.woodDamage = 12", perks=["cut", "crit_damage", "health_leech", "titan_edge", "barbarians_path"], inputs=[("bronze", 10), ("hardwood", 6), ("fossil", 5), ("feather", 6)], icon="--fill 1.0"),
        dict(key="khopesh", debug="Weapon_Set_LastRites", name="Last Rites", set="Bonepicker", clone="SWORD", look="SWORD_LOOK", text="It hooks, it cuts, it says a few words.",
             model=m("khopesh", "bonepicker", "khopesh"), edit="d.dmgMod = 1.05; d.speedMod = 0.95", perks=["cut", "merciless", "crit_damage", "health_leech", "vs_wildlife"], inputs=[("bronze", 8), ("leather", 2), ("fossil", 3), ("feather", 3)], icon="--fill 1.06"),
        dict(key="lilystaff", debug="Weapon_Set_Noonflower", name="Noonflower", set="Sunlily Augur", clone='"%s"' % STAFF, look='"%s"' % STAFF_LOOK, text="It turns to follow the sun. Under a roof it turns to follow you.",
             model=r("lilystaff", "sunlily", "staff", "wpn_staff_01", "43c7c65e-3e1d-41a0-87c7-68a950622129"), edit="", perks=["fire", "mana_on_hit", "max_mana", "crit_chance_magic", "mana_currents"], inputs=[("hardwood", 6), ("bronze", 6), ("lily", 8), ("linen", 3)], icon="--fill 1.0"),
        dict(key="lilywand", debug="Weapon_Set_FirstLight", name="First Light", set="Sunlily Augur", clone=balance.wand("fire", LEVEL), look='"%s"' % FIRE_WAND_LOOK, text="A bud that has been about to open since the day it was picked.",
             model=r("lilywand", "sunlily", "wand", "wpn_wand_01", "77940b81-9744-4e97-a0ce-33873ece5699"), edit="", perks=["fire", "mana_on_hit", "crit_chance_magic", "wand_mastery", "quick_charge"], inputs=[("hardwood", 3), ("bronze", 3), ("lily", 6), ("leather", 2)], icon="--fill 1.0"),
        dict(key="dunebow", debug="Weapon_Set_FarHorizon", name="Far Horizon", set="Dunewalker", clone="BOW", look="BOW_LOOK", text="Bronze over old wood, bent toward whatever is furthest away.",
             model=r("dunebow", "dunewalker", "bow", "wpn_bow_01", "cecf1fb9-dc4b-4493-a3c4-2a91479ce819"), edit="", perks=["pierce", "crit_chance_ranged", "vs_wildlife", "reaping", "marksman"], inputs=[("hardwood", 8), ("bronze", 5), ("leather", 3), ("feather", 6)], icon="--fill 1.0"),
        dict(key="kukri", debug="Weapon_Set_Sandbite", name="Sandbite", set="Dunewalker", clone="SWORD", look="SWORD_LOOK", text="The curve does the work. You only have to mean it.",
             model=m("kukri", "dunewalker", "kukri"), edit="d.dmgMod = 0.85; d.speedMod = 1.15", perks=["cut", "crit_chance", "backstab", "sneak", "vs_wildlife"], inputs=[("bronze", 5), ("leather", 2), ("feather", 2), ("hardwood", 1)], icon="--fill 1.0")]
    return [dict(w, level=LEVEL) for w in W]
