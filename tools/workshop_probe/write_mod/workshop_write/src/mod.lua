-- Staged copy only. A workshop of our own: registry entry, menu tree, one recipe, an NPC (clone of the Blacksmith),
-- its summon item and its roster entry. Every step reports whether EML took it.
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local function try(name, f) local ok, e = pcall(f); print("TRY " .. name .. ": " .. s(ok) .. " " .. s(e)) end
local G = {
	workshop = "8c0af526-88b9-4882-9423-5f8f90eef423",
	template = "f3ea845e-6532-4520-9ebe-2117519cdb76",
	item = "c453fc18-cabe-4b37-9cd0-d2aebef9f2bd",
	recipe = "1101f319-3083-4bab-86ea-90935c901f04",
	name = "1c2bb70a-abc5-4e06-82cd-9cdcedea41b4",
}
local BLACKSMITH = 1103055054
local BLACKSMITH_TEMPLATE = "c313f0a8-ed2e-444e-8384-a540f6bbd98e"  -- NPC_Workshop_Blacksmith01
local BLACKSMITH_ITEM = "505ccfbc-440d-4d63-a3d6-d689d3d55e78"      -- NPC_Crafter_Blacksmith01
local WEAPONS, ARMOUR = "2632c31c-37fe-48f6-b788-dfa649065edb", "b50bb867-6d23-4d69-8c51-9e61212e2aec"
local id = game.guid.hash(G.workshop)
local recipe_id = game.guid.hash(G.recipe)
local npc_id = game.guid.hash(G.template)
print("ids workshop " .. id .. " recipe " .. recipe_id .. " npc " .. npc_id .. " item " .. game.guid.hash(G.item))

try("registry", function()
	local list = game.assets.get_resources_by_type("keen::WorkshopRegistryResource")[1].data.workshops
	local src
	for i = 1, #list do if list[i].workshopId.value == BLACKSMITH then src = list[i] end end
	table.insert(list, src)
	local w = list[#list]
	w.workshopGuid = G.workshop
	w.workshopId = { value = id }
	w.name = { value = game.guid.hash(G.name) }
	w.item = { value = game.guid.hash(G.item) }
	w.itemRef = G.item
	print("  registry now " .. #list .. " last " .. s(w))
end)

try("recipe", function()
	local recipes = game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data.recipes
	local src
	for _, r in ipairs(recipes) do if r.debugName == "Weapon_ScrappySword_T1_Grassland" then src = r end end
	table.insert(recipes, src)
	local r = recipes[#recipes]
	r.recipeGuid = G.recipe
	r.recipeId = { value = recipe_id }
	r.workshopGuid = G.workshop
	r.workshopId = { value = id }
	r.debugName = "WorkshopWrite_TestSword"
	local req = r.knowledgeRequirement
	req.knowledgeOrQueryId = { value = 0 }
	req.compareValue = 0
	req.compareOperator = 0
	req.type = 0
	print("  recipes now " .. #recipes .. " last workshop " .. s(r.workshopId.value))
end)

try("menu tree", function()
	local col = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting.recipes
	local from, at
	for i = 1, #col.workshops do
		local v = col.workshops[i].value
		if v == BLACKSMITH then from = i end
		if not at and v > id then at = i end
	end
	at = at or (#col.workshops + 1)
	local src_tree = col.trees[from]
	table.insert(col.workshops, at, { value = id })   -- the game's list is sorted by id: keep it so
	table.insert(col.trees, at, src_tree)
	local tree = col.trees[at]
	for gi = #tree.groups, 1, -1 do
		local g = tree.groups[gi]
		if g.groupId ~= WEAPONS and g.groupId ~= ARMOUR then
			table.remove(tree.groups, gi)
		else
			while #g.sets > 1 do table.remove(g.sets) end
			while #g.sets[1].entries > 0 do table.remove(g.sets[1].entries) end
		end
	end
	for _, g in ipairs(tree.groups) do
		if g.groupId == WEAPONS then table.insert(g.sets[1].entries, { value = recipe_id }) end
	end
	print("  workshops " .. #col.workshops .. " trees " .. #col.trees .. " at " .. at .. " tree " .. s(col.trees[at]))
	-- the Blacksmith's own tree must be untouched by the pruning of the copy
	local bi
	for i = 1, #col.workshops do if col.workshops[i].value == BLACKSMITH then bi = i end end
	print("  blacksmith tree groups still " .. #col.trees[bi].groups)
end)

try("template", function()
	local src = game.assets.get_resource(BLACKSMITH_TEMPLATE, "keen::ecs::TemplateResource")
	local tpl = game.assets.create_resource(src.data, "keen::ecs::TemplateResource", G.template, 0).data
	tpl.name = "NPC_Workshop_WriteTest"
	for i = 1, #tpl.components do
		local c = tpl.components[i]
		local ty = s(c.type)
		if ty == "keen::ecs::Crafting" or ty == "keen::ecs::CraftingInteraction" then
			c.value.workshop = G.workshop
			c.value.workshopId = { value = id }
			print("  " .. ty .. " " .. s(c.value))
		elseif ty == "keen::ecs::ActiveNpcState" then
			c.value.npcId = { value = npc_id }
			print("  npcId " .. s(c.value.npcId.value) .. " type " .. s(c.value.npcType))
		end
	end
end)

try("summon item", function()
	local src = game.assets.get_resource(BLACKSMITH_ITEM, "keen::ItemInfo")
	local item = game.assets.create_resource(src.data, "keen::ItemInfo", G.item, 0).data
	item.itemId = { value = game.guid.hash(G.item) }
	item.objectId = G.item
	item.debugName = "NPC_Crafter_WriteTest"
	print("  source placedEntity " .. s(src.data.equipment.placedEntity))
	item.equipment.placedEntity = G.template
	local icon = game.assets.get_resource(BLACKSMITH_ITEM, "keen::UiTextureResource")
	if icon then game.assets.create_resource(icon.data, "keen::UiTextureResource", G.item, 0) end
	local reg = game.assets.get_resources_by_type("keen::ItemRegistryResource")[1].data
	table.insert(reg.itemRefs, G.item)
	table.insert(reg.dbgNames, "NPC_Crafter_WriteTest")
	print("  item placedEntity " .. s(item.equipment.placedEntity) .. " icon " .. s(icon ~= nil))
end)

try("roster", function()
	local npcs = game.assets.get_resources_by_type("keen::NpcCollection")[1].data.npcs
	local src
	for _, n in ipairs(npcs) do if n.debugName == "NPC_Workshop_Blacksmith01" then src = n end end
	table.insert(npcs, src)
	local n = npcs[#npcs]
	n.id = { value = npc_id }
	n.workshopId = { value = id }
	n.itemId = { value = game.guid.hash(G.item) }
	n.itemRef = G.item
	n.debugName = "NPC_Workshop_WriteTest"
	n.unlockRequirement.knowledgeOrQueryId = { value = 0 }
	n.unlockRequirement.compareValue = 0
	print("  roster now " .. #npcs .. " last " .. s(n))
end)
print("workshop_write done")
