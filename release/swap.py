"""python swap.py <mod folder> <prop ...>: builds only these props of sets/sets_v1/sets_v1.json and puts them into an unpacked compact pack
(under a minute, the whole pack takes five). GEAR_SOFT as for gen_pack.py. Never use it on release/mod.
Several at once (swap_fine.sh): each with its own SWAP_TAG, after one run of gen_pack.py, with SWAP_NOGEN=1; only the merging waits for its turn."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import glob, json, os, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "..", "sets", "sets_v1"); to = os.path.abspath(sys.argv[1]); names = sys.argv[2:]
assert os.path.basename(to) != "mod" and os.path.isdir(os.path.join(to, "src")) and names
TAG = os.environ.get("SWAP_TAG", "")
if not os.environ.get("SWAP_NOGEN"): subprocess.run([sys.executable, "gen_pack.py"], cwd=V, check=True)
pack = json.load(open(os.path.join(V, "sets_v1.json"), encoding="utf-8")); pack["props"] = [p for p in pack["props"] if p["name"] in names]; assert len(pack["props"]) == len(names)
work = os.path.join(V, "work", "swap" + TAG); shutil.rmtree(work, ignore_errors=True); os.makedirs(os.path.join(work, "small", "src")); os.makedirs(os.path.join(work, "small", "bin"))
pack["out"], pack["icons"] = "work/swap%s/mod" % TAG, {}; part = os.path.join(V, "swap_part%s.json" % TAG); json.dump(pack, open(part, "w", encoding="utf-8"))
env = dict(os.environ, EMF_TEXTURE_CACHE=os.path.join(V, "work", "texcache").replace("\\", "/"))
try: subprocess.run([sys.executable, (gear_paths.EMF + "/make_mod.py"), os.path.basename(part)], cwd=V, env=env, check=True)
finally: os.remove(part)
M = os.path.join(work, "mod"); open(os.path.join(M, "files.txt"), "w", newline="\n").write("\n".join(sorted(os.listdir(os.path.join(M, "src")))) + "\n")
subprocess.run(["luajit", os.path.join(HERE, "compact.lua"), M.replace("\\", "/"), os.path.join(work, "small").replace("\\", "/")], check=True)
lock = to + ".swaplock"; t0 = time.time()
while True:                                                          # one at a time into the pack
    try: os.mkdir(lock); break
    except FileExistsError:
        assert time.time() - t0 < 600, lock + " is left over from a run that was stopped: look, then remove it"
        time.sleep(.5)
try:
    new = open(os.path.join(work, "small", "src", "props.lua"), encoding="utf-8").read().splitlines(); old = open(os.path.join(to, "src", "props.lua"), encoding="utf-8").read().splitlines()
    for n in names:
        for d in ("src", "bin"):
            for f in glob.glob(os.path.join(to, d, n + "_*")): os.remove(f)
            for f in glob.glob(os.path.join(work, "small", d, n + "_*")): shutil.copy(f, os.path.join(to, d))
        pick = lambda L: [i for i, x in enumerate(L) if '{name = "%s",' % n in x]; (j,) = pick(new)
        if not pick(old): e = max(i for i, x in enumerate(old) if x.lstrip().startswith('{name = "')); old[e] = old[e].rstrip().rstrip(",") + ","; old.insert(e + 1, new[j].rstrip().rstrip(","))      # a model the pack did not have
        (i,) = pick(old); old[i] = new[j].rstrip().rstrip(",") + ("," if old[i].rstrip().endswith(",") else "")
    open(os.path.join(to, "src", "props.lua"), "w", encoding="utf-8", newline="\n").write("\n".join(old) + "\n")
    for f in ("props.lua",) + tuple(x for n in names for x in sorted(os.listdir(os.path.join(to, "src"))) if x.startswith(n + "_")): subprocess.run(["luajit", "-bl", os.path.join(to, "src", f)], check=True, stdout=subprocess.DEVNULL)
    m = open(os.path.join(work, "small", "src", "mod.lua"), encoding="utf-8").read()          # props without textures of their own get a shorter mod.lua: never put that into the pack
    if "emissive_source" in m and "write_raw_texture" in m: shutil.copy(os.path.join(work, "small", "src", "mod.lua"), os.path.join(to, "src"))
    shutil.copy(os.path.join(M, "src", "content_sets_v1_content.lua"), os.path.join(to, "src"))
finally: os.rmdir(lock)
shutil.rmtree(work); print("SWAPPED", *names)
