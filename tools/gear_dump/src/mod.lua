-- Read-only: every weapon, armour, shield and vanity item's record, and for the items named in SAMPLES every template
-- and render model the record (or one of those templates) names, with the model's render data, skeleton and materials.
if not loader.features.export then
	return
end
local SAMPLES = {
	Weapon_T7_1H_MaceEpic_01 = true, Weapon_T7_1H_MaceEpic_02 = true, Weapon_T7_1H_Mace_01 = true,
	Weapon_T7_1H_Mace_02 = true, Weapon_T7_2H_DaggersEpic_DPS = true, Weapon_T7_2H_DaggersEpic_Poison_Parry = true,
	Weapon_T7_2H_Daggers_DPS = true, Weapon_T7_2H_Daggers_Poison_Parry = true, Shield_TX_Skull_HollowHall = true,
}
local PREFIX = { "Weapon_", "Armor_", "Shield_", "Vanity_" }
local function s(v)
	local ok, text = pcall(tostring, v)
	return ok and text or "?"
end
local GUID = "%x%x%x%x%x%x%x%x%-%x%x%x%x%-%x%x%x%x%-%x%x%x%x%-%x%x%x%x%x%x%x%x%x%x%x%x"
local log, seen = {}, {}

local function dump_model(guid, why)
	local res = game.assets.get_resource(guid, "keen::RenderModel")
	if not res then return false end
	local name = s(res.data.debugName)
	log[#log + 1] = string.format("model,%s,%s,%s", why, guid, name)
	if seen["m" .. guid] then return true end
	seen["m" .. guid] = true
	io.export("models/" .. name .. ".json", s(res.data))
	local content = game.assets.get_content(res.data.renderData.hash)
	if content then io.export("models/" .. name .. ".render.bin", content:read_data()) end
	local h = game.assets.get_resource(s(res.data.hierarchy), "keen::ModelHierarchyResource")
	if h then io.export("models/" .. name .. ".hierarchy.json", s(h.data)) end
	for i, m in ipairs(res.data.materials) do
		local mat = game.assets.get_resource(s(m.material), "keen::RenderMaterialResource")
		if mat then io.export(string.format("models/%s.material%d.json", name, i), s(mat.data)) end
	end
	return true
end

local function follow(text, why, depth)
	for guid in text:gmatch(GUID) do
		if not dump_model(guid, why) and depth > 0 then
			local tpl = game.assets.get_resource(guid, "keen::ecs::TemplateResource")
			if tpl then
				local name = s(tpl.data.name)
				log[#log + 1] = string.format("template,%s,%s,%s", why, guid, name)
				if not seen["t" .. guid] then
					seen["t" .. guid] = true
					local parts = { "# " .. name .. " " .. guid }
					for _, comp in ipairs(tpl.data.components) do
						parts[#parts + 1] = "## " .. s(comp.type)
						parts[#parts + 1] = s(comp.value)
					end
					local body = table.concat(parts, "\n")
					io.export("templates/" .. name .. "_" .. guid:sub(1, 8) .. ".txt", body)
					follow(body, why .. ">" .. name, depth - 1)
				end
			end
		end
	end
end

local count = 0
for _, res in ipairs(game.assets.get_resources_by_type("keen::ItemInfo")) do
	local name = s(res.data.debugName)
	local want = false
	for _, p in ipairs(PREFIX) do
		if name:sub(1, #p) == p then want = true end
	end
	if want then
		local body = s(res.data)
		io.export("items/" .. name .. ".txt", s(res.guid) .. "\n" .. body)
		count = count + 1
		if SAMPLES[name] then follow(body, name, 2) end
	end
end
log[#log + 1] = "items," .. count
io.export("log.csv", table.concat(log, "\n"))
print("gear_dump: done, " .. count .. " items")
