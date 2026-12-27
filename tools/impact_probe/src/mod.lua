-- Read-only: the impact configs (always-on values) of every item, perk, skill node and buff type.
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local function cfgs(iv)
	local t = {}
	local ok, e = pcall(function()
		for _, key in ipairs({ "simple", "scaled" }) do
			local a = iv[key]
			for i = 1, #a do t[#t + 1] = key .. "|" .. s(a[i].type) .. "|" .. s(a[i].value) end
		end
	end)
	if not ok then t[#t + 1] = "ERR " .. s(e) end
	return table.concat(t, "\t")
end
local rows = {}
for _, r in ipairs(game.assets.get_resources_by_type("keen::ItemInfo")) do
	local d = r.data
	rows[#rows + 1] = "ITEM\t" .. s(r.guid) .. "\t" .. s(d.debugName) .. "\t" .. s(d.equipment and d.equipment.impactEntity) .. "\t" .. cfgs(d.impactValues)
end
for _, r in ipairs(game.assets.get_resources_by_type("keen::Perk")) do
	local d = r.data
	rows[#rows + 1] = "PERK\t" .. s(r.guid) .. "\t" .. s(d.debugName) .. "\t" .. s(d.impact) .. "\t" .. cfgs(d.impactValues)
end
for _, r in ipairs(game.assets.get_resources_by_type("keen::SkillTreeResource")) do
	local n = r.data.nodes
	for i = 1, #n do
		local d = n[i]
		rows[#rows + 1] = "SKILL\t" .. s(d.id.value) .. "\t" .. s(d.name.value) .. "/" .. s(d.type) .. "/max" .. s(d.maxLevel) .. "/lvl" .. s(d.levelIndex) .. "\t" .. s(d.impactReference) .. "\t" .. s(d.uiValues) .. "\t" .. cfgs(d.configValues)
	end
end
for _, r in ipairs(game.assets.get_resources_by_type("keen::BuffTypeCollectionResource")) do
	local d = r.data
	local okk, e = pcall(function()
		local list = d.buffTypes or d.types or d.buffs
		for i = 1, #list do
			local b = list[i]
			rows[#rows + 1] = "BUFF\t" .. s(b.buffTypeId and b.buffTypeId.value) .. "\t" .. s(b.debugName) .. "\t" .. s(b.impact) .. "\t" .. cfgs(b.impactValues)
		end
	end)
	if not okk then rows[#rows + 1] = "BUFFERR " .. s(e) end
end
io.export("configs.tsv", table.concat(rows, "\n"))
print("impact_probe done")
