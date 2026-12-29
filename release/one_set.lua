-- lua one_set.lua <small script> [<full script>]: plays them on forge/play.lua's stand-in, as a game and as a server. What the small one makes (items, recipes, looks, texts, pictures, drops) has to come out of the full one, too, value for value.
-- Prints ICON <picture module>, MADE <guid> of everything the script makes, TEXT <guid> of texts that belong to nothing else, and a line of numbers. one_set.py reads that
local play = dofile((arg[0]:match("^(.*[/\\])") or "./") .. "../forge/play.lua")
local function read(p) local f = assert(io.open(p, "rb")); local s = f:read("a"); f:close(); return s end
-- empty tables don't count: the stand-in makes them when a script only reads a game record
local function show(v, deep)
	if type(v) == "function" then return "f" elseif type(v) ~= "table" then return tostring(v) elseif deep > 12 then return "..." end
	local o = {}; for k, x in pairs(v) do x = show(x, deep + 1); if x ~= "{}" then o[#o + 1] = tostring(k) .. "=" .. x end end table.sort(o); return "{" .. table.concat(o, ",") .. "}"
end
local function plain(l) l = l:gsub("content:%d+: ", ""):gsub("table: %x+", "table"); return l end
local small, full = read(arg[1]), arg[2] and read(arg[2])
local icons, made, text = {}, {}, {}
for _, o in ipairs({ { "as a game", {} }, { "as a server", { server = true } } }) do
	local a, b = play(small, o[2]), full and play(full, o[2]); local n = { items = 0, looks = 0 }
	assert(a.calls.finish == 1, "content.finish() was not reached")
	for g, i in pairs(a.icons) do icons[i] = true; assert(not b or b.icons[g] == i, "another picture: " .. i) end
	for g, d in pairs(a.items) do n.items = n.items + 1; made[g] = true
		for k, v in pairs(d) do if type(v) == "string" and v:find("^%x+%-%x+%-%x+%-%x+%-%x+$") and k:find("guid") and k ~= "hint_guid" then made[v] = true end end
		if b then assert(b.items[g], "not in the full pack: " .. tostring(d.debug_name)); assert(d.person_guid or show(d, 0) == show(b.items[g], 0), "another item: " .. d.debug_name) end end
	for g, d in pairs(a.defs) do made[g] = true; if b then local e, f = assert(b.defs[g], "a recipe the full pack has not: " .. d.debug_name), {}
		for k, v in pairs(d) do if k ~= "menu" then f[k] = v end end for k, v in pairs(f) do assert(show(v, 0) == show(e[k], 0), "another recipe: " .. d.debug_name .. ", " .. k) end end end
	for g, r in pairs(a.made) do if type(g) == "string" then
		if not a.items[g] and not (o.game and o.game[g]) then n.looks = n.looks + 1 end
		if b then assert(b.made[g], "a record the full pack does not touch: " .. g); assert(show(r.data, 0) == show(b.made[g].data, 0), "another record: " .. g) end
	end end
	for g in pairs(a.created) do made[g] = true end
	local texts = {}; for _, t in ipairs(a.tags) do texts[t.id.value] = true end
	for g in small:gmatch("%x+%-%x+%-%x+%-%x+%-%x+") do if #g == 36 and texts[a.hash(g)] then text[g] = true end end
	for _, s in ipairs(a.shops) do if s.workshopGuid then made[s.workshopGuid] = true end end
	for _, p in ipairs(a.people) do for k, v in pairs(p) do if type(v) == "string" and k:find("guid") then made[v] = true end end for _, t in ipairs(p.topics or {}) do made[t.ask_guid], made[t.answer_guid] = true, true end if p.look then made[p.look.guid] = true end end
	assert(#a.people > 0, "nobody opens the Armoury")
	for i, p in ipairs(b and a.people or {}) do local q = b.people[i]      -- the Armourer herself: the same but for clothes that were left out
		for k, v in pairs(p) do if k ~= "look" then assert(show(v, 0) == show(q[k], 0), "another person: " .. k) end end
		for k, v in pairs(p.look.wear) do assert(q.look.wear[k] == v, "other clothes: " .. k) end end
	for g in pairs(a.placed) do made[g] = true end
	for _, p in ipairs(a.props) do made[p.craftingPropGuid] = true end
	if not o[2].server then local mine = {}; for _, s in ipairs(a.shops) do if s.workshopGuid then mine[s.workshopId.value] = true end end      -- groups, headings and their labels are made with the menu
		for i, w in ipairs(a.menu.workshops) do if mine[w.value] then for _, g in ipairs(a.menu.trees[i].groups) do made[g.groupId], made[g.label or ""] = true, true; for _, q in ipairs(g.sets) do made[q.recipeSetId], made[q.label] = true, true end end end end end
	local known = {}; if b then for _, t in ipairs(b.tags) do known[t.id.value] = t.text end for _, t in ipairs(a.tags) do assert(known[t.id.value] == t.text, "another text: " .. t.text) end end
	local said = {}; if b then for _, l in ipairs(b.out) do said[plain(l)] = true end end
	if b then for _, l in ipairs(a.out) do l = plain(l); assert(said[l], "a new message: " .. l) end end
	local recipes = 0; for _ in pairs(a.defs) do recipes = recipes + 1 end
	-- the menu: every recipe of the two workshops in one place, no heading without entries
	if not o[2].server then local seen, all, heads = {}, 0, 0
		for i, w in ipairs(a.menu.workshops) do for _, s in ipairs(a.shops) do if s.workshopGuid and s.workshopId.value == w.value then
			for _, g in ipairs(a.menu.trees[i].groups) do for k, q in ipairs(g.sets) do if k > 1 then heads = heads + 1; assert(#q.entries > 0, "a heading without entries") end for _, e in ipairs(q.entries) do assert(not seen[e.value], "listed twice"); seen[e.value] = true end end end
			for _, r in ipairs(a.recipes) do if r.workshopId.value == w.value then all = all + 1; assert(seen[r.recipeId.value], "in no menu: " .. r.debugName) end end end end end
		n.menu = ", menu: " .. all .. " recipes under " .. heads .. " headings" end
	local function count(t) local c = 0; for _ in pairs(t) do c = c + 1 end return c end
	print(string.format("PLAY %s: %d items, %d recipes, %d records touched, %d texts, %d drops%s%s", o[1], n.items, recipes, count(a.made), #a.tags, #a.calls, n.menu or "",
		b and string.format("; the full pack: %d, %d, %d, %d, %d; all of ours are the same there", count(b.items), count(b.defs), count(b.made), #b.tags, #b.calls) or ""))
end
for i in pairs(icons) do print("ICON " .. i) end
for g in pairs(made) do print("MADE " .. g) end
for g in pairs(text) do if not made[g] then print("TEXT " .. g) end end
