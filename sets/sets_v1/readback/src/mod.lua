-- Read-only, run on the patched copy: per item of items.lua its record, texts, icon, look, recipes, menu place, registry
if not loader.features.export then return end
local want = require("items")
local function s(v) local ok, t = pcall(tostring, v) return ok and t or "?" end
local hash = game.guid.hash
local col = game.assets.get_resources_by_type("keen::LocaTagCollectionResource")[1].data
local loca = game.assets.get_content(game.guid.from_content_hash(col.keenglishData.hash)):read_data():read_resource("keen::LocaTagCollectionResourceData")
local text = {}
for _, t in ipairs(loca.tags) do text[t.id.value] = t.text end
local refs = {}
for _, r in ipairs(game.assets.get_resources_by_type("keen::ItemRegistryResource")[1].data.itemRefs) do refs[s(r)] = (refs[s(r)] or 0) + 1 end
local recipes = game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data.recipes
local listed = {}
local menu = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting.recipes
for i, w in ipairs(menu.workshops) do
	for _, g in ipairs(menu.trees[i].groups) do
		for _, set in ipairs(g.sets) do
			for _, e in ipairs(set.entries) do
				listed[e.value] = (listed[e.value] or "") .. w.value .. "/" .. s(g.groupId) .. " "
			end
		end
	end
end
local known = {}
for _, k in ipairs(game.assets.get_resources_by_type("keen::GameKnowledgeResource")[1].data.playerKnowledge.keys) do known[k.id.value] = true end
for _, w in ipairs(want) do
	local out = {}
	local function line(k, v) out[#out + 1] = k .. "\t" .. s(v) end
	local item = game.assets.get_resource(w.item, "keen::ItemInfo")
	if item then
		local d = item.data
		line("debugName", d.debugName) line("name", text[hash(s(d.name))]) line("description", text[hash(s(d.description))])
		line("source", text[hash(s(d.acquisitionHint))]) line("rarity", d.rarity) line("generateRarity", d.generateRarity)
		line("level", d.itemLevelRange) line("damage", d.damageSetup) line("block", d.blockSetup) line("perks", d.perkReferences) line("perkIds", d.perkIds)
		line("iconModel", d.iconModel) line("visualEntity", d.equipment.visualEntity) line("modelSetup", d.equipment.equipmentEntityModelSetup)
		line("registry", refs[w.item] or 0) line("knowledge", known[hash(w.item)] or false)
		line("model", game.assets.get_resource(s(d.iconModel), "keen::RenderModel") and "there" or "MISSING")
		local worn = game.assets.get_resource(s(d.equipment.visualModel), "keen::RenderModel")
		line("visualModel", d.equipment.visualModel) line("hideMask", d.equipment.hideMask)
		if worn then
			local mats = {}
			for _, m in ipairs(worn.data.materials) do mats[#mats + 1] = s(m.material) end
			line("materials", table.concat(mats, " ")) line("collider", worn.data.collider) line("clothMeshes", worn.data.cloth and #worn.data.cloth.meshes or 0)
		end
		local look = game.assets.get_resource(s(d.equipment.visualEntity), "keen::ecs::TemplateResource")
		if look then
			line("look", look.data.name)
			for _, c in ipairs(look.data.components) do if s(c.type) == "keen::ecs::ModelResource" then line("lookModel", c.value.model) end end
		end
		local n = 0
		for _, r in ipairs(recipes) do
			if #r.output > 0 and s(r.output[1].itemRef) == w.item then
				n = n + 1
				local inp = {}
				for _, i in ipairs(r.input) do
					local m = game.assets.get_resource(s(i.itemStack.itemRef), "keen::ItemInfo")
					inp[#inp + 1] = (m and s(m.data.debugName) or "MISSING") .. " x" .. s(i.itemStack.count)
				end
				line("recipe", s(r.debugName) .. " | " .. s(r.workshopGuid) .. " | menu " .. s(listed[r.recipeId.value]) .. "| " .. table.concat(inp, ", "))
			end
		end
		line("recipes", n)
		local icon = game.assets.get_resource(w.item, "keen::UiTextureResource")
		local src = game.assets.get_resource(w.clone, "keen::UiTextureResource")
		if icon then
			line("icon", icon.data) line("cloneIcon", src and src.data)
			io.export("icons/" .. w.key .. ".bin", game.assets.get_content(icon.data.data.hash):read_data())
		end
	else
		line("item", "MISSING")
	end
	io.export("items/" .. w.key .. ".txt", table.concat(out, "\n"))
end
print("sets_v1_readback: done")

-- the Armourer: her preset, her roster entry and what her template says about her look
do
	local out, LOOK = {}, "d494c8d5-9019-46f0-b1c3-b2052c5688fc"
	local ps = game.assets.get_resources_by_type("keen::CharacterPresetCollection")[1].data.presets
	out[#out + 1] = "presets " .. #ps
	out[#out + 1] = tostring(ps[#ps])
	local npcs = game.assets.get_resources_by_type("keen::NpcCollection")[1].data.npcs
	out[#out + 1] = tostring(npcs[#npcs])
	local t = game.assets.get_resource("6a9ce1d7-a9e0-435d-9eb7-89618a8e46bf", "keen::ecs::TemplateResource")
	for _, c in ipairs(t.data.components) do
		if tostring(c.type) == "keen::ecs::CharacterSetup" or tostring(c.type) == "keen::ecs::NpcDialog" then out[#out + 1] = tostring(c.value) end
	end
	io.export("armourer.txt", table.concat(out, "\n"))
end
