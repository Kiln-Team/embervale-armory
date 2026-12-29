-- lua pack_test.lua [script]: plays the whole content script as a server without models does, on a stand-in where every record of the game has every field, and checks what comes out for the Ivory Rook
local T = (os.getenv("GEAR_WORK") or "../../work") .. "/ivoryrook/try/gear/sets/sets_v1/"; local f = assert(io.open(arg[1] or T .. "sets_v1_content.lua")); local src = f:read("a"); f:close()
local function any() local t = {}; return setmetatable(t, { __index = function(s, k) if type(k) == "number" then return nil end local v = any(); rawset(s, k, v); return v end }) end      -- a record that has whatever is asked for
local function has(kind, v) return { type = "keen::ecs::" .. kind, value = v } end
local function value(id) return { value = { configGuid = id, configId = { value = 0 }, value = 0 } } end
local function template(guid)
	local t = any(); t.name = guid
	t.components = { has("ModelResource", any()), has("SlotAttachment", { attachmentSlot = "HandR" }), has("VfxComponent", any()), has("VfxComponentResource", any()), has("LerpRenderTransform", any()),
		has("SubEntities", { subEntities = { { slot = "HandL" }, { slot = "HandR" } } }), has("ImpactConfiguration", { configValues = { simple = { value("6f531c86-b497-4dd6-b8c0-19ae368ee786"), value("a4707919-5d68-4be0-80f5-f7751f33909e") } } }),
		has("VfxParametersTemplateComponent", { parameters = { data = { [8] = 4294915124 } } }) }
	return t
end
local made, items, recipes, icons, texts = {}, {}, {}, {}, {}
local function copy(t) if type(t) ~= "table" then return t end local o = getmetatable(t) and any() or {} for k, v in pairs(t) do o[k] = copy(v) end return o end
local function record(guid, kind) if made[guid] then return made[guid] end local r = { guid = guid, data = kind == "keen::ecs::TemplateResource" and template(guid) or any() }; made[guid] = r; return r end
local content = setmetatable({ id = function(g) return g end, set_icon = function(g, i) icons[g] = i end, set_perks = function(it, p) it.perks = p end, finish = function() end,
	add_item = function(d)
		assert(not items[d.guid], "an item twice: " .. d.guid); assert(d.guid and d.name_guid and d.name and d.clone_of, "an item without its parts: " .. tostring(d.name))
		local it = record(d.guid, "keen::ItemInfo").data; it.debugName = d.debug_name; it.itemLevelRange.minLevel, it.itemLevelRange.maxLevel = d.level, d.level; it.impactValues.simple, it.uiValues = nil, nil
		it.impactValues.simple = setmetatable({}, { __len = function() return 0 end }); it.uiValues = {}
		local ok, e = pcall(d.edit or function() end, it); if not ok and not tostring(e):find("has no value") and not tostring(e):find("has no line") and not tostring(e):find("attempt") then error(d.debug_name .. ": " .. tostring(e)) end
		items[d.guid] = { d = d, it = it, ok = ok, e = e }; return it
	end, add_recipe = function(d) assert(not recipes[d.guid], "a recipe twice"); recipes[d.guid] = d; return any() end }, { __index = function() return function() return any() end end })
local env = setmetatable({ require = function(n) return n:match("^icon_") and n or content end, print = function() end, loader = { is_server = true },
	game = { guid = {}, assets = { get_resource = record, get_resources_by_type = function() return {} end, create_resource = function(d, kind, guid) made[guid] = { guid = guid, data = copy(d) }; return made[guid] end } } }, { __index = _G })
local at = src:find("-- ---- world drops", 1, true); assert(load(src:sub(1, at - 1), "=content", "t", env))()
local J = io.open("pack_guids.json") or io.open("ivoryrook/pack_guids.json"); local dir = io.open("pack_guids.json") and "" or "ivoryrook/"; J:close()
local function guids(n) local h = io.open(dir .. n); local out, key = {}, {}; for l in h:lines() do local ind, k, v = l:match('^(%s*)"([%w_]+)": (.*)$'); if k then key[#ind] = k; local g = v:match('^"([%x%-]+)"'); if g then local p = {}; for i = 1, #ind do p[#p + 1] = key[i] end; out[table.concat(p, ".")] = g end end end h:close(); return out end
local A, P = guids("guids.json"), guids("pack_guids.json"); local n = 0
local function check(guid, level, rarity, what, recipe)
	local x = assert(items[guid], what .. ": no such item"); assert(x.ok, what .. ": " .. tostring(x.e)); local it = x.it; assert(x.d.level == level, what .. ": level " .. tostring(x.d.level)); assert(it.rarity == rarity, what .. ": rarity " .. tostring(it.rarity))
	local r = assert(recipes[recipe], what .. ": no recipe"); local want = {}; for _, i in ipairs(r.inputs) do assert(type(i[1]) == "string" and #i[1] == 36 and i[2] > 0, what .. ": a material is missing"); want[#want + 1] = i[2] end
	if it.perks and what:sub(1, 7) ~= "kindled" and rawget(it, "perks") and #it.perks > 0 then assert(#it.perks == 5, what .. ": enhancements"); for _, p in ipairs(it.perks) do assert(#p == 36) end end
	n = n + 1; print(string.format("%-34s %-26s level %d %-9s %d materials%s", what, x.d.name, level, rarity, #r.inputs, icons[guid] and "  " .. icons[guid] or "")); return x
end
for _, k in ipairs { "helm", "chest", "hands", "legs", "feet" } do
	local x = check(A[k .. ".item"], 47, "Rare", k, A[k .. ".recipe"]); assert(x.it.equipment.visualModel == A[k .. ".model"]); assert(icons[x.d.guid] == "icon_ivoryrook_" .. k); assert(x.d.description:find("Castling: ", 1, true), x.d.description)
	check(P["kindled.ivoryrook_" .. k .. ".item"], 50, "Legendary", "kindled " .. k, P["kindled.ivoryrook_" .. k .. ".recipe"])
end
check(A["cloak.item"], 47, "Rare", "cloak", A["cloak.recipe"])
for k, c in pairs { checkplease = "", lightinthewindow = "c968578c-c398-40f4-9dcc-7445be4a7217" } do
	local s = check(P[k .. ".item"], 47, "Rare", k, P[k .. ".recipe"]); assert(s.it.equipment.visualEntity == P[k .. ".visual"] and (c == "" and #s.d.clone_of == 36 or s.d.clone_of == c)); assert(made[P[k .. ".visual"]].data.components[1].value.model == P[k .. ".model"]); assert(icons[s.d.guid] == "icon_set_" .. k)
	check(P["kindled." .. k .. ".item"], 50, "Legendary", "kindled " .. k, P["kindled." .. k .. ".recipe"])
end
-- the second chest: eight rows, each mixture of the flags with Female in it exactly once, all with our second model
local fem, want = P["chest_female.model"], {}; assert(fem and fem ~= A["chest.model"])
for _, a in ipairs { "", " Tight" } do for _, b in ipairs { "", " ArmsTight01" } do for _, c in ipairs { "", " Shield" } do want["Female" .. a .. b .. c] = true end end end
local rows = rawget(items[A["chest.item"]].it.equipment, "visualModels"); assert(rows and #rows == 8, "the chest's rows"); for _, r in ipairs(rows) do local k = table.concat(r.mask, " "); assert(want[k], "a mask too many: " .. k); want[k] = nil; assert(r.model == fem); print("  row: " .. k) end; assert(next(want) == nil)
local chests = dofile((dir == "" and "../" or "") .. "second_chests.lua")(items, "ivoryrook", dir == "" and "../" or ""); print("chests with rows of their own in the script: " .. chests)      -- every other set's rows are looked at just as closely, nothing else may have any
assert(items[P["kindled.ivoryrook_chest.item"]].d.clone_of == A["chest.item"], "the Kindled chest is no copy of ours"); assert(src:find('model("' .. fem .. '").materials[1].material = "' .. A["chest.material"] .. '"', 1, true), "the second chest's material")
print("second chest: 8 rows right, the common chest's material, the Kindled chest copies them")
local seen = {}; for g, x in pairs(items) do assert(not seen[x.d.name], "a name twice: " .. x.d.name); seen[x.d.name] = true end; print("no item name twice"); local n8, shops = 0, {}; for g, d in pairs(recipes) do n8 = n8 + 1 end; print("recipes in the script:", n8)
local all = 0; for _ in pairs(items) do all = all + 1 end; local m = src:sub(src:find("-- ---- the Armourer's menu", 1, true) or 1); assert(m:find('name = "Ivory Rook", "Armor_Set_IvoryrookHelm", "Armor_Set_IvoryrookCuirass", "Armor_Set_IvoryrookGauntlets", "Armor_Set_IvoryrookBreeches", "Armor_Set_IvoryrookSabatons", "Armor_Set_IvoryrookCape", "Weapon_Set_CheckPlease", "Weapon_Set_LightInTheWindow"', 1, true), "the menu's heading")
print(n .. " items of ours right, " .. all .. " in the script, menu heading there")
