"""The Armourer's menu: a group per zone, in it a heading per set (its armour, its cloak, its weapons), the Kindled
versions last. lua(sets, weapons) gives the block that sorts the finished menu; it goes before content.finish().
The GUIDs of groups and headings are in menu_guids.json: fixed.
From 0.26.0 on the Kindled versions are in the menu of the Flameguard Forge (../../forge/kindling.py), laid out the same way;
its GUIDs are the keys forge_<zone or set>, made from the Armourer's of the same name."""
import json, os, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from duskswallow import pack as duskswallow      # the Dusk Swallow, from 0.26.0 on (../duskswallow/pack.py)
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from unlithour import pack as unlithour      # the Lady of the Unlit Hour, from 0.26.0 on (../unlithour/pack.py)
import sys as _s; _s.path.insert(0, os.path.join(HERE, "..")); from ivoryrook import pack as ivoryrook      # the Ivory Rook, from 0.26.0 on (../ivoryrook/pack.py)
ZONES = [("springlands", "Springlands", (None, 8), "noonlion"), ("revelwood", "Revelwood", (13,), "tuskreaver"), ("nomad", "Nomad Highlands", (18,), "sunlily"),
         ("kindlewastes", "Kindlewastes", (23,), "emberforged"), ("albaneve", "Albaneve", (33,), "glacierheart"),
         ("veilwater", "Veilwater Basin", (43,), "regent"), ("endgame", "Beyond the Flame", (47,), "eclipse")]      # the set whose helm is the group's picture
ORDER = ["tank", "ranger", "caster", "melee", "eclipse", "kintsugi", "springjaw", "stormcrown", "work"]
if duskswallow.ON: ORDER.insert(ORDER.index("melee") + 1, duskswallow.KEY)
if unlithour.ON: ORDER.insert(ORDER.index("caster") + 1, unlithour.KEY)
if ivoryrook.ON: ORDER.insert(ORDER.index("tank") + 1, ivoryrook.KEY)
MORE = {"wolfskin": ["Weapon_Set_HowlerAxes"], "greenwood": ["Weapon_Set_ThornmotherClaws", "Weapon_Set_AntlerHatchets"], "sporecap": ["Weapon_Set_StranglerSeed"],   # pairs and thrown items
        "fenstalker": ["Weapon_Set_FenFangs"], "dunewalker": ["Weapon_Set_Sandbites"], "viper": ["Weapon_Set_MilkTeeth"], "silverhart": ["Weapon_Set_Silverleaves"],
        "glasswing": ["Weapon_Set_MendedPair"], "springjaw": ["Weapon_Set_UpperAndLower", "Weapon_Set_BackAwaySlowly"]}
FLAMEGUARD = ["Armor_Flameguard_" + x for x in ("Helmet", "Chest", "Arms", "Legs", "Boots", "Cloak")] + ["Shield_Flameguard_Round"] + ["Weapon_Flameguard_" + x for x in (
    "Falchion", "Sickle", "MorningStar", "Flail", "WarPick", "Scythe", "Bow")]


def guid(key):
    path = os.path.join(HERE, "menu_guids.json"); G = json.load(open(path)) if os.path.exists(path) else {}
    if key not in G: G[key] = str(uuid.uuid4()); json.dump(G, open(path, "w", newline="\n"), indent=1)
    return G[key]


def forge_guid(key):
    """the forge's group or heading beside the Armourer's: made from hers, so a new set needs no GUID of its own for it"""
    path = os.path.join(HERE, "menu_guids.json"); own = guid(key); G = json.load(open(path)); k, new = "forge_" + key, str(uuid.uuid5(uuid.UUID(own), "Flameguard Forge"))
    if k not in G: G[k] = new; json.dump(G, open(path, "w", newline="\n"), indent=1)
    assert G[k] == new, "menu_guids.json: %s is not the one made from %s" % (k, key)
    return new


def layout(sets, weapons, role_of):
    """[(key, title, helm item debug name, [(heading key, title, [debug names])])]"""
    out, used = [], set()
    for zone, title, levels, face in ZONES:
        heads = []
        for k in sorted((k for k, s in sets.items() if s.get("level") in levels), key=lambda k: ORDER.index(role_of[k])):
            s = sets[k]; mine = [w["debug"] for w in weapons if w["set"] == s["name"]]; used |= set(mine)
            heads.append((k, s["name"], [p[1] for p in s["pieces"]] + ([s["cloak"][0]] if s.get("cloak") else []) + mine + MORE.get(k, [])))
        if zone == "springlands": heads.append(("flameguard", "Flameguard", FLAMEGUARD))
        out.append((zone, title, sets[face]["pieces"][0][1], heads))
    left = [w["debug"] + " (" + w["set"] + ")" for w in weapons if w["debug"] not in used]
    assert not left, "weapons of no set: " + ", ".join(left)
    return out


def lua(sets, weapons, role_of):
    q = lambda s: '"%s"' % s
    if tuple(map(int, os.environ.get("GEAR_VERSION", "0.0.0").split("."))) >= (0, 26, 0):                                                      # 0.26.0 and later: two menus out of one table
        return LUA_TWO % "".join("\t\t{ guid = %s, forge = %s, label = %s, name = %s, face = %s, sets = {\n%s\t\t} },\n" % (
            q(guid(zone)), q(forge_guid(zone)), q(guid(zone + "_label")), q(title), q(face), "".join(
                "\t\t\t{ guid = %s, forge = %s, label = %s, name = %s, %s },\n" % (q(guid(k)), q(forge_guid(k)), q(guid(k + "_label")), q(t), ", ".join(map(q, names))) for k, t, names in heads))
            for zone, title, face, heads in layout(sets, weapons, role_of))
    rows = []
    for zone, title, face, heads in layout(sets, weapons, role_of):
        rows.append("\t\t{ guid = %s, label = %s, name = %s, face = %s, sets = {\n%s\t\t} },\n" % (q(guid(zone)), q(guid(zone + "_label")), q(title), q(face), "".join(
            "\t\t\t{ guid = %s, label = %s, name = %s, %s },\n" % (q(guid(k)), q(guid(k + "_label")), q(t), ", ".join(map(q, names))) for k, t, names in heads)
            + "\t\t\t{ guid = %s, label = %s, name = \"Kindled\", kindled = true },\n" % (q(guid(zone + "_kindled")), q(guid("kindled_label")))))
    return LUA % "".join(rows)


LUA = '''-- ---- the Armourer's menu: a group per zone, a heading per set (written by sets/sets_v1/menu.py) ----
if not loader.is_server then
	local MENU = {
%s	}
	local col, tree = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting.recipes, nil
	local id_of, item_of = {}, {}
	local workshop = content.id(A.workshop)
	for _, r in ipairs(game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data.recipes) do
		if r.workshopId.value == workshop then
			local name = string.gsub(r.debugName, "^Craft_", "")
			id_of[name], item_of[name] = r.recipeId.value, tostring(r.output[1].itemRef)
		end
	end
	for i, w in ipairs(col.workshops) do if w.value == workshop then tree = col.trees[i] end end
	local groups, blank = tree.groups, "00000000-0000-0000-0000-000000000000"
	while #groups > 1 do table.remove(groups) end
	local listed, last = {}, nil
	for i, z in ipairs(MENU) do
		if i > 1 then table.insert(groups, groups[1]) end
		local g = groups[i]
		content.add_text(content.id(z.label), z.name)
		g.groupId, g.label = z.guid, z.label
		if item_of[z.face] then g.icon.image = item_of[z.face] end
		local sets, kindled = g.sets, {}
		while #sets > 1 do table.remove(sets) end
		while #sets[1].entries > 0 do table.remove(sets[1].entries) end  -- set 1 has no heading, and stays empty as the game's own
		sets[1].recipeSetId, sets[1].label = blank, blank
		for _, s in ipairs(z.sets) do
			table.insert(sets, sets[1])
			local to = sets[#sets]
			content.add_text(content.id(s.label), s.name)
			to.recipeSetId, to.label = s.guid, s.label
			for _, name in ipairs(s.kindled and kindled or s) do
				local id = id_of[name]
				if id and not listed[name] then table.insert(to.entries, { value = id }); listed[name] = true
				else print("embervale armory: the menu names " .. name .. ", which is not there or was listed") end
				if not s.kindled and id_of[name .. "_Kindled"] then kindled[#kindled + 1] = name .. "_Kindled" end
			end
			last = to
		end
	end
	for name, id in pairs(id_of) do  -- nothing may be missing from the menu
		if not listed[name] then print("embervale armory: no heading for " .. name); table.insert(last.entries, { value = id }) end
	end
end

'''


LUA_TWO = '''-- ---- the Armourer's menu and the forge's: a group per zone, a heading per set (written by sets/sets_v1/menu.py) ----
if not loader.is_server then
	local MENU = {
%s	}
	local blank = "00000000-0000-0000-0000-000000000000"
	local col = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting.recipes
	local function sort(workshop, own, version)  -- own: which GUID of a row is this menu's; version: what the names in it end in
		local id_of, item_of, tree = {}, {}, nil
		for _, r in ipairs(game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data.recipes) do
			if r.workshopId.value == workshop then
				local name = string.gsub(r.debugName, "^Craft_", "")
				id_of[name], item_of[name] = r.recipeId.value, tostring(r.output[1].itemRef)
			end
		end
		for i, w in ipairs(col.workshops) do if w.value == workshop then tree = col.trees[i] end end
		local groups = tree.groups
		while #groups > 1 do table.remove(groups) end
		local listed, last = {}, nil
		for i, z in ipairs(MENU) do
			if i > 1 then table.insert(groups, groups[1]) end
			local g = groups[i]
			content.add_text(content.id(z.label), z.name)
			g.groupId, g.label = z[own], z.label
			local face = item_of[z.face .. version]
			if face then g.icon.image = face end
			local sets = g.sets
			while #sets > 1 do table.remove(sets) end
			while #sets[1].entries > 0 do table.remove(sets[1].entries) end  -- set 1 has no heading, and stays empty as the game's own
			sets[1].recipeSetId, sets[1].label = blank, blank
			for _, s in ipairs(z.sets) do
				local ids = {}
				for _, name in ipairs(s) do
					local id = id_of[name .. version]
					if id and not listed[name .. version] then ids[#ids + 1] = id; listed[name .. version] = true
					elseif version == "" then print("embervale armory: the menu names " .. name .. ", which is not there or was listed") end
				end
				if #ids > 0 then  -- cloaks, thrown things and work clothes have no Kindled version
					table.insert(sets, sets[1])
					last = sets[#sets]
					content.add_text(content.id(s.label), s.name)
					last.recipeSetId, last.label = s[own], s.label
					for _, id in ipairs(ids) do table.insert(last.entries, { value = id }) end
				end
			end
		end
		for name, id in pairs(id_of) do  -- nothing may be missing from the menu
			if not listed[name] then print("embervale armory: no heading for " .. name); table.insert(last.entries, { value = id }) end
		end
	end
	sort(content.id(A.workshop), "guid", "")
	sort(content.id(KINDLING.workshop), "forge", "_Kindled")
end

'''
