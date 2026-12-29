-- ---- the Flameguard Forge: the Armourer's own bench, made by her and placed in the base ----
-- A copy of the game's Workbench with the pack's model, a fire, solid parts of its own and her menu behind E.
-- Goes into sets_v1_content.lua after the block that sorts her menu and before content.finish() (merge.txt).
--
-- Safe for worlds: no recipe asks for the forge, so nothing is lost with it. A world opened without the pack drops the
-- placed forge and forges in bags, as it does with every added object; the world itself loads. The object comes first
-- and every extra stands in a pcall of its own: an error costs the extra (a look, the fire), never the placed forges.
--
-- The GUIDs are FIXED FOREVER (forge_guids.json).
do
	local content = require("emf_content")
	local F = { item = "1c58ef9f-3348-4156-b37e-bdb31309fc3a", template = "c7c8cf80-d2bf-467b-a30f-e6a379ee0c51",
		name = "6f16da4e-9f37-4100-af03-82dbdfb48749", description = "3c94cc9e-a5b4-448b-a7b9-aee06c3f3207",
		recipe = "c3d987d3-6422-4f3e-8bfa-69eeb6c80f45", model = "5b75b633-79f4-4976-a876-1ae6303df43f",
		heading = "734921d0-0b2e-4217-9693-05d8401733f3", heading_label = "0b5ac1ba-8352-4135-b31c-a441ccbd4bd9" }

	local OPENS_MENU = true  -- false: a decoration without a prompt, should her menu make trouble at an object

	local ARMOURY       = "47a383d8-7133-46de-a6b0-b8013e9848b0"  -- her workshop (G.armourer.workshop)
	local ARMOURER_HINT = "342ed63f-75c0-44c4-b238-3de7f8a9df1d"  -- the "Source: Armourer" line (G.hint.armourer)
	local SPRINGLANDS   = "e052ee1a-6795-4c3f-a609-db1200f59189"  -- the first group of her menu (menu_guids.json)
	local WORKBENCH     = "2f04a05f-697d-489b-a32f-76bb3439f5bc"
	local BLACKSMITH    = "Weapon_ScrappySword_T1_Grassland"      -- his recipe whose settings are copied
	local FIRE_FROM     = "21060742-5211-45dc-bac7-b1c6225b284b"  -- Prop_Aztec_Brazier_01_Ground_Small_On: a small fire, its light and sound
	local STONE_FEEL    = { material = "5e754f17-b0a4-4774-a282-dc14ace3d4a1", item = "8870fa83-04e6-4b5a-ac2a-ea13205ce469", id = 2061289211 }
	local CRAFT_VERB, CRAFT_SEQUENCE = 3769230109, 3832656061     -- "Craft", as at the Kitchen and the Carpenter's bench
	local INPUTS = {
		{ "8870fa83-04e6-4b5a-ac2a-ea13205ce469", 20 },  -- Stone
		{ "4fbf9866-7d39-4473-b3f1-b9d03a55ca83", 12 },  -- Metal Scraps
		{ "3f4093ae-75ed-4e5d-bd0b-784ba83b88f5", 8 },   -- Wood Logs
		{ "3e08747a-4074-42d2-ba1d-c8a418d46989", 10 },  -- Charcoal
	}

	-- its solid parts, metres from its middle on the ground, front = -z, the side the player sees when placing it: hearth,
	-- back wall, the hood's rim, its slope, the pipe, stump, anvil, bellows on their stand, the lever's post, the bucket
	local BOXES = {
		{ at = { -0.34, 0.40, 0.25 },  half = { 0.67, 0.40, 0.50 } },
		{ at = { -0.34, 1.03, 0.50 },  half = { 0.62, 0.23, 0.24 } },
		{ at = { -0.34, 1.32, 0.275 }, half = { 0.65, 0.07, 0.48 } },
		{ at = { -0.34, 1.63, 0.37 },  half = { 0.36, 0.24, 0.28 } },
		{ at = { -0.34, 2.06, 0.455 }, half = { 0.13, 0.21, 0.13 } },
		{ at = { 0.655, 0.25, -0.455 }, half = { 0.19, 0.25, 0.19 } },
		{ at = { 0.655, 0.65, -0.455 }, half = { 0.26, 0.15, 0.08 } },
		{ at = { 0.70, 0.42, 0.345 }, half = { 0.28, 0.42, 0.23 } },
		{ at = { 0.93, 0.72, 0.685 }, half = { 0.04, 0.72, 0.04 } },
		{ at = { 0.875, 0.14, -0.025 }, half = { 0.11, 0.14, 0.11 } },
	}
	local LOW, HIGH = { -1.02, 0.015, -0.69 }, { 1.02, 2.29, 0.77 }  -- the room it takes while it is placed
	local FIRE = { -0.34, 0.82, 0.185 }                              -- the middle of the coals

	local function try(what, step, ...)
		local ok, why = pcall(step, ...)
		if not ok then print("Embervale Armory: the forge's " .. what .. ": " .. tostring(why)) end
		return ok
	end
	local function vec(v, x, y, z) v.x, v.y, v.z = x, y, z end
	local function part(tpl, name)
		for _, c in ipairs(tpl.components) do if c.type == name then return c.value end end
		error("the Workbench has no " .. name .. " (the game changed?)", 0)
	end
	local function boxes_into(collider, list)
		local data = collider.dataArray
		if #data ~= 1 or tostring(data[1].type) ~= "keen::ecs::BoxColliderData" then error("the collider is not one box: kept", 0) end
		for _ = 2, #list do table.insert(data, data[1]) end
		for i, b in ipairs(list) do
			local v = data[i].value
			vec(v.offset, b.at[1], b.at[2], b.at[3])
			vec(v.shape.halfSize, b.half[1], b.half[2], b.half[3])
		end
		local shapes = collider.joltObjects[1].shapeIndexList
		for i = #shapes + 1, #list do table.insert(shapes, i - 1) end
	end

	local workshop, known = content.id(ARMOURY), false
	for _, w in ipairs(game.assets.get_resources_by_type("keen::WorkshopRegistryResource")[1].data.workshops) do
		if w.workshopId.value == workshop then known = true end
	end
	local opens = OPENS_MENU and known
	-- a dedicated server has no pictures and no models: there the names of the pack's are written all the same
	local has_model = #game.assets.get_resources_by_type("keen::RenderModel") == 0
		or game.assets.get_resource(F.model, "keen::RenderModel") ~= nil
	if not has_model then print("Embervale Armory: the forge's model was not made: it looks like the Workbench") end

	local function shape(tpl)
		if has_model then try("model", function() part(tpl, "keen::ecs::ModelResource").model = F.model end) end
		if opens then
			try("menu", function()
				for _, name in ipairs({ "keen::ecs::Crafting", "keen::ecs::CraftingInteraction" }) do
					local c = part(tpl, name)
					c.workshop = ARMOURY
					c.workshopId.value = workshop
				end
			end)
			try("prompt", function()
				local offer = part(tpl, "keen::ecs::InteractionOfferRuntime")
				offer.defaultVerbId.value, offer.defaultSequence.value = CRAFT_VERB, CRAFT_SEQUENCE
			end)
			try("place to stand", function()  -- townsfolk, as she is, walk up to its front instead of carpenters
				local t = part(tpl, "keen::ecs::ActiveNpcTarget")
				vec(t.targetOffset.localOffset, -0.34, 0, -1.0)
				local spots = { { -0.34, -1.05 }, { -0.75, -1.0 }, { 0.1, -1.15 }, { 0.655, -1.2 }, { -1.7, -0.1 }, { 1.65, -0.3 } }
				for i = 1, #t.interactionOffsets do
					local o, s = t.interactionOffsets[i], spots[i] or spots[1]
					o.positionOffset.x, o.positionOffset.z = s[1], s[2]
				end
				t.npcType = "TownFolk"
				local q = t.targetOffset.orientationOffset  -- half a turn: the Workbench has its place at +z and no turn
				q.x, q.y, q.z, q.w = 0, 1, 0, 0
			end)
		end
		if has_model then
			try("solid parts", function() boxes_into(part(tpl, "keen::ecs::ColliderResourceComponent").colliders[1], BOXES) end)
			try("stone sound", function()
				local m = part(tpl, "keen::ecs::CollisionFeedbackMaterialComponent")
				m.material, m.itemRef, m.itemId.value, m.materialId.value = STONE_FEEL.material, STONE_FEEL.item, content.id(STONE_FEEL.item), STONE_FEEL.id
				m.propDamageSusceptibility = "Stone"
			end)
			try("prompt's place", function() vec(part(tpl, "keen::ecs::UiOffsets").interactionPromptOffset.localOffset, -0.34, 1.0, -0.3) end)
			try("fire", function()
				local from = game.assets.get_resource(FIRE_FROM, "keen::ecs::TemplateResource")
				if not from then error("no brazier to take it from (the game changed?)", 0) end
				local want = { ["keen::ecs::VfxComponent"] = "attachmentOffset", ["keen::ecs::VfxComponentResource"] = "",
					["keen::ecs::AudioComponent"] = "offset", ["keen::ecs::AudioResourceComponent"] = "" }
				local found = {}
				for _, c in ipairs(from.data.components) do if want[c.type] then found[#found + 1] = c end end
				for _, c in ipairs(found) do
					table.insert(tpl.components, c)
					local at = want[c.type]
					if at ~= "" then vec(tpl.components[#tpl.components].value[at].localOffset, FIRE[1], FIRE[2], FIRE[3]) end
				end
				if #found < 4 then print("Embervale Armory: the forge's fire has " .. #found .. " of 4 parts" .. (loader.is_server and " on the server" or "")) end
			end)
		end
	end

	local strip = { "keen::ecs::RequiredCraftingProp" }  -- it does not count as a Workbench
	if not opens then strip = { content.STATION_PARTS, content.PROMPT_PARTS } end
	local made = try("object", content.add_placeable, {
		guid = F.item, template_guid = F.template, clone_of = WORKBENCH, debug_name = "Prop_Flameguard_Forge",
		name_guid = F.name, name = "Flameguard Forge", description_guid = F.description,
		description = opens and "A hearth of the first keepers, with bellows, an anvil and coals that do not go out. Everything the Armourer makes can be crafted at it. Improvements remain the Blacksmith's work."
			or "A hearth of the first keepers, with bellows, an anvil and coals that do not go out. Place it where your Armourer works.",
		hint_guid = ARMOURER_HINT, hint = "Armourer",
		strip = strip, edit_template = shape,
		edit = function(item)
			if not has_model then return end
			try("outline", function() item.equipment.cursorModel, item.iconModel = F.model, F.model end)
			try("room", function()
				vec(item.equipment.placementAABBmin, LOW[1], LOW[2], LOW[3])
				vec(item.equipment.placementAABBmax, HIGH[1], HIGH[2], HIGH[3])
				boxes_into(item.equipment.placementColliders[1], { { at = { 0, (LOW[2] + HIGH[2]) / 2, (LOW[3] + HIGH[3]) / 2 },
					half = { HIGH[1] - 0.02, (HIGH[2] - LOW[2]) / 2 - 0.02, (HIGH[3] - LOW[3]) / 2 - 0.02 } } })
			end)
		end,
	})
	if made and not loader.is_server then try("picture", function() content.set_icon(F.item, require("icon_forge")) end) end

	-- her recipe: under a heading of its own, first in her Springlands list; in the Blacksmith's list when she has no menu
	if made then try("recipe", function()
		local def = { guid = F.recipe, debug_name = "Craft_Prop_Flameguard_Forge", output = { F.item, 1 }, inputs = INPUTS,
			like = BLACKSMITH, unlock = "always" }
		if known then
			local group
			if not loader.is_server then
				local col = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting.recipes
				for i, w in ipairs(col.workshops) do
					if w.value == workshop then
						for _, g in ipairs(col.trees[i].groups) do if g.groupId == SPRINGLANDS then group = g end end
						group = group or col.trees[i].groups[1]
					end
				end
				if group then
					local at = math.min(2, #group.sets + 1)  -- set 1 has no heading and stays empty
					table.insert(group.sets, at, group.sets[1])
					local set = group.sets[at]
					while #set.entries > 0 do table.remove(set.entries) end
					set.recipeSetId, set.label = F.heading, F.heading_label
					content.add_text(content.id(F.heading_label), "Her Forge")
					def.workshop, def.menu = ARMOURY, { group = group.groupId, set = at }
				end
			else
				def.workshop, def.menu = ARMOURY, { group = SPRINGLANDS }
			end
		end
		content.add_recipe(def)
	end) end
end

