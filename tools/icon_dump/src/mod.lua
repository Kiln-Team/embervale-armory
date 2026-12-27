-- Read-only: the icon texture records of a few items, with every content blob a record names by hash.
if not loader.features.export then return end
local ITEMS = {
	sword_craft = "60678d98-c0a0-4c4c-8ece-606024c6cf62", greatsword = "73f2d21c-fe76-41e4-b7d0-d4d3a7790fc7",
	shield = "ddd45a6e-a3ea-4a66-8f7b-f2a9af2d13a4", wood_logs = "3f4093ae-75ed-4e5d-bd0b-784ba83b88f5",
}
local function walk(v, path, out, depth)
	if depth > 6 then return end
	local t = type(v)
	if t == "table" or t == "userdata" then
		local ok = pcall(function()
			for k, x in pairs(v) do walk(x, path .. "." .. tostring(k), out, depth + 1) end
		end)
		if not ok then out[#out + 1] = path .. " = " .. tostring(v) end
	else
		out[#out + 1] = path .. " = " .. tostring(v)
	end
end
for name, guid in pairs(ITEMS) do
	local res = game.assets.get_resource(guid, "keen::UiTextureResource")
	if res then
		local text = tostring(res.data)
		io.export("icons/" .. name .. ".txt", text)
		local n = 0
		local function try(h)
			local ok, content = pcall(game.assets.get_content, h)
			if ok and content then
				n = n + 1
				io.export(string.format("icons/%s.blob%d.bin", name, n), content:read_data())
			end
		end
		local ok, err = pcall(function() try(res.data.data.hash) end)
		if not ok then print("icon_dump: " .. name .. " data.hash: " .. tostring(err)) end
		print("icon_dump: " .. name .. " blobs " .. n)
	else
		print("icon_dump: no icon for " .. name)
	end
end
