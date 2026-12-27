-- Export run only (nothing is patched): a copy of the chain dagger's model gets the values make_mod's chain_scale
-- gives for 20 cm links, with the same statements as make_mod's mod.lua; the record before and after is written out.
if not loader.features.export then return end
local function fill(list, items)
	while #list > 0 do table.remove(list) end
	for _, item in ipairs(items) do table.insert(list, item) end
end
local c = { chain_scale = {factor = 1.628001628001628, chains = {
    {index = 1, extent_rest = 400, extent_max = 800, joints = {
      {index = 2, skin_add = {-0.07715000989697161, 2.512006106295639e-08, 2.5120059389623914e-08}},
      {index = 3, skin_add = {-0.15430001043598976, 5.024012603035524e-08, 5.024012212591279e-08}}
    }, rest = {786432, 525312}}
  }} }
local src = game.assets.get_resource("c53c8513-9769-42ed-97e5-efd8c567a941", "keen::RenderModel")
io.export("before.txt", tostring(src.data.chain))
local ok, err = pcall(function()
	local m = game.assets.create_resource(src.data, "keen::RenderModel", "0c0ffee0-0000-4000-8000-00000000c4a1", 0).data
	local f = c.chain_scale.factor
	for _, ch in ipairs(c.chain_scale.chains) do
		local cfg = m.chain.chains2[ch.index].config
		cfg.extentRestPosition = ch.extent_rest
		cfg.extentMaxAllowedDist = ch.extent_max
		if ch.rest then fill(cfg.restPosition, ch.rest) end
		for _, j in ipairs(ch.joints) do
			local p = m.chain.modelMatrices[j.index].pos
			p.x = p.x * f; p.y = p.y * f; p.z = p.z * f
			local s = m.chain.skinToJointMatrix[j.index].pos
			s.x = s.x + j.skin_add[1]; s.y = s.y + j.skin_add[2]; s.z = s.z + j.skin_add[3]
		end
	end
	io.export("after.txt", tostring(m.chain))
	local again = game.assets.get_resource("0c0ffee0-0000-4000-8000-00000000c4a1", "keen::RenderModel")
	io.export("after_read_back.txt", again and tostring(again.data.chain) or "not found")
end)
io.export("result.txt", ok and "ok" or ("error: " .. tostring(err)))
print("chain_write " .. tostring(ok) .. " " .. tostring(err))
