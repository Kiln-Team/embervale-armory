"""python small_normals.py <unpacked pack>: relief maps 2048 wide lose their largest level (for the compact download: kiln.nexus takes at most 512 MB)"""
import hashlib, os, re, sys
P = sys.argv[1]; S, B = os.path.join(P, "src"), os.path.join(P, "bin"); assert os.path.basename(os.path.realpath(P)) not in ("mod", "soft_mod", "lod_mod"), "work on a copy"; n = 0
for f in sorted(os.listdir(S)):
    if not f.endswith("_normal.lua"): continue
    q = os.path.join(S, f); t = open(q, encoding="utf-8", newline="").read()
    if "width = 2048" not in t: continue
    old = re.search(r"bin/([\w.-]+\.bin)", t)[1]; d = open(os.path.join(B, old), "rb").read(); cut = 2048 * 2048; assert len(d) == 5592432 and t.count("s:sub(") == 12, f
    d = d[cut:]; new = re.sub(r"-[0-9a-f]{8}\.bin$", "-%s.bin" % hashlib.sha256(d).hexdigest()[:8], old)
    t = t.replace("s:sub(1, %d), " % cut, "", 1).replace(old, new).replace("#s == 5592432", "#s == %d" % len(d)).replace("2048", "1024").replace("12 levels", "11 levels")
    t = re.sub(r"s:sub\((\d+), (\d+)\)", lambda m: "s:sub(%d, %d)" % (int(m[1]) - cut, int(m[2]) - cut), t); assert t.count("s:sub(") == 11 and "s:sub(1, 1048576)" in t
    open(os.path.join(B, new), "wb").write(d); open(q, "w", encoding="utf-8", newline="").write(t); os.remove(os.path.join(B, old)); n += 1
print("SMALL", n, "relief maps halved")
