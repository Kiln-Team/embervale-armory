-- lua forge_test.lua [new]: "new": as from pack version 0.26.0 on, with the workshop of its own (kindling.py makes that text);
-- without: as in 0.25. The whole pack is played by kindling_test.lua. This plays forge_content.lua with the pack's real emf_content.lua on a small stand-in for the game's data
-- (field names and values as in the game's Workbench, small brazier and Blacksmith menu), once per situation.
local LIB = "../content/lib/?.lua"; package.path = LIB .. ";" .. package.path
local WB, WBT, FIRE = "2f04a05f-697d-489b-a32f-76bb3439f5bc", "ebf450c3-fb96-4240-a3be-8ebe0713eccd", "21060742-5211-45dc-bac7-b1c6225b284b"
local ARM, SPRING, NONE = "47a383d8-7133-46de-a6b0-b8013e9848b0", "e052ee1a-6795-4c3f-a609-db1200f59189", "00000000-0000-0000-0000-000000000000"
local G = {}; for k, v in io.open("forge_guids.json"):read("a"):gmatch('"([%w_]+)": "([^"]+)"') do G[k] = v end
local function copy(t) if type(t) ~= "table" then return t end local o = {} for k, v in pairs(t) do o[k] = copy(v) end return o end
local insert, say = table.insert, print
table.insert = function(t, a, b) if b == nil then return insert(t, copy(a)) end return insert(t, a, copy(b)) end   -- EML's lists copy
local function fnv(s) local h = 2166136261 for i = 1, #s do h = ((h ~ s:byte(i)) * 16777619) & 0xFFFFFFFF end return h end
local v3 = function(x, y, z) return { x = x, y = y, z = z } end
local off = function(x, y, z) return { localOffset = v3(x, y, z), worldOffset = v3(0, 0, 0), orientationOffset = { x = 0, y = 0, z = 0, w = 1 } } end
local function box() return { dataArray = { { type = "keen::ecs::BoxColliderData", value = { offset = v3(0, .51, 0), shape = { halfSize = v3(1.2, .5, .6) } } } }, joltObjects = { { shapeIndexList = { 0 } } } } end

local NEW = arg[1] == "new"
local OWN = NEW and G.workshop or ARM      -- the workshop its E opens
local SCRIPT = "forge_content.lua"
if NEW then
	SCRIPT = os.getenv("TEMP"):gsub("\\", "/") .. "/forge_content_new.lua"
	assert(os.execute('python -c "import kindling; open(r\'' .. SCRIPT .. '\', \'w\', encoding=\'utf-8\', newline=chr(10)).write(kindling.forge(open(\'forge_content.lua\', encoding=\'utf-8\').read()))"'))
end
local function play(o)
	local out, res, by = {}, {}, {}
	print = function(...) insert(out, table.concat({ ... }, " ")) end
	local function put(kind, guid, data) res[kind] = res[kind] or {}; by[kind] = by[kind] or {}; local r = { guid = guid, data = data }; res[kind][guid] = r; insert(by[kind], r); return r end
	local K = "keen::ecs::"
	local comps = {
		{ type = K .. "ActiveNpcTarget", value = { npcType = "Carpenter", targetOffset = off(0, 0, 1), interactionOffsets = {} } },
		{ type = K .. "ColliderResourceComponent", value = { colliders = { box() } } },
		{ type = K .. "CollisionFeedbackMaterialComponent", value = { itemId = { value = 1 }, materialId = { value = 1 } } },
		{ type = K .. "Crafting", value = { workshop = "wb", workshopId = { value = 1302892403 } } }, { type = K .. "CraftingInteraction", value = { workshop = "wb", workshopId = { value = 1302892403 } } },
		{ type = K .. "InteractionOfferRuntime", value = { defaultVerbId = { value = 1 }, defaultSequence = { value = 1 } } }, { type = K .. "RequiredCraftingProp", value = { type = "a3941a98", craftingPropId = { value = 1950585083 } } }, { type = K .. "CheckPlayerInRange", value = {} },
		{ type = K .. "ModelResource", value = { model = "wbm" } }, { type = K .. "UiOffsets", value = { interactionPromptOffset = off(0, 1.2, 0) } } }
	for i = 1, 6 do comps[1].value.interactionOffsets[i] = { positionOffset = v3(2, 1, i) } end
	if not o.server then insert(comps, { type = K .. "ClientCraftingInteraction", value = {} }); insert(comps, { type = K .. "ClientInteractionOffer", value = {} }) end
	if o.changed then comps[2].value.colliders[1].dataArray[1].type = "Mesh"; table.remove(comps, 10); table.remove(comps, 6) end
	put(K .. "TemplateResource", WBT, { name = "Craftingstation_Workbench", components = comps })
	if not o.no_fire then put(K .. "TemplateResource", FIRE, { components = { { type = K .. "VfxComponent", value = { attachmentOffset = off(0, 1.9, 0) } }, { type = K .. "VfxComponentResource", value = { vfx = "f" } }, { type = K .. "AudioComponent", value = { offset = off(0, 0, 0) } }, { type = K .. "AudioResourceComponent", value = { soundContainer = "s" } }, { type = K .. "Other", value = {} } } }) end
	if not o.no_bench then put("keen::ItemInfo", WB, { itemId = { value = fnv(WB) }, equipment = { placedEntity = WBT, cursorModel = "wbm", placementAABBmin = v3(-1, 0, -1), placementAABBmax = v3(1, 1, 1), placementColliders = { box() } }, itemLevelRange = {}, iconModel = "wbm" }) end
	local function known() local k = { entries = { { start = 0, count = 2 } }, keys = {}, values = {} } for _, id in ipairs({ fnv(WB), 42 }) do insert(k.keys, { id = { value = id } }); insert(k.values, { id = { id = { value = id } } }) end return k end
	put("keen::GameKnowledgeResource", "r", { playerKnowledge = known(), worldKnowledge = known() })
	put("keen::ItemRegistryResource", "r", { itemRefs = {}, dbgNames = {} })
	local recipes = { { debugName = "Weapon_ScrappySword_T1_Grassland", recipeId = { value = 42 }, workshopId = { value = 1103055054 }, output = { {} }, input = { { itemStack = {}, inputItemCategory = {} } }, completionRequirementQuery = {}, knowledgeRequirement = {} } }
	if o.no_recipe then recipes = {} end
	put("keen::RecipeRegistryResource", "r", { recipes = recipes })
	local shops = { { workshopId = { value = 1103055054 } } }; if not o.alone then insert(shops, { workshopId = { value = fnv(ARM) } }); if NEW then insert(shops, { workshopId = { value = fnv(OWN) } }) end end
	KINDLING = NEW and { workshop = G.workshop, prop = G.crafting_prop, counts = not o.no_room } or nil
	put("keen::WorkshopRegistryResource", "r", { workshops = shops })
	local function set(...) return { recipeSetId = NONE, label = NONE, entries = { ... } } end
	local menu = { workshops = { { value = 1103055054 } }, trees = { { groups = { { groupId = "b", sets = { set({ value = 42 }) } } } } } }
	if not o.alone then insert(menu.workshops, { value = fnv(ARM) }); insert(menu.trees, { groups = { { groupId = o.old_menu and "old" or SPRING, sets = { set(), set({ value = 7 }) } }, { groupId = "z", sets = { set() } } } }) end
	local tags, written = {}, 0
	if not o.server then
		put("keen::FbUiBundle", "r", { menu = { crafting = { recipes = menu } } }); put("keen::UiTextureResource", WB, { data = {}, size = {}, format = "BC7" }); put("keen::RenderModel", "wbm", {}); if not o.no_model then put("keen::RenderModel", G.model, {}) end
		put("keen::LocaTagCollectionResource", "r", { keenglishData = { hash = "h" } })
	end
	loader = { is_server = o.server or false }
	buffer = { create = function() return { write_string = function() end, write_resource = function(_, _, d) written = #d.tags end } end, wrap = function(x) return x end }
	image = { decode = function(p) return { width = p, height = p, get_pixel = function() end } end, create = function() return { set_pixel = function() end } end, encode_texture = function() return { to_string = function() return "" end } end }
	game = { guid = { hash = fnv, from_content_hash = function(h) return h end }, types = { get_by_qualified_name = function(n) return n:find("^keen::") end }, assets = {
		get_resource = function(g, k) return res[k] and res[k][g] end, get_resources_by_type = function(k) return by[k] or {} end,
		create_resource = function(d, k, g) assert(not (res[k] and res[k][g]), "made twice: " .. g); return put(k, g, copy(d)) end, create_content = function() return "c" end,
		get_content = function() return { read_data = function() return { read_resource = function() return { tags = tags } end } end } end } }
	package.loaded.emf_content = nil; package.loaded.icon_forge = nil
	package.preload.icon_forge = function() if o.no_icon then error("no picture") end return { 256, 128, 64, 32, 16, 8, 4, 2, 1 } end
	local ok, err = pcall(dofile, SCRIPT); if ok then require("emf_content").finish() end
	print = say
	return { ok = ok, err = err, out = out, res = res, recipes = recipes, menu = menu, tags = tags, written = written, tpl = res[K .. "TemplateResource"][G.template], item = res["keen::ItemInfo"] and res["keen::ItemInfo"][G.item] }
end
local function part(r, name) for _, c in ipairs(r.tpl.data.components) do if c.type == "keen::ecs::" .. name then return c.value end end end
local function text(r, g) for _, t in ipairs(r.tags) do if t.id.value == fnv(g) then return t.text end end end
local n = 0
local function check(name, o, f) local r = play(o); assert(r.ok, name .. ": " .. tostring(r.err)); local ok, e = pcall(f, r); if not ok then say("FAIL " .. name .. ": " .. tostring(e)); for _, l in ipairs(r.out) do say("   " .. l) end os.exit(1) end n = n + 1; say("ok   " .. name .. (r.out[1] and "   [" .. r.out[1]:sub(1, 90) .. "]" or "")) end
local function opens(r) assert(part(r, "Crafting").workshop == OWN and part(r, "Crafting").workshopId.value == fnv(OWN)); assert(part(r, "CraftingInteraction").workshop == OWN and part(r, "CraftingInteraction").workshopId.value == fnv(OWN))
	local c = part(r, "RequiredCraftingProp"); if KINDLING and KINDLING.counts then assert(c.type == G.crafting_prop and c.craftingPropId.value == fnv(G.crafting_prop)) else assert(not c) end end
local function last(r) return r.recipes[#r.recipes] end

check("in the pack", {}, function(r)
	assert(#r.out == 0); opens(r); assert(r.item.data.equipment.placedEntity == G.template and r.item.data.equipment.cursorModel == G.model); assert(part(r, "ModelResource").model == G.model)
	local c = part(r, "ColliderResourceComponent").colliders[1]; assert(#c.dataArray == 10 and #c.joltObjects[1].shapeIndexList == 10 and c.joltObjects[1].shapeIndexList[10] == 9 and c.dataArray[1].value.offset.x == -.34 and c.dataArray[10].value.offset.x == .875)
		local t = part(r, "ActiveNpcTarget"); assert(t.targetOffset.localOffset.z == -1 and t.targetOffset.orientationOffset.y == 1 and t.targetOffset.orientationOffset.w == 0); for _, o in ipairs(t.interactionOffsets) do assert(o.positionOffset.z < 0) end   -- in front = -z
		local e = r.item.data.equipment; assert(e.placementAABBmin.z == -.69 and e.placementAABBmax.z == .77 and math.abs(e.placementColliders[1].dataArray[1].value.offset.z - .04) < 1e-9 and part(r, "UiOffsets").interactionPromptOffset.localOffset.z == -.3 and part(r, "VfxComponent").attachmentOffset.localOffset.z == .185)
	assert(part(r, "VfxComponent").attachmentOffset.localOffset.y == .82 and part(r, "AudioResourceComponent") and not part(r, "Other")); assert(part(r, "ActiveNpcTarget").npcType == "TownFolk")
	local g = r.menu.trees[2].groups[1]; assert(#g.sets == 3 and #g.sets[1].entries == 0 and #g.sets[2].entries == 1 and g.sets[2].entries[1].value == fnv(G.recipe) and g.sets[2].label == G.heading_label and g.sets[3].entries[1].value == 7)
	assert(last(r).workshopGuid == ARM and #last(r).input == 4 and last(r).output[1].itemRef == G.item); assert(text(r, G.name) == "Flameguard Forge" and text(r, G.heading_label) and text(r, G.description) and r.written == #r.tags)
	local bench = r.res["keen::ecs::TemplateResource"][WBT].data.components; for _, c in ipairs(bench) do if c.type == "keen::ecs::ModelResource" then assert(c.value.model == "wbm") end end   -- the game's own stays as it is
	local fire = r.res["keen::ecs::TemplateResource"][FIRE].data.components[1]; assert(fire.value.attachmentOffset.localOffset.y == 1.9)
end)
check("dedicated server", { server = true }, function(r) opens(r); assert(#r.out == 0 and part(r, "ModelResource").model == G.model and last(r).workshopGuid == ARM and #r.tags == 0) end)
check("without the Armourer", { alone = true }, function(r) assert(not part(r, "Crafting") and not part(r, "InteractionOfferRuntime") and not part(r, "ActiveNpcTarget")); assert(#r.menu.trees[1].groups[1].sets[1].entries == 2 and last(r).workshopId.value == 1103055054) end)
check("model not made", { no_model = true }, function(r) opens(r); assert(part(r, "ModelResource").model == "wbm" and #part(r, "ColliderResourceComponent").colliders[1].dataArray == 1 and r.item.data.equipment.cursorModel == "wbm" and not part(r, "VfxComponent")) end)
check("no brazier", { no_fire = true }, function(r) opens(r); assert(#r.out == 1 and r.item and #r.recipes == 2) end)
check("no picture", { no_icon = true }, function(r) opens(r); assert(#r.out == 1 and #r.recipes == 2) end)
check("no Blacksmith's recipe", { no_recipe = true }, function(r) opens(r); assert(r.item and #r.out == 1) end)
check("Workbench changed", { changed = true }, function(r) opens(r); assert(r.item and r.tpl and #r.recipes == 2 and #r.out >= 3) end)
check("another menu", { old_menu = true }, function(r) assert(#r.menu.trees[2].groups[1].sets == 3) end)
check("no Workbench", { no_bench = true }, function(r) assert(not r.tpl and not r.item and #r.recipes == 1 and #r.out == (NEW and 2 or 1)) end)
if NEW then check("no room among the crafting props", { no_room = true }, function(r) opens(r); assert(#r.out == 0) end) end
say(n .. " situations passed")
