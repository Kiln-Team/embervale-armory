-- lua mark_test.lua <emf_content.lua folder> <glide_mark.lua>: plays glide_mark.lua with the real emf_content.lua on a small stand-in for the game's data
package.path = arg[1] .. "/?.lua;" .. package.path
local CLASP = "24b457b7-1552-45ed-a1e2-4ae2564ac92c"
local function copy(t) if type(t) ~= "table" then return t end local o = {} for k, v in pairs(t) do o[k] = copy(v) end return o end
local n = 0
for _, server in ipairs({ true, false }) do
	local res = { ["keen::ItemInfo"] = { [CLASP] = { data = { itemId = { value = 1 }, itemLevelRange = {}, generateRarity = true, equipment = { slot = "Armour_Ring", hideMask = {}, visualModel = "0" } } } },
		["keen::UiTextureResource"] = { [CLASP] = { data = {} } } }
	local reg = { itemRefs = {}, dbgNames = {} }
	local know = { entries = { { start = 0, count = 1 } }, keys = { { id = { value = 1 } } }, values = { { id = { id = { value = 1 } } } } }
	local lists = { ["keen::ItemRegistryResource"] = { { data = reg } }, ["keen::GameKnowledgeResource"] = { { data = { playerKnowledge = copy(know), worldKnowledge = copy(know) } } },
		["keen::LocaTagCollectionResource"] = { { data = { keenglishData = { hash = "h" } } } } }
	loader = { is_server = server }
	game = { guid = { hash = function(g) return #g + g:byte(1) end, from_content_hash = function(h) return h end }, types = { get_by_qualified_name = function() return true end }, assets = {
		get_resource = function(g, k) return res[k] and res[k][g] end, get_resources_by_type = function(k) return lists[k] or {} end,
		get_content = function() return { read_data = function() return { read_resource = function() return { tags = {} } end } end } end,
		create_resource = function(d, k, g) assert(not res[k][g]); res[k][g] = { data = copy(d) }; return res[k][g] end } }
	package.loaded.emf_content = nil
	local said; local say = print; print = function(s) said = s end
	dofile(arg[2]); print = say
	assert(not said, said)
	local e = res["keen::ItemInfo"]["f8c9e136-5a32-44ef-9f12-f86bf0a729c3"].data.equipment
	assert(e.slot == "BodyPart_EyeBrow" and #e.hideMask == 1 and e.hideMask[1] == "Ring0" and #reg.itemRefs == 1)
	local c = res["keen::ItemInfo"][CLASP].data.equipment; assert(c.slot == "Armour_Ring" and #c.hideMask == 0)
	n = n + 1
end
print("mark: " .. n .. " cases passed")
