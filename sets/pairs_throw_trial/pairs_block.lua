-- ---- PAIRS AND THROW TRIAL (the one addition to the Embervale script; pairs_block.lua through gen_pack.py) ----
do
	local P = @GUIDS@
	local TEMPLATE, EFFECT = "keen::ecs::TemplateResource", "keen::VfxResource"
	local function copy(src, guid, name)
		local t = game.assets.create_resource(resource(src, TEMPLATE, name).data, TEMPLATE, guid, 0).data
		t.name = name
		return t
	end
	local function part(t, kind)
		for _, c in ipairs(t.components) do if c.type == "keen::ecs::" .. kind then return c.value end end
		error("pairs trial: " .. t.name .. " has no " .. kind .. " (the game changed?)")
	end
	local function need_model(guid, what) assert(not has_render or game.assets.get_resource(guid, "keen::RenderModel"), "pairs trial: the model of " .. what .. " was not made") end

	-- two weapons, one per hand, with the dagger pair's moves: a look per hand and a parent look that names both
	for _, t in ipairs({
		{ g = P.pair_axe, icon = "pair_axe", debug = "Weapon_Pair_HowlerAxes", name = "Howler Axes (trial)",
		  text = "Test piece: two wolf-headed hand axes, one in each hand, swung as a pair of daggers.",
		  perks = { PERK.cut, PERK.crit_damage, PERK.vs_scavengers, PERK.merciless, PERK.slasher },
		  inputs = { { MAT.sheets, 4 }, { MAT.logs, 2 }, { MAT.fur, 2 }, { MAT.string, 2 }, { MAT.charcoal, 4 } } },
		{ g = P.pair_sickle, icon = "pair_sickle", debug = "Weapon_Pair_ThornmotherClaws", name = "Thornmother Claws (trial)",
		  text = "Test piece: two thorned sickles, one in each hand, swung as a pair of daggers.",
		  perks = { PERK.cut, PERK.poisons, PERK.vs_wildlife, PERK.backstab, PERK.sneak },
		  inputs = { { MAT.scraps, 6 }, { MAT.twigs, 6 }, { MAT.string, 2 }, { MAT.bones, 2 }, { MAT.gland, 2 } } },
	}) do
		local g = t.g
		need_model(g.model_r, t.debug); need_model(g.model_l, t.debug)
		part(copy("217fd1c7-0a27-4811-b179-febce4e6bebd", g.visual_l, "Visuals_" .. t.debug .. "_L"), "ModelResource").model = g.model_l
		part(copy("8c09a8aa-8f10-42fc-b5b6-72dee3d1c690", g.visual_r, "Visuals_" .. t.debug .. "_R"), "ModelResource").model = g.model_r
		local hands = part(copy("8fb982c1-d3af-4abb-9884-29f62ca313c3", g.visual, "Visuals_" .. t.debug), "SubEntities").subEntities
		assert(#hands == 2, "pairs trial: the dagger pair no longer has two parts (the game changed?)")
		local seen = {}
		for i = 1, 2 do
			local slot = tostring(hands[i].slot)
			assert(slot == "HandL" or slot == "HandR", "pairs trial: a dagger sits at " .. slot .. " (the game changed?)")
			seen[slot] = true
			hands[i].templateRef = slot == "HandL" and g.visual_l or g.visual_r
		end
		assert(seen.HandL and seen.HandR, "pairs trial: both daggers sit in one hand (the game changed?)")
		content.add_item{ guid = g.item, name_guid = g.name, debug_name = t.debug, name = t.name, description_guid = g.desc, description = t.text,
			clone_of = "a133d701-838b-4bdc-a6ff-4ec8e9269b6b", level = LEVEL, hint_guid = G.hint.armourer, hint = "Armourer",
			edit = function(it)
				it.equipment.visualEntity = g.visual
				it.iconModel = g.model_r
				if it.collectionInfo.isOverrideModelSet then it.collectionInfo.overrideModel = g.model_r end
				it.damageSetup.distribution.physicalPierceDamage = 0
				it.damageSetup.distribution.physicalCutDamage = 1
				it.generateRarity = false
				it.rarity = "Uncommon"
				content.set_perks(it, t.perks)
			end }
		content.set_icon(g.item, require("icon_" .. t.icon))
		recipe{ guid = g.recipe, debug_name = "Craft_" .. t.debug, output = { g.item, 1 }, inputs = t.inputs }
	end

	-- thrown items: copies of the game's snowball (its throw needs no hand effect); what flies is placedEntity
	local function config(t, id)
		local list = part(t, "ImpactConfiguration").configValues.simple
		for i = 1, #list do if tostring(list[i].value.configGuid) == id then return list[i].value end end
		error("pairs trial: " .. t.name .. " has no value " .. id .. " (the game changed?)")
	end
	local function from_hand(t)
		local lerp = part(t, "LerpRenderTransform")
		lerp.entityReferenceType, lerp.attachmentSlot, lerp.lerpDuration.value = "Parent", "HandR", 200000000
	end
	local function add_throwable(g, icon, debug, name, text, flies, velocity, count, inputs, edit)
		content.add_item{ guid = g.item, name_guid = g.name, debug_name = debug, name = name, description_guid = g.desc, description = text,
			clone_of = "b64ea3e7-2123-4221-b63d-c56538d18905", level = LEVEL, hint_guid = G.hint.armourer, hint = "Armourer",
			edit = function(it)
				it.equipment.placedEntity = flies
				local v = it.equipment.placedEntityLocalSpawnVelocity
				v.x, v.y, v.z = velocity[1], velocity[2], velocity[3]
				it.maxStackSize = 50
				edit(it)
			end }
		content.set_icon(g.item, require("icon_" .. icon))
		recipe{ guid = g.recipe, debug_name = "Craft_" .. debug, output = { g.item, count }, inputs = inputs }
	end
	local function cut(it)
		local d = it.damageSetup
		d.isSet, d.speedMod, d.dmgMod, d.distribution.physicalCutDamage, d.distribution.woodDamage = true, 1, 1.2, 1, 3
	end

	-- the hatchet: the scrap arrow's flight and damage-on-hit. Its model is drawn by a copy of the lizard folk's chakram
	-- effect, whose shader turns it about the upright axis (spin += 5 turns a second); two numbers are changed there:
	-- the size (1.5 -> 1) and the model's lie (-90 about x -> 90 about z: the hatchet flat, its edge leading the turn)
	local H = P.hatchet
	need_model(H.model, "the hatchet")
	local ARROW = "ca6956d0-9b3a-4a10-9766-8d2c6011830d"
	if not loader.is_server and has_render then
		local fx = game.assets.create_resource(resource("84fda1a1-d896-4b1d-9cd6-055a88fb14d2", EFFECT, "the chakram's effect").data, EFFECT, H.vfx, 0).data
		assert(#fx.models == 1 and fx.models[1].patchPoint.resourceDataRange.start == 40, "pairs trial: the chakram's effect changed (its model)")
		fx.models[1].model = H.model
		local bytes = fx.gpuResourceData
		local function patch(at, old, new)
			for i = 1, 4 do
				assert(bytes[at + i] == old[i], "pairs trial: the chakram's effect changed (byte " .. at + i - 1 .. ")")
				bytes[at + i] = new[i]
			end
		end
		local ZERO, ONE, SPIN = { 0, 0, 0, 0 }, { 0, 0, 0x80, 0x3f }, { 0, 0, 0xa0, 0x40 }
		patch(92, SPIN, SPIN)                                  -- 5 turns a second (a float; kept, only checked)
		patch(60, { 0, 0, 0xc0, 0x3f }, ONE)                   -- size
		patch(76, { 0, 0, 0xb4, 0xc2 }, ZERO)                  -- turned -90 about x: no
		patch(84, ZERO, { 0, 0, 0xb4, 0x42 })                  -- 90 about z
		fx.defaultParameterData.data[1] = 0xFFA0FFC0           -- the trail's colour: orange -> pale green
	end
	local spin = copy(ARROW, H.projectile, "Projectile_Trial_AntlerHatchet")
	part(spin, "ModelResource").model = "00000000-0000-0000-0000-000000000000"
	part(spin, "VfxComponentResource").vfx = H.vfx
	part(spin, "VfxComponent").attachmentOffset.localOffset.z = 0
	from_hand(spin)
	add_throwable(H, "throw_hatchet", "Weapon_Throw_AntlerHatchet", "Antler Hatchets (trial)",
		"Test piece: throwing hatchets that spin as they fly and cut what they hit.",
		H.projectile, { 0, 4, 28 }, 5, { { MAT.logs, 1 }, { MAT.flint, 2 }, { MAT.string, 1 } }, cut)

	-- the same without the effect: the model on the arrow, as the game's arrows are drawn; it does not turn
	local N = P.hatchet_plain
	local still = copy(ARROW, N.projectile, "Projectile_Trial_AntlerHatchet_Plain")
	part(still, "ModelResource").model = H.model
	from_hand(still)
	add_throwable(N, "throw_hatchet", "Weapon_Throw_AntlerHatchet_Plain", "Antler Hatchets, no spin (trial)",
		"Test piece: the throwing hatchets drawn the plain way, edge first. For when the spinning ones cannot be seen.",
		N.projectile, { 0, 4, 28 }, 5, { { MAT.logs, 1 }, { MAT.flint, 2 }, { MAT.string, 1 } }, cut)

	-- the Strangler Seed: the critter bomb's flight (it spawns a zone where it lands or whom it hits) with a copy of the
	-- game's Root spell zone: roots every enemy within 3 m for 5 s, vines grow from the ground
	local S = P.seed
	need_model(S.model, "the Strangler Seed")
	copy("cab8a33e-7613-46af-bbe1-9ea527469b4e", S.zone, "Zone_Trial_StranglerSeed")
	local seed = copy("4ed1f87a-71a5-4a7d-a083-b3a97222f400", S.projectile, "Projectile_Trial_StranglerSeed")
	part(seed, "ModelResource").model = S.model
	part(seed, "VfxComponentResource").vfx = "58415bf9-6b60-4f31-bec0-105a0f763fc4"  -- an arrow's trail for the crawling critter
	config(seed, "6f531c86-b497-4dd6-b8c0-19ae368ee786").value = S.zone      -- what lands
	config(seed, "a4707919-5d68-4be0-80f5-f7751f33909e").value = S.zone      -- the same in water
	add_throwable(S, "throw_seed", "Weapon_Throw_StranglerSeed", "Strangler Seeds (trial)",
		"Test piece: a seed pod to throw. Where it lands, vines burst out and hold every enemy near it for a few seconds.",
		S.projectile, { 0, 4, 20 }, 5, { { "23eff985-6f54-4ca0-968c-5b7b11c844bd", 5 }, { MAT.bones, 2 }, { "ff00a9f6-fd7e-4933-9c6b-33c36223cd2b", 4 } },
		function(it) end)

	-- what the stage check reads
	for _, k in ipairs({ "pair_axe", "pair_sickle", "hatchet", "hatchet_plain", "seed" }) do
		local it = game.assets.get_resource(P[k].item, "keen::ItemInfo").data
		local d = it.damageSetup
		print(string.format("PAIRS TRIAL %s level %s-%s stack %s look %s flies %s cut %s set %s", tostring(it.debugName), tostring(it.itemLevelRange.minLevel), tostring(it.itemLevelRange.maxLevel),
			tostring(it.maxStackSize), tostring(it.equipment.visualEntity), tostring(it.equipment.placedEntity), tostring(d.distribution.physicalCutDamage), tostring(d.isSet)))
	end
end

