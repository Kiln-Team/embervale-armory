-- Read-only: everything the four gliders are made of (items, templates, models with materials and textures, skeletons,
-- animation graphs with their clips), and every template that names a glider.
if not loader.features.export then return end
local function s(v) local ok, text = pcall(tostring, v); return ok and text or "?" end
local log = {}
local function note(...) log[#log + 1] = table.concat({ ... }, "\t") end
local function step(what, f, ...)
	local ok, why = pcall(f, ...)
	if not ok then note("ERROR", what, (s(why):gsub("[\r\n]", " "))) end
end
local MAX_SIZE = 2048
local function level_bytes(format, w, h)
	local b = (format:find("BC1") or format:find("BC4")) and 8 or 16
	return math.max(1, (w + 3) // 4) * math.max(1, (h + 3) // 4) * b
end
local seen = {}

local function dump_texture(tex, file)
	local format, w, h = s(tex.format), tex.width, tex.height
	local content = game.assets.get_content(game.guid.from_content_hash(tex.content.hash))
	if not content then return "no content" end
	local data, offset = content:read_data():to_string(), 0
	while w > MAX_SIZE or h > MAX_SIZE do
		offset = offset + level_bytes(format, w, h)
		w, h = math.max(1, w // 2), math.max(1, h // 2)
	end
	local size = level_bytes(format, w, h)
	if #data < offset + size then return "too short" end
	io.export(file, image.encode(image.decode_texture(buffer.wrap(data:sub(offset + 1, offset + size)), tex.format, w, h, 0), "png"))
	return w .. "x" .. h
end

local function dump_model(res)
	local name = s(res.data.debugName)
	if seen[name] then return end
	seen[name] = true
	note("model", s(res.guid), name)
	io.export("models/" .. name .. ".json", s(res.data))
	step("render data", function() io.export("models/" .. name .. ".render.bin", game.assets.get_content(res.data.renderData.hash):read_data()) end)
	step("skeleton", function() io.export("models/" .. name .. ".hierarchy.json", s(game.assets.get_resource(s(res.data.hierarchy), "keen::ModelHierarchyResource").data)) end)
	for i, m in ipairs(res.data.materials) do
		local mat = game.assets.get_resource(s(m.material), "keen::RenderMaterialResource")
		if mat then
			io.export(string.format("models/%s.material%d.json", name, i), s(mat.data))
			for _, im in ipairs(mat.data.images) do
				local map = s(im.texture.debugName)
				step("texture " .. map, function()
					note("texture", name, i, map, s(im.texture.format), im.texture.width, im.texture.height,
						dump_texture(im.texture, string.format("textures/%s.material%d.%s.png", name, i, (map:gsub("[^%w_]", "_")))))
				end)
			end
		end
	end
end

for _, res in ipairs(game.assets.get_resources_by_type("keen::RenderModel")) do
	if s(res.data.debugName):lower():find("glider", 1, true) then step("model", dump_model, res) end
end
for _, res in ipairs(game.assets.get_resources_by_type("keen::ItemInfo")) do
	local name = s(res.data.debugName)
	if name:lower():find("glider", 1, true) then
		note("item", s(res.guid), name)
		io.export("items/" .. name .. ".txt", s(res.guid) .. "\n" .. s(res.data))
	end
end
for _, res in ipairs(game.assets.get_resources_by_type("keen::ecs::TemplateResource")) do
	step("template", function()
		local name = s(res.data.name)
		if name:lower():find("glider", 1, true) then
			note("template", s(res.guid), name)
			local parts = { "# " .. name .. " " .. s(res.guid) }
			for _, comp in ipairs(res.data.components) do
				parts[#parts + 1] = "## " .. s(comp.type)
				parts[#parts + 1] = s(comp.value)
			end
			io.export("templates/" .. name .. ".txt", table.concat(parts, "\n"))
		end
	end)
end
local GRAPH_TYPE = "keen::anim_graph::runtime_graph::AnimationGraphResource2_0"
for name, guid in pairs({ glider123 = "da286ade-733d-46cf-9316-d4903d2ad4d7", glider4 = "627e44a5-9f8b-4cf7-82a7-371073c021b9" }) do
	step("graph " .. name, function()
		local g, rows = game.assets.get_resource(guid, GRAPH_TYPE), {}
		io.export("graphs/" .. name .. ".json", s(g.data))
		for i, v in ipairs(g.data.nodeDefinitions) do rows[#rows + 1] = i .. "\t" .. s(v.type) .. "\t" .. s(v.value) end
		io.export("graphs/" .. name .. "_nodes.tsv", table.concat(rows, "\n"))
	end)
end
for _, res in ipairs(game.assets.get_resources_by_type("keen::JointAnimation")) do
	step("clip", function()
		if res.data.jointCount == 10 then io.export("clips/" .. s(res.guid) .. ".json", s(res.data)) end
	end)
end
for _, res in ipairs(game.assets.get_resources_by_type("keen::RecipeRegistryResource")[1].data.recipes) do
	local name = s(res.debugName)
	if name:lower():find("glider", 1, true) then io.export("recipes/" .. name .. ".txt", s(res)) end
end
io.export("log.tsv", table.concat(log, "\n"))
print("glider_dump: done")
