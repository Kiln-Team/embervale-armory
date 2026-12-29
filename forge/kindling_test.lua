-- lua kindling_test.lua <new script> <script before the split> : the whole pack played as game client and as server: the forge as a workshop of its own.
-- Every recipe in exactly one workshop and under exactly one heading, none lost against the script before, numbers and GUIDs unchanged.
local play = dofile((arg[0]:match("^(.*[/\\])") or "./") .. "play.lua")
local function read(p) local f = assert(io.open(p)); local s = f:read("a"); f:close(); return s end
local new, old = read(arg[1]), read(arg[2]); local J = read((arg[0]:match("^(.*[/\\])") or "./") .. "forge_guids.json")
local F = {}; for k, v in J:gmatch('"([%w_]+)": "([^"]+)"') do F[k] = v end
local EDDA, NONE = "47a383d8-7133-46de-a6b0-b8013e9848b0", "00000000-0000-0000-0000-000000000000"
local n = 0; local function ok(name, more) n = n + 1; print("ok   " .. name .. (more and "   " .. more or "")) end
local function by_guid(r) local o = {}; for i = 4, #r.recipes do local x = r.recipes[i]; assert(not o[x.recipeGuid], "twice: " .. x.debugName); o[x.recipeGuid] = x end return o end
local function parts(list) local o = {}; for _, s in ipairs(list) do o[#o + 1] = (s.itemStack and s.itemStack.itemRef or s.itemRef) .. "x" .. (s.itemStack and s.itemStack.count or s.count) end return table.concat(o, " ") end
local function text(r, g) for _, t in ipairs(r.tags) do if t.id.value == r.hash(g) then return t.text end end end
local function tree(r, g) local found; for i, w in ipairs(r.menu.workshops) do if i > 1 then assert(r.menu.workshops[i - 1].value < w.value, "the menu's list is not sorted") end; if w.value == r.hash(g) then found = r.menu.trees[i] end end return found end
local function comp(t, k) for _, c in ipairs(t.components) do if c.type == "keen::ecs::" .. k then return c.value end end end

local c, before = play(new), play(old); local s, sb = play(new, { server = true }), play(old, { server = true })
local function said(r) local o = {}; for _, l in ipairs(r.out) do if not l:find("^HAND ") and not l:find("^PAIRS ") then o[(l:gsub("content:%d+: ", ""))] = true end end return o end      -- (its own notes on hands and pairs aside)
for _, p in ipairs({ { c, before }, { s, sb } }) do local b = said(p[2]); for l in pairs(said(p[1])) do assert(b[l], "new in the log: " .. l) end; assert(p[1].calls.finish == 1) end
local base = {}; for l in pairs(said(before)) do base[l] = true end
local function extra(r) local o = {}; for l in pairs(said(r)) do if not base[l] then o[#o + 1] = l end end table.sort(o); return o end
ok("plays through as a game client and as a server, no message that was not there before")

for who, p in pairs({ client = { c, before }, server = { s, sb } }) do
	local a, b = by_guid(p[1]), by_guid(p[2]); local all, moved = 0, 0
	for g, x in pairs(b) do
		local y = assert(a[g], "lost: " .. x.debugName); all = all + 1
		assert(y.debugName == x.debugName and y.recipeId.value == x.recipeId.value and y.recipeId.value == p[1].hash(g) and parts(y.input) == parts(x.input) and parts(y.output) == parts(x.output), "changed: " .. x.debugName)
		local kindled = x.debugName:find("_Kindled$") ~= nil
		assert(y.workshopGuid == (kindled and F.workshop or x.workshopGuid) and y.workshopId.value == (kindled and p[1].hash(F.workshop) or x.workshopId.value), "in the wrong workshop: " .. x.debugName); if kindled then moved = moved + 1 end
	end
	for g, x in pairs(a) do assert(b[g], "new: " .. x.debugName) end
	ok(who .. ": the same recipes, GUIDs, inputs and outputs; only the Kindled ones changed workshop", all .. " recipes, " .. moved .. " moved")
end
for g, d in pairs(before.items) do local e = assert(c.items[g], "an item lost"); assert(e.name == d.name and e.clone_of == d.clone_of and (e.level == d.level or type(d.level) == "table" and e.level[1] == d.level[1] and e.level[2] == d.level[2]) and (e.hint == d.hint or e.debug_name:find("_Kindled$") and e.hint == "Flameguard Forge" and e.hint_guid == F.kindled_hint), d.name) end
for g, d in pairs(c.items) do assert(before.items[g]); if (d.debug_name or ""):find("_Kindled$") then assert(d.hint == "Flameguard Forge", d.name) end end
ok("the same items; every Kindled one names the forge as its source")

local function listed(r, g, want_kindled)
	local t, ids, heads, labels, count = tree(r, g), {}, {}, {}, 0; local name = {}; for _, x in ipairs(r.recipes) do name[x.recipeId.value] = x end
	assert(#t.groups <= 15, "too many groups")
	for _, z in ipairs(t.groups) do
		assert(not heads[z.groupId], "a group's GUID twice"); heads[z.groupId] = true; assert(#z.sets <= 28 and #z.sets > 1 and #z.sets[1].entries == 0 and z.sets[1].label == NONE and text(r, z.label), "a group")
		local line = {}
		for i = 2, #z.sets do local q = z.sets[i]; assert(#q.entries > 0 and #q.entries <= 512 and not heads[q.recipeSetId], "a heading without entries, or its GUID twice"); heads[q.recipeSetId] = true; line[#line + 1] = assert(text(r, q.label), "a heading without a text") .. " " .. #q.entries
			for _, e in ipairs(q.entries) do local x = assert(name[e.value], "an entry without a recipe"); assert(not ids[e.value], "listed twice: " .. x.debugName); ids[e.value] = true; count = count + 1
				assert(x.workshopGuid == g, x.debugName .. " is listed in another workshop's menu"); assert((x.debugName:find("_Kindled$") ~= nil) == want_kindled, x.debugName) end end
		print("     " .. text(r, z.label) .. ": " .. table.concat(line, ", ") .. "   [" .. tostring(z.icon.image):sub(1, 8) .. "]")
	end
	for _, x in ipairs(r.recipes) do if x.workshopGuid == g then assert(ids[x.recipeId.value], "in no menu: " .. x.debugName) end end
	return count, heads, t
end
print("     -- the Armourer"); local a, h1, t1 = listed(c, EDDA, false); print("     -- the forge"); local k, h2 = listed(c, F.workshop, true)
for g in pairs(h1) do assert(not h2[g], "a group or heading GUID in both menus") end
for _, z in ipairs(t1.groups) do for _, q in ipairs(z.sets) do assert(q.label == NONE or text(c, q.label) ~= "Kindled", "a heading Kindled is left") end end
assert(t1.groups[1].sets[2].recipeSetId == F.heading and t1.groups[1].sets[2].entries[1].value == c.hash(F.recipe)); ok("every recipe under exactly one heading; the forge itself first at the Armourer's", a .. " there, " .. k .. " at the forge")
assert(a <= 500 and k <= 500)

for _, r in ipairs({ c, s }) do
	local w; for _, x in ipairs(r.shops) do if x.workshopGuid == F.workshop then w = x end end
	assert(w.isNpc == false and w.itemRef == F.item and w.item.value == r.hash(F.item) and w.name.value == r.hash(F.name) and w.workshopId.value == r.hash(F.workshop), "the workshop's row")
	assert(#r.shops == 4 and #r.props == 52); local p, seen = r.props[52], {}
	assert(p.craftingPropIndex == 51 and p.craftingPropGuid == F.crafting_prop and p.craftingPropId.value == r.hash(F.crafting_prop) and p.itemRef == F.item and p.item.value == w.item.value and p.name.value == w.name.value, "the crafting prop"); assert(r.props[51].itemRef == "i50" and r.props[51].craftingPropIndex == 50)
	local t = r.placed[F.item]; assert(comp(t, "Crafting").workshop == F.workshop and comp(t, "Crafting").workshopId.value == r.hash(F.workshop) and comp(t, "CraftingInteraction").workshop == F.workshop and comp(t, "CraftingInteraction").workshopId.value == r.hash(F.workshop), "E opens another menu")
	local q = comp(t, "RequiredCraftingProp"); assert(q.type == F.crafting_prop and q.craftingPropId.value == p.craftingPropId.value, "it counts as something else"); assert(r.people[1].workshop == EDDA)
end
assert(text(c, F.name) == "Flameguard Forge" and text(c, F.kindled_hint) == "Flameguard Forge" and #s.tags == 0); ok("workshop, crafting prop number 51, and the placed forge agree, on client and server")

local x = play(new, { props = 64 }); assert(#x.props == 64 and #extra(x) == 1 and extra(x)[1]:find("room for 64") and not comp(x.placed[F.item], "RequiredCraftingProp") and comp(x.placed[F.item], "Crafting").workshop == F.workshop); ok("no room among the crafting props: still opens and crafts", "[" .. extra(x)[1] .. "]")
x = play(new, { odd_props = true }); assert(#x.props == 51 and #extra(x) == 1 and not comp(x.placed[F.item], "RequiredCraftingProp")); ok("crafting props numbered otherwise: left alone")
x = play(new, { no_forge_part = true }); assert(#extra(x) == 1 and comp(x.placed[F.item], "Crafting").workshop == F.workshop); ok("a Workbench without the part", "[" .. extra(x)[1] .. "]")
x = play(new, { no_forge = true }); assert(#extra(x) == 2 and extra(x)[2]:find("nothing can be kindled") and #x.recipes == #c.recipes - 1, table.concat(extra(x), "|")); ok("the forge cannot be made: the rest stands, and it says so")
for _, g in ipairs({ F.workshop, F.crafting_prop, F.kindled_hint }) do assert(not old:find(g, 1, true)) end
print(n .. " checks passed")
