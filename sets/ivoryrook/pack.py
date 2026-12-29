"""The Ivory Rook in the pack: rows for sets_v1/armour.py (SETS), gen_pack.py (WEAPONS), bonus.py and menu.py, made as ../unlithour/pack.py makes its own, and the second chest for the female body.
into_pack.py puts the few lines that read this file into those scripts; they do nothing unless GEAR_VERSION is 0.26.0 or later. GUIDs: guids.json (the armour) and pack_guids.json (the rest),
both fixed for ever and never written by a pack run."""
import json, os
ME = os.path.dirname(os.path.abspath(__file__)); KEY, NAME, LEVEL = "ivoryrook", "Ivory Rook", 47
G, P = (json.load(open(os.path.join(ME, f), encoding="utf-8")) for f in ("guids.json", "pack_guids.json"))
ON = tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split("."))) >= (0, 26, 0)
ROLE, RING = (("health",), ("stamina_regen",)), "Health"         # a pair of its own: 3 worn: health, 5 worn: stamina recovery (what a raised shield eats); the clasp's ring as the other tanks'
POWER = dict(name="Castling", on="hurt", cooldown=5, heal=.02, stamina=25)      # no other set gives stamina for a hit taken
CLOSED = "33ce9ac0-0c63-4284-a433-3effd299a663"        # the game's closed trousers (T1 Ranger): crotch, upper and lower legs of the body are hidden; without them a bare thigh comes through narrow cloth (seen with the Dusk Swallow); our breeches are tucked in under the knee plates
LOOK = dict(block="power_aura-plates", color="#f0dcae", size=.8)


def sets(balance, cover, medium):
    """the row for armour.SETS; cover: the item whose hide mask fits a closed chest, medium: those of the arms and legs our pieces were fitted on"""
    C = balance.t7(helm="Warrior_Tank", chest="Warrior_Tank", hands="Warrior_Tank", legs="Warrior_Tank", feet="Warrior_Tank")
    return {KEY: {"dir": "../ivoryrook", "name": NAME, "head": "helm", "level": LEVEL, "glow": ("helm",), "masks": dict({k: medium[k].strip('"') for k in ("hands", "feet")}, chest=cover, legs=CLOSED), "pieces": [
        ("helm", "Armor_Set_IvoryrookHelm", "Corner Piece", C["helm"], "Every rook begins in a corner. This one has been on its way out ever since.",
         ["max_health", "armor_pierce", "health_recharge", "recharge_stamina", "stamina"], [("giant_bones", 6), ("gold", 2), ("steel", 2), ("shroud_heart", 1), ("archaic_shards", 1)]),
        ("chest", "Armor_Set_IvoryrookCuirass", "By Appointment", C["chest"], "It has a gate at the front. It has never been opened, but it is polite to have one.",
         ["max_health", "armor_blunt", "health_recharge", "recharge_stamina", "veteran"], [("giant_bones", 12), ("gold", 3), ("violet_fabric", 8), ("hard_leather", 6), ("shroud_heart", 1), ("archaic_shards", 2)]),
        ("hands", "Armor_Set_IvoryrookGauntlets", "Touch Move", C["hands"], "Whatever you pick up, you have to use. House rules.",
         ["max_health", "armor_cut", "power_parry", "heavy_handed", "retaliation"], [("giant_bones", 4), ("gold", 1), ("hard_leather", 5)]),
        ("legs", "Armor_Set_IvoryrookBreeches", "Second Row", C["legs"], "For those who stand behind the pawns. Somebody has to, and it is usually quieter.",
         ["max_health", "armor_pierce", "stamina", "health_recharge", "athlete"], [("giant_bones", 3), ("hard_leather", 8), ("violet_fabric", 4)]),
        ("feet", "Armor_Set_IvoryrookSabatons", "No Diagonals", C["feet"], "Forward, back and to the side. It does not sound like much until it is coming towards you.",
         ["recharge_stamina", "armor_fog", "max_health", "stamina", "warriors_path"], [("giant_bones", 4), ("gold", 1), ("steel", 1), ("hard_leather", 5)])],
        "cloak": ("Armor_Set_IvoryrookCape", "Half the Board", "The other player kept the rest. Its clasp is worn like a ring.", [("violet_fabric", 10), ("gold", 2), ("archaic_shards", 1)])}}


KEYS = ("checkplease", "lightinthewindow")


def weapons(still):
    """arming sword and tower shield; both copy what the other endgame swords and shields copy (sets_v1/endgame.py)"""
    m = lambda k, f: still("../ivoryrook_f/glb/%s.glb" % f, "../ivoryrook_f/tex/%s" % f, P[k]["model"], P[k]["material"])
    return [dict(key="checkplease", debug="Weapon_Set_CheckPlease", name="Check, Please", set=NAME, level=LEVEL, clone="SWORD", look="SWORD_LOOK", text="Good manners are to say it out loud first. The bill comes right after.",
                 model=m("checkplease", "sword"), edit="s.physicalCutDamage = 0.7; s.physicalPierceDamage = 0.3", perks=["cut", "pierce", "health_leech", "crit_damage", "stamina_on_hit"],
                 inputs=[("steel", 10), ("giant_bones", 3), ("gold", 3), ("hard_leather", 2), ("shroud_heart", 1), ("archaic_shards", 1)], icon="--fill 1.0"),
            dict(key="lightinthewindow", debug="Weapon_Set_LightInTheWindow", name="Light in the Window", set=NAME, level=LEVEL, clone='"c968578c-c398-40f4-9dcc-7445be4a7217"', look="SHIELD_LOOK", text="Somebody is at home. They will not be coming down.",
                 model=m("lightinthewindow", "shield"), edit="", perks=["retaliation", "armor_blunt", "armor_pierce", "power_parry", "bash"],
                 inputs=[("giant_bones", 12), ("steel", 4), ("gold", 3), ("hard_leather", 3), ("candle_wax", 2), ("archaic_shards", 1)], icon="--tilt 0 --turn 20 --fill 0.94")]


FIELDS = ("item", "name", "desc", "recipe", "visual")
GUIDS = {k: {f: P[k][f] for f in FIELDS} for k in KEYS}

FEMALE = P["chest_female"]["model"]
ROWS = '''				if g.item == "%s" then      -- the Ivory Rook's chest: a mesh of its own for the female body. The game takes a row only when its mask is exactly the flags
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
