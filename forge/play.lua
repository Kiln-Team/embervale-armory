-- play(script text, options): plays the pack's whole content script on a stand-in for EML and the game's data, with the pack's real emf_content.lua for
-- workshops, recipes, texts, drops of names; items, looks and drops are only noted down. Returns what came out. Options: server, no_menu_data, props (number of
-- crafting props), no_forge_part, full (the game's own recipes and workshops as numbers: { recipes =, workshops = }).
local HERE = (debug.getinfo(1, "S").source:match("^@(.*[/\\])") or "./")
local insert = table.insert
local ARMOURY_LIKE, BENCH_LIKE, NONE = 1103055054, 1302892403, "00000000-0000-0000-0000-000000000000"
local function copy(t) if type(t) ~= "table" then return t end local o = getmetatable(t) and setmetatable({}, getmetatable(t)) or {} for k, v in pairs(t) do o[k] = copy(v) end return o end
local any_meta; any_meta = { __index = function(s, k) if type(k) == "number" then return nil end local v = setmetatable({}, any_meta); rawset(s, k, v); return v end }
local function any() return setmetatable({}, any_meta) end                                                                          -- a record that has whatever is asked for
local function raw(g) local h, b = g:gsub("-", ""), {}; for _, k in ipairs({ 4, 3, 2, 1, 6, 5, 8, 7, 9, 10, 11, 12, 13, 14, 15, 16 }) do b[#b + 1] = tonumber(h:sub(2 * k - 1, 2 * k), 16) end return b end
local function hash(s) local h, b = 2166136261, #s == 36 and s:find("^%x+%-%x+%-") and raw(s) or { s:byte(1, -1) } for i = 1, #b do h = ((h ~ b[i]) * 16777619) & 0xFFFFFFFF end return h end
assert(hash("a3941a98-77c9-46a3-a007-80cf8e8670d8") == 1950585083 and hash("965d3192-0287-49a2-ad51-a716139571a6") == 1302892403)      -- the Workbench's ids, as in the game's data

local function play(src, o)
	o = o or {}
	local made, created, out, tags = {}, {}, {}, {}
	local K = "keen::ecs::"
	local function has(kind, v) return { type = K .. kind, value = v } end
	local function value(id) return { value = { configGuid = id, configId = { value = 0 }, value = 0 } } end
	local function template(guid)
		local t = any(); t.name = guid
		t.components = { has("ModelResource", any()), has("SlotAttachment", { attachmentSlot = "HandR" }), has("VfxComponent", any()), has("VfxComponentResource", any()), has("AudioComponent", any()), has("AudioResourceComponent", any()), has("LerpRenderTransform", any()),
			has("SubEntities", { subEntities = { { slot = "HandL" }, { slot = "HandR" } } }), has("ImpactConfiguration", { configValues = { simple = { value("6f531c86-b497-4dd6-b8c0-19ae368ee786"), value("a4707919-5d68-4be0-80f5-f7751f33909e") } } }),
			has("VfxParametersTemplateComponent", { parameters = { data = { [8] = 4294915124 } } }), has("Crafting", { workshop = "965d3192-0287-49a2-ad51-a716139571a6", workshopId = { value = BENCH_LIKE } }), has("CraftingInteraction", { workshop = "965d3192-0287-49a2-ad51-a716139571a6", workshopId = { value = BENCH_LIKE } }),
			has("InteractionOfferRuntime", any()), has("ActiveNpcTarget", any()), has("ColliderResourceComponent", any()), has("CollisionFeedbackMaterialComponent", any()), has("UiOffsets", any()) }
		if not o.no_forge_part then insert(t.components, has("RequiredCraftingProp", { type = "a3941a98-77c9-46a3-a007-80cf8e8670d8", craftingPropId = { value = 1950585083 } })) end
		return t
	end
	local function record(guid, kind) if made[guid] then return made[guid] end local r = { guid = guid, data = kind == K .. "TemplateResource" and template(guid) or any() }; made[guid] = r; return r end
	-- the lists that count
	local recipes = {}
	for i, w in ipairs({ ARMOURY_LIKE, ARMOURY_LIKE, 0 }) do
		insert(recipes, { debugName = ({ "Weapon_ScrappySword_T1_Grassland", "Armor_ScrappyMetalChest_T1_Grassland", "Consumable_Tool_Campfire_PK" })[i], recipeId = { value = i }, workshopId = { value = w }, output = { {} }, input = { { itemStack = {}, inputItemCategory = {} } }, completionRequirementQuery = {}, knowledgeRequirement = {} }) end
	local shops, props = {}, {}
	for i, w in ipairs({ { BENCH_LIKE, false, "2f04a05f-697d-489b-a32f-76bb3439f5bc" }, { ARMOURY_LIKE, true, "505ccfbc-440d-4d63-a3d6-d689d3d55e78" } }) do insert(shops, { isNpc = w[2], workshopId = { value = w[1] }, itemRef = w[3], name = { value = 5 } }) end
	for i = 0, (o.props or 51) - 1 do insert(props, { craftingPropIndex = o.odd_props and i + 1 or i, craftingPropId = { value = 1000 + i }, craftingPropGuid = "p" .. i, name = { value = 5 }, item = { value = 6 }, itemRef = "i" .. i }) end
	local function set(...) return { recipeSetId = NONE, label = NONE, entries = { ... } } end
	local menu = { workshops = { { value = ARMOURY_LIKE }, { value = BENCH_LIKE } }, trees = {
		{ groups = { { groupId = "2632c31c-37fe-48f6-b788-dfa649065edb", icon = { image = "w" }, sets = { set({ value = 1 }) } }, { groupId = "b50bb867-6d23-4d69-8c51-9e61212e2aec", icon = { image = "a" }, sets = { set({ value = 2 }) } } } },
		{ groups = { { groupId = "8c91ca52-be38-468c-ae74-bc6a5ffab28e", icon = { image = "b" }, sets = { set({ value = 77 }), set({ value = 78 }) } }, { groupId = "other", icon = {}, sets = { set() } } } } } }
	local function known() local k = { entries = { { start = 0, count = 3 } }, keys = {}, values = {} } for id = 1, 3 do insert(k.keys, { id = { value = id } }); insert(k.values, { id = { id = { value = id } } }) end return k end
	local by = { ["keen::RecipeRegistryResource"] = { recipes = recipes }, ["keen::WorkshopRegistryResource"] = { workshops = shops, craftingProps = props }, ["keen::GameKnowledgeResource"] = { playerKnowledge = known(), worldKnowledge = known() } }
	if not o.server then
		by["keen::FbUiBundle"] = { menu = { crafting = { recipes = menu } } }; by["keen::LocaTagCollectionResource"] = { keenglishData = { hash = "h" } }      -- no models: the script then writes the names of its own, as a server does
	end
	local env = setmetatable({}, { __index = _G }); env._G = env
	env.table = setmetatable({ insert = function(t, a, b) if b == nil then return insert(t, copy(a)) end return insert(t, a, copy(b)) end }, { __index = table })      -- EML's lists copy
	env.print = function(...) insert(out, table.concat({ ... }, " ")) end
	env.loader = { is_server = o.server or false }
	env.buffer = { create = function() return { write_string = function() end, write_resource = function() end } end, wrap = function(x) return x end }
	env.game = { guid = { hash = hash, from_content_hash = function(h) return h end }, types = { get_by_qualified_name = function() return true end }, assets = {
		get_resource = record, get_resources_by_type = function(k) return by[k] and { { guid = "r", data = by[k] } } or {} end,
		create_resource = function(d, kind, guid) assert(not made[guid], "made twice: " .. guid); made[guid], created[guid] = { guid = guid, data = copy(d) }, true; return made[guid] end,
		create_content = function() return "c" end, get_content = function() return { read_data = function() return { read_resource = function() return { tags = tags } end } end } end } }
	local f = assert(io.open(HERE .. "../content/lib/emf_content.lua")); local lib = assert(load(f:read("a"), "=emf_content", "t", env))(); f:close()
	local items, icons, people, calls, placed = {}, {}, {}, {}, {}
	lib.add_item = function(d)
		assert(not items[d.guid], "an item twice: " .. d.guid); assert(d.guid and d.name_guid and d.name and d.clone_of, "an item without its parts: " .. tostring(d.name))
		local it = record(d.guid, "keen::ItemInfo").data; it.debugName = d.debug_name; it.itemLevelRange.minLevel, it.itemLevelRange.maxLevel = d.level, d.level; it.uiValues = {}
		it.impactValues.simple = nil; it.impactValues.simple = {}
		local ok, e = pcall(d.edit or function() end, it); if not ok and not tostring(e):find("has no value") and not tostring(e):find("has no line") and not tostring(e):find("attempt") then error(d.debug_name .. ": " .. tostring(e)) end
		lib.add_text(lib.id(d.name_guid), d.name); if d.description_guid then lib.add_text(lib.id(d.description_guid), d.description) end; if d.hint_guid then lib.add_text(lib.id(d.hint_guid), d.hint) end
		items[d.guid] = d; return lib.id(d.guid)
	end
	lib.add_placeable = function(d)
		if o.no_forge then error("no item to copy") end
		local strip = {}; for _, s in ipairs(d.strip or {}) do for _, n in ipairs(type(s) == "table" and s or { s }) do strip[n] = true end end
		local t = template(d.template_guid); for i = #t.components, 1, -1 do if strip[t.components[i].type] then table.remove(t.components, i) end end
		if d.edit_template then d.edit_template(t) end; placed[d.guid] = t; return lib.add_item(d)
	end
	lib.set_icon = function(g, i) icons[g] = i end; lib.set_perks = function(it, p) it.perks = p end; lib.finish = function() calls.finish = (calls.finish or 0) + 1 end
	lib.add_craftsperson = function(d) people[#people + 1] = d; items[d.guid] = d end; lib.add_drop = function(d) insert(calls, d) end
	local add = lib.add_recipe; local defs = {}
	lib.add_recipe = function(d) assert(not defs[d.guid], "a recipe twice: " .. d.debug_name); if not (d.like and (d.like:find("^Weapon_ScrappySword") )) and d.like then recipes[2].debugName = d.like end; local id = add(d); defs[d.guid] = d; return id end   -- the armour's donor by whatever name the script knows it
	env.require = function(n) if n == "emf_content" then return lib end return n end
	assert(load(src, "=content", "t", env))()
	return { recipes = recipes, defs = defs, shops = shops, props = props, menu = menu, items = items, placed = placed, people = people, tags = tags, out = out, icons = icons, hash = hash, calls = calls, made = made, created = created, knowledge = by["keen::GameKnowledgeResource"] }
end
return play
