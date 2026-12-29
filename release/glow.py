"""The glow settings: python glow.py <mod folder>. Writes settings.txt and lets src/mod.lua read it. Can run again."""
import pathlib, re, sys
mod = pathlib.Path(sys.argv[1]); p = mod / "src/mod.lua"; s = p.read_text(encoding="utf-8")
if "glow_settings" in s: sys.exit("already in")
PARTS = "chest hauberk hands bracers feet boots legs greaves helm hood hat cap pelt cloak".split()
names = {f.name[:-13] for f in (mod / "src").glob("*_emissive.lua")}
print("armour", sum(n.rsplit("_", 1)[-1] in PARTS for n in names), "weapons", sorted(n for n in names if n.rsplit("_", 1)[-1] not in PARTS))
code = '''-- glow_settings: settings.txt in the mod's folder; a missing file or line means on
local glow = { armour = true, weapons = true }
do
	local ok, text = pcall(io.read_to_string, "settings.txt")
	for line in (ok and text or ""):gmatch("[^\\r\\n]+") do
		local key, value = line:lower():match("^%s*(%a+)%s+glow%s*=%s*(%a+)")
		if key == "armor" then key = "armour" end
		if key and glow[key] ~= nil then glow[key] = value ~= "off" end
	end
	if not glow.armour then log("armour glow: off") end
	if not glow.weapons then log("weapons glow: off") end
end
local armour_part = { PARTS }
-- the same light texture without light: every BC6H block black
local function without_light(source)
	assert(source.format == "BC6H_ufloat_block", "a light texture of another kind")
	local levels, black = {}, "\\3" .. ("\\0"):rep(15)
	for i, level in ipairs(source.levels) do levels[i] = black:rep(#level // 16) end
	return { format = source.format, width = source.width, height = source.height, levels = levels, raw = true }
end

local function write_raw_texture('''.replace("PARTS", ", ".join(f"{x} = true" for x in PARTS))
a = "local function write_raw_texture("; b = '\t\t\tlocal source = require(c.name .. "_" .. kind)\n'
assert s.count(a) == 1 and s.count(b) == 1
s = s.replace(a, code).replace(b, b + '\t\t\tif kind == "emissive" and not c.name:find("_forge$") and not glow[armour_part[c.name:match("([^_]+)$")] and "armour" or "weapons"] then source = without_light(source) end\n')
p.write_text(s, encoding="utf-8", newline="\n")
(mod / "settings.txt").write_text('''Embervale Armory: settings. Write on or off, save, and start the game again (the mod is then built anew, which takes a few minutes).
They hold for this game only: each player chooses for themselves.
The sparks and flames around the gear are another setting: type /gearfx off in the chat. Your cloak: /gearfx cloak off

armour glow = on
weapons glow = on
''', encoding="utf-8", newline="\r\n")
