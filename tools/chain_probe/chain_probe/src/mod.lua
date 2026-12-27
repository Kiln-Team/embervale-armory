-- Read-only: every render model whose chain record holds a chain: its name, joint counts, skinning map, hierarchy
-- and the whole chain record as text.
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local rows, total, with = {}, 0, 0
for _, r in ipairs(game.assets.get_resources_by_type("keen::RenderModel")) do
	total = total + 1
	local ok, err = pcall(function()
		local d = r.data
		local c = d.chain
		if c ~= nil and (#c.chains2 > 0 or #c.chains > 0 or #c.joints > 0) then
			with = with + 1
			local h = game.assets.get_resource(s(d.hierarchy), "keen::ModelHierarchyResource")
			rows[#rows + 1] = table.concat({ s(r.guid), s(d.debugName), s(d.hierarchy), s(d.jointCount),
				s(d.hierarchyJointCount), h and s(h.data.jointCount) or "?", s(d.skinningMap), s(d.boundingBox),
				s(d.cloth ~= nil), s(c) }, "\t")
		end
	end)
	if not ok then rows[#rows + 1] = "ERR\t" .. s(r.guid) .. "\t" .. s(err) end
end
io.export("chains.tsv", table.concat(rows, "\n"))
io.export("count.txt", total .. " render models, " .. with .. " with a chain")
print("chain_probe done " .. total .. " " .. with)
