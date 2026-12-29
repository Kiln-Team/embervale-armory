"""bonus.py   The bonus for wearing 3 or 5 armour pieces of one set: numbers, item text, and the effects mod's data (python bonus.py writes it).

The game has no set bonus of its own. The Kiln mod gear-effects counts the pieces and grants a buff; the buffs are copies of a plain one that run the food program (it adds
the values below while the buff lasts and takes them back when it ends), 2 per set, written to effects/content/set_bonuses.json (Kiln's data pack) and
effects/data/sets.json (which pieces belong to which set). GUIDs are kept in bonus_guids.json: fixed for ever.
"""
import json, os, uuid

import balance

HERE = os.path.dirname(os.path.abspath(__file__))
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from duskswallow import pack as duskswallow      # the Dusk Swallow, from 0.26.0 on (../duskswallow/pack.py)
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from unlithour import pack as unlithour      # the Lady of the Unlit Hour, from 0.26.0 on (../unlithour/pack.py)
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from ivoryrook import pack as ivoryrook      # the Ivory Rook, from 0.26.0 on (../ivoryrook/pack.py)
MOD = os.path.join(HERE, "..", "..", "effects")
# A buff copy shares its value list with the buff it was copied from (Kiln 0.2.0-dev.33.30): with a food buff as the base all copies wrote into one list, the
# food's own. So the base is a good buff WITHOUT values, no effects, not saved; values Kiln adds to it get a list of their own.
BASE = "0xe0e95129"
FOOD = "3c0f204c-a465-468c-834e-ff1caae891e6"   # the program of the food buffs
# value: config id, the words for the item text
V = {"health": ("0x9d74c0c0", "health"), "health_regen": ("0xc24ecbbb", "health recovery"), "mana": ("0xcdfaf8a5", "mana"),
     "mana_regen": ("0x4e133b42", "mana recovery"), "stamina": ("0x6fcbc14e", "stamina"), "stamina_regen": ("0xa22ca171", "stamina recovery"),
     "melee": ("0x0f614860", "melee damage"), "magic": ("0x4bf0438d", "magic damage"), "ranged": ("0xc0d6755c", "ranged damage"),
     "shroud": ("0xc1ba3f52", "s in the Shroud")}
#         level      8    13   18   23   33   43   47
LEVELS = balance.LEVELS
N = {"health": (30, 40, 50, 65, 95, 130, 130), "health_regen": (2, 3, 4, 5, 7, 9, 9), "mana": (12, 20, 28, 40, 60, 80, 80), "mana_regen": (2, 3, 4, 5, 6, 8, 8),
     "stamina": (6, 8, 10, 12, 16, 20, 20), "stamina_regen": (2, 2, 3, 3, 4, 5, 5), "shroud": (30, 40, 50, 60, 75, 90, 90),
     "melee": (.03, .04, .05, .06, .08, .10, .08), "magic": (.03, .04, .05, .06, .08, .10, .08), "ranged": (.03, .04, .05, .06, .08, .10, .08)}
# role: what 3 pieces give, what 5 add
ROLE = {"tank": (("health",), ("health_regen",)), "ranger": (("stamina",), ("ranged",)), "caster": (("mana",), ("magic",)), "melee": (("stamina_regen",), ("melee",)),
        "work": (("stamina",), ("stamina_regen", "shroud")),
        "eclipse": (("mana",), ("melee", "magic")), "kintsugi": (("health",), ("health_regen", "mana_regen")),
        "springjaw": (("stamina",), ("melee", "ranged")), "stormcrown": (("stamina",), ("ranged", "magic"))}
SETS = {"tank": "flameguard noonlion amberback stonecoil emberforged glacierheart regent", "ranger": "greenwood fenstalker dunewalker viper silverhart glasswing",
        "caster": "sporecap mothoracle sunlily lapis aurora moonjelly", "melee": "wolfskin tuskreaver bonepicker dunesting nightglass lanternjaw",
        "work": "harvest copperwarden steppewarden oasis snowdrift lilypad",
        "eclipse": "eclipse", "kintsugi": "kintsugi", "springjaw": "springjaw", "stormcrown": "stormcrown"}
ROLE_OF = {s: r for r, l in SETS.items() for s in l.split()}
if duskswallow.ON: ROLE_OF[duskswallow.KEY], ROLE[duskswallow.KEY], balance.RING_OF[duskswallow.KEY] = duskswallow.KEY, duskswallow.ROLE, duskswallow.RING
if unlithour.ON: ROLE_OF[unlithour.KEY], ROLE[unlithour.KEY], balance.RING_OF[unlithour.KEY] = unlithour.KEY, unlithour.ROLE, unlithour.RING
if ivoryrook.ON: ROLE_OF[ivoryrook.KEY], ROLE[ivoryrook.KEY], balance.RING_OF[ivoryrook.KEY] = ivoryrook.KEY, ivoryrook.ROLE, ivoryrook.RING


# The power of a full set (effects/data/powers.json, src/Core/Powers.cs): burst is a factor of BURST, about one weapon hit of the level.
BURST = (18, 28, 38, 52, 85, 125, 125)
POWER = {
    "flameguard": dict(name="Altar Fire", on="hurt", cooldown=4, burst=.9),
    "noonlion": dict(name="Noon Roar", on="hurt", cooldown=8, burst=.8, strikes="near", targets=6, radius=5),
    "amberback": dict(name="Amber Shell", on="low", below=.35, cooldown=90, heal=.35),
    "stonecoil": dict(name="Coiled Stone", on="hurt", cooldown=3, burst=.8),
    "emberforged": dict(name="Forge Burst", on="hurt", cooldown=10, burst=1.1, strikes="near", targets=8, radius=5),
    "glacierheart": dict(name="Frozen Heart", on="low", below=.35, cooldown=90, heal=.25, burst=1, strikes="near", targets=8, radius=6),
    "regent": dict(name="Tidal Mercy", on="hurt", cooldown=8, heal=.03, friends=True, radius=15),
    "greenwood": dict(name="Second Wind", on="hit", every=4, stamina=10),
    "fenstalker": dict(name="Skipping Stone", on="crit", cooldown=2, burst=.6),
    "dunewalker": dict(name="Desert Stride", on="crit", cooldown=2, stamina=15),
    "viper": dict(name="Viper Bite", on="hit", every=4, burst=.7),
    "silverhart": dict(name="Hart's Grace", on="crit", cooldown=4, heal=.03),
    "glasswing": dict(name="Splinter", on="crit", cooldown=2, burst=.5, strikes="near", targets=3, radius=6),
    "sporecap": dict(name="Spore Bloom", on="kill", cooldown=1, burst=.8, strikes="near", targets=6, radius=4),
    "mothoracle": dict(name="Moth Light", on="kill", mana=20),
    "sunlily": dict(name="Shared Sun", on="hit", every=5, cooldown=4, heal=.03, friends=True, radius=15),
    "lapis": dict(name="Falling Star", on="crit", cooldown=3, burst=1),
    "aurora": dict(name="Vespers", on="crit", cooldown=4, mana=12, friends=True, radius=15),
    "moonjelly": dict(name="Jelly Spark", on="hit", every=5, burst=.6, strikes="near", targets=3, radius=8),
    "wolfskin": dict(name="Red Muzzle", on="hit", every=4, heal=.02),
    "tuskreaver": dict(name="Tusk Quake", on="kill", cooldown=1, burst=1, strikes="near", targets=6, radius=4),
    "bonepicker": dict(name="Marrow Strike", on="hit", every=5, burst=1),
    "dunesting": dict(name="Sting in the Tail", on="crit", cooldown=2, burst=.7),
    "nightglass": dict(name="Final Cut", on="hit", below=.2, cooldown=3, burst=1.5),
    "lanternjaw": dict(name="Deep Hunger", on="hit", below=.2, cooldown=4, heal=.05, stamina=20),
    "eclipse": dict(name="Both Halves", on="crit", cooldown=3, burst=.8, mana=15),
    "kintsugi": dict(name="Golden Seam", on="dying", cooldown=300, heal=.35, safe=2),
    "springjaw": dict(name="Chain Trap", on="kill", cooldown=2, burst=1.4, strikes="near", targets=8, radius=6),
    "stormcrown": dict(name="Crown Lightning", on="crit", cooldown=3, burst=.8, strikes="near", targets=4, radius=10),
}
# How each power looks: the effect (effects/blocks), its colour, size (0.3 to 3), brightness (0.2 to 1.5), and each = on every enemy it strikes.
LOOK = {
    "flameguard": dict(block="power_blast-flame", color="#ff8a3a", size=0.35, each=True),
    "noonlion": dict(block="power_blast-clap", color="#ffc040", size=0.8),
    "greenwood": dict(block="power_ground-roots", color="#90e070", size=1.8, bright=1.4),
    "wolfskin": dict(block="power_ground-wolves", color="#ff6a50", size=0.6),
    "sporecap": dict(block="power_cloud-mist", color="#9a70ff", size=1.2, bright=1.4),
    "fenstalker": dict(block="power_hit-water", color="#7080ff", size=1.3, each=True),
    "mothoracle": dict(block="power_aura-heal", color="#c0a0ff", size=1.4, bright=1.3),
    "tuskreaver": dict(block="power_blast-stomp", size=0.9),
    "amberback": dict(block="power_aura-plates", color="#ffb040", size=1.2),
    "stonecoil": dict(block="power_ground-spikes", color="#c8b088", each=True),
    "bonepicker": dict(block="power_hit-grasp", color="#fff0c8", size=1.3, each=True),
    "sunlily": dict(block="power_ground-bloom", color="#ffe080", size=0.5),
    "dunewalker": dict(block="power_ground-land", color="#ffd890"),
    "emberforged": dict(block="power_blast-flame", color="#ff7a2e", size=0.45),
    "dunesting": dict(block="power_hit-venom", color="#c06a10", size=1.4, each=True, bright=1.4),
    "lapis": dict(block="power_hit-star", color="#80a0ff", size=0.8, each=True),
    "viper": dict(block="power_hit-venom", color="#b0ff50", size=1, each=True),
    "glacierheart": dict(block="power_blast-frost", color="#80c8ff", size=0.8),
    "nightglass": dict(block="power_hit-slash", color="#b080ff", size=1.4, each=True),
    "aurora": dict(block="power_column-light", color="#80ffc0", size=0.8, bright=0.4),
    "silverhart": dict(block="power_aura-heal", color="#d8e8ff", size=1.2),
    "regent": dict(block="power_blast-water", color="#60c8d8", size=0.5),
    "lanternjaw": dict(block="power_hole-void", color="#50e0c0", size=0.5),
    "moonjelly": dict(block="power_hit-spark", color="#a0c0ff", each=True),
    "glasswing": dict(block="power_blast-glass", color="#90f0e8", size=0.45, each=True),
    "eclipse": dict(block="power_hit-shadow", color="#ffb050", size=1.4, each=True),
    "kintsugi": dict(block="power_aura-burst", color="#ffc040", size=1.1),
    "springjaw": dict(block="power_ground-tether"),
    "stormcrown": dict(block="power_hit-spark", color="#fff0a0", size=1.7, each=True),
}

if duskswallow.ON: POWER[duskswallow.KEY], LOOK[duskswallow.KEY] = duskswallow.POWER, duskswallow.LOOK

if unlithour.ON: POWER[unlithour.KEY], LOOK[unlithour.KEY] = unlithour.POWER, unlithour.LOOK

if ivoryrook.ON: POWER[ivoryrook.KEY], LOOK[ivoryrook.KEY] = ivoryrook.POWER, ivoryrook.LOOK


def power(key, level):
    """the row of powers.json, with the burst's damage for the set's level"""
    p = POWER.get(key)
    return p and {"set": key, **p, **LOOK[key], **({"burst": round(p["burst"] * BURST[LEVELS.index(level)])} if "burst" in p else {})}


def power_text(key, level):
    """the item text's sentence, made from the same row as the game reads"""
    p = power(key, level)
    if not p: return ""
    every = {2: "second", 3: "third", 4: "fourth", 5: "fifth"}
    when = {"kill": "slaying an enemy", "crit": "a critical hit", "hurt": "being hit", "blocked": "every %s hit you block" % every[p["every"]] if "every" in p else "blocking a hit", "parry": "a parry", "low": "falling below %d%% health" % round(100 * p.get("below", 0)),
            "dying": "a killing blow", "hit": "every %s hit" % every[p["every"]] if "every" in p else "hitting an enemy below %d%% health" % round(100 * p.get("below", 0))}[p["on"]]
    does = []
    if p["on"] == "dying": does.append("leaves you standing with %d%% health, safe for %d s" % (round(100 * p["heal"]), p["safe"]))
    if "burst" in p:
        n = p.get("targets", 1)
        does.append("deals %d damage to " % p["burst"] + ("the attacker" if p["on"] in ("hurt", "blocked", "parry") else "the target") if p.get("strikes") != "near"
                    else "deals %d damage to %s within %d m" % (p["burst"], "another enemy" if n == 1 else "up to %d %senemies" % (n, "" if p["on"] in ("hurt", "low", "blocked", "parry") else "other "), p["radius"]))
    gets = (["%d%% health" % round(100 * p["heal"])] if "heal" in p and p["on"] != "dying" else []) + ["%d %s" % (p[k], k) for k in ("mana", "stamina") if k in p]
    if gets: does.append("restores " + " and ".join(gets) + (" to you and friends within %d m" % p["radius"] if p.get("friends") else ""))
    cd = p.get("cooldown", 0)
    return " %s: %s %s%s." % (p["name"], when, " and ".join(does), " (every %s)" % ("%d min" % (cd // 60) if cd >= 120 else "%d s" % cd) if cd > 1 else "")


def values(key, level, count):
    three, five = ROLE[ROLE_OF[key]]
    return {v: N[v][LEVELS.index(level)] for v in three + (five if count == 5 else ())}


def words(vals):
    return ", ".join("+%d%% %s" % (round(x * 100), V[v][1]) if isinstance(x, float) else ("+%d%s" if v == "shroud" else "+%d %s") % (x, V[v][1]) for v, x in vals.items())


def text(key, level):
    """what every armour piece's text ends with, after the set's name"""
    three = values(key, level or 8, 3)
    return " 3 worn: %s. 5 worn: %s." % (words(three), words({k: v for k, v in values(key, level or 8, 5).items() if k not in three})) + power_text(key, level or 8)


# the set of ../../flameguard, which is not in armour.SETS
FLAMEGUARD = {"name": "Flameguard", "pieces": [(None, "Armor_Flameguard_" + x) for x in ("Helmet", "Chest", "Arms", "Legs", "Boots")]}


def write(sets):
    path = os.path.join(HERE, "bonus_guids.json"); ids = json.load(open(path)) if os.path.exists(path) else {}; before = dict(ids)
    assert set(ROLE_OF) == set(sets), set(ROLE_OF) ^ set(sets)
    buffs, table = [], []
    for key, S in sets.items():
        row = {"key": key, "name": S["name"], "pieces": [p[1] for p in S["pieces"]], "tiers": []}
        for n in (3, 5):
            g = ids.setdefault("%s_%d" % (key, n), str(uuid.uuid4()))
            vals = values(key, S.get("level") or 8, n)
            buffs.append({"guid": g, "name": "Set_%s_%d" % (key, n), "base": BASE, "displayName": S["name"], "description": "%d pieces of the set: %s." % (n, words(vals)),
                          "fields": {"impact": FOOD, "hideDurationInUi": True, "defaultLifeTime": 60,
                                     **{"impactValues." + V[v][0]: x for v, x in vals.items()}}})
            row["tiers"].append({"pieces": n, "buff": g})
        table.append(row)
    if ids != before: balance.save(path, ids)
    os.makedirs(os.path.join(MOD, "content"), exist_ok=True)
    json.dump({"format": 1, "comment": "Written by sets/sets_v1/bonus.py: copies of a plain buff with the food program, one for 3 and one for 5 worn pieces of each set.", "buffs": {"add": buffs}},
              open(os.path.join(MOD, "content", "set_bonuses.json"), "w"), indent=1)
    json.dump({"comment": "Written by sets/sets_v1/bonus.py.", "sets": table}, open(os.path.join(MOD, "data", "sets.json"), "w"), indent=1)
    rows = [r for r in (power(k, S.get("level") or 8) for k, S in sets.items()) if r]
    assert set(POWER) <= set(sets), set(POWER) - set(sets)
    with open(os.path.join(MOD, "data", "powers.json"), "w", newline="\n") as f:
        f.write('{\n "comment": "Written by sets/sets_v1/bonus.py: what a full set of five pieces does.",\n "powers": [\n  ' + ",\n  ".join(json.dumps(r) for r in rows) + "\n ]\n}\n")
    return len(table), len(buffs)


if __name__ == "__main__":
    import armour
    print("%d sets, %d buffs" % write({"flameguard": FLAMEGUARD, **armour.SETS}))
    for k, S in {"flameguard": FLAMEGUARD, **armour.SETS}.items():
        print("%-14s%s" % (k, text(k, S.get("level"))))
