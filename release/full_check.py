"""(. ./sw.env; python full_check.py $GEAR_WORK/full): builds the whole pack from the sources into an own empty folder and compares it
with soft_mod, which was put together piece by piece with swap.py. Prints every file that differs. Changes nothing in soft_mod."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import hashlib, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(H, "..", "sets", "sets_v1"); W = os.path.abspath(sys.argv[1]); assert not os.path.exists(W) or not os.listdir(W), W
subprocess.run([sys.executable, "gen_pack.py"], cwd=V, check=True); pack = json.load(open(os.path.join(V, "sets_v1.json"), encoding="utf-8")); M = os.path.join(W, "mod"); T = os.path.join(W, "small")
[os.makedirs(os.path.join(T, d)) for d in ("src", "bin")]; pack["out"] = M.replace("\\", "/"); part = os.path.join(V, "full_part.json"); json.dump(pack, open(part, "w", encoding="utf-8"))
try: subprocess.run([sys.executable, (gear_paths.EMF + "/make_mod.py"), "full_part.json"], cwd=V, env=dict(os.environ, EMF_TEXTURE_CACHE=os.path.join(V, "work", "texcache").replace("\\", "/")), check=True, stdout=subprocess.DEVNULL)
finally: os.remove(part)
open(os.path.join(M, "files.txt"), "w", newline="\n").write("\n".join(sorted(os.listdir(os.path.join(M, "src")))) + "\n")
subprocess.run(["luajit", os.path.join(H, "compact.lua"), M.replace("\\", "/"), T.replace("\\", "/")], check=True)
def tree(d):
    """by name without the checksum that swap_icons.py and compact.lua make in different ways; the content decides"""
    def one(s, n):
        b = open(os.path.join(d, s, n), "rb").read(); b = b.replace(b"\r\n", b"\n") if s == "src" else b
        return hashlib.sha256(re.sub(rb"-[0-9a-f]{8}\.bin", b".bin", b) if s == "src" else b).hexdigest()
    return {s + "/" + re.sub(r"-[0-9a-f]{8}\.bin$", ".bin", n): one(s, n) for s in ("src", "bin") for n in os.listdir(os.path.join(d, s))}
a, b = tree(T), tree(os.path.join(H, "soft_mod")); print(len(a), "files built,", len(b), "in soft_mod")
print("only built:", sorted(set(a) - set(b))[:20]); print("only in soft_mod:", sorted(set(b) - set(a))[:20]); print("different:", sorted(k for k in a if k in b and a[k] != b[k])[:40])
