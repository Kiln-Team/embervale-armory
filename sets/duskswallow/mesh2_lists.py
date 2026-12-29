"""python duskswallow/mesh2_lists.py <mesh2 folder> <base pack>: replace.txt (pictures) and models.txt (name file) for release/lay_lists.py, out of <mesh2>/files"""
import os, re, sys
W, B = sys.argv[1:]; F = W + "/files"; rd = lambda f: open(f, encoding="utf-8", errors="replace").read(); bins = lambda t: sorted(set(re.findall(r"bin/([\w.-]+\.bin)", t))); src = sorted(f for f in os.listdir(F + "/src") if re.search(r"_(albedo|normal|material|emissive)\.lua$|^icon_", f)); a, gone = [], []
for f in src:
    new, old = bins(rd(F + "/src/" + f)), bins(rd(B + "/src/" + f)) if os.path.exists(B + "/src/" + f) else []; a += ["src/" + f] + ["bin/" + b for b in new]; gone += ["bin/" + b for b in old if b not in new]
open(W + "/replace.txt", "w", newline="\n").write("new or changed, out of %s\n%s\n\nno longer used, to take out\n%s\n" % (F, "\n".join(a), "\n".join(gone))); m = ["duskswallow_" + p for p in ("helm", "chest", "chestfem", "hands", "legs", "feet")]
open(W + "/models.txt", "w", newline="\n").write("out of %s\n" % F + "".join("%s %s_data.lua %s_blob.lua\n" % (n, n, n) for n in m)); print(len(src), "pictures' files,", len(gone), "to take out,", len(m), "models")
