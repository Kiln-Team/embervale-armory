-- Read-only: rarity fields of every item, the loot resources, loot components of templates, a few whole recipes.
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local function fname(t) return (t:gsub("[^%w]", "_")) end
local counts = {}

-- A: every item
local rows = {}
for _, r in ipairs(game.assets.get_resources_by_type("keen::ItemInfo")) do
	local d = r.data
	local ok, line = pcall(function()
		return table.concat({ s(r.guid), s(d.debugName), s(d.itemId.value), s(d.category), s(d.rarity), s(d.generateRarity),
			s(d.disableRarityGeneration), s(d.itemLevelRange), s(d.flags), s(d.tags), s(d.randomLootStackRange),
			s(d.itemClassAlignment), s(d.weaponCategoryReference), s(d.equipment and d.equipment.slot), s(d.perkReferences),
			s(d.maxStackSize), s(d.gemSlotOverride) }, "\t")
	end)
	rows[#rows + 1] = ok and line or ("ERR\t" .. s(r.guid) .. "\t" .. s(line))
end
io.export("items_all.tsv", table.concat(rows, "\n"))
counts[#counts + 1] = "keen::ItemInfo\t" .. #rows

-- B: whole resources
local TYPES = { "keen::LootableItemsResource", "keen::DevLootableItemsResource", "keen::DefaultLootLabelCollectionResource",
	"keen::LootDistributionTreeResource", "keen::SceneRandomLootResource", "keen::BalancingTable",
	"keen::ecs::DefaultInventoryResource", "keen::fishing::TrashLootTableResource", "keen::LootTag", "keen::ItemTag",
	"keen::DefaultLootLabelCollection", "keen::ItemTagInfoList", "keen::LootTagIntermediateList", "keen::ItemDirectory",
	"keen::SceneWhiteboxLootInfos", "keen::LootEntityTransforms", "keen::LootTreeIntermediate", "keen::LootSettingsResource",
	"keen::ObjectLootSettings", "keen::WorkshopRegistryResource", "keen::QuestRewardResource", "keen::JournalItemSetRewardResource",
	"keen::ShufflebagCategoryWeightsDirectory", "keen::ItemLabelGroupResource", "keen::LootTagDirectory" }
for _, t in ipairs(TYPES) do
	local ok, list = pcall(game.assets.get_resources_by_type, t)
	local n = ok and #list or -1
	counts[#counts + 1] = t .. "\t" .. n
	if n > 0 then
		local parts = {}
		for i, r in ipairs(list) do
			if i <= 400 then parts[#parts + 1] = s(r.guid) .. "\n" .. s(r.data) end
		end
		io.export("res_" .. fname(t) .. ".txt", table.concat(parts, "\n"))
	end
end
local okr, reg = pcall(function() return game.assets.get_resources_by_type("keen::ItemRegistryResource")[1].data end)
if okr then io.export("item_registry_tags.txt", s(reg.itemTags)) end

-- C: loot components of templates
local WANT = { "RandomLoot", "DefaultInventory", "PickupItem", "AreaLoot", "PickupLootSlot", "LootRefill", "CreateItemLoot", "SceneLootNodeId" }
local trows, ntpl = {}, 0
for _, r in ipairs(game.assets.get_resources_by_type("keen::ecs::TemplateResource")) do
	ntpl = ntpl + 1
	pcall(function()
		local d = r.data
		for _, c in ipairs(d.components) do
			local ct = s(c.type)
			for _, w in ipairs(WANT) do
				if ct:find(w, 1, true) then
					trows[#trows + 1] = s(r.guid) .. "\t" .. s(d.name) .. "\t" .. ct .. "\t" .. s(c.value)
					break
				end
			end
		end
	end)
end
io.export("template_loot_components.tsv", table.concat(trows, "\n"))
counts[#counts + 1] = "keen::ecs::TemplateResource\t" .. ntpl

-- D: whole recipes of crafted epic / legendary / plain weapons
local recs = {}
local okq, rr = pcall(function() return game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data end)
if okq then
	for _, r in ipairs(rr.recipes) do
		local n = s(r.debugName)
		if n:find("chineseNewYear") or n:find("Leg_forge") or n:find("Lore_") or n == "Weapon_ScrappySword_T1_Grassland"
			or n:find("^Craft_Weapon_T2") then
			recs[#recs + 1] = n .. "\t" .. s(r)
		end
	end
	io.export("recipes_whole.tsv", table.concat(recs, "\n"))
end
io.export("counts.tsv", table.concat(counts, "\n"))
print("rare_probe done")
