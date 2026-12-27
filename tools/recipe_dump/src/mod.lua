-- Read-only: every recipe as a CSV row (name, workshop, output, inputs), with item names from the item registry.
if not loader.features.export then
	return
end
local function s(v)
	local ok, text = pcall(tostring, v)
	return ok and text or "?"
end
local names = {}
for _, res in ipairs(game.assets.get_resources_by_type("keen::ItemInfo")) do
	names[s(res.guid)] = s(res.data.debugName)
end
local rows = { "recipe,workshop,output,count,inputs" }
local reg = game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data
for _, r in ipairs(reg.recipes) do
	local ins = {}
	for _, i in ipairs(r.input) do
		local ref = s(i.itemStack.itemRef)
		local cat = s(i.inputItemCategory.categoryRef)
		ins[#ins + 1] = (names[ref] or ("category:" .. cat)) .. " x"
			.. s(names[ref] and i.itemStack.count or i.inputItemCategory.count)
	end
	local out = r.output[1]
	rows[#rows + 1] = string.format("%s,%s,%s,%s,%s", s(r.debugName), s(r.workshopId and r.workshopId.value or 0),
		out and (names[s(out.itemRef)] or s(out.itemRef)) or "", out and s(out.count) or "", table.concat(ins, " | "))
end
-- whole records of a few recipes (recipe_records/<name>.txt), to read every field a recipe carries
local WHOLE = { Weapon_ScrappySword_T1_Grassland = true, Consumable_Tool_Campfire_PK = true }
local n_whole = 0
for _, r in ipairs(reg.recipes) do
	local name = s(r.debugName)
	if WHOLE[name] or (n_whole < 6 and name:find("Armor")) then
		io.export("recipe_records/" .. name .. ".txt", s(r))
		n_whole = n_whole + 1
	end
end
io.export("recipes.csv", table.concat(rows, "\n"))
print("recipe_dump: " .. (#rows - 1) .. " recipes")
