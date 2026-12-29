-- ---- the workshop of the Flameguard Forge: every Kindled piece is made there, all else at the Armourer's (forge/kindling.py) ----
-- The game holds at most 512 recipes in one workshop and stops while loading a world with more. A bench's workshop, as the
-- Workbench's: its item is the forge, and the forge is one of the crafting props a base knows, so a recipe names the
-- "Flameguard Forge" with its picture, in red as long as the base has none.
local KINDLING = { workshop = "@workshop@", group = "8c91ca52-be38-468c-ae74-bc6a5ffab28e", forge = "@item@", name = "@name@",
	prop = "@crafting_prop@", hint = "@kindled_hint@", like = 1302892403 }  -- like: the Workbench's workshop; group: the first of its menu, renamed with the menu
content.add_workshop{ guid = KINDLING.workshop, name_guid = KINDLING.name, name = "Flameguard Forge", like = KINDLING.like, item = KINDLING.forge,
	groups = { KINDLING.group } }
do
	local ok, why = pcall(function()
		local props = game.assets.get_resources_by_type("keen::WorkshopRegistryResource")[1].data.craftingProps
		local at = #props  -- its number is its place, counted from 0: a bit in the base's list of 64
		if at < 1 or at > 63 then error(at .. " crafting props, there is room for 64", 0) end
		if props[at].craftingPropIndex ~= at - 1 then error("the crafting props are numbered otherwise (the game changed?)", 0) end
		table.insert(props, props[at])
		local p = props[at + 1]
		p.craftingPropGuid, p.craftingPropId, p.craftingPropIndex = KINDLING.prop, { value = content.id(KINDLING.prop) }, at
		p.name, p.item, p.itemRef = { value = content.id(KINDLING.name) }, { value = content.id(KINDLING.forge) }, KINDLING.forge
		KINDLING.counts = true
	end)
	if not ok then print("Embervale Armory: the recipes will show the Flameguard Forge as missing, crafting works all the same: " .. tostring(why)) end
end
-- where a recipe belongs, by its name: Craft_..._Kindled to the forge, the others to the Armourer's group named
local function made_at(def, group)
	if string.find(def.debug_name, "_Kindled$") then return KINDLING.workshop, { group = KINDLING.group } end
	return A.workshop, { group = group }
end

