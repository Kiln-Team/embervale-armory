"""python textures_check.py <unpacked pack>: every texture's levels against its file: sizes, order, no gap; no file missing or unused."""
import os, re, sys
P = sys.argv[1]; used, bad, n, other = set(), [], 0, 0; B = {"BC1": 8}
for f in sorted(os.listdir(P + "/src")):
    t = open(P + "/src/" + f, encoding="utf-8", errors="replace").read(); used |= set(re.findall(r"bin/([\w.-]+\.bin)", t))
    m = re.search(r'io\.read_to_string\("bin/([\w.-]+)"\)', t); r = re.findall(r"s:sub\((\d+), (\d+)\)", t); w, h = re.search(r"width = (\d+)", t), re.search(r"height = (\d+)", t)
    if not (m and "levels = {" in t): continue
    if not (r and w and h): other += 1; print("other:", f, t[:160].replace("\n", " ")); continue
    n += 1; w, h, s, pos = int(w[1]), int(h[1]), os.path.getsize(P + "/bin/" + m[1]), 1; ok = "#s == %d" % s in t; k = 8 if "BC1" in t else 16
    for a, b in r:
        ok &= int(a) == pos and int(b) - int(a) + 1 == max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * k; pos = int(b) + 1; w, h = max(1, w // 2), max(1, h // 2)
    if not ok or pos - 1 != s: bad.append(f)
d = set(os.listdir(P + "/bin")); print("textures %d, bad %d %s, other %d; files missing %d, unused %d" % (n, len(bad), bad[:4], other, len(used - d), len(d - used))); sys.exit(bool(bad or used - d or d - used))
