"""python -I glimmer.py <folder of github.com/frostdev-ops/glimmerfx>: copies the library effects our powers use (MIT, LICENSE goes along) into
blocks/power_*.json (Kiln reads no folder below blocks/), vfx/ and shaders/build/, each under the name power_<effect>, so that players need no second mod. The list is data/powers.json's 'block's."""
import json, os, re, shutil, sys
lib = os.path.join(sys.argv[1], "mod"); here = os.path.dirname(os.path.abspath(__file__))
own = json.load(open(os.path.join(here, "blocks", "gear_effects.json"), encoding="utf-8-sig"))["vfx"]
want = sorted({p["block"] for p in json.load(open(os.path.join(here, "data", "powers.json"), encoding="utf-8"))["powers"]} - set(own))
for d in ("vfx", "shaders"): shutil.rmtree(os.path.join(here, d), ignore_errors=True)
for f in os.listdir(os.path.join(here, "blocks")):
    if f.startswith("power_"): os.remove(os.path.join(here, "blocks", f))
files = set()
for b in want:
    name = b.removeprefix("power_"); text = open(os.path.join(lib, "blocks", name + ".json"), encoding="utf-8").read()
    assert text.count('"%s": {' % name) == 1, name
    text = text.replace('"%s": {' % name, '"%s": {' % b); files |= set(re.findall(r'"((?:vfx|shaders)/[a-z0-9/.-]+)"', text))
    open(os.path.join(here, "blocks", b + ".json"), "w", encoding="utf-8", newline="\n").write(text)
for f in sorted(files): assert ".." not in f; os.makedirs(os.path.dirname(os.path.join(here, f)), exist_ok=True); shutil.copy(os.path.join(lib, f), os.path.join(here, f))
shutil.copy(os.path.join(sys.argv[1], "LICENSE"), os.path.join(here, "vfx", "LICENSE-GlimmerFX.txt"))
print(len(want), "effects,", len(files), "files,", sum(os.path.getsize(os.path.join(here, f)) for f in files) >> 20, "MB")
