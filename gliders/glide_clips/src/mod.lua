-- Read-only: the player's clips while gliding (where hands and body are under a glider): the states of the player's
-- animation graphs whose name has "glid" in it, everything they refer to, and the clips found there.
if not loader.features.export then return end
local function s(v) local ok, text = pcall(tostring, v); return ok and text or "?" end
local GRAPH_TYPE = "keen::anim_graph::runtime_graph::AnimationGraphResource2_0"
local log, clips = {}, {}
for _, guid in ipairs({ "21319e83-5087-4fff-8795-22997843649e", "402df515-5965-4b01-a17b-17d482a91af4", "d86c7efa-d930-40d3-b1df-348406c20af4" }) do
	local ok, why = pcall(function()
		local g = game.assets.get_resource(guid, GRAPH_TYPE)
		local text, order, names, rows = {}, {}, {}, {}
		for i, v in ipairs(g.data.nodeDefinitions) do
			local t = s(v.value)
			local id = t:match('"id":{"value":(%d+)}')
			if id then text[id] = s(v.type) .. "\t" .. t; order[#order + 1] = id end
			local name = t:match('"debugName":"([^"]*)"')
			if name and name ~= "" then names[#names + 1] = name end
		end
		io.export("player/" .. guid:sub(1, 8) .. "_names.txt", table.concat(names, "\n"))
		local seen, todo = {}, {}
		for _, id in ipairs(order) do
			local name = text[id]:match('"debugName":"([^"]*)"') or ""
			if name:lower():find("glid", 1, true) then todo[#todo + 1] = { id, 0 } end
		end
		while #todo > 0 and #rows < 3000 do
			local id, depth = todo[#todo][1], todo[#todo][2]
			todo[#todo] = nil
			if text[id] and not seen[id] then
				seen[id] = true
				rows[#rows + 1] = depth .. "\t" .. text[id]
				for c in text[id]:gmatch('"%w*[Aa]nimation%w*":"(%x+%-%x+%-%x+%-%x+%-%x+)"') do clips[c] = true end
				if depth < 12 then
					for ref in text[id]:gmatch('{"value":(%d+)}') do
						if text[ref] and not seen[ref] and not text[ref]:find('"type":"StateMachineState"', 1, true) then todo[#todo + 1] = { ref, depth + 1 } end
					end
				end
			end
		end
		io.export("player/" .. guid:sub(1, 8) .. "_glide_nodes.tsv", table.concat(rows, "\n"))
		log[#log + 1] = guid .. "\t" .. #order .. " nodes\t" .. #rows .. " for gliding"
	end)
	if not ok then log[#log + 1] = guid .. "\tERROR " .. s(why) end
end
local n = 0
for guid in pairs(clips) do
	local r = game.assets.get_resource(guid, "keen::JointAnimation")
	if r then io.export("player/clips/" .. guid .. ".json", s(r.data)); n = n + 1 end
end
log[#log + 1] = n .. " clips"
io.export("player/log.tsv", table.concat(log, "\n"))
print("glide_clips: done")
