-- Read-only: workshops, the crafting menu's trees, recipes per workshop, the NPC roster, templates with Crafting.
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local function try(name, f)
	local ok, e = pcall(f)
	if not ok then io.export("err_" .. name .. ".txt", s(e)) end
end
local names = {}
try("items", function()
	for _, res in ipairs(game.assets.get_resources_by_type("keen::ItemInfo")) do names[s(res.guid)] = s(res.data.debugName) end
end)
-- 1. workshop registry
try("workshops", function()
	local list = game.assets.get_resources_by_type("keen::WorkshopRegistryResource")
	local out = { "count " .. #list }
	for _, r in ipairs(list) do
		out[#out + 1] = "RES " .. s(r.guid)
		local w = r.data.workshops
		for i = 1, #w do
			out[#out + 1] = string.format("%d\t%s\titemName=%s", i, s(w[i]):gsub("%s+", " "), s(names[s(w[i].itemRef)]))
		end
	end
	io.export("workshops.txt", table.concat(out, "\n"))
end)
-- 2. recipes per workshop
local per = {}
try("recipes", function()
	local reg = game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data
	local byid = {}
	for _, r in ipairs(reg.recipes) do
		local w = r.workshopId and r.workshopId.value or 0
		per[w] = per[w] or { n = 0, guid = s(r.workshopGuid), first = s(r.debugName) }
		per[w].n = per[w].n + 1
		byid[r.recipeId.value] = s(r.debugName)
	end
	local out = { "workshopId\thex\tworkshopGuid\trecipes\tfirst" }
	for w, p in pairs(per) do out[#out + 1] = string.format("%d\t%08x\t%s\t%d\t%s", w, w, p.guid, p.n, p.first) end
	io.export("recipes_per_workshop.tsv", table.concat(out, "\n"))
	-- 3. menu trees
	local crafting = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting
	local col = crafting.recipes
	local t = { string.format("workshops %d trees %d maxGroup %s maxSet %s", #col.workshops, #col.trees, s(col.maxRecipeGroupCount), s(col.maxRecipeSetCount)) }
	for i = 1, #col.workshops do
		local tree = col.trees[i]
		local w = col.workshops[i].value
		t[#t + 1] = string.format("WORKSHOP %d %08x groups %d", w, w, #tree.groups)
		for gi, g in ipairs(tree.groups) do
			local head = s(g):sub(1, 0)
			local fields = {}
			for _, k in ipairs({ "groupId", "name", "icon", "title", "locaTag", "description" }) do
				local ok, v = pcall(function() return g[k] end)
				if ok and v ~= nil then fields[#fields + 1] = k .. "=" .. s(v):gsub("%s+", " ") end
			end
			t[#t + 1] = string.format("  GROUP %d %s sets %d", gi, table.concat(fields, " "), #g.sets)
			for si, st in ipairs(g.sets) do
				local f2 = {}
				for _, k in ipairs({ "recipeSetId", "name", "title", "locaTag" }) do
					local ok, v = pcall(function() return st[k] end)
					if ok and v ~= nil then f2[#f2 + 1] = k .. "=" .. s(v):gsub("%s+", " ") end
				end
				local first = st.entries[1] and (byid[st.entries[1].value] or "?gone") or ""
				t[#t + 1] = string.format("    SET %d %s entries %d first %s", si, table.concat(f2, " "), #st.entries, first)
			end
		end
	end
	io.export("menu_trees.txt", table.concat(t, "\n"))
	-- one whole tree (the smallest with recipes) and the crafting struct without the recipes, to see every field
	io.export("tree_fisher_whole.txt", "")
	for i = 1, #col.workshops do
		if col.workshops[i].value == 0xc4acc104 then io.export("tree_fisher_whole.txt", s(col.trees[i])) end
	end
	local txt = s(crafting)
	io.export("fbui_crafting_head.txt", txt:sub(1, 6000))
	io.export("fbui_crafting_len.txt", tostring(#txt))
end)
-- 4. NPC roster candidates
for _, ty in ipairs({ "keen::NpcCollection", "keen::NpcCollectionResource", "keen::NpcResource", "keen::NpcRegistryResource", "keen::NpcResourceCollection" }) do
	try("npc_" .. ty:gsub("%W", "_"), function()
		local list = game.assets.get_resources_by_type(ty)
		io.export("npc_count_" .. ty:gsub("%W", "_") .. ".txt", tostring(#list))
		for i, r in ipairs(list) do
			if i <= 3 then io.export("npc_" .. ty:gsub("%W", "_") .. "_" .. i .. ".txt", s(r.guid) .. "\n" .. s(r.data)) end
		end
	end)
end
-- 5. templates that carry Crafting
try("templates", function()
	local out = {}
	local whole = 0
	local list = game.assets.get_resources_by_type("keen::ecs::TemplateResource")
	for _, r in ipairs(list) do
		local d = r.data
		local comps, hit = {}, {}
		for i = 1, #d.components do
			local c = d.components[i]
			local ty = s(c.type)
			comps[#comps + 1] = ty
			if ty:find("Crafting") or ty:find("Npc") or ty:find("InteractionOffer") then hit[#hit + 1] = s(c):gsub("%s+", " ") end
		end
		local has = false
		for _, ty in ipairs(comps) do if ty == "keen::ecs::Crafting" or ty:find("Crafting") then has = true end end
		if has then
			out[#out + 1] = "TEMPLATE\t" .. s(r.guid) .. "\t" .. s(d.name) .. "\t" .. table.concat(comps, ",")
			for _, h in ipairs(hit) do out[#out + 1] = "\t" .. h end
			local nm = s(d.name)
			if nm == "NPC_Workshop_Blacksmith" or nm == "Craftingstation_Workbench" or nm == "NPC_Workshop_Fisher_Trader" or (whole < 1 and nm:find("NPC_Workshop")) then
				whole = whole + 1
				io.export("template_" .. nm .. ".txt", s(d))
			end
		end
	end
	out[#out + 1] = "templates total " .. #list
	io.export("templates_crafting.txt", table.concat(out, "\n"))
end)
print("workshop_probe done")

-- ---- second pass: component values, roster table, hash checks, texts ----
local text = {}
try("loca", function()
	local collection = game.assets.get_resources_by_type("keen::LocaTagCollectionResource")[1].data
	local content = game.assets.get_content(game.guid.from_content_hash(collection.keenglishData.hash))
	local data = content:read_data():read_resource("keen::LocaTagCollectionResourceData")
	for _, tag in ipairs(data.tags) do text[tag.id.value] = tag.text end
end)
local function tx(id) return id and id ~= 0 and (text[id] or ("?" .. id)) or "" end
local tpl_by_id, tpl_name = {}, {}
local WANT = { ["keen::ecs::Crafting"] = 1, ["keen::ecs::CraftingInteraction"] = 1, ["keen::ecs::ClientCraftingInteraction"] = 1,
	["keen::ecs::RequiredCraftingProp"] = 1, ["keen::ecs::NpcSetup"] = 1, ["keen::ecs::InteractionOfferRuntime"] = 1,
	["keen::ecs::ClientInteractionOffer"] = 1, ["keen::ecs::LocaTagComponent"] = 1, ["keen::ecs::CheckPlayerInRange"] = 1,
	["keen::ecs::NpcDialog"] = 1, ["keen::ecs::ActiveNpcTarget"] = 1 }
try("templates2", function()
	local out = {}
	for _, r in ipairs(game.assets.get_resources_by_type("keen::ecs::TemplateResource")) do
		local d = r.data
		local g = s(r.guid)
		tpl_by_id[game.guid.hash(g)] = s(d.name)
		tpl_name[g] = s(d.name)
		local has, rows = false, {}
		for i = 1, #d.components do
			local c = d.components[i]
			local ty = s(c.type)
			if ty == "keen::ecs::Crafting" then has = true end
			if WANT[ty] then
				rows[#rows + 1] = "\t" .. ty .. "\t" .. s(c.value):gsub("%s+", " ")
			elseif ty == "keen::ecs::ActiveNpcState" then
				rows[#rows + 1] = "\t" .. ty .. "\tnpcId=" .. s(c.value.npcId.value) .. " npcType=" .. s(c.value.npcType)
			end
		end
		if has then
			out[#out + 1] = "TEMPLATE\t" .. g .. "\t" .. s(d.name) .. "\tfamily=" .. s(d.family) .. "\tidOfGuid=" .. game.guid.hash(g)
			for _, row in ipairs(rows) do out[#out + 1] = row end
		end
	end
	io.export("crafting_templates.txt", table.concat(out, "\n"))
end)
try("roster", function()
	local npcs = game.assets.get_resources_by_type("keen::NpcCollection")[1].data.npcs
	local out = { "i\tdebugName\tid\ttemplateOfId\tname\tassistant\tworkshopId\thex\tworkshopLabel\tsummonItem\titemRef\tplacedEntity\tplacedTemplate\tunlock" }
	for i, n in ipairs(npcs) do
		local item = game.assets.get_resource(s(n.itemRef), "keen::ItemInfo")
		local placed = item and s(item.data.equipment.placedEntity) or ""
		local u = n.unlockRequirement
		out[#out + 1] = table.concat({ i, s(n.debugName), s(n.id.value), s(tpl_by_id[n.id.value]), tx(n.name.value), s(n.isCraftingAssistant),
			s(n.workshopId.value), string.format("%08x", n.workshopId.value), tx(n.workshopLabel.value), s(names[s(n.itemRef)]), s(n.itemRef),
			placed, s(tpl_name[placed]), s(u.knowledgeOrQueryId.value) .. "/" .. s(u.type) }, "\t")
	end
	io.export("roster.tsv", table.concat(out, "\n"))
	io.export("roster_blacksmith_whole.txt", "")
	for _, n in ipairs(npcs) do
		if n.workshopId.value == 1103055054 and not n.isCraftingAssistant then io.export("roster_blacksmith_whole.txt", s(n)) end
	end
end)
try("workshops2", function()
	local w = game.assets.get_resources_by_type("keen::WorkshopRegistryResource")[1].data.workshops
	local col = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting.recipes
	local intree = {}
	for i = 1, #col.workshops do intree[col.workshops[i].value] = #col.trees[i].groups end
	local out = { "i\tid\thex\thashOfGuidMatches\tisNpc\tignoreInJournalUi\tname\titem\trecipes\ttreeGroups\tguid" }
	local seen = {}
	for i = 1, #w do
		local x = w[i]
		local id = x.workshopId.value
		seen[id] = true
		out[#out + 1] = table.concat({ i, id, string.format("%08x", id), s(game.guid.hash(s(x.workshopGuid)) == id), s(x.isNpc), s(x.ignoreInJournalUi),
			tx(x.name.value), s(names[s(x.itemRef)]), s(per[id] and per[id].n or 0), s(intree[id]), s(x.workshopGuid) }, "\t")
	end
	for id, n in pairs(intree) do
		if not seen[id] then out[#out + 1] = "treeOnly\t" .. id .. "\t" .. string.format("%08x", id) .. "\t\t\t\t\t\t" .. s(per[id] and per[id].n or 0) .. "\t" .. n end
	end
	for id, p in pairs(per) do
		if not seen[id] and not intree[id] then out[#out + 1] = "recipesOnly\t" .. id .. "\t" .. p.n end
	end
	io.export("workshops.tsv", table.concat(out, "\n"))
end)
try("uiloca", function()
	local b = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data
	io.export("fbui_loca_crafting.txt", s(b.locatags.crafting):sub(1, 20000))
	local keys = {}
	for k in pairs(b.menu.crafting) do keys[#keys + 1] = s(k) end
	io.export("fbui_crafting_keys.txt", table.concat(keys, "\n"))
end)
try("recipe_whole", function()
	local reg = game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data
	for _, r in ipairs(reg.recipes) do
		if s(r.debugName) == "Weapon_ScrappySword_T1_Grassland" then io.export("recipe_scrappy_sword.txt", s(r)) end
	end
end)
try("defs", function()
	for _, ty in ipairs({ "keen::WorkshopDefinition", "keen::CraftingPropDefinition", "keen::CraftingWorkshopDirectory", "keen::RecipeList" }) do
		local ok, list = pcall(game.assets.get_resources_by_type, ty)
		io.export("count_" .. ty:gsub("%W", "_") .. ".txt", ok and tostring(#list) or ("error " .. s(list)))
	end
end)
print("workshop_probe pass 2 done")
