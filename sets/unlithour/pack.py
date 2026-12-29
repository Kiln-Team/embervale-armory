"""The Lady of the Unlit Hour in the pack: rows for sets_v1/armour.py (SETS), gen_pack.py (WEAPONS), bonus.py and menu.py, made as ../duskswallow/pack.py makes its own, and the second chest for the female body.
into_pack.py puts the few lines that read this file into those scripts; they do nothing unless GEAR_VERSION is 0.26.0 or later. GUIDs: guids.json (the armour) and pack_guids.json (the rest),
both fixed for ever and never written by a pack run."""
import json, os
ME = os.path.dirname(os.path.abspath(__file__)); KEY, NAME, LEVEL = "unlithour", "Lady of the Unlit Hour", 47
G, P = (json.load(open(os.path.join(ME, f), encoding="utf-8")) for f in ("guids.json", "pack_guids.json"))
ON = tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split("."))) >= (0, 26, 0)
MATS = {"candle_wax": "cff958dc-d9bd-4b72-bce4-4db1f527ecc7"}          # Material_T1_Wax

ROLE, RING = (("mana_regen",), ("magic",)), "Mana"         # a pair of its own: 3 worn: mana recovery, 5 worn: magic damage; the clasp's ring as the other casters'
POWER = dict(name="Lights Out", on="hit", below=.2, cooldown=4, burst=.9, mana=20)
CLOSED = "33ce9ac0-0c63-4284-a433-3effd299a663"        # the game's closed trousers (T1 Ranger): crotch, upper and lower legs of the body are hidden; without them a bare thigh comes through narrow cloth (seen with the Dusk Swallow)
LOOK = dict(block="power_hit-shadow", color="#9068e0", size=1.2, each=True)


def sets(balance, cover, medium):
    """the row for armour.SETS; cover: the item whose hide mask fits a closed chest, medium: those of the arms and legs our pieces were fitted on"""
    C = balance.t7(helm="Mage_Wizard", chest="Mage_Wizard", hands="Mage_Wizard", legs="Mage_Healer", feet="Mage_Wizard")
    return {KEY: {"dir": "../unlithour", "name": NAME, "head": "helm", "level": LEVEL, "glow": ("helm", "chest"), "masks": dict({k: medium[k].strip('"') for k in ("hands", "feet")}, chest=cover, legs=CLOSED), "pieces": [
        ("helm", "Armor_Set_UnlithourHennin", "Past Your Bedtime", C["helm"], "She is not asleep. She is waiting for you to finish.",
         ["crit_chance_magic", "armor_fog", "max_mana", "shroud_filter", "healer"], [("violet_fabric", 8), ("silver", 3), ("candle_wax", 6), ("amethyst", 2), ("shroud_heart", 1), ("archaic_shards", 1)]),
        ("chest", "Armor_Set_UnlithourGown", "Evening Wear", C["chest"], "Black, for the occasion. There has only ever been the one occasion.",
         ["max_mana", "armor_blunt", "recharge_mana", "life_essences", "wizard"], [("violet_fabric", 16), ("silver", 4), ("silver_dust", 6), ("amethyst", 4), ("shroud_heart", 1), ("archaic_shards", 2)]),
        ("hands", "Armor_Set_UnlithourSleeves", "Pinch of Dark", C["hands"], "For putting out candles with two fingers. It works on other things that flicker.",
         ["crit_chance_magic", "armor_cut", "recharge_mana", "mana_currents", "quick_charge"], [("violet_fabric", 6), ("silver", 1), ("hard_leather", 3), ("candle_wax", 4)]),
        ("legs", "Armor_Set_UnlithourBreeches", "Nobody Asked", C["legs"], "Under a gown like that, nobody does. They are warm, and they have pockets.",
         ["max_mana", "armor_pierce", "stamina", "resist_poison", "dark_arts"], [("violet_fabric", 5), ("hard_leather", 6), ("silver_dust", 2)]),
        ("feet", "Armor_Set_UnlithourBoots", "Eleven Steps", C["feet"], "The stairs have twelve. She has never said what is wrong with the last one.",
         ["recharge_mana", "armor_cut", "recharge_stamina", "shroud_resistance", "runner"], [("hard_leather", 6), ("silver", 2), ("violet_fabric", 2), ("candle_wax", 3)])],
        "cloak": ("Armor_Set_UnlithourVeil", "Longest Night", "Cut from the middle of it, where the dark is thickest. Its clasp is worn like a ring.", [("violet_fabric", 10), ("silver_dust", 5), ("archaic_shards", 1)])}}


KEYS = ("fivetotwelve",)


def weapons(skinned, STAFF, STAFF_LOOK):
    """the candle staff on the game staff's joint, its spells and values the game's of the last tier, as the other sets' staffs"""
    g = P["fivetotwelve"]
    return [dict(key="fivetotwelve", debug="Weapon_Set_FiveToTwelve", name="Five to Twelve", set=NAME, level=LEVEL, clone='"%s"' % STAFF, look='"%s"' % STAFF_LOOK, text="Five candles, and they burn the other way: light goes in. Nobody has found out where it comes out.",
                 model=skinned("wpn_staff_01", "43c7c65e-3e1d-41a0-87c7-68a950622129", "../unlithour_f/glb/staff_rigged.glb", "../unlithour_f/tex/staff", g["model"], g["material"]), edit="",
                 perks=["mana_on_hit", "fog", "max_mana", "crit_chance_magic", "mana_currents"], inputs=[("silver", 10), ("candle_wax", 10), ("amethyst", 5), ("obsidian", 4), ("shroud_heart", 1), ("archaic_shards", 1)], icon="--turn 90 --fill 1.12")]


FIELDS = ("item", "name", "desc", "recipe", "visual")
GUIDS = {k: {f: P[k][f] for f in FIELDS} for k in KEYS}

FEMALE = P["chest_female"]["model"]
ROWS = '''				if g.item == "%s" then      -- the Lady of the Unlit Hour's chest: a mesh of its own for the female body. The game takes a row only when its mask is exactly the flags
					local rows = {}                                                      -- that are on and that a chest knows (Female, Tight, ArmsTight01, Shield): a row for each mixture
					for n = 0, 7 do
						local mask = { "Female" }
						if n %% 2 >= 1 then mask[#mask + 1] = "Tight" end
						if n %% 4 >= 2 then mask[#mask + 1] = "ArmsTight01" end
						if n %% 8 >= 4 then mask[#mask + 1] = "Shield" end
						rows[#rows + 1] = { mask = mask, model = "%s" }
					end
					it.equipment.visualModels = rows
				end
''' % (G["chest"]["item"], FEMALE)


def into_armour(M):
    """the last line of sets_v1/armour.py calls this: one more model with its own cloth, which wears the other chest's material, and its rows in the item"""
    if not ON: return
    chest = next(p for p in M["PROPS"] if p["name"] == KEY + "_chest"); twin = {k: v for k, v in chest.items() if k != "texture"}; assert chest["game_dump"].endswith("/soft/chest") and chest["cloth_data"].endswith("/soft/cloth.json")
    twin.update(name=KEY + "_chestfem", game_dump=chest["game_dump"] + "fem", cloth_data=chest["cloth_data"].replace("cloth.json", "clothfem.json"), model_guid=FEMALE)
    M["PROPS"].insert(M["PROPS"].index(chest) + 1, twin); lua, guids = M["lua"], M["guids"]; M["guids"] = lambda: guids() + [FEMALE]; M["EXTRA"]["soft"].append(FEMALE)

    def more(*a):
        s = lua(*a); at = "\t\t\t\tit.equipment.visualModel, it.iconModel = g.model, g.model\n"; assert s.count(at) == 1, s.count(at); s = s.replace(at, at + ROWS)
        at = "\t\t-- the cloaks: the feel of the game's adventurer cape"; assert s.count(at) == 1, s.count(at); return s.replace(at, '\t\tmodel("%s").materials[1].material = "%s"      -- the female chest wears the other one\'s pictures\n' % (FEMALE, G["chest"]["material"]) + at)
    M["lua"] = more
