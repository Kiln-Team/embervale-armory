"""The four sets' weapons, first real version: Embervale Armory (../../flameguard, left as it is) plus the weapons of
WEAPONS below. Writes sets_v1.json (for make_mod.py) and sets_v1_content.lua (the Embervale script with one block added).

  python gen_pack.py          then build.sh (icons, this script, make_mod.py) and stage_check.sh

ONE TABLE: a weapon is one entry of WEAPONS. To change
  the model          "model": a function call giving the prop's source (still / skinned / chain below); the item, texts
                     and recipe stay. A new mesh under the same GUIDs is fine while the pack is not shared.
  the class          "clone" (the game item copied: its moves) and "look" (the game's visuals template copied): names of
                     the Embervale script's locals, or a quoted GUID.
  the rare material  RARE, once for all, or "rare" in one entry.
A pair (the game's dagger pairs) has a parent template and a left and a right one: this block makes one template per
weapon, so a pair needs its own few lines (../../fit/gear_fit.lua line 126 has a working one).
GUIDs of items, names, texts, recipes and visuals are in GUIDS: fixed, never reused. Models and materials keep the
trials' GUIDs."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json
import os
import re

import armour
import balance
import pairs
import zone3
import zone4
import zone5
import zone6, endgame

HERE = os.path.dirname(os.path.abspath(__file__))
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from duskswallow import pack as duskswallow      # the Dusk Swallow, from 0.26.0 on (../duskswallow/pack.py)
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from unlithour import pack as unlithour      # the Lady of the Unlit Hour, from 0.26.0 on (../unlithour/pack.py)
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from ivoryrook import pack as ivoryrook      # the Ivory Rook, from 0.26.0 on (../ivoryrook/pack.py)
VERSION = tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split(".")))
import sys as _s; _s.path.append(os.path.join(HERE, "../..")); from forge import kindling      # the Flameguard Forge's own workshop, from 0.26.0 on (../../forge/kindling.py)
FLAME = "../../flameguard"
LEVEL = 8
RARE = ("G.ember.item", 1)   # the Keeper's Ember, shared by all four sets for now

DAGGER = {"guid": "f735679c-e440-44a9-a68f-3fcf7611d445", "json": "../../export_chain/models/wpn_dagger_t7_common_01.json"}
DAGGER_MATERIAL = "4c5df886-5a06-4a86-a4a8-c4d26ccad2fa"  # has an emissive image; the donor where the source has none
STAFF = "05532bb1-746d-4f37-9616-8a9da4cca667"            # Weapon_T1_2H_Staff_01
STAFF_LOOK = "61069584-3b1d-475c-a7dd-d89f36a69f0d"
FIRE_WAND = "2b2a672c-45c1-4455-863e-27756a45a3ad"        # Weapon_T1_1H_Wand_01_Fire
FIRE_WAND_LOOK = "5e669a01-bec2-43f7-a922-5d0601a61118"
TIP = {"sundial": " tip = 0.248,", "coralwand": " tip = 0.205,"}   # metres from the game wand's tip (0.523) back towards the hand (+x): the middle of the dial (0.275) and the pearl (0.318)
FOG_WAND = "85b5e6ce-4a8a-4184-af6e-2ec5adffa62b"         # Weapon_T4_1H_Wand_01_Fog: its cast and its own effect
FOG_WAND_LOOK = "32dda566-85f7-4961-8e8c-6ed1daac99f0"


# ---- where a weapon's model comes from ----
def texture(folder, material, donor):
    """folder: <trial>/tex or <trial>/tex/<key>; the linear glow map lies in the same place under tex_src."""
    t = {"albedo_dir": folder, "slot": 0, "blocks": True, "flat_size": 64, "material_guid": material,
         "emissive_float": folder.replace("/tex", "/tex_src", 1) + "/emissive_linear.npy", "emissive_size": 1024}
    if donor:
        t["emissive_donor"] = DAGGER_MATERIAL
    return t


def still(glb, tex, model, material):
    """A still one-piece weapon on the game's glowing dagger material."""
    return {"glb": glb, "source_model_guid": DAGGER["guid"], "source_model_json": DAGGER["json"], "model_guid": model,
            "keep_origin": True, "scale": 1.0, "material": 0, "texture": texture(tex, material, False)}


def skinned(stem, source, glb, tex, model, material):
    """A bow, staff or wand on the game weapon's joints."""
    base = "../../export_2026-12-22_t1/models/" + stem
    return {"glb": glb, "hierarchy": base + ".hierarchy.json", "source_model_guid": source, "source_model_json": base + ".json",
            "model_guid": model, "texture": texture(tex, material, True)}


def chain(glb, tex, model, material):
    """A flail on the game chain dagger's swinging joints, as the Flameguard flail."""
    base = "../../export_chain/models/wpn_dagger_t7_epic_02_chain"
    return {"game_dump": base, "keep_simulation": True, "chain_glb": glb,
            "chain_slots": [[-1, 0.5, 0], [0.5, 0.7, 1, 0.5], [0.7, 0.9, 2, 0.5], [0.9, 9, 3, 0.5]], "chain_shift": [0, 0.625, 0],
            "chain_scale": 1.628, "material": 0, "source_model_guid": "c53c8513-9769-42ed-97e5-efd8c567a941",
            "source_model_json": base + ".json", "model_guid": model, "texture": texture(tex, material, True)}


FLAME2 = "../flameguard_w2"                 # the Flameguard's eight weapons, made anew in Blender (0.24.0)
FLAME2_KEYS = ("falchion", "sickle", "morning_star", "scythe", "war_pick", "shield", "bow", "flail")


def new_flame(pack):
    """The Flameguard's weapons and bag pictures from FLAME2, each on its own model and material GUID."""
    for p in pack["props"]:
        k = p["name"].replace("flameguard_", "")
        if k not in FLAME2_KEYS: continue
        old = p["model_guid"], p["texture"]["material_guid"]; glb, tex = "%s/glb/%s.glb" % (FLAME2, k), "%s/tex/%s" % (FLAME2, k)
        new = (skinned("wpn_bow_01", p["source_model_guid"], glb.replace("bow.", "bow_rigged."), tex, *old) if k == "bow" else
               chain(glb, tex, *old) if k == "flail" else still(glb, tex, *old))
        name = p["name"]; p.clear(); p.update({"name": name}, **new)
        assert pack["icons"][k]; pack["icons"][k] = "%s/icons/%s" % (FLAME2, k)


# the Flameguard's armour of its own (0.24.0): its piece, the finished model's key, the item whose hide mask it takes
FLAME_ARMOUR = (("helm", "helm", "2f332ac2-0018-4918-95e9-875d4cdd8e05"), ("hauberk", "chest", "c893951e-6576-40f5-a190-5e170f54aca7"),
                ("bracers", "hands", "990d812e-0d6b-4c54-9d9a-2d5040f060da"), ("greaves", "legs", "31e5a68d-df86-43e1-9608-0151cb40b651"),
                ("boots", "feet", "dbaf9a42-56b2-40c5-9aa3-d4855ec57d16"))
FLAME_TEXTS = (("An iron cap with a nose guard, blackened by the altar fires it stood watch over.", "A closed helm with a crest of bronze flames, blackened by the altar fires it stood watch over."),
               ("Leather and mail under iron shoulder plates. The breast plate bears the flame of the wardens.", "Black iron over red quilting, mended more than once. The breast plate bears the flame of the wardens, and a coal rides on the shoulder."),
               ("Iron-banded bracers, scorched where the keepers reached into the coals.", "Iron splints over leather, scorched where the keepers reached into the coals."),
               ("Hobnailed boots, tarred against the damp of the Shroud.", "Iron over tarred leather, against the damp of the Shroud."))


def new_flame_armour(pack, lua):
    """The Flameguard's armour from ../flameguard2_f, built like the Emberforged set's (same joints, two materials, a skirt of cloth)."""
    M = json.load(open(os.path.join(HERE, "flame2_guids.json"))); P = {p["name"]: p for p in pack["props"]}
    for piece, key, _ in FLAME_ARMOUR:
        p, like = P["flameguard_" + piece], json.loads(json.dumps(P["emberforged_" + key]).replace("../emberforged_f/", "../flameguard2_f/"))
        assert "emberforged" not in json.dumps(dict(like, name="")), "the Emberforged set is not the finished one"
        old = p["model_guid"]; p.clear(); p.update(like, name="flameguard_" + piece, model_guid=old); p["texture"]["material_guid"] = M[piece]
        pack["icons"]["flameguard_" + piece] = "icons_f/flameguard2_" + key
        if key in armour.SECOND: armour.EXTRA["second"].append('model("%s").materials[2].material = "%s"' % (old, armour.SECOND[key]))
        if key == "chest":
            armour.EXTRA["soft"].append(old)
            p["own_chain"] = bool(json.load(open(os.path.join(HERE, "../flameguard2_f/soft/chest.json"))).get("chain"))
    c = M.pop("cloak"); cloak = json.loads(json.dumps(P["emberforged_cloak"]).replace("../emberforged_f/", "../flameguard2_f/").replace("../emberforged/", "../flameguard2/"))
    cloak.update(name="flameguard_cloak", model_guid=c["model"]); cloak["texture"]["material_guid"] = c["material"]; assert "emberforged" not in json.dumps(cloak); pack["props"].append(cloak)
    pack["icons"]["flameguard_cloak"] = "icons_f/flameguard2_cloak"
    armour.EXTRA["cloaks"].append(armour.capsules(c["model"], json.load(open(os.path.join(HERE, "../flameguard2/cloak/shapes.json")))))
    armour.EXTRA["rows"].append('\t\t{ g = { %s },\n\t\t  debug = "Armor_Flameguard_Cloak", name = "Flameguard Cloak", clone = "%s", icon = "flameguard_cloak", rarity = "Uncommon",\n'
                                '\t\t  text = "Ember-red wool. The sparks got through it, and it still kept someone warm. Its clasp is worn like a ring. Cloak of the Flameguard set.",\n'
                                '\t\t  inputs = { { MAT.cloth, 5 }, { MAT.string, 4 }, { MAT.charcoal, 4 }, { MAT.fur, 2 } } },\n'
                                % (", ".join('%s = "%s"' % (k, c[k]) for k in ("item", "name", "desc", "recipe", "model")), balance.ring("tank", None)))
    for a, b in FLAME_TEXTS:
        assert lua.count(a) == 1, "the Embervale script changed"; lua = lua.replace(a, b)
    a = lua.index("local ARMOUR_PIECES = {"); b = lua.index("\n}\n", a)                       # every piece's text ends with the set and its bonus
    part, n = re.subn(r'(\n\t  text = "[^"\n]*)"', lambda m: m.group(1) + " Flameguard set." + armour.set_bonus.text("flameguard", None) + '"', lua[a:b]); assert n == 5
    lua = lua[:a] + part + lua[b:]
    a = "\t\t\tif g.model then it.equipment.visualModel = g.model; it.iconModel = g.model end\n"; assert lua.count(a) == 1, "the Embervale script changed"
    lua = lua.replace(a, a + "\t\t\tlocal like = resource(({ %s })[p.key], \"keen::ItemInfo\", \"the item with the hide mask of \" .. p.debug).data.equipment\n"
                      "\t\t\tit.equipment.hideMask, it.equipment.blendShapeMask = like.hideMask, like.blendShapeMask\n" % ", ".join('%s = "%s"' % (x[0], x[2]) for x in FLAME_ARMOUR))
    a = '\tcontent.add_item{ guid = g.kindled, name_guid = g.kindled_name, debug_name = p.debug .. "_Kindled", name = "Kindled " .. p.name,\n'; i = lua.rindex(a)
    assert lua.count(a) == 2, "the Embervale script changed"
    return lua[:i] + '\tcontent.set_icon(g.item, require("icon_flameguard_" .. p.key))\n' + lua[i:], list(M.values()) + list(c.values())


T = "../weapons_trial"

# the game keeps dmgMod x speedMod at 1.0 for one hand, 1.5 for two, 0.65-0.715 for daggers: stay within 5 %
# damage: d = it.damageSetup, s = its distribution (shares; tool damage is in points). "icon": render_icon.py's options
# (a skinned weapon's picture is made from its glb without the joints, "<key>.glb" beside "<key>_rigged.glb").
WEAPONS = [
    # ---- Noon Lion (tank)
    {"key": "shield", "debug": "Weapon_Set_ZenithSun", "name": "Zenith Sun", "set": "Noon Lion", "clone": "SHIELD", "look": "SHIELD_LOOK",
     "text": "A disc ringed with rays around a roaring lion. At noon it is hard to look at.",
     "model": still(T + "/glb/shield.glb", T + "/tex/shield", "2e522664-7dc1-4743-bd88-319f0153e7d6", "b5a2f020-11e2-46e0-ab5a-13d8542e7185"),
     "edit": "it.blockSetup.quality = 0.25",
     "perks": ["retaliation", "armor_blunt", "armor_pierce", "power_parry", "bash"],
     "inputs": [("sheets", 4), ("logs", 4), ("nails", 6), ("fur", 2), ("resin", 2)],
     "icon": "--tilt 0 --turn 20 --fill 0.94"},
    {"key": "pick", "debug": "Weapon_Set_ZenithTalon", "name": "Zenith Talon", "set": "Noon Lion", "clone": "HAMMER", "look": "HAMMER_LOOK",
     "text": "Two brass talons closed around a caged sun. It finds the gap in any plate.",
     "model": still(T + "/glb/pick.glb", T + "/tex/pick", "c4985f06-5a3c-45cd-9991-1b4b0fa78dfd", "64ab7e91-69be-4ed9-85a8-12bb5e36a719"),
     "edit": "d.dmgMod = 1.425; s.physicalBluntDamage = 0; s.physicalPierceDamage = 1; s.stoneDamage = 12; s.metalDamage = 8",
     "perks": ["pierce", "stamina_on_hit", "vs_skeletons", "durability_on_kill", "mason"],
     "inputs": [("sheets", 4), ("logs", 4), ("nails", 4), ("flint", 4), ("charcoal", 4)], "icon": "--fill 1.22"},
    {"key": "mace", "debug": "Weapon_Set_ArmillarySun", "name": "Armillary Sun", "set": "Noon Lion", "clone": "HAMMER", "look": "HAMMER_LOOK",
     "text": "An orb in crossed rings, as the star readers drew the heavens. It was never meant to be gentle.",
     "model": still("../mace_trial/mace_trial.glb", "../mace_trial/tex", "f5abbf43-f8ea-4f2b-9751-4ddc9ecfcd7b", "0f938ab2-0072-472d-bdb4-09a5e49533e0"),
     "edit": "s.physicalBluntDamage = 0.8; s.magicalFireDamage = 0.2",
     "perks": ["blunt", "health_on_hit", "vs_fell", "retaliation", "heavy_handed"],
     "inputs": [("sheets", 4), ("logs", 4), ("nails", 4), ("charcoal", 6), ("resin", 2)], "icon": "--fill 1.27"},
    # ---- Sporecap Seer (caster)
    {"key": "staff", "debug": "Weapon_Set_VeiledLady", "name": "Veiled Lady", "set": "Sporecap Seer", "clone": '"%s"' % STAFF, "look": '"%s"' % STAFF_LOOK,
     "text": "A morel on a long stem, in a skirt of glowing lace. Seers say she listens.",
     "model": skinned("wpn_staff_01", "43c7c65e-3e1d-41a0-87c7-68a950622129", T + "/glb/staff_rigged.glb", T + "/tex/staff",
                      "e279caf3-1af5-4607-bc33-0a765566bcbd", "5518f0fa-0d42-4ed8-9b09-59f4b708d712"),
     "edit": "", "perks": ["fog", "mana_on_hit", "max_mana", "crit_chance_magic", "mana_currents"],
     "inputs": [("logs", 4), ("string", 3), ("mycelium", 8), ("spores", 6), ("shroud_liquid", 2)], "icon": "--fill 1.0"},
    {"key": "wand", "debug": "Weapon_Set_SporeVial", "name": "Spore Vial", "set": "Sporecap Seer", "clone": '"%s"' % FIRE_WAND, "look": '"%s"' % FOG_WAND_LOOK,
     "text": "Root claws grip a stoppered vial. Shake it, and the Shroud answers.",
     "model": skinned("wpn_wand_01", "77940b81-9744-4e97-a0ce-33873ece5699", T + "/glb/wand_rigged.glb", T + "/tex/wand",
                      "03dbaaf3-08e7-4696-8a62-d4da5c5db344", "6eeef1ba-d0f4-4187-aadd-de161f8d56a7"),
     "edit": 's.magicalFireDamage = 0; s.magicalFogDamage = 1; local w = resource("%s", "keen::ItemInfo", "the fog wand").data; it.sequences = w.sequences; it.equipment.placedEntity = w.equipment.placedEntity' % FOG_WAND, "perks": ["fog", "poisons", "mana_on_hit", "crit_chance_magic", "wand_mastery"],
     "inputs": [("bones", 4), ("string", 2), ("resin", 2), ("spores", 8), ("shroud_liquid", 3)], "icon": "--fill 1.0"},
    {"key": "knife", "debug": "Weapon_Set_GillHook", "name": "Gill Hook", "set": "Sporecap Seer", "clone": "SWORD", "look": "SWORD_LOOK",
     "text": "A hooked blade engraved like the underside of a cap. It was made for cutting offerings.",
     "model": still(T + "/glb/knife.glb", T + "/tex/knife", "e3093769-ab96-4eb1-93ec-d99d486b9569", "c30f0dc8-2963-4a46-b25e-49ac12306c08"),
     "edit": "d.dmgMod = 0.85; d.speedMod = 1.15",
     "perks": ["cut", "mana_on_hit", "max_mana", "crit_chance", "poisons"],
     "inputs": [("scraps", 5), ("bones", 4), ("string", 2), ("mycelium", 6), ("spores", 4)], "icon": "--fill 1.16"},
    # ---- Wolfskin Berserker (melee)
    {"key": "axe", "debug": "Weapon_Set_HowlerAxe", "name": "Howler Axe", "set": "Wolfskin Berserker", "clone": "AXE", "look": "AXE_LOOK",
     "text": "An iron wolf head spitting a crescent blade.",
     "model": still("../axe_trial/axe_trial.glb", "../axe_trial/tex", "c348b0cb-e2e9-4ff1-a544-3f5bda57a8a5", "166e771e-d066-4595-907e-e264917a97f4"),
     "edit": "d.dmgMod = 1.05; s.woodDamage = 9",
     "perks": ["cut", "crit_chance", "merciless", "health_on_hit", "blood_rage"],
     "inputs": [("scraps", 6), ("logs", 2), ("string", 2), ("fur", 2), ("bones", 4)], "icon": "--fill 0.97"},
    {"key": "falchion", "debug": "Weapon_Set_FangBack", "name": "Fang-Back Falchion", "set": "Wolfskin Berserker", "clone": "SWORD", "look": "SWORD_LOOK",
     "text": "Fangs set down the spine of the blade, an antler for a guard.",
     "model": still(T + "/glb/falchion.glb", T + "/tex/falchion", "c625d584-c43c-4ca8-a2e6-181ca84553f2", "a9bfcb6d-a0ab-4350-8dec-b67d5affd5f9"),
     "edit": "d.dmgMod = 0.95; d.speedMod = 1.1; s.physicalCutDamage = 0.85; s.physicalPierceDamage = 0.15",
     "perks": ["cut", "crit_damage", "vs_wildlife", "backstab", "slasher"],
     "inputs": [("sheets", 3), ("logs", 2), ("string", 2), ("bones", 6), ("tar", 2)], "icon": "--fill 1.06"},
    {"key": "flail", "debug": "Weapon_Set_CagedEmber", "name": "Caged Ember", "set": "Wolfskin Berserker", "clone": "MACE", "look": "CHAIN_MACE_LOOK",
     "text": "A cage of ribs around a live coal, on a chain. It howls when swung.",
     "model": chain(T + "/glb/flail.glb", T + "/tex/flail", "fc15a0c9-6d64-4988-86da-38e206b69296", "f04501cc-dac1-4e52-b0be-2c6a845a94ea"),
     "edit": "d.dmgMod = 1.05; s.physicalBluntDamage = 0.7; s.magicalFireDamage = 0.3",
     "perks": ["blunt", "fire", "merciless", "crit_damage", "brute"],
     "inputs": [("sheets", 4), ("scraps", 6), ("logs", 2), ("bones", 4), ("charcoal", 6), ("nails", 4)], "icon": "--fill 1.16"},
    {"key": "greataxe", "debug": "Weapon_Set_TwinHowler", "name": "Twin Howler Greataxe", "set": "Wolfskin Berserker", "clone": "HAMMER", "look": "HAMMER_LOOK",
     "text": "Two wolf heads back to back, two crescent bits. One swing is usually enough.",
     "model": still("../greataxe_v2/glb/greataxe2.glb", "../greataxe_v2/tex/greataxe2", "ffcc5027-e034-4549-8739-c97905443346", "0db45e03-5c56-4f03-b0d8-0aff6f945a13"),
     "edit": "s.physicalBluntDamage = 0; s.physicalCutDamage = 1; s.woodDamage = 10",
     "perks": ["cut", "crit_damage", "health_leech", "titan_edge", "barbarians_path"],
     "inputs": [("sheets", 5), ("logs", 4), ("fur", 3), ("bones", 4), ("string", 2)], "icon": "--fill 1.0"},
    # ---- Greenwood Stalker (ranger)
    {"key": "bow", "debug": "Weapon_Set_HeartwoodStag", "name": "Heartwood Stag", "set": "Greenwood Stalker", "clone": "BOW", "look": "BOW_LOOK",
     "text": "Two living staves joined under an antler crown. The heartwood still glows like fireflies.",
     "model": skinned("wpn_bow_01", "cecf1fb9-dc4b-4493-a3c4-2a91479ce819", T + "/glb/bow_rigged.glb", T + "/tex/bow",
                      "3cec536d-5e4b-4b4a-86d3-833a94f81652", "425ef508-6c1b-4688-9ebc-cf7bfa695df4"),
     "edit": "", "perks": ["pierce", "crit_chance_ranged", "vs_wildlife", "reaping", "marksman"],
     "inputs": [("logs", 4), ("string", 4), ("twigs", 6), ("resin", 2), ("fibre", 4)], "icon": "--fill 1.0"},
    {"key": "sickle", "debug": "Weapon_Set_ThornmotherClaw", "name": "Thornmother Claw", "set": "Greenwood Stalker", "clone": "AXE", "look": "AXE_LOOK",
     "text": "A great thorn, still sprouting. What it cuts does not heal clean.",
     "model": still(T + "/glb/sickle.glb", T + "/tex/sickle", "b28c301d-9eb2-42f6-90eb-bf205cf9fcd8", "2936e59e-895f-453b-81ce-8f566cff9459"),
     "edit": "s.physicalCutDamage = 0.7; s.poisonDamage = 0.3",
     "perks": ["cut", "poisons", "backstab", "sneak", "backstab_mastery"],
     "inputs": [("scraps", 6), ("dead_wood", 2), ("fibre", 4), ("gland", 2), ("goo", 2)], "icon": "--fill 0.97"},
    {"key": "hatchet", "debug": "Weapon_Set_AntlerHatchet", "name": "Antler Hatchet", "set": "Greenwood Stalker", "clone": "AXE", "look": "AXE_LOOK",
     "text": "A small hand axe on an antler haft, its head cut with a root spiral.",
     "model": still(T + "/glb/hatchet.glb", T + "/tex/hatchet", "2f57610d-f08f-42ac-804e-dc876ac89cb9", "eefba0e1-b70e-4159-ad73-c9e1c0c4c23f"),
     "edit": "d.dmgMod = 0.95; d.speedMod = 1.1",
     "perks": ["cut", "crit_chance", "vs_wildlife", "stamina_on_hit", "lumberjack"],
     "inputs": [("scraps", 4), ("twigs", 4), ("bones", 2), ("string", 2)], "icon": "--fill 0.96"},
    # ---- Indigo Fen Stalker (ranger, zone 2)
    {"key": "fenbow", "debug": "Weapon_Set_Reedsong", "name": "Reedsong", "set": "Indigo Fen Stalker", "clone": "BOW", "look": "BOW_LOOK", "level": 13,
     "text": "Horn and black wood under a coat of scales. The string hums the way reeds do before rain.",
     "model": skinned("wpn_bow_01", "cecf1fb9-dc4b-4493-a3c4-2a91479ce819", "../fenstalker/glb/bow_rigged.glb", "../fenstalker/tex/bow",
                      "237e8c3b-47b6-4c5b-879f-1d83a3466d25", "76f8b707-16fa-49ff-826c-c1ba55181a7c"),
     "edit": "", "perks": ["pierce", "crit_chance_ranged", "poisons", "reaping", "marksman"],
     "inputs": [("scales", 6), ("hardwood", 6), ("linen", 4), ("copper", 2)], "icon": "--fill 1.0"},
    {"key": "fenfang", "debug": "Weapon_Set_FenFang", "name": "Fen Fang", "set": "Indigo Fen Stalker", "clone": "SWORD", "look": "SWORD_LOOK", "level": 13,
     "text": "Blue watered steel with a lizard's back. It parts reeds without a sound.",
     "model": still("../fenstalker/glb/knife.glb", "../fenstalker/tex/knife", "d4f31757-b28b-4401-ae00-ae7cde6fc55f", "3d04f837-2f06-4a54-9a21-3361889140e8"),
     "edit": "d.dmgMod = 0.85; d.speedMod = 1.15", "perks": ["cut", "poisons", "backstab", "sneak", "vs_wildlife"],
     "inputs": [("copper", 4), ("scales", 3), ("indigo", 2), ("linen", 2)], "icon": "--fill 1.0"},
    # ---- zone 2: Lantern-Moth Oracle (caster)
    {"key": "mothstaff", "debug": "Weapon_Set_LampInTheReeds", "name": "Lamp in the Reeds", "set": "Lantern-Moth Oracle", "clone": '"%s"' % STAFF, "look": '"%s"' % STAFF_LOOK, "level": 13,
     "text": "The cage has no lock. The moth has simply never wanted to leave.",
     "model": skinned("wpn_staff_01", "43c7c65e-3e1d-41a0-87c7-68a950622129", "../mothoracle/glb/staff_rigged.glb", "../mothoracle/tex/staff", "81a0c891-4436-469c-8944-756323eb249f", "f6ba6a26-36a6-4b08-801c-a972974610af"),
     "edit": "", "perks": ["fire", "mana_on_hit", "max_mana", "crit_chance_magic", "mana_currents"],
     "inputs": [("hardwood", 6), ("copper", 5), ("amber", 4), ("indigo", 2)], "icon": "--fill 1.0"},
    {"key": "mothwand", "debug": "Weapon_Set_Cocoon", "name": "Cocoon", "set": "Lantern-Moth Oracle", "clone": balance.wand("fire", 13), "look": '"%s"' % FIRE_WAND_LOOK, "level": 13,
     "text": "Warm to hold, and a little warmer every night.",
     "model": skinned("wpn_wand_01", "77940b81-9744-4e97-a0ce-33873ece5699", "../mothoracle/glb/wand_rigged.glb", "../mothoracle/tex/wand", "f104e331-25eb-4c45-80b6-8f318de669b7", "e638702c-9061-4f8f-a89b-718bb162528b"),
     "edit": "", "perks": ["fire", "mana_on_hit", "crit_chance_magic", "wand_mastery", "quick_charge"],
     "inputs": [("hardwood", 3), ("copper", 2), ("amber", 4), ("string", 3)], "icon": "--fill 1.0"},
    # ---- Tuskreaver (melee, zone 2)
    {"key": "tuskaxe", "debug": "Weapon_Set_TwinTusk", "name": "Twin Tusk", "set": "Tuskreaver", "clone": "HAMMER", "look": "HAMMER_LOOK", "level": 13,
     "text": "Two corrupted tusks bent around one shaft. They still try to grow.",
     "model": still("../tuskreaver/glb/greataxe.glb", "../tuskreaver/tex/greataxe", "9dcc95c2-bef2-4ea0-8443-6a026aa89141", "fa4b8d5a-0563-4d50-b754-aed4f277d64b"),
     "edit": "s.physicalBluntDamage = 0; s.physicalCutDamage = 1; s.woodDamage = 11", "perks": ["cut", "crit_damage", "health_leech", "titan_edge", "barbarians_path"],
     "inputs": [("copper", 6), ("hardwood", 6), ("bones", 8), ("fur", 2)], "icon": "--fill 1.0"},
    {"key": "cleaver", "debug": "Weapon_Set_Gristle", "name": "Gristle", "set": "Tuskreaver", "clone": "AXE", "look": "AXE_LOOK", "level": 13,
     "text": "Black iron with a tusk for a spine. It was a kitchen knife once, in a very bad kitchen.",
     "model": still("../tuskreaver/glb/cleaver.glb", "../tuskreaver/tex/cleaver", "12fa355d-f57b-488a-88cb-8f89e850bd14", "88d114e4-8167-4412-9d88-ed62ffa1e0ec"),
     "edit": "", "perks": ["cut", "merciless", "crit_damage", "health_leech", "vs_wildlife"],
     "inputs": [("copper", 3), ("scraps", 6), ("bones", 5), ("hardwood", 2)], "icon": "--fill 1.0"},
    # ---- zone 2: Amberback Bulwark (tank)
    {"key": "wingcase", "debug": "Weapon_Set_Wingcase", "name": "Wingcase", "set": "Amberback Bulwark", "clone": '"2646dbd2-6cfc-491a-a9d1-ac2a98218279"', "look": "SHIELD_LOOK", "level": 13,
     "text": "Two copper wings that never open. Stand behind them and wait.",
     "model": still("../amberback/glb/shield.glb", "../amberback/tex/shield", "d24029b8-b974-476a-9ad5-ff25e956ab52", "ae9b3147-090c-4978-b392-749bd900d452"),
     "edit": "", "perks": ["retaliation", "armor_blunt", "armor_pierce", "power_parry", "bash"],
     "inputs": [("copper", 6), ("hardwood", 6), ("amber", 3), ("scales", 3)], "icon": "--tilt 0 --turn 20 --fill 0.94"},
    {"key": "amberhammer", "debug": "Weapon_Set_AmberHammer", "name": "Resin Knock", "set": "Amberback Bulwark", "clone": "MACE", "look": "MACE_LOOK", "level": 13,
     "text": "A lump of amber between two copper caps. It hums a little after every blow.",
     "model": still("../amberback/glb/hammer.glb", "../amberback/tex/hammer", "e55bc600-2085-43ef-8f87-c612c2832421", "e78b3517-9063-4483-950d-96ecb9127dec"),
     "edit": "s.physicalBluntDamage = 0.85; s.magicalFireDamage = 0.15", "perks": ["blunt", "stamina_on_hit", "vs_fell", "health_on_hit", "heavy_handed"],
     "inputs": [("copper", 6), ("hardwood", 3), ("amber", 4), ("linen", 2)], "icon": "--fill 1.1"},
]
WEAPONS += zone3.weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK) + zone4.weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK) + zone5.weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK) + zone6.weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK) + endgame.weapons(still, skinned, STAFF, STAFF_LOOK, FIRE_WAND, FIRE_WAND_LOOK)
if duskswallow.ON: WEAPONS += duskswallow.weapons(still)
if unlithour.ON: WEAPONS += unlithour.weapons(skinned, STAFF, STAFF_LOOK)
if ivoryrook.ON: WEAPONS += ivoryrook.weapons(still)
GUIDS = {
    **zone3.GUIDS, **zone4.GUIDS, **zone5.GUIDS, **zone6.GUIDS, **endgame.GUIDS,
    "wingcase": {"item": "c3d02ef6-b776-4d4d-88f8-ee5356e71135", "name": "ff4388c4-d853-4bf7-8edb-80d1ffd2011d", "desc": "b7b92885-6ee9-4d4d-8532-337c0ee755cf", "recipe": "98cbdb99-e42f-467c-96e8-b7601b4e1a32", "visual": "88080958-dad9-4863-b3d2-24f691880583"},
    "fenbow": {"item": "3659574a-7719-486c-8ab6-050314a8e386", "name": "a9520138-64b7-40ca-a99c-eea6c4c41bb8", "desc": "199835d2-4905-4473-b03e-7ac7b971028a", "recipe": "0282c1e5-41c7-4f4a-a22c-916f9f91bacd", "visual": "38818e1c-29e4-466c-b990-8da0df496248"},
    "fenfang": {"item": "8a72823b-862a-4970-a073-998659c56950", "name": "824b25df-7943-4cb7-8afa-81399653a6dc", "desc": "ebb2ce40-b31a-49bf-9c6d-03aefe5b6200", "recipe": "2410e5a9-953c-46b1-870d-b82238d42b76", "visual": "ab0518a8-7c06-433f-aa43-8b56b56e6289"},
    "amberhammer": {"item": "592d2e40-7384-443a-8dd9-cdac1b85fa7c", "name": "86a8c3ff-c4e7-4227-b7a0-4aec90a2e6bb", "desc": "3528b609-5763-4ed4-85b8-047b9d613e64", "recipe": "0ce00a35-2945-41a2-af4c-6338d338c54c", "visual": "8aa7e7cb-732b-4ba2-a575-db78de324c12"},
    "shield": {"item": "04d7579b-3aa4-4201-b378-237ba373abcc", "name": "61d07a05-6cce-4b76-8f67-6c3432454143", "desc": "83f11973-9e75-49bb-93ee-2c9e5029770d", "recipe": "e6ca7f0a-dd9f-4f31-8f4f-1ba5f5609b89", "visual": "814eddcb-1866-466f-a5ca-01efe07031f1"},
    "pick": {"item": "02de53f3-a9fb-4d6c-a27c-2762ecd8aa85", "name": "99078e75-0cda-453c-b064-141eb18f812c", "desc": "7a15401b-0c75-4251-bbf0-40ac31ceb6b4", "recipe": "436536d4-cdfe-48cb-89fe-4018112260b8", "visual": "aee3bde7-9511-47de-8065-693e233b96be"},
    "mace": {"item": "2ecab2bb-5781-4791-9882-df9ec1f72cab", "name": "6942c2f2-7919-40bf-9ac0-d7865ec86c31", "desc": "f7ccfb09-2339-4124-a7bc-b6a0a62f0d4c", "recipe": "148b86a9-59da-4b35-a010-73b5d8411702", "visual": "18b04f0f-0240-4ef7-8dcb-e65c4ac41135"},
    "staff": {"item": "5c503d99-a3e2-4528-86bc-48e06d573e13", "name": "daac9dbc-c0e9-4dcf-a85b-8719e2ac6213", "desc": "20d03ca4-4eba-4ead-839d-d4c8c4c0789c", "recipe": "d94e3fb9-2c8b-44cd-99b4-b785c7e8e6d8", "visual": "3b91a904-4af6-416d-87be-47f0c7b41364"},
    "wand": {"item": "7453c592-b84b-42cd-a185-c4baa296c7dc", "name": "56b81007-11a5-4dbf-ab86-6121959d26ac", "desc": "1bbdc699-c532-4b6f-a219-dccc32527328", "recipe": "d22c5660-455d-4a6e-ac5c-8a5d86d89a1a", "visual": "c9beadcd-d6b4-454e-b742-9f8bf85ed791"},
    "knife": {"item": "2691fe9b-62d8-4eb7-ac46-7bd6dd377c41", "name": "2137f7cc-f96d-4a47-a6cd-a29dfaf8d97e", "desc": "2c683357-8078-40fe-b8d3-136114574634", "recipe": "9711e942-84df-4357-a589-bdc19d4dc9d9", "visual": "cf6bca2f-c51d-4f2e-84a1-c10cf3be3288"},
    "axe": {"item": "5037e255-a670-46f4-b8b7-1fe867e29202", "name": "56e1f022-c06c-4687-82e0-e927b9808500", "desc": "8ed06148-2767-483e-8d35-f34b4eb1c0d3", "recipe": "23c96516-15fb-4eff-9e01-cb0312354ec9", "visual": "0d77e49d-eced-48b1-bd4f-8a63a9b7a00a"},
    "falchion": {"item": "b29409bd-d6c9-4fde-8c18-7fc24ec6406e", "name": "6ba4325a-7138-4ffe-9c36-39e88e830da2", "desc": "8ff25cf0-2862-4482-b48a-df170c4fa846", "recipe": "4cc96a4f-1d96-4f16-b0ea-d7591bf6d62f", "visual": "00a80676-7834-49c1-8379-8280a48d74d9"},
    "flail": {"item": "cbe1bcc1-61a0-4920-8020-b0b4f5155490", "name": "85c07a64-2b39-43a4-a274-2a2dcd188906", "desc": "f9f354c1-b160-4501-9725-fa525e3b11a9", "recipe": "c520e51a-b289-4c4d-a664-3aaaf06eee39", "visual": "6d26604a-0738-4f9b-a3c7-6be9b831013d"},
    "tuskaxe": {"item": "0014c2c6-f540-489b-a7ef-e5be696a2acf", "name": "bb8e5c4a-df4c-4259-bb8e-78590cdec2e7", "desc": "f56a9d42-5e3f-450d-ba7a-3563a05baf3d", "recipe": "cedc3be0-d86a-4713-b249-080a347c443c", "visual": "67bdf07a-437b-40a7-bb1d-69d99b532f8e"},
    "cleaver": {"item": "b71e7a48-c43a-4214-aab2-48dd9433f26e", "name": "4189a403-d6e4-4b0d-b6ba-a3da37f13ad0", "desc": "2e7c5109-5993-4112-a5fa-9e07af0b7383", "recipe": "245b25ed-f5d5-4d42-9c0a-82e456cd8ce6", "visual": "6895d15e-ff80-4b1e-a986-5da6b6d40b31"},
    "greataxe": {"item": "cb8f6c6c-d24c-401a-81c8-a86e63714750", "name": "878b4d22-9075-483c-a93c-0745926273ca", "desc": "089a2e90-205c-44ce-9035-a15e191b6890", "recipe": "2b766373-a259-4307-a5ed-9827332a5dfd", "visual": "ab0a9fb8-245d-42cf-9887-abfc82bc91fe"},
    "bow": {"item": "83c51a24-d3fc-4892-9da6-46b498553019", "name": "4b7b96d0-23aa-41b1-be3a-2e520883e49f", "desc": "57f8fbed-d017-4cce-82b5-44c518820b78", "recipe": "0a627964-83c1-46e7-98b8-3a16043b3c8f", "visual": "9ba16575-ce3c-45ab-a3eb-741652406795"},
    "mothstaff": {"item": "6dbf4d37-f094-49e1-899e-2a4e06afc4c6", "name": "ed26ed75-2e60-4149-9549-f3c850d16327", "desc": "a2dd4467-ba71-40bb-8b30-2428b8c800f1", "recipe": "19bbf17c-018d-4c58-807f-8685ca4cb213", "visual": "48aa079d-cc72-4c73-acf2-3f3f5116be35"},
    "mothwand": {"item": "b01f7055-aeed-4bb1-88ed-08ce1e6ec4cd", "name": "7b389fe4-0db2-46c5-a682-c64feca69a50", "desc": "f7b5c78d-8091-42c2-af49-fd5904a93dda", "recipe": "475e5ba6-e7aa-48bf-a585-4b19e152c086", "visual": "4aa64c53-c423-49eb-8630-fc45d62fabc0"},
    "sickle": {"item": "58098ba0-bb05-42b4-a710-5cc127cc9ebf", "name": "9e27d653-6a42-4b03-95ba-9b2a4f261c55", "desc": "a9ddeef8-1534-46f9-8505-7916b3991285", "recipe": "f605d69f-032e-4563-9ea5-94c4831999e5", "visual": "ce61736d-fbc8-433c-9fb1-b6c235c95484"},
    "hatchet": {"item": "5f0d6a71-e72d-4a6d-9121-ce44ef087516", "name": "6d63f97a-832a-4a5a-bb40-8b286ee054fc", "desc": "9ce6171c-8748-4612-b6d0-c14dd4d72897", "recipe": "aa099b46-2f66-4824-931b-ee90d717880c", "visual": "961fcc67-ab6f-4985-819e-bc5abdc5941e"},
}
# the plain copies: a bow or staff of a later zone copies the game's of its tier (balance.weapon)
for w in WEAPONS: w["clone"] = balance.weapon(w["clone"], w.get("level"))
if duskswallow.ON: GUIDS.update(duskswallow.GUIDS)
if unlithour.ON: GUIDS.update(unlithour.GUIDS)
if ivoryrook.ON: GUIDS.update(ivoryrook.GUIDS)
# the game's records the Embervale script's MAT and PERK tables lack (read in export_rare/items_all.tsv, export_perks/perk_names.tsv)
MATS = balance.merge({"spores": "ac7a1c00-196c-4c0e-b8b4-edca46552701", "shroud_liquid": "aee4a0fa-8b2f-4cac-adfe-9a57ebd62c6e",
        "mycelium": "689fce88-018b-4b0f-9b28-2cc478e0c0e6", "dead_wood": "30223f80-743d-45f7-b89c-5e7e9d0c55d0",
        "fibre": "ff00a9f6-fd7e-4933-9c6b-33c36223cd2b",
        "copper": "f00faea6-1d70-4209-9b18-0f225e06ae45", "linen": "c9e1e0eb-2cb9-4113-8e1f-c08509fdec2d", "amber": "25e6f60d-44a2-4a39-82d0-92391a2a995f",
        "scales": "dd74ca87-476b-4287-ae12-53f927c2d226", "indigo": "4410780b-79d5-4227-be50-d2a9a5a19782", "hardwood": "18272f9d-0021-4149-9776-4cfcdf2394a9"},
                     zone3.MATS, zone4.MATS, zone5.MATS, zone6.MATS, endgame.MATS)
if unlithour.ON: MATS = balance.merge(MATS, unlithour.MATS)
PERKS = {"ice": "07e696d7-85d7-4d29-a57b-266ff40b47e8", "armor_ice": "d0886b73-4113-4ebc-9598-db2daef40e26", "lightning": "2cb11a61-51c5-416c-94ce-600423ead504", "bash": "6113ddd9-7d1b-4e44-a1fd-67b62080b110", "fog": "a9290847-546b-4307-bcc3-46e6886bb406",
         "mana_on_hit": "37d6ddc9-3156-42e6-a766-88b40bd6432b", "mana_currents": "f26b8157-26de-4694-8fc7-08d38bae639d",
         "max_mana": "3215c04a-1d1d-437d-8272-b6d36f9eb4fd", "crit_chance_magic": "7fb53c26-70c0-463a-a4bb-eb03947d92ee",
         "wand_mastery": "801bd6d9-cc3c-48ee-ba2a-5e8efe954fc9", "blood_magic": "db0d9a9c-3303-418e-b617-ae09fa543115",
         "dark_arts": "22a187fc-2315-49b2-93e8-38b7063c1500", "snake_eater": "27c3be4b-d9b3-4dd9-82d1-65480d99c640",
         "blood_rage": "3356df43-48a9-4868-bed2-bf52e53c0f4f", "health_leech": "08d96828-e115-44a2-8997-8d34bc1a39f7",
         "barbarians_path": "268fd57e-b769-4aa4-b8ca-b2dfbb381436", "reaping": "77ea4247-4639-4d1e-984a-0e2e9ccd570b",
         "recharge_stamina": "3c6a467d-d262-4feb-bc95-984a0080e873",
         "runner": "061f80b4-ac3b-4f90-a783-88ac9935e717",
         "ranger": "8e7cc48c-76b3-4303-b040-8d6109f428cc",
         "vitality_surge": "39ae91ae-68a3-4a3f-9eb4-88784fe78382",
         "fatal_precision": "cca7833b-a703-4693-b318-7563acd28173",
         "puncture": "6ca48e1b-c33b-43be-bd9a-df748c0bdb70",
         "blessed_arrows": "6acc3677-aacd-494e-b24e-cc7c793bf2c4",
         "swiftshot": "f61d32a6-3977-47bf-a01e-8804b98810b4",
         "armor_fog": "0682c69e-cc7a-4202-a3bd-57ac8ed1d78f",
         "backstab_mastery": "b7d211c3-ab1d-4db1-8bbb-8735c360083a",
         "shroud_filter": "b2a3f1e5-f9d3-4931-a61f-63245f2ad6a0", "healer": "aabe8b6f-619b-4107-ab5e-c43ac189ea8b",
         "recharge_mana": "d693a112-d404-49c2-b830-d625af668646", "life_essences": "f591378e-0cca-4389-8ec8-927b0ed1e87c",
         "wizard": "1071a974-97d6-476c-ada1-2255bead0fc6", "quick_charge": "bb803ba3-1729-4b42-aa19-6ca1d76489e7",
         "resist_poison": "665bb302-885c-433a-9ae0-9ce8abd3a193", "shroud_resistance": "a0f2cd4a-2d60-4245-a93b-de6d0788248a"}

LOOP = '''}) do
	local g = p.g
	assert(not has_render or game.assets.get_resource(g.model, "keen::RenderModel"), "embervale armory: the model of " .. p.debug .. " was not made")
	local look = game.assets.create_resource(resource(p.look, "keen::ecs::TemplateResource", "the look of " .. p.debug).data, "keen::ecs::TemplateResource", g.visual, 0).data
	look.name = "Visuals_" .. p.debug
	local hand   -- a weapon with swinging parts wears a staff's look; it hangs in the hand its own kind of weapon does
	if p.hand_of then
		for _, c in ipairs(resource(p.hand_of, "keen::ecs::TemplateResource", "the own look of " .. p.debug).data.components) do
			if c.type == "keen::ecs::SlotAttachment" then hand = tostring(c.value.attachmentSlot) end
		end
		assert(hand == "HandL" or hand == "HandR", "embervale armory: no hand for " .. p.debug)
	end
	for _, c in ipairs(look.components) do
		if c.type == "keen::ecs::ModelResource" then c.value.model = g.model end
		if p.tip and c.type == "keen::ecs::VfxComponent" then c.value.attachmentOffset.localOffset.x = p.tip end   -- the game wand's own effect hangs 0.523 m up; ours is shorter
		if hand and c.type == "keen::ecs::SlotAttachment" then c.value.attachmentSlot = hand end
	end
	if hand then print("HAND " .. p.debug .. " " .. hand) end
	content.add_item{ guid = g.item, name_guid = g.name, debug_name = p.debug, name = p.name, description_guid = g.desc, description = p.text,
		clone_of = p.clone, level = p.level, hint_guid = G.hint.armourer, hint = "Armourer",
		edit = function(it)
			it.equipment.visualEntity = g.visual
			if it.equipment.equipmentEntityModelSetup.isSet then it.equipment.equipmentEntityModelSetup.model = g.model end
			it.iconModel = g.model
			it.generateRarity = false
			it.rarity = p.rarity
			if it.collectionInfo.isOverrideModelSet then it.collectionInfo.overrideModel = g.model end
			content.set_perks(it, p.perks)
			p.edit(it, it.damageSetup, it.damageSetup.distribution)
		end }
	content.set_icon(g.item, require("icon_" .. p.icon))
	recipe{ guid = g.recipe, debug_name = "Craft_" .. p.debug, output = { g.item, 1 }, inputs = p.inputs }
end

'''


def rebase(value):
    """A path of embervale_armory.json (relative to flameguard/) as seen from here."""
    return os.path.normpath(os.path.join(FLAME, value)).replace("\\", "/")


def without_homesteader(lua):
    """The Embervale script without the Homesteader's clothes (the Harvest Warden has their GUIDs now), and their tool bonus as a function."""
    a = lua.index("\thomestead = {"); lua = lua[:a] + lua[lua.index("\t},\n", a) + len("\t},\n"):]
    a = lua.index("-- The Homesteader's work clothes: the game's fur clothes"); lua = lua[:a] + lua[lua.index("\n}\n", a) + 3:]
    a = lua.index("-- ---- the Homesteader's work clothes ----"); a = lua.index("\ndo\n", a) + 4; b = lua.index("\nend\n", a) + 1
    part, mark = lua[a:b], "\t\t\t\t-- three values and three tooltip lines"
    head, body = part[:part.index("\tfor _, p in ipairs(WORK_PIECES)")], part[part.index(mark):part.index("\t\t\tend }")]
    lua = lua[:a - 3] + lua[b + 4:]
    assert body.count("WORK_SHARE * 100") == 1
    body = body.replace("WORK_SHARE * 100", "math.floor(WORK_SHARE * 100 + 0.5)")      # .14 * 100 is not a whole number, and the game's field takes nothing else
    return lua, head + "\tlocal function work_bonus(it, WORK_SHARE)\n" + body + "\tend"


# the Flameguard's own rows (../../flameguard/embervale_armory.lua stays as it was released): what is changed in them here
FALCHION = ("d.dmgMod = 1.2; d.speedMod = 1.15", "d.dmgMod = 0.9; d.speedMod = 1.15")      # a one-hand weapon's damage times speed is 1 in the game; it was 1.38
FLAME_PERKS = {"Shield_Flameguard_Round": ["retaliation", "armor_cut", "armor_blunt", "armor_pierce", "power_parry"],
               "Armor_Flameguard_Helmet": ["health_recharge", "armor_fire", "max_health", "stamina", "brute"],
               "Armor_Flameguard_Chest": ["max_health", "armor_fire", "health_recharge", "crit_damage", "veteran"],
               "Armor_Flameguard_Arms": ["max_health", "armor_fire", "crit_damage", "heavy_handed", "slasher"],
               "Armor_Flameguard_Legs": ["max_health", "armor_fire", "stamina", "health_recharge", "athlete"],
               "Armor_Flameguard_Boots": ["health_recharge", "armor_fire", "max_health", "stamina", "warriors_path"]}


def flameguard(lua):
    """The Falchion's damage, the order of the enhancements, and a text of their own for the Kindled pieces. Returns the script and the new GUIDs."""
    assert lua.count(FALCHION[0]) == 1, "the Embervale script changed"
    lua = lua.replace(*FALCHION)
    own = lua[lua.index("local PERK = {"):lua.index("local PIECES = {")]                    # these rows stand before our own names are added
    for debug, perks in FLAME_PERKS.items():
        assert all(re.search(r"\b%s = " % p, own) for p in perks), "not a perk of the Embervale script: " + debug
        a = lua.index('debug = "%s"' % debug); b = lua.index("perks = {", a); c = lua.index("}", b)
        assert lua.count('debug = "%s"' % debug) == 1 and b - a < 600, "the Embervale script changed"
        lua = lua[:b] + "perks = { " + ", ".join("PERK." + p for p in perks) + " " + lua[c:]
    kindled = sorted(set(re.findall(r'\bkindled = "([0-9a-f-]{36})"', lua)))
    new = balance.guids(os.path.join(HERE, "kindled.json"), ["of_" + g for g in kindled], ("desc",))
    old = 'description_guid = g.desc, description = p.text, clone_of = g.item, level = LEVEL + 3'
    assert len(kindled) == 13 and lua.count(old) == 2, "the Embervale script changed"
    lua = lua.replace(old, 'description_guid = KINDLED_DESC[g.kindled], description = "%s" .. p.text, clone_of = g.item, level = LEVEL + 3' % balance.KINDLED_TEXT)
    mark = "local PIECES = {\n"
    assert lua.count(mark) == 1, "the Embervale script changed"
    lua = lua.replace(mark, "local KINDLED_DESC = {\n" + "".join('\t["%s"] = "%s",\n' % (g, new["of_" + g]["desc"]) for g in kindled) + "}\n" + mark)
    return lua, [new["of_" + g]["desc"] for g in kindled]


# sets a copied item's own values and their lines in the item's page, found by their ids
VALUES = '''-- ---- a copied item's own values and lines, changed by id ----
local function values_of(it, values, lines)
	local a, l = {}, {}
	for i = 1, #it.impactValues.simple do a[i] = it.impactValues.simple[i] end
	for i = 1, #it.uiValues do l[i] = it.uiValues[i] end
	it.impactValues.simple, it.uiValues = a, l
	a, l = it.impactValues.simple, it.uiValues
	for id, v in pairs(values) do
		local n = 0
		for i = 1, #a do if a[i].value.configId.value == id then a[i].value.value = v; n = n + 1 end end
		assert(n == 1, "embervale armory: a copied item has no value " .. id .. " (the game changed?)")
	end
	for id, v in pairs(lines) do
		local n = 0
		for i = 1, #l do if l[i].locaId.value == id then l[i].value = v; n = n + 1 end end
		assert(n == 1, "embervale armory: a copied item has no line " .. id .. " (the game changed?)")
	end
end
-- a wand's two values that rise with its tier: a share in percent, and mana
local function wand_values(it, share, mana)
	values_of(it, { [3157566724] = share / 100, [1309883202] = mana }, { [945732883] = share, [1748353866] = mana })
end

'''


def kindled_sources():
    P = pairs.G
    return ([(w["key"], GUIDS[w["key"]]["item"], GUIDS[w["key"]]["desc"], w["debug"], w["name"], "%s Weapon of the %s set." % (w["text"], w["set"])) for w in WEAPONS],
            [(k, P[k]["item"], P[k]["desc"], pairs.ITEMS[k], n, t) for k, n, t in (
                ("pair_axe", "Howler Axes", "One howls, the other answers. Weapon of the Wolfskin Berserker set."),
                ("pair_sickle", "Thornmother Claws", "Two thorns from the same root. Weapon of the Greenwood Stalker set."),
                ("pair_fenfang", "Fen Fangs", "Two lizards, one shadow. Weapon of the Indigo Fen Stalker set."),
                ("pair_kukri", "Sandbites", "One for the wind and one for the shade. Weapon of the Dunewalker set."),
                ("pair_fang", "Milk Teeth", "One on each side, as it was in the snake. Weapon of the Sunscale Viper set."),
                ("pair_leaf", "Silverleaves", "The last two on the tree. Weapon of the Silverhart Strider set."),
                ("pair_darner", "Mended Pair", "One goes in, the other comes out. Weapon of the Glasswing Skirmisher set."),
                ("pair_jaw", "Upper and Lower", "Two jaws. You are the spring. Weapon of the Springjaw Trapper set."))])


# The Armourer: a person of her own instead of the Blacksmith's double. She is copied from the Blacksmith's assistant (a
# townswoman with plain lines, dressed from a character preset) and wears the Copper Warden's work clothes, bareheaded.
ARMOURER_LOOK = "d494c8d5-9019-46f0-b1c3-b2052c5688fc"
ARMOURER_FACE = 3561247617                                          # a grown woman's face (Loraine Crim's preset)
ARMOURER_HAIR = "5b6a4fbd-3565-4ce8-abaa-db42817b2003"              # VC_Hair_01_01_bun
ARMOURER_HAIR_COLOUR = 2409231272

ARMOURER_TOPICS = [                                                 # what the player can ask her: (guid, question, guid, answer)
    ("44398743-2b8f-43f5-9cb0-a62e252b6749", "Who were the Flameguard?",
     "25f8b755-0c94-4158-aaa6-f08ece6012cc", "The first keepers of the altars. When the Shroud came they stood at the flames until the last of them went out. What they carried is all that is left of them, and I know how to make it."),
    ("63186ce4-543a-4793-b716-06ba3d69b3f0", "What can you make for me?",
     "75c65957-d4d9-4e91-a4da-6c72c8135066", "A set for every trade. The Noon Lion stands in front, the Greenwood Stalker is never seen, the Sporecap Seer casts, the Wolfskin Berserker bites. And work clothes, for those who earn their bread with an axe. Bring me what grows where you found the need for them. The further you travel, the more I can make."),
    ("d77170dc-68d2-4a84-b765-bd6ef9b3a7a0", "What does it mean to kindle something?",
     "0d851c4e-0b2d-425d-a7cb-7f999cf2ae1f", "Bring me a finished piece, a Keeper's Ember and a Shroud Core. The finished piece is used up: it goes back into the fire, and what comes out is awake. You will see it burn from far away. Scavengers carry the embers. They think they are charms."),
    ("b17c93aa-dd54-4265-a76c-4738fe1cd874", "How do I wear a cloak?",
     "641008f8-ffb8-4453-8094-45218b7c595c", "The clasp goes where a ring would go, so you give up a ring for it. It is worth it as soon as you run."),
]


def armourer(lua):
    old = 'like = { template = BLACKSMITH_TEMPLATE, item = BLACKSMITH_ITEM, roster = "NPC_Workshop_Blacksmith01" },\n'
    assert lua.count(old) == 1, "the Embervale script changed"
    worn = {"armourUpperBody": "chest", "armourArms": "hands", "armourLowerBody": "legs", "armourFeet": "feet"}
    wear = ", ".join('%s = "%s"' % (k, armour.G["copperwarden"][v]["item"]) for k, v in worn.items())
    mark = "\t-- the Blacksmith writes her summons"
    assert lua.count(mark) == 1, "the Embervale script changed"
    lua = lua.replace(mark, '\tcontent.set_icon(A.item, require("icon_armourer"))\n' + mark).replace("(a copy of the Blacksmith) who", "who")
    return lua.replace(old, 'like = { template = "%s", item = "%s", roster = "%s" },\n\t\tlook = { guid = "%s", like = %d, hair_color = %d,\n'
                       '\t\t\twear = { armourHead = false, hair = "%s", %s } },\n'
                       % ("04d42ed2-beb4-4013-8f10-5d63efae2015", "a514d932-4cf0-4eac-b25c-d8cf32f6d394", "NPC_Workshop_Blacksmith_Assistant_01",
                          ARMOURER_LOOK, ARMOURER_FACE, ARMOURER_HAIR_COLOUR, ARMOURER_HAIR, wear)
                       + '\t\titem_name = "Edda Cinderhand", topics = {\n'
                       + "".join('\t\t\t{ ask_guid = "%s", ask = "%s", answer_guid = "%s", answer = "%s" },\n' % t for t in ARMOURER_TOPICS) + '\t\t},\n')


def icon_dir(key):
    if key in ivoryrook.GUIDS: return "../ivoryrook/icons/set_" + key
    if key in unlithour.GUIDS: return "../unlithour/icons/set_" + key
    if key in duskswallow.GUIDS: return "../duskswallow/icons/set_" + key
    """a weapon's picture; one with swinging parts (GEAR_SWING) has a new one in icons_v2 (kit3/weapon_icons.sh)"""
    done = os.path.join(HERE, "..", "fine", "icons.json")              # the finished weapons (fine/weapon_icon.py)
    if armour.FINE and os.path.isdir(os.path.join(HERE, "icons_f", "w_" + key)) and json.load(open(done)).get(key, [None])[0]: return "icons_f/w_" + key
    new = "icons_v2/" + key
    return new if "set_%s:" % key in os.environ.get("GEAR_SWING", "") and os.path.isdir(os.path.join(HERE, new)) else "icons/" + key


def outside(name):
    """a trial pack's table; $GEAR_WORK in it is the working folder (gear_paths.py)"""
    return json.loads(open(os.path.join(HERE, name), encoding="utf-8").read().replace("$GEAR_WORK", gear_paths.WORK))


def main():
    with open(os.path.join(HERE, FLAME, "embervale_armory.json"), encoding="utf-8") as f:
        pack = json.load(f)
    for p in pack["props"]:
        for k in ("glb", "hierarchy", "source_model_json", "game_dump", "chain_glb"):
            if k in p:
                p[k] = rebase(p[k])
        if "texture" in p:
            p["texture"]["albedo_dir"] = rebase(p["texture"]["albedo_dir"])
    pack["icons"] = {k: rebase(v) for k, v in pack["icons"].items()}
    pack["version"] = os.environ.get("GEAR_VERSION", "0.23.4")
    pack["description"] = ("New weapon and armour sets for Embervale, zone by zone. Zone 1: the Flameguard set and thirteen weapons of "
                           "the Noon Lion, Sporecap Seer, Wolfskin Berserker and Greenwood Stalker sets, three weapon pairs, throwing hatchets and a thrown root trap, the armour and cloaks of all four sets, and the Harvest Warden's work clothes; zone 2: the Amberback Bulwark, the Indigo Fen Stalker, the Tuskreaver and the Lantern-Moth Oracle, armour, cloaks and weapons, and the Copper Warden's work clothes; zone 3: the Stonecoil Sentinel, the Bonepicker, the Sunlily Augur and the Dunewalker, armour, cloaks and weapons, and the Steppe Warden's work clothes; zone 4: the Emberforged Bastion, the Dunesting Reaver, the Lapis Stargazer and the Sunscale Viper, armour, cloaks and weapons, and the Oasis Warden's work clothes; zone 5: the Glacierheart Warden, the Nightglass Headsman, the Aurora Cantor and the Silverhart Strider, armour, cloaks and weapons, and the Snowdrift Warden's work clothes; zone 6: the Drowned Regent, the Lanternjaw Reaver, the Moonjelly Tidesinger and the Glasswing Skirmisher, armour, cloaks and weapons, and the Lilypad Warden's work clothes; for the end of the journey, sets for mixed roles: the Eclipse Duelist, the Kintsugi Saint, the Springjaw Trapper and the Stormcrown Warden, made by an Armourer of its own.")
    pack["notes"] = ("Written by gen_pack.py: flameguard/embervale_armory.json (0.4.0, its files read from there) plus the props "
                     "set_<key>, the Meshy weapons of sets/weapons_trial, sets/mace_trial and sets/axe_trial. " + pack["notes"])
    with open(os.path.join(HERE, FLAME, "embervale_armory.lua"), encoding="utf-8") as f:
        lua = f.read()
    lua, bonus = without_homesteader(lua)
    lua, flame_guids = flameguard(armourer(lua))
    pack["icons"]["armourer"] = "icons/armourer"

    guids = re.findall(r'"([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})"', lua[:lua.index("local MAT")]) + flame_guids
    # one name, one GUID: against the script's own two tables, and in ours
    own = [dict(re.findall(r'\b(\w+) = "([0-9a-f-]{36})"', lua[lua.index(t):lua.index("\n}", lua.index(t))])) for t in ("local MAT = {", "local PERK = {")]
    mats, perks = balance.merge(own[0], MATS), balance.merge(own[1], PERKS)
    steps = balance.perks(perks)
    balance.merge(perks, steps)
    block_names = "".join('%s = "%s"\n' % kv for kv in list(MATS.items()) + list(PERKS.items()) + list(steps.items()))
    rows = []
    for w in WEAPONS:
        g = dict(GUIDS[w["key"]], model=w["model"]["model_guid"])
        guids += list(g.values()) + [w["model"]["texture"]["material_guid"]]
        pack["props"].append(dict({"name": "set_" + w["key"]}, **w["model"]))
        pack["icons"]["set_" + w["key"]] = icon_dir(w["key"])
        for m, _ in w["inputs"]:
            assert m in mats, "no material " + m
        for p in w["perks"]:
            assert p in perks, "no perk " + p
        assert len(w["perks"]) == 5 and len(set(w["perks"])) == 5
        rare, count = w.get("rare", RARE)
        still = any(x.split(":")[0] == "set_" + w["key"] and not w["model"].get("hierarchy") for x in os.environ.get("GEAR_SWING", "").split(",") if x)
        look = '"%s"' % STAFF_LOOK if still else w["look"]               # swinging parts move only under a look with an animation graph, and the graph must know the staff's joints
        rows.append('\t{ g = { %s },\n\t  debug = "%s", name = "%s", clone = %s, look = %s,%s icon = "set_%s", level = %s, rarity = "%s",\n\t  text = "%s",\n\t  perks = { %s },\n'
                    '\t  inputs = { %s, { %s, %d } },\n\t  edit = function(it, d, s) %s end },\n'
                    % (", ".join('%s = "%s"' % kv for kv in g.items()), w["debug"], w["name"], w["clone"], look, (" hand_of = %s," % w["look"] if still else "") + TIP.get(w["key"], ""), w["key"], w.get("level", "LEVEL"), balance.rarity(w.get("level")),
                       "%s Weapon of the %s set." % (w["text"], w["set"]), ", ".join("PERK." + balance.perk(p, w.get("level")) for p in w["perks"]),
                       ", ".join("{ MAT.%s, %d }" % i for i in w["inputs"]), rare, count, w["edit"]))
    pack["props"] += pairs.props({w["key"]: w["model"]["texture"]["material_guid"] for w in WEAPONS})
    pack["icons"].update({k: pairs.icon(k, v) for k, v in pairs.ICONS.items()})
    guids += pairs.guids()
    pack["props"] += armour.PROPS
    pack["icons"].update({k: armour.icon_dir(k) for k in armour.icons()})
    guids += armour.guids()
    if tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split("."))) >= (0, 24, 0): lua, more = new_flame_armour(pack, lua); guids += more
    krows, kguids = armour.kindled(*kindled_sources())
    guids += [v for g in kguids.values() for v in g.values()]
    assert len(guids) == len(set(guids)), "a GUID is used twice"
    armour.check(lua + block_names)
    block = ("-- ---- the four sets' weapons (written by sets/sets_v1/gen_pack.py: change its table, not this) ----\n"
             + "".join('MAT.%s = "%s"\n' % kv for kv in MATS.items()) + "".join('PERK.%s = "%s"\n' % kv for kv in list(PERKS.items()) + list(steps.items())) + VALUES
             + "for _, p in ipairs({\n" + "".join(rows) + LOOP + pairs.lua())
    mark = "-- ---- the armour: five pieces"
    assert lua.count(mark) == 1, "the Embervale script changed"
    after = "-- ---- the Homesteader's work clothes ----"
    assert lua.count(after) == 1, "the Embervale script changed"
    lua = lua.replace(after, armour.lua(RARE, bonus) + armour.kindled_lua(krows, kguids, {**{w["key"]: w.get("level") for w in WEAPONS}, **pairs.LEVELS}))
    swing = [x for x in os.environ.get("GEAR_SWING", "").split(",") if x]     # <prop>:<folder>/<piece>: weapons with swinging parts (kit3/swingweapon.py), none unless named
    for x in swing:
        name, at = x.split(":"); folder, piece = at.split("/"); (p,) = [p for p in pack["props"] if p["name"] == name]; old = json.dumps(p["texture"]); base = p["glb"].split("/glb/")[0]
        if "hierarchy" not in p:                                    # a still weapon (kit3/graft_weapon.py): the staff's record, grip at the origin like ours
            (q,) = [q for q in pack["props"] if q["name"] == "set_lilystaff"]; p.update({k: q[k] for k in ("source_model_guid", "source_model_json")}); [p.pop(k) for k in ("glb", "keep_origin", "scale", "material")]
            p.update(game_dump="../%s/soft/%s" % (folder, piece), keep_simulation=True, own_chain=True, texture=dict(texture("../%s/tex/%s" % (folder, piece), p["texture"]["material_guid"], True))); continue
        for k in ("glb", "hierarchy"): del p[k]
        p.update(game_dump="../%s/soft/%s" % (folder, piece), keep_simulation=True, own_chain=True, texture=json.loads(old.replace(base + "/", "../%s/" % folder)))
    def joined(d): d = d.split("/"); return os.path.isdir(os.path.join(HERE, "..", d[1], "work", d[-1] + "_alone"))
    if armour.FINE:                                               # weapons that went through the finishing pass: ../<folder>_f, for the weapons of the sets GEAR_FINE names
        of = json.load(open(os.path.join(HERE, "..", "fine", "settings.json")))["_of"]
        for p in pack["props"]:
            t = p.get("texture", {}).get("albedo_dir", "").split("/")
            if len(t) != 4 or t[2] != "tex" or t[3] in ("chest", "hands", "feet", "legs", "cloak", "helm", "hood", "hat", "cap", "pelt"): continue
            b = re.sub("_(soft|v2)$", "", t[1])
            if of.get(b, b) in armour.FINE and os.path.exists(os.path.join(HERE, "..", b + "_f", "tex", t[3], "albedo_mip00.png")):
                for k in ("glb", "game_dump"):
                    if k in p: p[k] = p[k].replace("../%s/" % t[1], "../%s_f/" % b)
                p["texture"] = json.loads(json.dumps(p["texture"]).replace("../%s/" % t[1], "../%s_f/" % b))
    if tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split("."))) >= (0, 24, 0): new_flame(pack)
    for p in pack["props"]:                                       # finer relief than 1024 is not seen, and it is the biggest part of the pack
        if p.get("texture", {}).get("blocks"):
            p["texture"]["normal_max"] = 2048 if "_f/" in json.dumps(p["texture"]) and (p["name"].endswith(("_chest", "_hauberk")) or joined(p["texture"]["albedo_dir"])) else 1024     # a finished chest has engraving on it, a joined shoe or glove (fine/join.py) has half the picture
    if tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split("."))) >= (0, 24, 0):      # 0.23.4 keeps its two long groups
        import menu
        guids += json.load(open(os.path.join(HERE, "menu_guids.json"))).values() if os.path.exists(os.path.join(HERE, "menu_guids.json")) else []; assert len(guids) == len(set(guids)), "a GUID is used twice"
        if VERSION >= (0, 26, 0): lua = kindling.workshop(lua)          # the Kindled recipes to the forge's own workshop, before the menus are sorted
        assert lua.count("\ncontent.finish()") == 1; lua = lua.replace("\ncontent.finish()", "\n" + menu.lua(armour.SETS, WEAPONS, __import__("bonus").ROLE_OF) + "content.finish()")
    if tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split("."))) >= (0, 25, 0):      # the Armourer's forge (../../forge)
        F = outside("../../forge/forge.json"); p = F["props"][0]; p["source_model_json"] = "../" + p["source_model_json"]
        pack["props"].append(p); pack["icons"]["forge"] = "../../forge/icon"; guids += json.load(open(os.path.join(HERE, "../../forge/forge_guids.json"))).values(); assert len(guids) == len(set(guids)), "a GUID is used twice"
        assert lua.count("\ncontent.finish()") == 1; lua = lua.replace("\ncontent.finish()", "\n" + (kindling.forge if VERSION >= (0, 26, 0) else str)(open(os.path.join(HERE, "../../forge/forge_content.lua"), encoding="utf-8").read()) + "content.finish()")
    if VERSION >= (0, 26, 0):                                         # the mark that hides a cloak under every glider (../../gliders/glide_mark.lua)
        assert lua.count("\ncontent.finish()") == 1; lua = lua.replace("\ncontent.finish()", "\n" + open(os.path.join(HERE, "../../gliders/glide_mark.lua"), encoding="utf-8").read() + "content.finish()")
        guids += ["f8c9e136-5a32-44ef-9f12-f86bf0a729c3", "a15a81bf-c12a-4b69-a430-5ba1a31844e8"]; assert len(guids) == len(set(guids)), "a GUID is used twice"
    pack["content_scripts"] = ["sets_v1_content.lua"]; lua = lua.replace(mark, block + mark)
    kindling.recipes(lua, VERSION)                                    # how many recipes each workshop has; stops above the limit, before anything is written
    for name, text in (("sets_v1_content.lua", lua), ("sets_v1.json", json.dumps(pack, indent=1) + "\n")):
        with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("wrote sets_v1.json (%d props) and sets_v1_content.lua (%d set weapons)" % (len(pack["props"]), len(WEAPONS)))


if __name__ == "__main__":
    main()
