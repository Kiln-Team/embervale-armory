"""python add_to_pack.py <unpacked pack>: the whole set into a pack that is built already, as release/add_prop.py does it for one prop: our models', textures' and pictures' files out of the trial build ($GEAR_WORK/ivoryrook/mod),
their lines in props.lua, the newest content script. First into_pack.py on sets_v1 and gen_pack.py with sw.env and GEAR_VERSION 0.26.0; afterwards release/lods.py makes the eight levels for the props named at the end; with COMPACT=1 the finished files (compact/: binary, all eight levels) go in, for a pack whose levels are done."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, re, shutil, sys
ME = os.path.dirname(os.path.abspath(__file__)); F = (gear_paths.WORK + "/ivoryrook/") + ("compact" if os.environ.get("COMPACT") else "mod"); P = sys.argv[1]; S = P + "/src/"; c = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ME, "..", "sets_v1", "sets_v1_content.lua")
PROPS = ["ivoryrook_" + k for k in ("helm", "chest", "hands", "feet", "legs", "cloak", "chestfem")] + ["set_checkplease", "set_lightinthewindow"]; ICONS = ["ivoryrook_" + k for k in ("helm", "chest", "hands", "legs", "feet", "cloak")] + ["set_checkplease", "set_lightinthewindow"]
def put(a, b):                                                        # never write through a hard link into another copy
    if os.path.exists(b): os.remove(b)
    shutil.copyfile(a, b)
s = open(c, encoding="utf-8").read(); assert s.count("Armor_Set_IvoryrookHelm") > 1 and "Weapon_Set_CheckPlease" in s, "the content script holds no Ivory Rook: into_pack.py, then gen_pack.py with GEAR_VERSION 0.26.0"
new = sorted(f for f in os.listdir(F + "/src") if f.startswith(("ivoryrook_", "set_checkplease_", "set_lightinthewindow_")) or f in ["icon_%s.lua" % k for k in ICONS]); assert len([f for f in new if f.startswith("icon_")]) == len(ICONS), "a picture is missing"
assert all(p + e in new for p in PROPS for e in ("_data.lua", "_blob.lua")), "a model is missing"
for f in new: put(F + "/src/" + f, S + f)
if os.environ.get("COMPACT"):
    os.makedirs(P + "/bin", exist_ok=True)
    for n in {n for f in new for n in re.findall(r"bin/([\w.-]+\.bin)", open(F + "/src/" + f, encoding="utf-8").read())}: put(F + "/bin/" + n, P + "/bin/" + n)
lines = open(F + "/src/props.lua", encoding="utf-8").read(); block = lambda p: r'\n  \{name = "%s"[^\n]*(?:\n(?!  \{name|\})[^\n]*)*' % p; t = open(S + "props.lua", encoding="utf-8", newline="").read()
for p in PROPS: line = re.search(block(p), lines).group(0).strip("\n"); t = re.sub(block(p), "", t).rstrip(); assert t.endswith("}"); t = re.sub(r",?\s*$", "", t[:-1].rstrip()) + ",\n" + line.rstrip(",") + "\n}\n"
os.remove(S + "props.lua"); open(S + "props.lua", "w", encoding="utf-8", newline="").write(t); put(c, S + "content_sets_v1_content.lua"); print(len(new), "files, props", t.count("{name = ")); print("the levels are in" if os.environ.get("COMPACT") else "next: lods.py ... " + " ".join(PROPS))
