"""The Dusk Swallow in the pack: rows for sets_v1/armour.py (SETS), gen_pack.py (WEAPONS), bonus.py and menu.py, and the second chest for the female body.
into_pack.py puts the few lines that read this file into those scripts; they do nothing unless GEAR_VERSION is 0.26.0 or later. GUIDs: guids.json (the armour) and pack_guids.json (the rest),
both fixed for ever and never written by a pack run."""
import json, os
ME = os.path.dirname(os.path.abspath(__file__)); KEY, NAME, LEVEL = "duskswallow", "Dusk Swallow", 47
G, P = (json.load(open(os.path.join(ME, f), encoding="utf-8")) for f in ("guids.json", "pack_guids.json"))
ON = tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split("."))) >= (0, 26, 0)

ROLE, RING = (("stamina",), ("melee",)), "Health"         # a role of its own: 3 worn: stamina, 5 worn: melee damage; the clasp's ring as the other melee sets'
POWER = dict(name="Not Yet Summer", on="kill", cooldown=2, heal=.04, stamina=25)
CLOSED = "33ce9ac0-0c63-4284-a433-3effd299a663"        # the game's closed trousers (T1 Ranger): crotch, upper and lower legs of the body are hidden. The medium legs hide the crotch only, and a body's bare thigh came through our narrow cloth
LOOK = dict(block="power_aura-burst", color="#c8503a", size=.8)


def sets(balance, cover, medium):
    """the row for armour.SETS; cover: the item whose hide mask fits a closed chest, medium: those of the arms and legs our pieces were fitted on"""
    C = balance.t7(helm="Warrior_DPS", chest="Warrior_DPS", hands="Warrior_DPS", legs="Warrior_DPS", feet="Ranger_Archer_DPS")
    return {KEY: {"dir": "../duskswallow", "name": NAME, "head": "helm", "level": LEVEL, "glow": ("helm",), "masks": dict({k: medium[k].strip('"') for k in ("hands", "feet")}, chest=cover, legs=CLOSED), "pieces": [
        ("helm", "Armor_Set_DuskswallowMask", "Early Bird", C["helm"], "The worm was not asked.",
         ["crit_chance", "armor_pierce", "crit_damage", "stamina", "slasher"], [("obsidian", 10), ("steel", 2), ("feather", 8), ("shroud_heart", 1), ("archaic_shards", 1)]),
        ("chest", "Armor_Set_DuskswallowTailcoat", "Black Tie", C["chest"], "Lacquered twelve times, and brushed after every funeral. None of them was the wearer's.",
         ["stamina", "armor_cut", "crit_damage", "max_health", "barbarians_path"], [("obsidian", 14), ("steel", 3), ("hard_leather", 6), ("feather", 16), ("shroud_heart", 1), ("archaic_shards", 2)]),
        ("hands", "Armor_Set_DuskswallowGloves", "Light Fingers", C["hands"], "You will miss them about an hour after you miss your purse.",
         ["crit_chance", "armor_cut", "stamina", "slasher", "merciless"], [("obsidian", 6), ("steel", 1), ("hard_leather", 5), ("feather", 6)]),
        ("legs", "Armor_Set_DuskswallowBreeches", "Second Position", C["legs"], "In the first position you stand and bow. There is no third.",
         ["stamina", "armor_pierce", "recharge_stamina", "max_health", "athlete"], [("obsidian", 8), ("steel", 2), ("hard_leather", 6), ("feather", 8)]),
        ("feet", "Armor_Set_DuskswallowBoots", "Gone by Autumn", C["feet"], "Nobody hears them leave. It is only that one morning the roof is quiet.",
         ["recharge_stamina", "armor_fog", "stamina", "warriors_path", "runner"], [("obsidian", 6), ("steel", 1), ("hard_leather", 5), ("feather", 6)])],
        "cloak": ("Armor_Set_DuskswallowTails", "Forked Tail", "Cut in two, so that it can leave in both directions. Its clasp is worn like a ring.", [("violet_fabric", 8), ("feather", 12), ("archaic_shards", 1)])}}


KEYS = ("smalltalk",)


def weapons(still):
    """the rapier; copies what the other endgame one-hand swords copy (sets_v1/endgame.py), and stabs more than it cuts"""
    g = P["smalltalk"]
    return [dict(key="smalltalk", debug="Weapon_Set_SmallTalk", name="Small Talk", set=NAME, level=LEVEL, clone="SWORD", look="SWORD_LOOK", text="It comes to the point at once. After that, there is not much left to say.",
                 model=still("../duskswallow_f/glb/rapier.glb", "../duskswallow_f/tex/rapier", g["model"], g["material"]), edit="s.physicalCutDamage = 0.3; s.physicalPierceDamage = 0.7",
                 perks=["pierce", "crit_chance", "crit_damage", "stamina_on_hit", "merciless"], inputs=[("obsidian", 6), ("steel", 8), ("feather", 10), ("hard_leather", 2), ("shroud_heart", 1), ("archaic_shards", 1)], icon="--fill 1.0")]


FIELDS = ("item", "name", "desc", "recipe", "visual")
GUIDS = {k: {f: P[k][f] for f in FIELDS} for k in KEYS}

FEMALE = P["chest_female"]["model"]
ROWS = '''				if g.item == "%s" then      -- the Dusk Swallow's chest: a mesh of its own for the female body. The game takes a row only when its mask is exactly the flags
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
    """the last line of sets_v1/armour.py calls this: one more model, which wears the other chest's material, and its rows in the item"""
    if not ON: return
    chest = next(p for p in M["PROPS"] if p["name"] == KEY + "_chest"); twin = {k: v for k, v in chest.items() if k != "texture"}; twin.update(name=KEY + "_chestfem", glb=chest["glb"].replace("chest_rigged", "chest_fem_rigged"), model_guid=FEMALE)
    M["PROPS"].insert(M["PROPS"].index(chest) + 1, twin); lua, guids = M["lua"], M["guids"]; M["guids"] = lambda: guids() + [FEMALE]

    def more(*a):
        s = lua(*a); at = "\t\t\t\tit.equipment.visualModel, it.iconModel = g.model, g.model\n"; assert s.count(at) == 1, s.count(at); s = s.replace(at, at + ROWS)
        at = "\t\t-- the cloaks: the feel of the game's adventurer cape"; assert s.count(at) == 1, s.count(at); return s.replace(at, '\t\tmodel("%s").materials[1].material = "%s"      -- the female chest wears the other one\'s pictures\n' % (FEMALE, G["chest"]["material"]) + at)
    M["lua"] = more
