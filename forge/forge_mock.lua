-- lua forge_mock.lua <mock_eml.lua> <mod src>: the make_mod tools' stand-in for EML with the prop's source model in it, to play the built model and its
-- textures (the content script is played by forge_test.lua, against the game's lists: here it only finds none).
local path, src = arg[1], arg[2]; local f = assert(io.open(path)); local text = f:read("a"); f:close()
local mark = "-- a model the packs do not use"; local at = assert(text:find(mark, 1, true))
text = text:sub(1, at - 1) .. 'for _, p in ipairs(require("props")) do resources["keen::RenderModel"][p.source_model_guid] = model(p.source_model_guid) end\n' .. text:sub(at)
arg = { [0] = path, src }; assert(load(text, "=mock"))()
