-- Read-only: every template whole (one file per 400), and in-memory tries (nothing is patched in an export run):
-- cloning a sequence and a template, changing a hit box, adding a component.
if not loader.features.export then return end
local function s(v) local ok, t = pcall(tostring, v); return ok and t or "?" end
local function variants(arr)
	local t = {}
	pcall(function() for i = 1, #arr do t[#t + 1] = s(arr[i].type) .. "=" .. s(arr[i].value) end end)
	return "[" .. table.concat(t, " ;; ") .. "]"
end
local function collider(cd)
	local out = "?"
	pcall(function() out = "slot=" .. s(cd.attachmentSlot) .. " flags=" .. s(cd.combinedFlags) .. " shapes=" .. variants(cd.dataArray) end)
	return out
end
local function configs(iv)
	local out = ""
	pcall(function() out = "simple=" .. variants(iv.simple) .. " scaled=" .. variants(iv.scaled) end)
	return out
end

local buf, part, n = {}, 0, 0
local function flush()
	if #buf > 0 then io.export(string.format("tpl_%03d.txt", part), table.concat(buf, "\n")); part = part + 1; buf = {} end
end
for _, r in ipairs(game.assets.get_resources_by_type("keen::ecs::TemplateResource")) do
	pcall(function()
		local d = r.data
		buf[#buf + 1] = "# " .. s(d.name) .. " " .. s(r.guid)
		for _, c in ipairs(d.components) do
			local ct = s(c.type)
			buf[#buf + 1] = "## " .. ct
			buf[#buf + 1] = s(c.value)
			if ct:find("ColliderResourceComponent", 1, true) then
				pcall(function() for i = 1, #c.value.colliders do buf[#buf + 1] = "COLLIDER " .. i .. " " .. collider(c.value.colliders[i]) end end)
			end
			pcall(function() if c.value.configValues then buf[#buf + 1] = "CONFIG " .. configs(c.value.configValues) end end)
			if ct:find("TriggerShape", 1, true) or ct:find("NoBuildZone", 1, true) or ct:find("DangerousArea", 1, true) then
				pcall(function() if c.value.shapes then buf[#buf + 1] = "SHAPES " .. variants(c.value.shapes) end end)
			end
		end
	end)
	n = n + 1
	if n % 400 == 0 then flush() end
end
flush()

-- in-memory tries
local T = {}
local function try(name, f)
	local ok, e = pcall(f)
	T[#T + 1] = name .. "\t" .. (ok and "ok" or "FAIL") .. "\t" .. s(e)
end
local SEQ = "23542042-4376-4ded-afc9-5d99cfd95aff"  -- Attack_Player_1H_Single_LightChain1
try("guid hash of the sequence (item says 2496979158)", function() return game.guid.hash(SEQ) end)
local NEWSEQ = "aaaaaaaa-0000-4000-8000-000000000001"
try("clone sequence", function()
	local src = game.assets.get_resource(SEQ, "keen::actor::ActorSequenceResource")
	local new = game.assets.create_resource(src.data, "keen::actor::ActorSequenceResource", NEWSEQ, 0)
	local d = new.data
	local out = "resourceId before " .. s(d.resourceId)
	d.resourceId = NEWSEQ
	out = out .. " after " .. s(d.resourceId) .. " events " .. #d.subSequences[1].events
	local changed = 0
	for i = 1, #d.subSequences[1].events do
		local ev = d.subSequences[1].events[i]
		if s(ev.type):find("SpawnImpact", 1, true) then
			local sh = ev.value.colliderData.dataArray[1].value
			sh.shape.halfSize.y = 2.5
			sh.offset.y = 2.6
			changed = changed + 1
			out = out .. " | new box " .. s(ev.value.colliderData.dataArray[1].value.shape) .. " off " .. s(ev.value.colliderData.dataArray[1].value.offset)
		end
	end
	local again = game.assets.get_resource(NEWSEQ, "keen::actor::ActorSequenceResource")
	out = out .. " | found again " .. s(again ~= nil) .. " name " .. s(again.data.subSequences[1].name)
	local o = game.assets.get_resource(SEQ, "keen::actor::ActorSequenceResource").data
	for i = 1, #o.subSequences[1].events do
		local ev = o.subSequences[1].events[i]
		if s(ev.type):find("SpawnImpact", 1, true) then out = out .. " | original box " .. s(ev.value.colliderData.dataArray[1].value.shape); break end
	end
	return out
end)
try("append to the sequence collection", function()
	local col = game.assets.get_resources_by_type("keen::ActorSequenceCollectionResource")[1].data
	local before = #col.sequences
	col.sequences[before + 1] = NEWSEQ
	return before .. " -> " .. #col.sequences .. " last " .. s(col.sequences[#col.sequences])
end)
try("add a SpawnImpact event (copy of an event) to the clone", function()
	local d = game.assets.get_resource(NEWSEQ, "keen::actor::ActorSequenceResource").data
	local evs = d.subSequences[1].events
	local before = #evs
	local src
	for i = 1, #evs do if s(evs[i].type):find("SpawnImpact", 1, true) then src = evs[i]; break end end
	evs[before + 1] = src
	evs[#evs].value.requiredEntityTag = "bbbbbbbb-0000-4000-8000-000000000002"
	return before .. " -> " .. #evs .. " new tag " .. s(evs[#evs].value.requiredEntityTag) .. " source tag " .. s(src.value.requiredEntityTag)
end)
local TNT, HOMING = "7fa09f0f-9f05-457d-b070-86a120d248d7", nil
for _, r in ipairs(game.assets.get_resources_by_type("keen::ecs::TemplateResource")) do
	if s(r.data.name) == "Test_Homing_Projectile" then HOMING = s(r.guid) end
end
local NEWT = "aaaaaaaa-0000-4000-8000-000000000003"
try("clone template and copy a HomeToTarget component into it", function()
	local new = game.assets.create_resource(game.assets.get_resource(TNT, "keen::ecs::TemplateResource").data, "keen::ecs::TemplateResource", NEWT, 0).data
	local before = #new.components
	local h = game.assets.get_resource(HOMING, "keen::ecs::TemplateResource").data
	local comp
	for _, c in ipairs(h.components) do if s(c.type) == "keen::ecs::HomeToTarget" then comp = c end end
	new.components[before + 1] = comp
	return before .. " -> " .. #new.components .. " last " .. s(new.components[#new.components].type) .. " " .. s(new.components[#new.components].value)
end)
try("make a Boomerang component from a table", function()
	local new = game.assets.get_resource(NEWT, "keen::ecs::TemplateResource").data
	local before = #new.components
	new.components[before + 1] = { type = "keen::ecs::Boomerang", value = { returnToSpawnerDelay = { value = 800000000 }, destroyOnApproachSpawnerDistance = 1.5 } }
	return before .. " -> " .. #new.components .. " last " .. s(new.components[#new.components].type) .. " " .. s(new.components[#new.components].value)
end)
try("make a Boomerang component: variant.new?", function()
	local keys = {}
	for k in pairs(game) do keys[#keys + 1] = "game." .. s(k) end
	for k in pairs(game.assets) do keys[#keys + 1] = "game.assets." .. s(k) end
	if game.types then for k in pairs(game.types) do keys[#keys + 1] = "game.types." .. s(k) end end
	if game.variant then for k in pairs(game.variant) do keys[#keys + 1] = "game.variant." .. s(k) end end
	return table.concat(keys, ",")
end)
io.export("tries.tsv", table.concat(T, "\n"))
print("nwk_probe2 done")
