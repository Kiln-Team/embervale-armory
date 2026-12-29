-- the sets whose chest has a second model for the female body, in one place for all their pack_test.lua. return function(items, key): every item of the script with rows must be the chest of a set in this list, or a copy of it,
-- with exactly its eight mixtures of the flags, all of them with that set's own second model; nothing else has rows, no model serves two sets, and the set asked for (key) is among them. A new set with a second chest is entered here
local SETS = { "duskswallow", "unlithour", "ivoryrook" }
return function(items, key, dir)
	local by, model, want = {}, {}, {}
	for _, s in ipairs(SETS) do
		local h = io.open(dir .. s .. "/guids.json"); local g = h:read("a"); h:close(); h = io.open(dir .. s .. "/pack_guids.json"); local p = h:read("a"); h:close()
		local item, m = g:match('"chest": {%s*"item": "([%x%-]+)"'), p:match('"chest_female": {%s*"model": "([%x%-]+)"'); assert(item and m, s); assert(not by[item] and not model[m], s .. " shares a GUID"); by[item] = { s, m }; model[m] = true
	end
	for _, a in ipairs { "", " Tight" } do for _, b in ipairs { "", " ArmsTight01" } do for _, c in ipairs { "", " Shield" } do want["Female" .. a .. b .. c] = true end end end
	local found, n, other = {}, 0, ""      -- OTHER_TEST=<a file with GUIDs>: items with rows that a pack_test.lua of their own looks after
	if os.getenv("OTHER_TEST") then local h = assert(io.open(os.getenv("OTHER_TEST"))); other = h:read("a"); h:close() end
	for g, x in pairs(items) do
		local rows = rawget(x.it.equipment, "visualModels")
		if rows and not other:find(g, 1, true) then
			local s = assert(by[g], tostring(x.d.name) .. " has rows and is no chest of second_chests.lua"); assert(#rows == 8, s[1] .. ": not eight rows"); local seen = {}
			for _, r in ipairs(rows) do local k = table.concat(r.mask, " "); assert(want[k] and not seen[k], s[1] .. ": the mask " .. k); seen[k] = true; assert(r.model == s[2], s[1] .. ": another set's second model") end
			found[s[1]] = true; n = n + 1
		end
	end
	assert(found[key], key .. ": its chest has no rows"); return n
end
