-- Read-only: which resource type holds an item's perks, and every perk's record.
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local GUID = "d7f8ed1f-4749-4a84-8921-bce598f3c63f"
local out = {}
for _, ty in ipairs({ "keen::PerkResource", "keen::Perk", "keen::PerkInfo", "keen::PerkDefinition", "keen::ItemPerk",
	"keen::PerkTemplate", "keen::PerkTemplateResource", "keen::PerkCollectionResource", "keen::PerkRegistryResource",
	"keen::ItemPerkResource", "keen::PerkData", "keen::PerkDefinitionResource", "keen::EquipmentPerk",
	"keen::ItemPerkInfo", "keen::PerkSetup", "keen::ecs::PerkTemplate", "keen::PerkReference", "keen::ItemPerkDefinition" }) do
	local ok, res = pcall(game.assets.get_resource, GUID, ty)
	local ok2, all = pcall(game.assets.get_resources_by_type, ty)
	out[#out + 1] = ty .. ": one=" .. s(ok and res ~= nil) .. " all=" .. s(ok2 and all and #all or 0)
	if ok2 and all and #all > 0 then
		local rows = {}
		for _, r in ipairs(all) do rows[#rows + 1] = s(r.guid) .. "\t" .. s(r.data) end
		io.export("perks_" .. ty:gsub("[^%w]", "_") .. ".txt", table.concat(rows, "\n"))
	end
end
io.export("perk_probe.txt", table.concat(out, "\n"))
print("perk_probe done")
