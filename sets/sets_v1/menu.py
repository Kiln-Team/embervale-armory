"""The Armourer's menu: a group per zone, in it a heading per set (its armour, its cloak, its weapons), the Kindled
versions last. lua(sets, weapons) gives the block that sorts the finished menu; it goes before content.finish().
The GUIDs of groups and headings are in menu_guids.json: fixed."""
import json, os, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
ZONES = [("springlands", "Springlands", (None, 8), "noonlion"), ("revelwood", "Revelwood", (13,), "tuskreaver"), ("nomad", "Nomad Highlands", (18,), "sunlily"),
         ("kindlewastes", "Kindlewastes", (23,), "emberforged"), ("albaneve", "Albaneve", (33,), "glacierheart"),
         ("veilwater", "Veilwater Basin", (43,), "regent"), ("endgame", "Beyond the Flame", (47,), "eclipse")]      # the set whose helm is the group's picture
ORDER = ["tank", "ranger", "caster", "melee", "eclipse", "kintsugi", "springjaw", "stormcrown", "work"]
MORE = {"wolfskin": ["Weapon_Set_HowlerAxes"], "greenwood": ["Weapon_Set_ThornmotherClaws", "Weapon_Set_AntlerHatchets"], "sporecap": ["Weapon_Set_StranglerSeed"],   # pairs and thrown items
        "fenstalker": ["Weapon_Set_FenFangs"], "dunewalker": ["Weapon_Set_Sandbites"], "viper": ["Weapon_Set_MilkTeeth"], "silverhart": ["Weapon_Set_Silverleaves"],
        "glasswing": ["Weapon_Set_MendedPair"], "springjaw": ["Weapon_Set_UpperAndLower", "Weapon_Set_BackAwaySlowly"]}
FLAMEGUARD = ["Armor_Flameguard_" + x for x in ("Helmet", "Chest", "Arms", "Legs", "Boots", "Cloak")] + ["Shield_Flameguard_Round"] + ["Weapon_Flameguard_" + x for x in (
    "Falchion", "Sickle", "MorningStar", "Flail", "WarPick", "Scythe", "Bow")]


def guid(key):
    path = os.path.join(HERE, "menu_guids.json"); G = json.load(open(path)) if os.path.exists(path) else {}
    if key not in G: G[key] = str(uuid.uuid4()); json.dump(G, open(path, "w", newline="\n"), indent=1)
    return G[key]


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
