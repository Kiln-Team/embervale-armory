"""python add_prop.py <unpacked pack> <forge>: new models into a pack that is built already: each one's files and bag picture out of its trial build, its line in props.lua, the newest content script.
Run sets_v1/gen_pack.py with sw.env first (GEAR_VERSION 0.25.0 or later). The levels of detail come from lods.py afterwards; with COMPACT=1 the finished files (compact/: binary, all levels) go in, for a pack whose levels are done."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import glob, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); E = (gear_paths.WORK + "/")
KNOWN = {"forge": ("flameguard_forge", E + "forge/mod", "forge/forge_content.lua")}
P = sys.argv[1]; S = P + "/src/"; c = HERE + "/../sets/sets_v1/sets_v1_content.lua"
def put(a, b):                                                        # never write through a hard link into another copy
    if os.path.exists(b): os.remove(b)
    shutil.copyfile(a, b)
for key in sys.argv[2:]:
    prop, F, script = KNOWN[key]
    assert open(f"{HERE}/../{script}", encoding="utf-8").read().strip() in open(c, encoding="utf-8").read(), f"the content script holds no {key} or an old one: run gen_pack.py first"
    if os.environ.get("COMPACT"): F = os.path.dirname(F) + "/compact"
    new = [f for f in glob.glob(F + "/src/*.lua") if os.path.basename(f).startswith((prop + "_", "icon_" + key))]; assert len(new) == 7 + os.path.exists(F + f"/src/{prop}_chain.lua"), new
    for f in new: put(f, S + os.path.basename(f))
    if os.environ.get("COMPACT"):
        for n in {n for f in new for n in re.findall(r"bin/([\w.-]+\.bin)", open(f, encoding="utf-8").read())}: put(F + "/bin/" + n, P + "/bin/" + n)
    line = next(l for l in open(F + "/src/props.lua", encoding="utf-8").read().splitlines() if f'"{prop}"' in l)
    t = open(S + "props.lua", encoding="utf-8", newline="").read(); t = re.sub(r'\n  \{name = "%s".*' % prop, "", t).rstrip(); assert t.endswith("}"); t = re.sub(r",?\s*$", "", t[:-1].rstrip()) + ",\n" + line.rstrip(",") + "\n}\n"
    os.remove(S + "props.lua"); open(S + "props.lua", "w", encoding="utf-8", newline="").write(t); print(key, len(new), "files, props", t.count("{name = "))
put(c, S + "content_sets_v1_content.lua")
