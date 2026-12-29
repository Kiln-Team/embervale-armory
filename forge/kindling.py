"""The Flameguard Forge as a workshop of its own, from GEAR_VERSION 0.26.0 on: gen_pack.py calls workshop(lua) on the pack's
script and forge(text) on forge_content.lua. Both change named places of texts that stay as they are for the versions before.
recipes(lua, version) plays the finished script (count.lua) and stops when a workshop holds too many recipes."""
import json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "forge_guids.json")))
GAME_LIMIT, OUR_LIMIT = 512, 500                                      # RecipeInfo*[512] per workshop; one more and the game stops while loading a world
DESCRIPTION = ("A hearth of the first keepers, with bellows, an anvil and coals that do not go out. Lay a finished piece of the Armourer's in it with a "
               "Keeper's Ember and a Shroud Core, and it comes out kindled.")


def change(text, *pairs):
    for old, new, times in pairs:
        assert text.count(old) == times, "%d times in the script, not %d: %s" % (text.count(old), times, old)
        text = text.replace(old, new)
    return text


def workshop(lua):
    """the pack's script before the menu block: the forge's workshop beside the Armoury, the Kindled recipes in it, their source, the texts"""
    block = re.sub(r"@(\w+)@", lambda m: G[m[1]], open(os.path.join(HERE, "kindling_content.lua"), encoding="utf-8").read())
    mark = "-- ---- the eight pieces: "
    lua = change(lua, (mark, block + mark, 1),
        ('def.workshop, def.menu = BLACKSMITH_SWORD, "always", A.workshop, { group = WEAPONS }\n', 'def.workshop, def.menu = BLACKSMITH_SWORD, "always", made_at(def, WEAPONS)\n', 1),
        ('def.workshop, def.menu = BLACKSMITH_CHEST, "always", A.workshop, { group = ARMOUR }\n', 'def.workshop, def.menu = BLACKSMITH_CHEST, "always", made_at(def, ARMOUR)\n', 1),
        ("An Armourer of the Flameguard can kindle a weapon with it.", "At a Flameguard Forge, a finished weapon or piece of armour is kindled with it.", 1),
        ("She forges the weapons of the first keepers of the flame, and kindles them with Keeper's Embers.", "She makes what the first keepers of the flame carried, and the forge that kindles it with Keeper's Embers.", 1),
        ("Bring me a finished piece, a Keeper's Ember and a Shroud Core. The finished piece is used up:", "Build my forge, it is the first thing on my list. Bring it a finished piece, a Keeper's Ember and a Shroud Core. The finished piece is used up:", 1))
    at, n = 0, 0                                                       # the source of every Kindled item: the forge
    while (at := lua.find('_Kindled", name = "Kindled "', at)) > 0:
        a = lua.index('hint_guid = G.hint.armourer, hint = "Armourer"', at); assert a - at < 400, "a Kindled item without its source"
        lua = lua[:a] + lua[a:].replace('hint_guid = G.hint.armourer, hint = "Armourer"', 'hint_guid = KINDLING.hint, hint = "Flameguard Forge"', 1); at = a; n += 1
    assert n == 3, "%d places make Kindled items, not 3" % n
    return lua


def forge(text):
    """forge_content.lua: its E opens the workshop of its own, and it counts as the crafting prop of its own instead of a Workbench"""
    return change(text,
        ("-- A copy of the game's Workbench with the pack's model, a fire, solid parts of its own and her menu behind E.\n",
         "-- A copy of the game's Workbench with the pack's model, a fire, solid parts of its own and the Kindled pieces behind E.\n", 1),
        ("-- Goes into sets_v1_content.lua after the block that sorts her menu and before content.finish() (merge.txt).\n",
         "-- Written from forge/forge_content.lua by forge/kindling.py: change it there.\n", 1),
        ("-- Safe for worlds: no recipe asks for the forge, so nothing is lost with it.", "-- Safe for worlds: no recipe of the game's asks for the forge.", 1),
        ("\tlocal opens = OPENS_MENU and known\n",
         "\tlocal kindling, own = content.id(KINDLING.workshop), false\n"
         "\tfor _, w in ipairs(game.assets.get_resources_by_type(\"keen::WorkshopRegistryResource\")[1].data.workshops) do\n"
         "\t\tif w.workshopId.value == kindling then own = true end\n\tend\n"
         "\tlocal opens = OPENS_MENU and own\n"
         "\tlocal counts = opens and KINDLING.counts  -- the base knows it: recipes show whether there is one\n", 1),
        ("\t\t\t\t\tc.workshop = ARMOURY\n\t\t\t\t\tc.workshopId.value = workshop\n", "\t\t\t\t\tc.workshop = KINDLING.workshop\n\t\t\t\t\tc.workshopId.value = kindling\n", 1),
        ("\t\t\ttry(\"prompt\", function()\n",
         "\t\t\tif counts then try(\"place in the base\", function()\n\t\t\t\tlocal c = part(tpl, \"keen::ecs::RequiredCraftingProp\")\n"
         "\t\t\t\tc.type, c.craftingPropId.value = KINDLING.prop, content.id(KINDLING.prop)\n\t\t\tend) end\n"
         "\t\t\ttry(\"prompt\", function()\n", 1),
        ("\tlocal strip = { \"keen::ecs::RequiredCraftingProp\" }  -- it does not count as a Workbench\n",
         "\tlocal strip = counts and {} or { \"keen::ecs::RequiredCraftingProp\" }  -- it does not count as a Workbench\n", 1),
        ("Everything the Armourer makes can be crafted at it. Improvements remain the Blacksmith's work.", DESCRIPTION.split("go out. ")[1], 1),
        ("\t-- her recipe: under a heading of its own,", "\tif not made then print(\"Embervale Armory: without the forge nothing can be kindled\") end\n\n\t-- her recipe: under a heading of its own,", 1))


def recipes(lua, version):
    """{workshop: number of recipes} of the finished script; stops above the limit, which is the game's own for the versions before the forge"""
    r = subprocess.run(["lua", os.path.join(HERE, "count.lua"), "-"], input=lua.encode("utf-8"), capture_output=True, cwd=HERE)
    assert r.returncode == 0, "forge/count.lua could not play the script:\n" + r.stderr.decode(errors="replace")
    n = {}
    for line in r.stdout.decode().splitlines():
        count, name = line.split(" ", 1); n[name] = int(count)
    top = OUR_LIMIT if version >= (0, 26, 0) else GAME_LIMIT
    print("recipes per workshop (the game stops above %d, we stop above %d): %s" % (GAME_LIMIT, top, ", ".join("%s %d" % (k, v) for k, v in n.items())))
    over = ["%s has %d" % kv for kv in n.items() if kv[1] > top]
    if over: raise SystemExit("STOPPED, nothing written: %s recipes, the limit here is %d. The game holds %d per workshop and crashes while loading a world with more. Move some to another workshop (forge/kindling.py)." % ("; ".join(over), top, GAME_LIMIT))
    return n
