-- Read-only: how the game dresses its craftspeople: every character preset, every roster entry, and the templates of some of them.
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
for _, kind in ipairs({ "keen::CharacterPreset", "keen::CharacterPresetResource", "keen::CharacterPresetCollection", "keen::CharacterPresetRegistry", "keen::CharacterPresetRegistryResource", "keen::ecs::CharacterPresetResource", "keen::CharacterCustomizationResource", "keen::CharacterPresetsResource" }) do
	local ok, list = pcall(game.assets.get_resources_by_type, kind)
	if ok and list then for i, r in ipairs(list) do if i <= 200 then io.export("presets/" .. kind:gsub(":", "_") .. "_" .. s(r.guid) .. ".txt", s(r.data)) end end; print("PRESETS " .. kind .. " " .. #list) end
end
local npcs = game.assets.get_resources_by_type("keen::NpcCollection")[1].data.npcs
local want = {}
for i = 1, #npcs do local n = npcs[i]; io.export("roster/" .. s(n.debugName) .. ".txt", s(n)); want[s(n.debugName)] = true end
for _, r in ipairs(game.assets.get_resources_by_type("keen::ecs::TemplateResource")) do
	local n = s(r.data.name)
	if want[n] then
		local p = { "# " .. n .. " " .. s(r.guid) }
		for _, c in ipairs(r.data.components) do p[#p + 1] = "## " .. s(c.type); p[#p + 1] = s(c.value) end
		io.export("templates/" .. n .. ".txt", table.concat(p, "\n"))
	end
end
print("preset_probe done")
