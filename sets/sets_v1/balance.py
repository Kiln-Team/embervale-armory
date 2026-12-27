"""balance.py   The numbers that follow from a set's level and role, for gen_pack.py, armour.py, pairs.py and bonus.py: the tiered perks,
the game items to copy (rings under the cloaks, bows, staffs, wands, the endgame's armour), the rarity, the shared words of the texts.
check_balance.py tests the result against the game's exports.
"""
import json, os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
#         level      8    13   18   23   33   43   47
LEVELS = (8, 13, 18, 23, 33, 43, 47)                     # one level per zone, the last is the endgame; the game's tiers T1 to T7


def tier(level):
    """1 to 7: the game's tier a set of this level stands beside"""
    return LEVELS.index(level or 8) + 1


def kindled(level):
    """level and rarity of a Kindled piece: three levels above the piece. The endgame's is Legendary, level 50: with its five upgrades it ends at 55, the game's highest"""
    return (level or 8) + 3, "Legendary" if tier(level) == 7 else "Epic"


def rarity(level):
    """as the game's own crafted armour: Rare from the second zone on"""
    return "Uncommon" if tier(level) == 1 else "Rare"


# ---- perks that come in steps ----
STEPS = {k: "Perk_" + n for k, n in dict(
    max_health="Max_Adder_Health_T%d", max_mana="Max_Adder_Mana_T%d", stamina="Max_Adder_Stamina_T%d",
    health_recharge="Recharge_Health_T%d", recharge_mana="Recharge_Mana_T%d", recharge_stamina="Recharge_Stamina_T%d",
    health_on_hit="Leech_OnDamage_Dealt_Absolute_Health_Wpn_T%d", mana_on_hit="Leech_OnDamage_Dealt_Absolute_Mana_Wpn_T%d",
    stamina_on_hit="Leech_OnDamage_Dealt_Absolute_Stamina_Wpn_T%d", poisons="OnDamage_Dealt_Debuff_Poisoned_T%d",
    crit_damage="Increase_Crit_Damage_T%d", merciless="Increase_MercilessStrike_Damage_T%d", backstab="Increase_Backstab_Damage_T%d",
    sneak="Increase_SneakAttack_Damage_T%d").items()}
STEPS = {k: [n % t for t in range(1, 8)] for k, n in STEPS.items()}
STEPS["crit_chance"] = ["Perk_Increase_Crit_Chance_" + t for t in ("T1_T2", "T1_T2", "T3_T4", "T3_T4", "T5_T6", "T5_T6", "T7")]
STEPS.update({k: ["Perk_Damage_Against_%s_%s" % (n, t) for t in ("T1", "T2", "T3", "T4", "T5", "T6_T7", "T6_T7")]
              for k, n in (("vs_fell", "Fogger"), ("vs_scavengers", "Scavenger"), ("vs_skeletons", "Skeleton"), ("vs_wildlife", "Wildlife"))})
# not named by tier in the game: the number is the value; the steps follow what the game's own items of a tier carry
STEPS["crit_chance_magic"] = ["Perk_Increase_Crit_Chance_Magic_%d" % n for n in (2, 2, 3, 3, 4, 5, 6)]
STEPS["crit_chance_ranged"] = ["Perk_Increase_Crit_Chance_Ranged_%d" % n for n in (2, 2, 3, 3, 4, 4, 5)]
STEPS["reaping"] = ["Perk_OnKill_Ranged_StaminaBuff_Reaping_%d" % n for n in (10, 20, 30, 40, 50, 60, 60)]
STEPS["resist_poison"] = ["Perk_Resistance_Poison_T%d" % n for n in (1, 2, 2, 2, 2, 2, 2)]


def perk(key, level):
    """the key in the PERK table: the plain one for the first step (gen_pack.py and the Embervale script have it), <key>_t<n> for a higher one"""
    s = STEPS.get(key)
    if not s: return key
    first = s.index(s[tier(level) - 1])                    # a step two tiers share has one key
    return key if first == 0 else "%s_t%d" % (key, first + 1)


def perks(plain):
    """the higher steps' keys and GUIDs, from the game's perk names; plain: the known first steps, checked against the same list"""
    with open(os.path.join(HERE, "..", "..", "export_perks", "perk_names.tsv"), encoding="utf-8") as f:
        guid = dict(l.rstrip("\n").split("\t")[:2] for l in f)
    for k, s in STEPS.items():
        assert plain.get(k) == guid[s[0]], "the first step of %s is not %s" % (k, s[0])
    return {perk(k, l): guid[s[tier(l) - 1]] for k, s in STEPS.items() for l in LEVELS if perk(k, l) != k}


# ---- game items to copy, by tier (their own values rise with it; the look, the grip and the moves come from our record) ----
RING = "24b457b7-1552-45ed-a1e2-4ae2564ac92c"              # Ring_T1_Ring_of_Health: the hide mask of every cloak
RINGS = {
    "Health": (RING, "e641117f-8d78-4d07-90bf-4ec96d8c261d", "4b818b1d-22dd-4dd0-9ba5-cd8d5397dd58", "a1f72866-c8c2-4ef8-babf-16e2c90f3a21",
               "0bdb4ebf-dfc6-4f5f-bec8-02b143186224", "36c217d2-8d22-4781-a5d7-4369f85fba81", "d436142d-7bbe-49b9-8473-f0196fdc79a0"),
    "Mana": ("ad345da5-acd3-448a-b897-25e74a7f8f9b", "33bb45ef-c5fe-4d7c-846b-098aeb1e5202", "fabbc113-91ac-4fec-a0a6-7429315b6506", "024d88c2-29bd-44a9-9820-df88ea7f9ee3",
             "88e55cff-fdf5-4406-9c3b-68ed9f7d0421", "d1bb726b-efd4-416e-ab95-581c7ed2785e", "e9c18b3a-6cdd-4ddf-a0a2-707e9c9e0b01"),
    "Stamina": ("517b9b94-6347-445f-8bbf-b5ee3a67db93", "38d7ce1b-7c53-43de-9eee-c29843649178", "0ac9fc84-607e-40e4-b54f-85b58e4cb06f", "38ba0480-fe74-4309-9ff9-f76eeac4a35a",
                "c1e832cc-e222-4c93-b1f1-6f4688aea5c9", "839782b7-2364-4a25-8b43-3461df71bc10", "9e0b009b-8ac4-48a8-9c8f-445f8bbe9a54")}
RING_OF = {"tank": "Health", "melee": "Health", "ranger": "Stamina", "work": "Stamina", "caster": "Mana",
           "eclipse": "Mana", "kintsugi": "Health", "springjaw": "Stamina", "stormcrown": "Mana"}      # the endgame: what its armour gives least of


def ring(role, level):
    return RINGS[RING_OF[role]][tier(level) - 1]


BOW = (None, "08e0f13b-3119-45fb-a40f-146f821d86b2", "d15fc6bb-2ff1-457b-94f7-18349e7b3bef", "a4b98d46-b4c1-4811-8848-e2291e0e9664",    # T1: the Embervale script's own BOW
       "92d01ea9-03e1-4dd0-b710-fed398f9aac7", "25f02fb1-99d3-459e-9efd-27e5f5f6d938", "bb32ad72-e768-45c2-a457-9503725de495")
STAFF = ("05532bb1-746d-4f37-9616-8a9da4cca667", "35a656b2-31c7-43a4-914a-678fb2895461", "177ab3db-571f-4201-8a06-6cc2c135c07c", "105258d9-124c-4a30-9429-d38e80421020",
         "54095b7f-accd-40fc-9dc7-d8b52ceee51a", "3f20e95d-a596-4eef-b793-1387a2b26ca8", "3e76b532-e112-45d6-b655-518ec4c9eef9")
# the plain wands that throw the same bolt from tier to tier (T4's fire wand throws another; the first plain lightning wand is T5's: zone 4
# copies it and takes its two values down, the first zone's fog wand is a fire wand with the T4 fog wand's cast)
WAND = {"fire": ("2b2a672c-45c1-4455-863e-27756a45a3ad", "fae4f6f6-26d4-4407-85cb-7073a2f29963", "0347f193-f41a-4074-8e54-29fbb095a390", None,
                 "647b658d-63e8-4584-841f-81343c6c6666", "82a0f93c-5bbe-4c5b-8472-39188c1f70fc", "b747938f-a2cd-4f78-85f2-9f8bf0a47956"),
        "lightning": (None, None, None, None, "5697f607-07ab-4766-b115-2763f84ad043", "159bf3fc-2437-4394-a89e-287d16befc55", None),
        "ice": (None, None, None, None, "afd39958-e764-42e5-90c3-7ad161008508", None, None)}


def wand(kind, level):
    return '"%s"' % WAND[kind][tier(level) - 1]


def weapon(clone, level):
    """the game item a weapon row copies: a bow or staff of its tier, everything else as the row says"""
    t = tier(level)
    if clone == "BOW" and t > 1: return '"%s"' % BOW[t - 1]
    if clone.strip('"') == STAFF[0]: return '"%s"' % STAFF[t - 1]
    return clone


T7 = {"Warrior_DPS": ("b5093b79-4258-4134-bfed-41a680e095b0", "42ebd88f-70eb-4440-ad1a-4c704a4eba6d", "9d4c312e-fa53-4795-b1ce-54d7ade49fdb", "35e3cae4-617f-4fcd-9504-dc053a8678d0", "f59a6ce0-c32a-4537-b205-7aa71f5bef41"),
      "Warrior_Tank": ("20143eef-e36c-427f-a8c7-5e5fc556538f", "92bd4842-e6a7-4e1b-ab6f-341204c4fedd", "2ede8898-76a9-4877-9247-4109018c2ff8", "ad00c464-fc70-4574-a25e-3802042edb87", "a6ae74b5-bb52-4c96-beae-cd40c8b01d8b"),
      "Ranger_Archer_DPS": ("7ab7f9cb-75f4-4197-b7ca-20ff4f65f8f7", "34f7790e-a545-4c79-a759-66c5ad28e478", "19e62186-691b-414c-a441-94aebe8a65b0", "7b9cdac9-1c62-4914-b8b6-0ef5275344de", "f35a7b33-9e78-4aa3-97ad-d5ad15f63e70"),
      "Mage_Wizard": ("829cc141-821a-4353-ade4-d2eb8d391b1e", "0407c0ce-a719-4854-ab02-bba359b2152e", "79eb29cf-eb90-49d4-b426-ba4515fab213", "883f500c-fdc6-4b60-b087-2557759b9510", "96784796-570c-4bf4-af9a-6d42efa304b9"),
      "Mage_Healer": ("d65679c4-a4e2-40f1-b480-bfd1f0f3266a", "1b3242c3-25c9-493a-af07-506d77129dee", "7a1ee2f1-807c-4684-9d17-a1cf5d92f041", "ebe95a83-c67d-4e46-b5b5-b913275ee159", "e6b3ee64-87aa-487a-ba92-34626df7cad1")}


def t7(helm, chest, hands, legs, feet):
    """the five pieces an endgame set copies, each from the role named. Not the wizard's legs: they bring a second model of their own."""
    assert legs != "Mage_Wizard"
    return {p: '"%s"' % T7[r][i] for i, (p, r) in enumerate(zip(("helm", "chest", "hands", "legs", "feet"), (helm, chest, hands, legs, feet)))}


# ---- words ----
KINDLED_TEXT = "Kindled from the finished piece, which is used up. "


# ---- files of GUIDs ----
def save(path, value):
    """whole or not at all: a broken-off run leaves the old file"""
    with open(path + ".new", "w", encoding="utf-8") as f: json.dump(value, f, indent=1)
    os.replace(path + ".new", path)


def guids(path, keys, fields):
    """the GUIDs of a file, made once and never reused; the file is written only when something was added"""
    d, added = {}, False
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f: d = json.load(f)
    for k in keys:
        for n in fields:
            if n not in d.setdefault(k, {}): d[k][n] = str(uuid.uuid4()); added = True
    if added: save(path, d)
    return d


def merge(*tables):
    """tables of names and GUIDs as one; a name with two GUIDs stops the run (zone 4's palm logs were zone 6's palm leaves for a while)"""
    out = {}
    for t in tables:
        for k, v in t.items():
            assert out.setdefault(k, v) == v, "%s has two GUIDs: %s and %s" % (k, out[k], v)
    return out
