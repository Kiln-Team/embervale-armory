local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local function try(name, f) local ok, e = pcall(f); print("TRY " .. name .. ": " .. s(ok) .. " " .. s(e)) end
local helm = game.assets.get_resource("fa03c3db-0b4b-4395-9d54-7eeb5cdddf0e", "keen::ItemInfo").data
local chest = game.assets.get_resource("c893951e-6576-40f5-a190-5e170f54aca7", "keen::ItemInfo").data
print("chest before n=" .. s(#chest.impactValues.simple) .. " ui=" .. s(#chest.uiValues))
for i = 1, #chest.impactValues.simple do print("  c" .. i .. " " .. s(chest.impactValues.simple[i].type) .. " " .. s(chest.impactValues.simple[i].value)) end
try("assign whole simple", function() chest.impactValues.simple = helm.impactValues.simple end)
print("after n=" .. s(#chest.impactValues.simple))
try("assign impactValues", function() chest.impactValues = helm.impactValues end)
print("after n=" .. s(#chest.impactValues.simple))
try("set value", function() chest.impactValues.simple[5].value.value = 0.25 end)
try("set configId", function() chest.impactValues.simple[5].value.configId.value = 3480184389 end)
try("append copy", function() local a = chest.impactValues.simple; a[#a + 1] = helm.impactValues.simple[6] end)
try("table.insert", function() table.insert(chest.impactValues.simple, helm.impactValues.simple[6]) end)
try("new table list", function()
	local t = {}
	for i = 1, #helm.impactValues.simple do t[i] = helm.impactValues.simple[i] end
	t[#t + 1] = helm.impactValues.simple[5]
	chest.impactValues.simple = t
end)
try("ui", function() chest.uiValues = helm.uiValues end)
print("final n=" .. s(#chest.impactValues.simple) .. " ui=" .. s(#chest.uiValues))
for i = 1, #chest.impactValues.simple do print("  f" .. i .. " " .. s(chest.impactValues.simple[i].type) .. " " .. s(chest.impactValues.simple[i].value)) end
try("set value last", function() local a = chest.impactValues.simple; a[#a].value.value = 0.25; a[#a].value.configId.value = 3480184389 end)
local a = chest.impactValues.simple
print("last " .. s(a[#a].value) .. " | 5: " .. s(a[5].value))
