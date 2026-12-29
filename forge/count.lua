-- lua count.lua <content script | ->: how many recipes each workshop gets, one line each: <number> <name>. gen_pack.py runs it on every script it writes
local play = dofile((arg[0]:match("^(.*[/\\])") or "./") .. "play.lua")
local src; if arg[1] == "-" then src = io.read("a") else local f = assert(io.open(arg[1])); src = f:read("a"); f:close() end
local r = play(src, { server = true }); local names, by = { [1103055054] = "the Blacksmith (ours in his 338)", [0] = "own crafting" }, {}
for name in src:gmatch('content.add_workshop%b{}') do local g, n = name:match('guid = ([%w.]+)'), name:match('name = "([^"]+)"'); local k = g == "A.workshop" and "47a383d8-7133-46de-a6b0-b8013e9848b0" or src:match('KINDLING = { workshop = "([^"]+)"'); names[r.hash(k)] = n end
for i = 4, #r.recipes do local w = r.recipes[i].workshopId.value; by[w] = (by[w] or 0) + 1 end
local list = {}; for w, n in pairs(by) do list[#list + 1] = { n, names[w] or ("workshop " .. w) } end
table.sort(list, function(a, b) return a[1] > b[1] or a[1] == b[1] and a[2] < b[2] end); for _, x in ipairs(list) do print(x[1] .. " " .. x[2]) end
