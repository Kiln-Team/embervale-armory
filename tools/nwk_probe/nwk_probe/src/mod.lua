-- Read-only: action sequences with their events, every item's sequences and equipment fields, an index of all
-- templates and the whole body of the ones about thrown things, projectiles, traps, totems and chains.
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local counts = {}

-- nested variants print as an address: spell out the ones we need
local function variants(arr)
	local t = {}
	pcall(function()
		for i = 1, #arr do t[#t + 1] = s(arr[i].type) .. "=" .. s(arr[i].value) end
	end)
	return "[" .. table.concat(t, " ;; ") .. "]"
end
local function collider(cd)
	local out = "?"
	pcall(function()
		out = "slot=" .. s(cd.attachmentSlot) .. " flags=" .. s(cd.combinedFlags) .. " shapes=" .. variants(cd.dataArray)
	end)
	return out
end
local function configs(iv)
	local out = ""
	pcall(function() out = "simple=" .. variants(iv.simple) .. " scaled=" .. variants(iv.scaled) end)
	return out
end

-- A: sequences
local okq, seqs = pcall(game.assets.get_resources_by_type, "keen::actor::ActorSequenceResource")
counts[#counts + 1] = "keen::actor::ActorSequenceResource\t" .. (okq and #seqs or -1)
if okq then
	local buf, part, n = {}, 0, 0
	local function flush()
		if #buf > 0 then
			io.export(string.format("sequences_%03d.txt", part), table.concat(buf, "\n"))
			part = part + 1; buf = {}
		end
	end
	for _, r in ipairs(seqs) do
		local ok, e = pcall(function()
			local d = r.data
			buf[#buf + 1] = "SEQ\t" .. s(r.guid) .. "\t" .. s(d.resourceId) .. "\t" .. #d.subSequences
			for si = 1, #d.subSequences do
				local ss = d.subSequences[si]
				buf[#buf + 1] = "SUB\t" .. si .. "\t" .. s(ss.name) .. "\t" .. s(ss.length) .. "\t" .. s(ss.loop) .. "\t" .. s(ss.majorDirection) .. "\t" .. s(ss.mask) .. "\t" .. s(ss.triggerRequirements)
				for ei = 1, #ss.events do
					local ev = ss.events[ei]
					local ty = s(ev.type)
					local extra = ""
					if ty:find("SpawnImpact", 1, true) then
						pcall(function() extra = "\tCOLLIDER " .. collider(ev.value.colliderData) .. "\tCONFIG " .. configs(ev.value.impactValues) end)
					elseif ty:find("PayUsageCost", 1, true) or ty:find("ApplyBuff", 1, true) or ty:find("Oportunity", 1, true) then
						pcall(function() extra = "\tCONFIG " .. configs(ev.value.impactValues) end)
					end
					buf[#buf + 1] = "EV\t" .. ty .. "\t" .. s(ev.value) .. extra
				end
			end
		end)
		if not ok then buf[#buf + 1] = "ERR\t" .. s(r.guid) .. "\t" .. s(e) end
		n = n + 1
		if n % 300 == 0 then flush() end
	end
	flush()
end

-- B: items
local FULL_ITEM = { "Grenade", "Bomb", "Throw", "Trap", "Totem", "Spell_", "Arrow", "Ammo", "Daggers", "Hook", "Fishing", "Staff_", "Wand_", "Bow_", "Spear", "Whip", "Chain", "Boomerang", "Torch", "Consumable_" }
local rows, fulls = {}, 0
for _, r in ipairs(game.assets.get_resources_by_type("keen::ItemInfo")) do
	local d = r.data
	local name = s(d.debugName)
	local ok, line = pcall(function()
		local e = d.equipment
		local sq = {}
		for i = 1, #d.sequences do
			local q = d.sequences[i]
			sq[#sq + 1] = s(q.triggeredBy) .. "|" .. s(q.requirements) .. "|" .. s(q.sequence) .. "|" .. s(q.sequenceId.value) .. "|" .. s(q.requiredSkill) .. "|" .. s(q.sequenceEntityTag) .. "|" .. s(q.costOverride)
		end
		return table.concat({ s(r.guid), name, s(d.category), s(d.ammunitionType), s(d.weaponCategoryReference), s(e.slot),
			s(e.primaryAnimationSet), s(e.secondaryAnimationSet), s(e.impactEntity), s(e.program), s(e.visualEntity), s(e.visualModel),
			s(e.placedEntity), s(e.buildZoneRequired), s(e.restrictDistance) .. "/" .. s(e.maxDistance), s(e.placementConsume), s(e.crosshairType),
			s(e.itemSequencesEntityTag), s(d.itemTargetingSetup), s(d.damageSetup), s(d.maxStackSize), s(d.flags), s(d.pidEntity),
			s(d.materialInteraction), configs(d.impactValues), table.concat(sq, " ;; ") }, "\t")
	end)
	rows[#rows + 1] = ok and line or ("ERR\t" .. s(r.guid) .. "\t" .. s(line))
	for _, p in ipairs(FULL_ITEM) do
		if name:find(p, 1, true) and not name:find("^Weapon_T[2-9]") and not name:find("^Craft_") then
			io.export("items/" .. name:gsub("[^%w_%-]", "_") .. ".txt", s(r.guid) .. "\n" .. s(d) .. "\nCONFIG " .. configs(d.impactValues))
			fulls = fulls + 1
			break
		end
	end
end
io.export("items_seq.tsv", table.concat(rows, "\n"))
counts[#counts + 1] = "keen::ItemInfo\t" .. #rows .. "\tfull " .. fulls

-- C: templates
local NAME = { "grenade", "bomb", "throw", "trap", "totem", "projectile", "arrow", "spell", "chain", "boomerang", "wisp", "lightning", "root", "spear", "whip", "javelin", "snare", "spike", "launcher", "ball", "bolt", "hook", "visuals_", "impact", "fire", "poison", "acid", "caltrop", "mine", "turret", "summon", "critter", "necro" }
local COMP = { "Boomerang", "HomeToTarget", "SimpleTrapActor", "Projectile", "AttachToSurface", "SpawnEntityOnDestroy", "Bounce", "Ricochet", "Pierc", "Sticky", "Totem", "TriggerShape", "TriggerVolume", "Lifetime", "ChainLightning", "Tether", "Rope", "Hook" }
local idx, nfull, ntpl = {}, 0, 0
for _, r in ipairs(game.assets.get_resources_by_type("keen::ecs::TemplateResource")) do
	ntpl = ntpl + 1
	pcall(function()
		local d = r.data
		local name = s(d.name)
		local types, want = {}, false
		for _, c in ipairs(d.components) do
			local ct = s(c.type):gsub("keen::ecs::", "")
			types[#types + 1] = ct
			for _, w in ipairs(COMP) do if ct:find(w, 1, true) then want = true end end
		end
		idx[#idx + 1] = s(r.guid) .. "\t" .. name .. "\t" .. table.concat(types, ",")
		local low = name:lower()
		for _, w in ipairs(NAME) do if low:find(w, 1, true) then want = true end end
		if want then
			local parts = { "# " .. name .. " " .. s(r.guid) }
			for _, c in ipairs(d.components) do
				local ct = s(c.type)
				parts[#parts + 1] = "## " .. ct
				parts[#parts + 1] = s(c.value)
				if ct:find("ColliderResourceComponent", 1, true) then
					pcall(function()
						for i = 1, #c.value.colliders do parts[#parts + 1] = "COLLIDER " .. i .. " " .. collider(c.value.colliders[i]) end
					end)
				end
				pcall(function() if c.value.configValues then parts[#parts + 1] = "CONFIG " .. configs(c.value.configValues) end end)
			end
			io.export("templates/" .. name:gsub("[^%w_%-]", "_") .. "_" .. s(r.guid):sub(1, 8) .. ".txt", table.concat(parts, "\n"))
			nfull = nfull + 1
		end
	end)
end
io.export("templates_index.tsv", table.concat(idx, "\n"))
counts[#counts + 1] = "keen::ecs::TemplateResource\t" .. ntpl .. "\tfull " .. nfull

-- D: small whole resources
for _, t in ipairs({ "keen::WeaponCategoryResource", "keen::WeaponCategoryDirectoryResource", "keen::ActorSequenceCollectionResource", "keen::ecs::EntityTagResource", "keen::EntityTagRegistryResource" }) do
	local ok, list = pcall(game.assets.get_resources_by_type, t)
	local n = ok and #list or -1
	counts[#counts + 1] = t .. "\t" .. n
	if n > 0 then
		local parts = {}
		for i, r in ipairs(list) do if i <= 2000 then parts[#parts + 1] = s(r.guid) .. "\t" .. s(r.data) end end
		io.export("res_" .. t:gsub("[^%w]", "_") .. ".txt", table.concat(parts, "\n"))
	end
end
io.export("counts.tsv", table.concat(counts, "\n"))
print("nwk_probe done")
