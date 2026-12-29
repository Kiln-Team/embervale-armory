-- (for scripts before 0.26.0; from then on ../../forge/kindling_test.lua plays the whole script and looks at both menus)
-- plays the menu block on a stand-in: every recipe of the pack in two long groups; table.insert copies, as EML's records do
local function copy(t) if type(t) ~= "table" then return t end local o = {} for k, v in pairs(t) do o[k] = copy(v) end return o end
local src = io.open("new_content.lua"):read("*a")
local ins = table.insert
local W, recipes, all = 777, {}, {}
local n = 0
local function add(name) n = n + 1; ins(recipes, {debugName = "Craft_" .. name, recipeId = {value = n}, workshopId = {value = W}, output = {{itemRef = "item-" .. name}}}); all[name] = n end
local seen = {}
local head = src:sub(1, src:find("%-%- %-%-%-%- the Armourer's menu") - 1)
for name in head:gmatch('debug = "([^"]+)", name') do if not seen[name] then seen[name] = 1; add(name); if not name:find("_Kindled") then end end end
for _, x in ipairs{"Weapon_Set_AntlerHatchets","Weapon_Set_StranglerSeed","Weapon_Set_BackAwaySlowly"} do add(x) end
for _, m in ipairs{"make = armour_recipe","make = recipe"} do for name in head:gmatch(m .. '.-debug = "([^"]+)"') do if not seen[name.."K"] then seen[name.."K"]=1; add(name .. "_Kindled") end end end
for name in pairs(seen) do if name:find("_Flameguard_") and not name:find("K$") then add(name .. "_Kindled") end end
local col = {workshops = {{value = 5}, {value = W}}, trees = {{groups = {}}, {groups = {{groupId = "w", icon = {image = "x"}, label = "l", sets = {{label = "0", recipeSetId = "0", entries = {{value = 1}}}}}, {groupId = "a", icon = {}, sets = {{entries = {}}}}}}}}
local texts = {}
local env = setmetatable({loader = {is_server = false}, A = {workshop = "W"}, table = {insert = function(t, a, b) if b == nil then ins(t, copy(a)) else ins(t, a, copy(b)) end end, remove = table.remove},
  content = {id = function(g) if g == "W" then return W end return g end, add_text = function(id, t) assert(not texts[id] or texts[id] == t); texts[id] = t end},
  game = {assets = {get_resources_by_type = function(k) if k == "keen::FbUiBundle" then return {{data = {menu = {crafting = {recipes = col}}}}} end return {{data = {recipes = recipes}}} end}}}, {__index = _G})
local block = src:sub((src:find("%-%- %-%-%-%- the Armourer's menu")), src:find("content%.finish%(%)") - 1)
setfenv(assert(loadstring(block)), env)()
local total, sets, once = 0, 0, {}
for _, g in ipairs(col.trees[2].groups) do
  local line = {}
  for i, s in ipairs(g.sets) do sets = sets + 1; total = total + #s.entries; for _, e in ipairs(s.entries) do assert(not once[e.value]); once[e.value] = 1 end; line[#line + 1] = (texts[s.label] or "-") .. " " .. #s.entries end
  print(texts[g.label], g.icon.image, table.concat(line, ", "))
end
print("recipes", n, "listed", total, "headings", sets)
