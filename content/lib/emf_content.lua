-- emf_content.lua: helpers for EML content mods built by EMF (docs/modding/content.md, "The helper").
-- Copy this file into your mod's src folder and load it with:   local content = require("emf_content")
-- Everything here edits the game's data while EMF builds content at start; nothing is changed on disk.
--
-- The rules that keep players' saves safe:
-- * GUIDs are FIXED FOREVER: a save stores items, recipes and placed objects by id (FNV-1a of the GUID). Pick new GUIDs
--   once (any GUID generator) and never change them; never delete something a released version added.
-- * Every player in a world, and the dedicated server, needs the mod. A world loaded without it drops what the mod
--   added (placed objects vanish on the next save, items from inventories).
-- * The game's UI data (the crafting menu, icons, text) only exists in the game, not on the dedicated server: these
--   helpers skip it there (loader.is_server).
local M = {}

M.version = 1

local function fail(fmt, ...) error("emf_content: " .. string.format(fmt, ...), 3) end

-- FNV-1a-32 of a text, as the game hashes its own ids and EMF its custom E prompt words.
function M.fnv1a(text)
	local h = 2166136261
	for i = 1, #text do
		h = h ~ text:byte(i)
		h = (h * 16777619) & 0xFFFFFFFF
	end
	return h
end

-- The loca id EMF gives an E prompt's own words (EMF API v25 EmfOffer.text, Lua emf.offer{text = ...}).
function M.verb_id(words) return M.fnv1a("emf.verb:" .. words) end

-- The id of a GUID (ItemId, RecipeId, ...).
function M.id(guid) return game.guid.hash(guid) end

-- ---- text ----

local keenglish = nil  -- the English loca table, read once and written back by M.finish()

local function loca()
	if keenglish then return keenglish end
	local collection = game.assets.get_resources_by_type("keen::LocaTagCollectionResource")[1].data
	local content = game.assets.get_content(game.guid.from_content_hash(collection.keenglishData.hash))
	keenglish = {collection = collection, data = content:read_data():read_resource("keen::LocaTagCollectionResourceData")}
	-- the ids, read once: reading them again for every text took minutes in a pack with a thousand items. nil when the
	-- table is not sorted (then add_text looks through it as it did)
	local ids = {}
	for i, tag in ipairs(keenglish.data.tags) do
		ids[i] = tag.id.value
		if i > 1 and ids[i] < ids[i - 1] then ids = nil break end
	end
	keenglish.ids = ids
	return keenglish
end

-- Adds text under a loca id (the game falls back to English for every language). Game only: does nothing on the
-- dedicated server. Call M.finish() once at the end of your mod.lua.
function M.add_text(id, text)
	if loader.is_server then return end
	local tags = loca().data.tags
	local ids = keenglish.ids
	if ids then
		local lo, hi = 1, #ids + 1  -- the first id that is not smaller
		while lo < hi do
			local mid = (lo + hi) // 2
			if ids[mid] < id then lo = mid + 1 else hi = mid end
		end
		if ids[lo] == id then
			local there = tags[lo].text
			if there == text then return end
			fail("the loca id 0x%08x is taken by %q", id, there)
		end
		table.insert(ids, lo, id)
		table.insert(tags, lo, {id = {value = id}, text = text, arguments = {}, genericArguments = 0})
		return
	end
	local at = #tags + 1
	for i, tag in ipairs(tags) do
		if tag.id.value == id then
			if tag.text == text then return end
			fail("the loca id 0x%08x is taken by %q", id, tag.text)
		end
		if tag.id.value > id then at = i break end
	end
	table.insert(tags, at, {id = {value = id}, text = text, arguments = {}, genericArguments = 0})
end

-- Words for an E prompt of your own (emf.offer{text = words}): the game then shows them for everyone with the mod.
function M.add_prompt_words(words) M.add_text(M.verb_id(words), words) end

-- Writes the text back. Call it once, after your last M.add_* call.
function M.finish()
	M._write_knowledge()
	if loader.is_server or not keenglish then return end
	local buf = buffer.create()
	buf:write_resource("keen::LocaTagCollectionResourceData", keenglish.data)
	keenglish.collection.keenglishData.hash = game.assets.create_content(buf)
	keenglish = nil
end

-- ---- knowledge ----
-- The game keeps what a player knows ("has had this item", "has crafted this recipe") and what a world knows in two
-- static hash maps of keen::GameKnowledgeResource: playerKnowledge (16384 buckets) and worldKnowledge (8192). Each
-- bucket i is {start, count} into keys and values, which are stored bucket after bucket; a key's bucket is
-- key & (buckets - 1). Every vanilla ItemId and RecipeId has a player entry. A new item or recipe gets a copy of its
-- source's entry, both sides (the server keeps the flags).


-- true, or false and why, when the map is not laid out as above (the game changed: nothing is inserted then).
function M._knowledge_check(map)
	local n = #map.entries
	if n == 0 or n & (n - 1) ~= 0 then return false, "the bucket count is not a power of two" end
	if #map.keys ~= #map.values then return false, "keys and values differ in number" end
	local at = 0
	for b = 1, n do
		local e = map.entries[b]
		if e.start ~= at then return false, string.format("bucket %d's start is %d, expected %d", b - 1, e.start, at) end
		for i = at + 1, at + e.count do
			if map.keys[i].id.value & (n - 1) ~= b - 1 then
				return false, string.format("key 0x%08x is in bucket %d", map.keys[i].id.value, b - 1)
			end
		end
		at = at + e.count
	end
	if at ~= #map.keys then return false, "the buckets do not hold every key" end
	return true
end

local function knowledge_find(map, key)
	local e = map.entries[(key & (#map.entries - 1)) + 1]
	for i = e.start + 1, e.start + e.count do
		if map.keys[i].id.value == key then return i end
	end
	return nil
end

-- Copies the entry of from_key under new_key. false when from_key has no entry (nothing changed).
function M._knowledge_copy(map, from_key, new_key)
	local src = knowledge_find(map, from_key)
	if not src then return false end
	if knowledge_find(map, new_key) then fail("the knowledge id 0x%08x is taken (a GUID used twice?)", new_key) end
	local n = #map.entries
	local b = (new_key & (n - 1)) + 1
	local e = map.entries[b]
	local at = e.start + e.count + 1
	table.insert(map.keys, at, {id = {value = new_key}})
	table.insert(map.values, at, map.values[src])  -- EML inserts a copy
	map.values[at].id = {id = {value = new_key}}
	e.count = e.count + 1
	for i = b + 1, n do
		local x = map.entries[i]
		x.start = x.start + 1
	end
	return true
end

-- The table as this mod sees it: which place (in the game's own order) holds a key, and the entries still to be
-- written. Every new entry moves the start of all buckets behind it; done one by one that was up to 16384 writes per
-- item and recipe (ten minutes in a pack with a thousand of them), so M.finish() writes them all in one pass.
local gathered = {}

local function gather(which, map)
	local g = {map = map, place = {}, new = {}, count = #map.entries}
	for i, k in ipairs(map.keys) do
		local v = k.id.value
		if not g.place[v] then g.place[v] = i end
	end
	gathered[which] = g
	return g
end

local function gather_copy(g, from_key, new_key)
	local src = g.place[from_key]
	if not src then return false end
	if g.place[new_key] then fail("the knowledge id 0x%08x is taken (a GUID used twice?)", new_key) end
	g.place[new_key] = src  -- a copy of a copy is a copy of the first
	g.new[#g.new + 1] = {key = new_key, src = src, bucket = (new_key & (g.count - 1)) + 1, order = #g.new}
	return true
end

-- Writes the gathered entries: each at the end of its bucket, in the order they came. M.finish() calls it.
function M._write_knowledge()
	for _, which in ipairs({"playerKnowledge", "worldKnowledge"}) do
		local g = gathered[which]
		if g and #g.new > 0 then
			local map, new = g.map, g.new
			table.sort(new, function(a, b)
				if a.bucket ~= b.bucket then return a.bucket < b.bucket end
				return a.order < b.order
			end)
			-- from the front: `done` entries are in already, all of them before this one
			local places = {}  -- where the ones that are in stand, by the game's own order (rising)
			local starts, counts, added = {}, {}, {}
			for _, x in ipairs(new) do added[x.bucket] = (added[x.bucket] or 0) + 1 end
			for b = new[1].bucket, g.count do
				local e = map.entries[b]
				starts[b], counts[b] = e.start, e.count
			end
			for done, x in ipairs(new) do
				local own = starts[x.bucket] + counts[x.bucket]  -- the last old key of the bucket (0: before the first)
				local at = own + done
				local lo, hi = 1, #places + 1  -- how many of those that are in stand before the source
				while lo < hi do
					local mid = (lo + hi) // 2
					if places[mid] < x.src then lo = mid + 1 else hi = mid end
				end
				table.insert(map.keys, at, {id = {value = x.key}})
				table.insert(map.values, at, map.values[x.src + lo - 1])  -- EML inserts a copy
				map.values[at].id = {id = {value = x.key}}
				places[#places + 1] = own
			end
			local before = 0
			for b = new[1].bucket, g.count do
				local n = added[b] or 0
				if before > 0 then map.entries[b].start = starts[b] + before end
				if n > 0 then map.entries[b].count = counts[b] + n end
				before = before + n
			end
		end
		gathered[which] = nil
	end
end

M._checked = {}  -- per table: true (checked, fine) or false (laid out otherwise: no entries are added)

-- Copies from_key's entry under new_key in table `which`: true when copied; false and "missing" when from_key has
-- none, false and "layout" when the table is not laid out as expected (a game update: only the entries are skipped,
-- with one warning; the "new" mark and item unlocks are what they cost).
local function copy_knowledge(which, from_key, new_key)
	local g = gathered[which]
	if g then
		if not gather_copy(g, from_key, new_key) then return false, "missing" end
		return true
	end
	if M._checked[which] == false then return false, "layout" end
	local res = game.assets.get_resources_by_type("keen::GameKnowledgeResource")[1]
	local map = res and res.data and res.data[which]
	if M._checked[which] == nil then
		local ok, why = false, "the game has no such table"
		if map then ok, why = M._knowledge_check(map) end
		M._checked[which] = ok
		if not ok then
			print(string.format("emf_content: the game's %s table is not laid out as this helper expects (%s): new items "
				.. "and recipes get no entries in it (update emf_content.lua)", which, why))
		end
	end
	if not M._checked[which] then return false, "layout" end
	if not gather_copy(gather(which, map), from_key, new_key) then return false, "missing" end
	return true
end

-- An item's entries: the player's "has had it" flag and, when the source item has one, the world's.
function M._item_knowledge(from_id, new_id)
	local ok, why = copy_knowledge("playerKnowledge", from_id, new_id)
	if not ok and why == "missing" then
		print(string.format("emf_content: item 0x%08x has no knowledge entry to copy: 0x%08x gets none", from_id, new_id))
	end
	copy_knowledge("worldKnowledge", from_id, new_id)
end

-- ---- items ----

local function item_registry() return game.assets.get_resources_by_type("keen::ItemRegistryResource")[1].data end

-- Adds an item copied from another (its model, icon, animations and perks), then your changes.
--   guid, name_guid: fixed GUIDs of your own; debug_name: what EMF's "items" and "give" use; name: what players see;
--   clone_of: the source item's GUID; edit(item): optional changes to the copy (fields of keen::ItemInfo);
--   level: the item's level (a number, or {min, max}). Set it for gear you craft: a loot item's range is wide (the
--   Bronze Sword: 1 to 55) and a craft picks a level inside it; the game's crafted items have one level (its own
--   crafting weapons: 3). nil keeps the copied item's range;
--   description_guid, description: optional, a text of your own instead of the copied item's.
-- Returns the item's id.
function M.add_item(def)
	for _, k in ipairs({"guid", "name_guid", "debug_name", "name", "clone_of"}) do
		if not def[k] then fail("add_item: %s is missing", k) end
	end
	if (def.description == nil) ~= (def.description_guid == nil) then
		fail("add_item: description and description_guid go together")
	end
	if (def.hint == nil) ~= (def.hint_guid == nil) then fail("add_item: hint and hint_guid go together") end
	local src = game.assets.get_resource(def.clone_of, "keen::ItemInfo")
	if not src then fail("add_item: no item %s to copy (the game changed?)", def.clone_of) end
	local item = game.assets.create_resource(src.data, "keen::ItemInfo", def.guid, 0).data
	local id = M.id(def.guid)
	item.itemId = {value = id}
	item.objectId = def.guid
	item.name = def.name_guid
	if def.description_guid then item.description = def.description_guid end
	if def.hint_guid then item.acquisitionHint = def.hint_guid end
	item.debugName = def.debug_name
	if def.level then
		local lo, hi = def.level, def.level
		if type(def.level) == "table" then lo, hi = def.level[1], def.level[2] or def.level[1] end
		if type(lo) ~= "number" or type(hi) ~= "number" or lo < 1 or hi < lo then
			fail("add_item: level is a number of at least 1, or {min, max} with min <= max")
		end
		item.itemLevelRange.minLevel = math.floor(lo)
		item.itemLevelRange.maxLevel = math.floor(hi)
	end
	if def.edit then def.edit(item) end
	if not loader.is_server then  -- the icon (a UiTextureResource under the item's own GUID) and the name
		local icon = game.assets.get_resource(def.icon_of or def.clone_of, "keen::UiTextureResource")
		if not icon then fail("add_item: no icon on %s", def.icon_of or def.clone_of) end
		game.assets.create_resource(icon.data, "keen::UiTextureResource", def.guid, 0)
		M.add_text(M.id(def.name_guid), def.name)
		if def.description then M.add_text(M.id(def.description_guid), def.description) end
		if def.hint then M.add_text(M.id(def.hint_guid), def.hint) end
	end
	local reg = item_registry()
	table.insert(reg.itemRefs, def.guid)
	table.insert(reg.dbgNames, def.debug_name)
	M._item_knowledge(src.data.itemId.value, id)  -- "has had it" (a recipe's unlock = {item = ...} reads it)
	return id
end

-- Gives an item added with add_item a picture of its own instead of the copied item's.
--   levels: the bytes of PNG files, largest first: square, each half the one before, down to 1x1 (256 to 1 for the
--   game's own item pictures). They are stored in the copied picture's format.
function M.set_icon(item_guid, levels)
	if loader.is_server then return end
	local res = game.assets.get_resource(item_guid, "keen::UiTextureResource")
	if not res then fail("set_icon: no icon on %s (add the item first)", item_guid) end
	if type(levels) ~= "table" or #levels < 1 then fail("set_icon: levels is a list of PNG files' bytes") end
	local tex = res.data
	local chain, first, last = buffer.create(), nil, nil
	for i, png in ipairs(levels) do
		local img = image.decode(buffer.wrap(png), "png")
		if img.width ~= img.height then fail("set_icon: level %d is %dx%d, not square", i, img.width, img.height) end
		if last and img.width * 2 ~= last and not (img.width == 1 and last == 1) then
			fail("set_icon: level %d is %d wide: each level is half the one before", i, img.width)
		end
		first, last = first or img.width, img.width
		if img.width < 4 then  -- one block, as the game stores such a level
			local big = image.create(4, 4)
			for y = 0, 3 do
				for x = 0, 3 do big:set_pixel(x, y, img:get_pixel(x % img.width, y % img.height)) end
			end
			img = big
		end
		chain:write_string(image.encode_texture(img, tex.format):to_string())
	end
	tex.data.hash = game.assets.create_content(chain)
	tex.size.x, tex.size.y = first, first
	tex.levelCount = #levels
end

-- ---- placeable objects ----

local ZERO_GUID = "00000000-0000-0000-0000-000000000000"

-- The parts that make a vanilla object a crafting station that villagers use (strip them from a Workbench copy).
M.STATION_PARTS = {"keen::ecs::Crafting", "keen::ecs::CraftingInteraction", "keen::ecs::ClientCraftingInteraction",
	"keen::ecs::RequiredCraftingProp", "keen::ecs::ActiveNpcTarget"}
-- The parts of the game's E prompt on an object. Without them the object is a plain decoration, and a Lua mod can put
-- its own prompt on a placed one (emf.offer refuses an entity that has the game's).
M.PROMPT_PARTS = {"keen::ecs::InteractionOfferRuntime", "keen::ecs::ClientInteractionOffer",
	"keen::ecs::CheckPlayerInRange"}

-- Adds an object players place in their base: a copy of a vanilla object's template (its model, collider and
-- behaviour) without the parts you strip, and a copy of the item that places it.
--   guid, name_guid, debug_name, name, level, description_guid, description, edit: as add_item (the item);
--   template_guid: the object's fixed GUID (saves store placed objects by it);
--   clone_of: the vanilla placing item's GUID (the Workbench: 2f04a05f-697d-489b-a32f-76bb3439f5bc);
--   strip = {component type names, or lists of them}: removed from the copy, e.g. {M.STATION_PARTS, M.PROMPT_PARTS};
--   a name the template does not have is an error; edit_template(template): optional changes to the copy
--   (keen::ecs::TemplateResource).
-- Saved when placed inside a base; picking it up gives the item back. Returns the item's id.
function M.add_placeable(def)
	for _, k in ipairs({"guid", "template_guid", "name_guid", "debug_name", "name", "clone_of"}) do
		if not def[k] then fail("add_placeable: %s is missing", k) end
	end
	local isrc = game.assets.get_resource(def.clone_of, "keen::ItemInfo")
	if not isrc then fail("add_placeable: no item %s to copy (the game changed?)", def.clone_of) end
	local from_tpl = isrc.data.equipment.placedEntity
	if not from_tpl or from_tpl == ZERO_GUID then
		fail("add_placeable: the item %s places nothing (pick an item that places an object)", def.clone_of)
	end
	local tsrc = game.assets.get_resource(from_tpl, "keen::ecs::TemplateResource")
	if not tsrc then fail("add_placeable: no template %s to copy (the game changed?)", from_tpl) end
	local strip, found = {}, {}
	for _, name in ipairs(def.strip or {}) do
		if type(name) == "table" then  -- a list of names (M.STATION_PARTS)
			for _, n in ipairs(name) do strip[n] = true end
		else
			strip[name] = true
		end
	end
	for _, c in ipairs(tsrc.data.components) do
		if strip[c.type] then found[c.type] = true end
	end
	for name in pairs(strip) do  -- a name that is no component type is a typo; a real one the copy lacks is only noted
		if not found[name] then  -- (the dedicated server's data may not carry the game-only parts)
			if not game.types.get_by_qualified_name(name) then
				fail("add_placeable: %s is not a component type (a typo?)", name)
			end
			print(string.format("emf_content: add_placeable: the template %s has no part %s: nothing to remove",
				tostring(tsrc.data.name), name))
		end
	end
	local tpl = game.assets.create_resource(tsrc.data, "keen::ecs::TemplateResource", def.template_guid, 0).data
	tpl.name = def.debug_name
	for i = #tpl.components, 1, -1 do
		if strip[tpl.components[i].type] then table.remove(tpl.components, i) end
	end
	if def.edit_template then def.edit_template(tpl) end
	local item_def = {}
	for k, v in pairs(def) do item_def[k] = v end
	item_def.edit = function(item)
		item.equipment.placedEntity = def.template_guid
		if def.edit then def.edit(item) end
	end
	return M.add_item(item_def)
end

-- ---- recipes ----

-- keen::KnowledgeQueryData enums, as numbers (EML takes either): compareOperator 2 = Equals, type 3 = SimpleFlag
local EQUALS, SIMPLE_FLAG = 2, 3
local ALWAYS_TRUE_QUERY = 2667184195

local function recipe_registry() return game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data end

local recipe_at = {}  -- debugName -> its place in the list (new ones come at the end, so it stays)

local function find_recipe(debug_name)
	local recipes = recipe_registry().recipes
	local at = recipe_at[debug_name]
	if at and recipes[at] and recipes[at].debugName == debug_name then return recipes[at] end
	for i, r in ipairs(recipes) do
		if r.debugName == debug_name then
			recipe_at[debug_name] = i
			return r
		end
	end
	return nil
end

-- The crafting menu's tree of a workshop (0: the player's own crafting). Game only.
local function menu_tree(workshop)
	local col = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting.recipes
	for i, w in ipairs(col.workshops) do
		if w.value == workshop then return col.trees[i] end
	end
	return nil
end

-- The menu's groups of a workshop with their sets and recipes (to pick a place for yours). Game only.
function M.menu_groups(workshop)
	local out = {}
	if loader.is_server then return out end
	local tree = menu_tree(workshop or 0)
	if not tree then return out end
	for _, g in ipairs(tree.groups) do
		local sets = {}
		for _, s in ipairs(g.sets) do sets[#sets + 1] = #s.entries end
		out[#out + 1] = {group = g.groupId, sets = sets}
	end
	return out
end

-- Adds a recipe, listed in the crafting menu.
--   guid: fixed; debug_name; output = {guid, count}; inputs = {{guid, count}, ...} (1 to 8, as the game's own);
--   like: a vanilla recipe's debugName whose settings (station, unlock, duration) are copied (default: the campfire,
--   own crafting, known once you have had wood logs);
--   unlock: "always", {item = guid} (once the player has had that item) or nil (the copied recipe's);
--   menu = {group = "<groupId GUID>", set = 1}: where it is listed, at the end of that set (see M.menu_groups); nil:
--   right after the copied recipe;
--   workshop: the GUID of a workshop added with add_workshop, instead of the copied recipe's (menu is then needed).
-- Returns the recipe's id.
function M.add_recipe(def)
	for _, k in ipairs({"guid", "debug_name", "output", "inputs"}) do
		if not def[k] then fail("add_recipe: %s is missing", k) end
	end
	if #def.inputs < 1 or #def.inputs > 8 then fail("add_recipe: 1 to 8 inputs") end
	if def.workshop and not def.menu then fail("add_recipe: a recipe in a workshop of your own needs menu = {group = ...}") end
	local unlock = def.unlock
	if unlock ~= nil and unlock ~= "always" and not (type(unlock) == "table" and type(unlock.item) == "string") then
		fail('add_recipe: unlock is "always", {item = "<item GUID>"} or nil (the copied recipe\'s), not %s',
			tostring(unlock))
	end
	local like = def.like or "Consumable_Tool_Campfire_PK"
	local source = find_recipe(like)
	if not source then fail("add_recipe: no recipe %s to copy (the game changed?)", like) end
	local recipes = recipe_registry().recipes
	table.insert(recipes, source)
	local r = recipes[#recipes]
	local id = M.id(def.guid)
	r.recipeGuid = def.guid
	r.recipeId = {value = id}
	r.debugName = def.debug_name
	if def.workshop then
		r.workshopGuid = def.workshop
		r.workshopId = {value = M.id(def.workshop)}
	end
	while #r.output > 1 do table.remove(r.output) end
	r.output[1].itemRef = def.output[1]
	r.output[1].item = {value = M.id(def.output[1])}
	r.output[1].count = def.output[2] or 1
	while #r.input > 1 do table.remove(r.input) end
	local template = r.input[1]
	for i, inp in ipairs(def.inputs) do
		if i > 1 then table.insert(r.input, template) end
		local slot = r.input[i]
		slot.itemStack.itemRef = inp[1]
		slot.itemStack.item = {value = M.id(inp[1])}
		slot.itemStack.count = inp[2] or 1
		slot.inputItemCategory.categoryRef = "00000000-0000-0000-0000-000000000000"
		slot.inputItemCategory.category = {value = 0}
		slot.inputItemCategory.count = 0
	end
	r.requiresSheltered = def.sheltered or false
	local done = r.completionRequirementQuery  -- "crafted once", per recipe: the game's own pattern on the new id
	done.knowledgeOrQueryId = {value = id}
	done.compareValue = 2
	done.compareOperator = EQUALS
	done.type = SIMPLE_FLAG
	done.isExplicitPlayerKnowledgeQuery = true
	local ok, why = copy_knowledge("playerKnowledge", source.recipeId.value, id)  -- that flag's entry
	if not ok and why == "missing" then
		print(string.format("emf_content: recipe %s has no knowledge entry to copy: %s is not marked crafted", like,
			def.debug_name))
	end
	local req = r.knowledgeRequirement
	if unlock == "always" then  -- all zero, as the club's and the bow's
		req.knowledgeOrQueryId = {value = 0}
		req.compareValue = 0
		req.compareOperator = 0
		req.type = 0
		req.isExplicitPlayerKnowledgeQuery = false
	elseif unlock then  -- once this player has had the item (the wood axe's pattern on stone)
		req.knowledgeOrQueryId = {value = M.id(unlock.item)}
		req.compareValue = 1
		req.compareOperator = EQUALS
		req.type = SIMPLE_FLAG
		req.isExplicitPlayerKnowledgeQuery = true
	end
	if not loader.is_server then
		local workshop = r.workshopId and r.workshopId.value or 0
		local tree = menu_tree(workshop)
		if not tree then fail("add_recipe: the crafting menu has no tree for workshop %d", workshop) end
		local placed = false
		if def.menu then  -- the group named, its set 1 or the set named, at the end
			for _, g in ipairs(tree.groups) do
				if g.groupId == def.menu.group then
					local set = g.sets[def.menu.set or 1]
					if not set then fail("add_recipe: the group %s has no set %d", def.menu.group, def.menu.set or 1) end
					table.insert(set.entries, {value = id})
					placed = true
					break
				end
			end
		else  -- right after the copied recipe, in its set
			for _, g in ipairs(tree.groups) do
				for _, s in ipairs(g.sets) do
					for i, e in ipairs(s.entries) do
						if not placed and e.value == source.recipeId.value then
							table.insert(s.entries, i + 1, {value = id})
							placed = true
						end
					end
				end
			end
		end
		if not placed then
			fail("add_recipe: %s in workshop %d", def.menu and ("no menu group " .. tostring(def.menu.group))
				or ("the menu does not list " .. like), workshop)
		end
	end
	return id
end

-- ---- perks and drops ----

-- Sets an item's perks (inside add_item's edit): up to as many GUIDs of the game's keen::Perk as the item has slots;
-- the rest are emptied. A crafted item only gets its record's rarity when enough slots are filled (Uncommon 2,
-- Rare 3, Epic 4, Legendary 5); the rarity also decides how many of them show.
function M.set_perks(item, perks)
	if #perks > #item.perkReferences then fail("set_perks: %d perks for %d slots", #perks, #item.perkReferences) end
	for i = 1, #item.perkReferences do
		local guid = perks[i] or ZERO_GUID
		item.perkReferences[i] = guid
		item.perkIds[i].value = guid == ZERO_GUID and 0 or M.id(guid)
	end
end

-- The first group with stacks in it, looked for level by level down the groups' own groups.
local function group_with_stacks(groups)
	for i = 1, #groups do
		if #groups[i].stacks > 0 then return groups[i] end
	end
	for i = 1, #groups do
		local found = group_with_stacks(groups[i].groups)
		if found then return found end
	end
end

local function set_stack(st, item, chance, count, weight)
	st.itemRef = item
	st.item.value = M.id(item)
	st.countMin, st.countMax = count[1], count[2] or count[1]
	st.spawnProbability, st.weight = chance, weight or 1
	st.lootLabelsId.value = 0
end

-- Makes an enemy drop items: a group of its own in the enemy's drop record, without loot labels (so in every biome).
--   record: the GUID of the enemy's keen::ecs::DefaultInventoryResource; chance: 0 to 1 per kill;
--   items = {{guid, weight}, ...}: one item drops with the chance; of several, one is picked by weight (default 1);
--   count = {min, max}: how many of it (default 1). A rolled rarity (generateRarity) is rolled per drop.
--   A record without groups gets a single item as one more stack of its own list.
function M.add_drop(def)
	for _, k in ipairs({"record", "chance", "items"}) do
		if not def[k] then fail("add_drop: %s is missing", k) end
	end
	if def.chance <= 0 or def.chance > 1 then fail("add_drop: chance is above 0 and at most 1") end
	if #def.items < 1 then fail("add_drop: no items") end
	local inv = game.assets.get_resource(def.record, "keen::ecs::DefaultInventoryResource")
	if not inv then fail("add_drop: no drop record %s (the game changed?)", def.record) end
	local root = inv.data.rootGroup
	local groups, count = root.groups, def.count or {1, 1}
	local from = group_with_stacks(groups)
	if not from then
		if #def.items > 1 or root.isSelector or #root.stacks < 1 then fail("add_drop: the drop record %s has no group to copy", def.record) end
		table.insert(root.stacks, root.stacks[1])
		set_stack(root.stacks[#root.stacks], def.items[1][1], def.chance, count)
		return
	end
	table.insert(groups, from)
	local g = groups[#groups]
	g.isSelector = #def.items > 1
	g.groups = {}
	g.lootLabels.labels = {}
	g.lootLabels.childGroups = {}
	while #g.stacks > 1 do table.remove(g.stacks) end
	for i = 2, #def.items do table.insert(g.stacks, g.stacks[1]) end
	for i, it in ipairs(def.items) do set_stack(g.stacks[i], it[1], def.chance, count, it[2]) end
end

-- ---- workshops and craftspeople ----

local function set_requirement(req, unlock, what)
	if unlock == nil or unlock == "always" then
		req.knowledgeOrQueryId = {value = 0}
		req.compareValue = 0
		req.compareOperator = 0
		req.type = 0
		req.isExplicitPlayerKnowledgeQuery = false
	elseif type(unlock) == "table" and type(unlock.item) == "string" then
		req.knowledgeOrQueryId = {value = M.id(unlock.item)}
		req.compareValue = 1
		req.compareOperator = EQUALS
		req.type = SIMPLE_FLAG
		req.isExplicitPlayerKnowledgeQuery = false  -- as every roster entry of the game: the server checks it when the person is placed
	else
		fail('%s: unlock is "always" or {item = "<item GUID>"}', what)
	end
end

-- Adds a workshop of your own: a crafting menu that only your recipes are in (add_recipe's workshop).
--   guid, name_guid, name: fixed GUIDs of your own and the menu's title;
--   like: the id of the game's workshop it copies (the Blacksmith: 1103055054);
--   item: the GUID of the item that places or summons what opens it (a craftsperson's item);
--   groups = {"<groupId GUID>", ...}: the copied menu's groups to keep, emptied (the Blacksmith's weapons
--   2632c31c-37fe-48f6-b788-dfa649065edb and armour b50bb867-6d23-4d69-8c51-9e61212e2aec).
-- The game has room for 64 workshops and uses 46. Returns the workshop's id.
function M.add_workshop(def)
	for _, k in ipairs({"guid", "name_guid", "name", "like", "item", "groups"}) do
		if not def[k] then fail("add_workshop: %s is missing", k) end
	end
	local id = M.id(def.guid)
	local list = game.assets.get_resources_by_type("keen::WorkshopRegistryResource")[1].data.workshops
	local src
	for i = 1, #list do
		if list[i].workshopId.value == def.like then src = list[i] end
		if list[i].workshopId.value == id then fail("add_workshop: the workshop %s is there already", def.guid) end
	end
	if not src then fail("add_workshop: no workshop %s to copy (the game changed?)", tostring(def.like)) end
	table.insert(list, src)
	local w = list[#list]
	w.workshopGuid = def.guid
	w.workshopId = {value = id}
	w.name = {value = M.id(def.name_guid)}
	w.item = {value = M.id(def.item)}
	w.itemRef = def.item
	M.add_text(M.id(def.name_guid), def.name)
	if loader.is_server then return id end
	local col = game.assets.get_resources_by_type("keen::FbUiBundle")[1].data.menu.crafting.recipes
	local from, at
	for i = 1, #col.workshops do
		local v = col.workshops[i].value
		if v == def.like then from = i end
		if not at and v > id then at = i end
	end
	if not from then fail("add_workshop: the crafting menu has no tree for workshop %s", tostring(def.like)) end
	at = at or (#col.workshops + 1)
	local tree_src = col.trees[from]
	table.insert(col.workshops, at, {value = id})  -- the game's list is sorted by id
	table.insert(col.trees, at, tree_src)
	local tree = col.trees[at]
	local keep, found = {}, {}
	for _, g in ipairs(def.groups) do keep[g] = true end
	for gi = #tree.groups, 1, -1 do
		local grp = tree.groups[gi]
		if not keep[grp.groupId] then
			table.remove(tree.groups, gi)
		else
			found[grp.groupId] = true
			while #grp.sets > 1 do table.remove(grp.sets) end
			while #grp.sets[1].entries > 0 do table.remove(grp.sets[1].entries) end
		end
	end
	for _, g in ipairs(def.groups) do
		if not found[g] then fail("add_workshop: the copied menu has no group %s", g) end
	end
	return id
end

-- The keys of keen::CharacterPreset a look can dress: an item id each.
local WEAR = {armourHead = true, armourUpperBody = true, armourArms = true, armourLowerBody = true, armourFeet = true, hair = true, beard = true}

-- Adds a character preset: a copy of the game's preset look.like (its id) with look.guid as its own GUID. look.wear =
-- {armourUpperBody = "<item GUID>" or false for nothing, ...}; look.hair_color: a colour preset id. Returns it.
local function add_look(look)
	local presets = game.assets.get_resources_by_type("keen::CharacterPresetCollection")[1].data.presets
	local src
	for i = 1, #presets do
		if presets[i].presetId.value == look.like then src = presets[i] end
	end
	if not src then fail("add_craftsperson: no character preset %s to copy (the game changed?)", tostring(look.like)) end
	table.insert(presets, src)
	local p = presets[#presets]
	p.presetId = {value = M.id(look.guid)}
	p.references.isPlayerCustomizationOption = false
	for key, item in pairs(look.wear or {}) do
		if not WEAR[key] then fail("add_craftsperson: a look has no %s to wear", tostring(key)) end
		p[key] = {value = item and M.id(item) or 0}
		p.references[key] = item or ZERO_GUID
	end
	if look.hair_color then p.hairColorPresetId = {value = look.hair_color} end
	return p
end

-- Puts the topics into a copied dialogue in place of the options it has.
local function set_topics(d, topics)
	if #topics > #d.dialogOptions then
		fail("add_craftsperson: at most %d topics, the copied person has no more", #d.dialogOptions)
	end
	while #d.dialogOptions > #topics do table.remove(d.dialogOptions) end
	for i, t in ipairs(topics) do
		for _, k in ipairs({"ask_guid", "ask", "answer_guid", "answer"}) do
			if not t[k] then fail("add_craftsperson: topic %d has no %s", i, k) end
		end
		M.add_text(M.id(t.ask_guid), t.ask)
		M.add_text(M.id(t.answer_guid), t.answer)
		local o = d.dialogOptions[i]
		o.optionId = {value = M.id(t.ask_guid)}
		o.optionText = {value = M.id(t.ask_guid)}
		while #o.bodyTexts > 1 do table.remove(o.bodyTexts) end
		o.bodyTexts[1].value = M.id(t.answer_guid)
		for v = 1, #o.voiceovers do o.voiceovers[v] = ZERO_GUID end
		while #o.knowledgeUnlockOperations > 0 do table.remove(o.knowledgeUnlockOperations) end
		o.uiHintType = "None"
		-- a topic is only shown for a condition from the game's own list; its _NPC_Flame_AlwaysTrue holds for everybody
		o.knowledgeRequirement = {knowledgeOrQueryId = {value = ALWAYS_TRUE_QUERY}, compareValue = 0, compareOperator = EQUALS, type = 0,
			isExplicitPlayerKnowledgeQuery = false}
	end
end

-- Adds a craftsperson who opens a workshop added with add_workshop: a copy of one of the game's (the same body,
-- voice and work), under a name of your own, summoned with an item of your own.
--   template_guid, template_name: a fixed GUID of your own and a name for the person's template and roster entry;
--   guid, name_guid, debug_name, description_guid, description: the summons item, as add_item (it is named
--   "<name>, <label>");
--   like = {template = "<NPC template GUID>", item = "<summons item GUID>", roster = "<roster debugName>"}: the
--   game's craftsperson to copy (the Blacksmith: c313f0a8-ed2e-444e-8384-a540f6bbd98e,
--   505ccfbc-440d-4d63-a3d6-d689d3d55e78, "NPC_Workshop_Blacksmith01");
--   workshop: your workshop's GUID; person_guid, name: who it is; label_guid, label: the trade under the name;
--   greeting_guid, greeting: optional, one line of its own instead of the copied person's lines;
--   topics = {{ask_guid, ask, answer_guid, answer}, ...}: optional, what the player can ask instead of the copied person's
--   story, always there; {} for nothing. At most as many as the copied person has (the Blacksmith's assistant: 4);
--   item_name: optional, the summons item's name instead of "<name>, <label>";
--   look = {guid = "<GUID of your own>", like = <the id of a character preset of the game>, wear = {armourHead,
--   armourUpperBody, armourArms, armourLowerBody, armourFeet, hair, beard = "<item GUID>" or false}, hair_color = <id>}:
--   optional, a body, face and clothes of its own. Only for a copied person the game dresses from a preset (the
--   assistants and townsfolk: the template has a CharacterSetup);
--   unlock: "always" (default) or {item = guid}: the roster entry's requirement. While it is not met the person does
--   not appear when placed: a rule on the summons item itself kept a person away whose item came from the console.
-- Returns the summons item's id.
function M.add_craftsperson(def)
	for _, k in ipairs({"template_guid", "template_name", "guid", "name_guid", "debug_name", "like", "workshop",
		"person_guid", "name", "label_guid", "label"}) do
		if not def[k] then fail("add_craftsperson: %s is missing", k) end
	end
	if (def.greeting == nil) ~= (def.greeting_guid == nil) then
		fail("add_craftsperson: greeting and greeting_guid go together")
	end
	local tsrc = game.assets.get_resource(def.like.template, "keen::ecs::TemplateResource")
	if not tsrc then fail("add_craftsperson: no template %s to copy (the game changed?)", tostring(def.like.template)) end
	local npcs = game.assets.get_resources_by_type("keen::NpcCollection")[1].data.npcs
	local rsrc
	for i = 1, #npcs do
		if npcs[i].debugName == def.like.roster then rsrc = npcs[i] end
	end
	if not rsrc then fail("add_craftsperson: no roster entry %s to copy (the game changed?)", tostring(def.like.roster)) end
	local workshop_id, npc_id = M.id(def.workshop), M.id(def.template_guid)
	M.add_text(M.id(def.person_guid), def.name)
	M.add_text(M.id(def.label_guid), def.label)
	if def.greeting then M.add_text(M.id(def.greeting_guid), def.greeting) end
	local tpl = game.assets.create_resource(tsrc.data, "keen::ecs::TemplateResource", def.template_guid, 0).data
	tpl.name = def.template_name
	local look, dressed = def.look and add_look(def.look), false
	for i = 1, #tpl.components do
		local c = tpl.components[i]
		local kind = tostring(c.type)
		if kind == "keen::ecs::Crafting" or kind == "keen::ecs::CraftingInteraction" then
			c.value.workshop = def.workshop
			c.value.workshopId = {value = workshop_id}
		elseif kind == "keen::ecs::ActiveNpcState" then
			c.value.npcId = {value = npc_id}
		elseif kind == "keen::ecs::LocaTagComponent" then
			c.value.locaTag = def.person_guid
		elseif kind == "keen::ecs::CharacterSetup" and look then
			dressed = true
			c.value.gender = look.gender
			c.value.presetId = {value = look.presetId.value}
			for key, from in pairs({voicePackId = "voicePackId", hair = "hair", beard = "beard", hairColorId = "hairColorPresetId",
				beardColorId = "beardColorPresetId", skinColor = "skinColorPresetId", eyeBrowColor = "eyeBrowColorPresetId",
				eyeColor = "eyeColorPresetId"}) do
				c.value[key] = {value = look[from].value}
			end
		elseif kind == "keen::ecs::NpcDialog" then
			local d = c.value.dialogResource
			d.headline = {value = M.id(def.person_guid)}
			if def.topics then set_topics(d, def.topics) end
			if def.greeting then
				-- one everyday line. Never a line with isWakeup: that is the line of a rescue, and the game sends the
				-- survivor away after it.
				local at
				for li = 1, #d.initLines do
					if not at and not d.initLines[li].isWakeup then at = li end
				end
				if not at then fail("add_craftsperson: %s has no everyday line to copy", tostring(def.like.template)) end
				for li = #d.initLines, 1, -1 do
					if li ~= at then table.remove(d.initLines, li) end
				end
				local line = d.initLines[1]
				while #line.bodyTexts > 1 do table.remove(line.bodyTexts) end
				line.bodyTexts[1].value = M.id(def.greeting_guid)
				for vi = 1, #line.voiceovers do line.voiceovers[vi] = ZERO_GUID end
			end
		end
	end
	if look and not dressed then
		fail("add_craftsperson: %s is not dressed from a character preset, so it can't have a look", tostring(def.like.template))
	end
	local id = M.add_item{guid = def.guid, name_guid = def.name_guid, debug_name = def.debug_name,
		name = def.item_name or (def.name .. ", " .. def.label), description_guid = def.description_guid, description = def.description,
		clone_of = def.like.item, edit = function(item) item.equipment.placedEntity = def.template_guid end}
	table.insert(npcs, rsrc)
	local n = npcs[#npcs]
	n.id = {value = npc_id}
	n.name = {value = M.id(def.person_guid)}
	n.workshopId = {value = workshop_id}
	n.workshopLabel = {value = M.id(def.label_guid)}
	n.itemId = {value = id}
	n.itemRef = def.guid
	n.debugName = def.template_name
	n.isCraftingAssistant = false
	if look then
		n.characterPresetId = {value = look.presetId.value}
		n.characterPresetReference = def.look.guid
	end
	set_requirement(n.unlockRequirement, def.unlock, "add_craftsperson")
	return id
end

return M
