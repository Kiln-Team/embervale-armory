-- Read-only second pass: ids of the default label collections the templates name, the enemy debug menu's label names,
-- the English words of item tags, and whether a Lua script may add an entry to the lootable items list (in memory only:
-- this run does not patch).
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local out = {}
-- 1: default label collection guid -> id
local seen = {}
for _, r in ipairs(game.assets.get_resources_by_type("keen::ecs::TemplateResource")) do
	pcall(function()
		for _, c in ipairs(r.data.components) do
			if s(c.type) == "keen::ecs::RandomLoot" then
				local g = s(c.value.defaultLabels)
				if not seen[g] then seen[g] = true; out[#out + 1] = "LABELS\t" .. g .. "\t" .. s(game.guid.hash(g)) end
			end
		end
	end)
end
-- 2: debug menu names
for _, t in ipairs({ "keen::debug::EnemyDebugMenu", "keen::debug::EnemyDebugMenuResource", "keen::debug::DebugMenuResource" }) do
	local ok, list = pcall(game.assets.get_resources_by_type, t)
	out[#out + 1] = "COUNT\t" .. t .. "\t" .. (ok and #list or -1)
	if ok and #list > 0 then
		pcall(function()
			for _, e in ipairs(list[1].data.lootLabels) do
				out[#out + 1] = "DEBUGLABEL\t" .. s(e.displayName) .. "\t" .. s(e.labelCollection) .. "\t" .. s(game.guid.hash(s(e.labelCollection)))
			end
		end)
	end
end
-- 3: item tag words
pcall(function()
	local collection = game.assets.get_resources_by_type("keen::LocaTagCollectionResource")[1].data
	local content = game.assets.get_content(game.guid.from_content_hash(collection.keenglishData.hash))
	local data = content:read_data():read_resource("keen::LocaTagCollectionResourceData")
	local words = {}
	for _, tag in ipairs(data.tags) do words[tag.id.value] = tag.text end
	local reg = game.assets.get_resources_by_type("keen::ItemRegistryResource")[1].data
	for _, t in ipairs(reg.itemTags) do
		out[#out + 1] = "ITEMTAG\t" .. s(t.tagGuid) .. "\t" .. s(t.labelId.value) .. "\t" .. s(words[t.labelId.value])
	end
	-- names of the lore / chinese new year craft items, to look them up on the wiki
	for _, r in ipairs(game.assets.get_resources_by_type("keen::ItemInfo")) do
		local n = s(r.data.debugName)
		if n:find("Lore_GreatAxeLeg") or n:find("chineseNewYear") or n:find("Vorgoth") or n:find("T1_1H_Sword_Craft") or n:find("Ministory_09") then
			out[#out + 1] = "ITEMNAME\t" .. n .. "\t" .. s(words[game.guid.hash(s(r.data.name))])
		end
	end
end)
-- 4: may a script add a lootable item entry? (memory only)
local ok4, err4 = pcall(function()
	local res = game.assets.get_resources_by_type("keen::LootableItemsResource")[1]
	local items = res.data.items
	local before = #items
	local src
	for i = 1, before do if items[i].itemId.value == 4139475742 then src = items[i] break end end  -- Weapon_T3_1H_Sword_01
	out[#out + 1] = "APPEND\tsource found\t" .. s(src ~= nil)
	table.insert(items, src)
	local last = res.data.items[#res.data.items]
	last.itemId.value = 123456789
	out[#out + 1] = "APPEND\tbefore " .. before .. " after " .. #res.data.items .. " last id " .. s(res.data.items[#res.data.items].itemId.value)
		.. " source id still " .. s(src.itemId.value) .. " last labels " .. #last.labelGroups.childGroups
	local r2 = game.assets.get_resources_by_type("keen::LootableItemsResource")[1]
	out[#out + 1] = "APPEND\tread again: " .. #r2.data.items
	r2.data.globalRarityDropRates[5] = 6
	out[#out + 1] = "APPEND\trate write ok: " .. s(r2.data.globalRarityDropRates[5])
end)
out[#out + 1] = "APPEND\tpcall " .. s(ok4) .. " " .. s(err4)
io.export("probe2.tsv", table.concat(out, "\n"))
print("rare_probe2 done")
