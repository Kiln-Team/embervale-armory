-- ---- The mark that hides a cloak in flight ----
-- Goes into sets_v1_content.lua before content.finish(), on client and server alike. Nobody can get this item: the effects mod shows it in the
-- player's empty eyebrow place while they glide (GlideCloak.cs). It has no model, it only says: Ring0 is hidden. Without the mod it does nothing.
-- The GUIDs are FIXED FOREVER; the mod finds the item by the first one.
do
	local content = require("emf_content")
	local ok, why = pcall(content.add_item, {
		guid = "f8c9e136-5a32-44ef-9f12-f86bf0a729c3", name_guid = "a15a81bf-c12a-4b69-a430-5ba1a31844e8",
		debug_name = "Embervale_GlideMark", name = "Glide Mark", clone_of = "24b457b7-1552-45ed-a1e2-4ae2564ac92c",  -- a plain clasp, no model
		edit = function(it)
			it.equipment.slot, it.equipment.hideMask = "BodyPart_EyeBrow", { "Ring0" }
			it.generateRarity = false
		end,
	})
	if not ok then print("Embervale Armory: cloaks will show while gliding: " .. tostring(why)) end
end
