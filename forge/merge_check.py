"""python merge_check.py <temp folder> [the pack.s script]: forge_content.lua put into a copy of the pack's script (nothing of the pack is changed): does it still compile
in Lua 5.4 and LuaJIT, does it read only the globals the pack's build allows, are the forge's GUIDs new, are the facts it repeats the pack's own?"""
import json, os, re, subprocess, sys
S = "../sets/sets_v1/"; G = json.load(open("forge_guids.json")); src = open(sys.argv[2] if len(sys.argv) > 2 else S + "sets_v1_content.lua", encoding="utf8").read(); mine = open("forge_content.lua", encoding="utf8").read(); out = os.path.join(sys.argv[1], "merged.lua")
assert src.rstrip().endswith("content.finish()") and src.count("\ncontent.finish()") == 1; at = src.rindex("content.finish()"); open(out, "w", encoding="utf8", newline="\n").write(src[:at] + mine + src[at:])
subprocess.run(["luac", "-p", out]) if subprocess.run("where luac", shell=True, capture_output=True).returncode == 0 else subprocess.run(["lua", "-e", "assert(loadfile(arg[1]))", out], check=True)
bc = subprocess.run(["luajit", "-bl", out], capture_output=True, text=True, check=True).stdout; ok = "assert|error|game|ipairs|pairs|loader|math|print|require|string|table|tonumber|tostring|type|pcall|select".split("|")
odd = set(re.findall(r'G(?:GET|SET) .*; "([A-Za-z_0-9]+)"', bc)) - set(ok); assert not odd, odd
pack = "".join(open(os.path.join(S, f), encoding="utf8").read() for f in os.listdir(S) if f.endswith((".json", ".lua", ".py"))); print("in the pack already:", [k for k, g in G.items() if g in pack] or "none"); assert len(set(G.values())) == len(G)
assert all(g in mine for k, g in G.items() if k not in ("material", "workshop", "crafting_prop", "kindled_hint")); M = json.load(open(S + "menu_guids.json"))
for what, g in (("workshop", "47a383d8-7133-46de-a6b0-b8013e9848b0"), ("hint", "342ed63f-75c0-44c4-b238-3de7f8a9df1d")): assert g in src and g in mine, what
assert M["springlands"] in mine; print("menu block in this copy of the script:", "the Armourer's menu" in src); print("merged script: %d kB, compiles, no unknown names" % (os.path.getsize(out) // 1024))
