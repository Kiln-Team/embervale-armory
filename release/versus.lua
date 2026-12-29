-- lua versus.lua <old script> <new script> [names]: plays both content scripts on forge/play.lua's stand-in and tells what the new one adds, has no more, or makes differently: items, recipes, texts, drops, by GUID. names: every new item by name.
-- For a release: nothing may be gone, and every change must be one you can name
local play = dofile((arg[0]:match("^(.*[/\\])") or "./") .. "../forge/play.lua")
local function read(p) local f = assert(io.open(p, "rb")); local s = f:read("a"); f:close(); return s end
local function show(v, deep)
	if type(v) == "function" then return "f" elseif type(v) ~= "table" then return tostring(v) elseif deep > 12 then return "..." end
	local o = {}; for k, x in pairs(v) do x = show(x, deep + 1); if x ~= "{}" then o[#o + 1] = tostring(k) .. "=" .. x end end table.sort(o); return "{" .. table.concat(o, ",") .. "}"
end
local a, b = play(read(arg[1]), {}), play(read(arg[2]), {}); local gone = 0
local function count(t) local c = 0; for _ in pairs(t) do c = c + 1 end return c end
local function both(what, x, y, name)
	local add, lost, kinds = {}, {}, {}
	for g, d in pairs(y) do if not x[g] then add[#add + 1] = name(d, g) end end
	for g, d in pairs(x) do local e = y[g]
		if not e then lost[#lost + 1] = name(d, g) .. " " .. tostring(g)
		else local keys = {}; for k in pairs(d) do keys[k] = true end for k in pairs(e) do keys[k] = true end
			for k in pairs(keys) do local p, q = show(d[k], 0), show(e[k], 0); if p ~= q then local l = kinds[k] or {}; kinds[k] = l; l[#l + 1] = { name(d, g), p, q } end end end end
	table.sort(add); table.sort(lost); gone = gone + #lost
	print(("%s: %d before, %d now; new %d, gone %d"):format(what, count(x), count(y), #add, #lost)); for _, l in ipairs(lost) do print("   GONE " .. l) end
	if arg[3] then for _, n in ipairs(add) do print("   new " .. n) end end
	for k, l in pairs(kinds) do table.sort(l, function(p, q) return p[1] < q[1] end); print(("   changed in %d: %s"):format(#l, tostring(k))); for i = 1, math.min(3, #l) do print(("      %s: %s -> %s"):format(l[i][1], l[i][2]:sub(1, 160), l[i][3]:sub(1, 160))) end end
end
local named = function(d, g) return tostring(d.debug_name or d.name or g) end
both("items", a.items, b.items, named); both("recipes", a.defs, b.defs, named)
local function made(r) local o = {}; for g, i in pairs(r.items) do o[g] = { icon = r.icons[g], data = r.made[g] and r.made[g].data } end return o end
local nm = function(_, g) return named(b.items[g] or a.items[g] or {}, g) end
both("the items as records, with their pictures", made(a), made(b), nm)
local function texts(r) local o = {}; for _, t in ipairs(r.tags) do o[t.id.value] = { text = t.text } end return o end
both("texts", texts(a), texts(b), function(d) return '"' .. tostring(d.text):sub(1, 60) .. '"' end)
local function drops(r) local o = {}; for i, c in ipairs(r.calls) do local s = show(c, 0); o[s] = {} end return o end
both("calls (drops and the like)", drops(a), drops(b), function(_, g) return g:sub(1, 160) end)
os.exit(gone == 0)
