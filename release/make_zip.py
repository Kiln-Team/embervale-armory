"""The download: python release/make_zip.py -> release/embervale-armory-<version>.zip, checked file by file against release/mod (first: bash release/compact.sh). Uploads nothing."""
import hashlib, json, os, re, sys, zipfile
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(H)
MOD, TO = (sys.argv[1:] + ["mod", H][len(sys.argv) - 1:])[:2]          # another unpacked pack and folder for the zip: python make_zip.py soft_mod <folder>
SRC = [(os.path.join(H, MOD), "mods/emf_embervale_armory"), (os.path.join(A, "effects", "dist", "gear-effects"), "kiln/mods/gear-effects")]
ME = os.environ.get("USERNAME") or os.environ.get("USER") or ""                 # nobody's name or folders in a download
PRIVATE = re.compile((rb"\b" + re.escape(ME.encode()) + rb"\b|" if len(ME) > 3 else b"") + rb"[A-Z]:[\\/]+Users[\\/]", re.I)
info = json.load(open(os.path.join(SRC[0][0], "mod.json"), encoding="utf-8")); assert not info["name"].startswith("trial"), "%s is a small pack for work (one_set.py), not for release" % info["name"]; ver = info["version"]; out = os.path.join(TO, "embervale-armory-%s.zip" % ver)
files = [(os.path.join(H, "README.txt"), "mods/emf_embervale_armory/README.txt")]
for root, to in SRC:
    for d, _, ns in os.walk(root):
        for n in ns:
            p = os.path.join(d, n)
            if d == SRC[0][0] and n not in ("mod.json", "settings.txt"): print("left out, not a part of the pack:", n); continue
            files.append((p, to + "/" + os.path.relpath(p, root).replace("\\", "/")))
assert not os.path.exists(out) or ver != "0.23.4", "0.23.4 is the safe version, it stays"
assert not [t for _, t in files if t.endswith((".pdb", ".log", ".blend"))]
m = open(os.path.join(SRC[0][0], "src", "mod.lua"), encoding="utf-8").read(); assert "emissive_source" in m and "write_raw_texture" in m, "mod.lua without the parts for our textures"
want = {}
# picture and mesh files with the same content go in once; the Lua files name the first of them
first, same = {}, {}
for p, t in sorted(files, key=lambda x: x[1]):
    if "/bin/" in t: k = hashlib.sha256(open(p, "rb").read()).digest(); same[os.path.basename(t)] = first.setdefault(k, os.path.basename(t))
same = {a: b for a, b in same.items() if a != b}; files = [(p, t) for p, t in files if "/bin/" not in t or os.path.basename(t) not in same]
print(len(same), "files share another's content")
def share(b): return re.sub(rb"bin/([\w.-]+\.bin)", lambda m: b"bin/" + same.get(m[1].decode(), m[1].decode()).encode(), b)
with zipfile.ZipFile(out + ".part", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p, t in sorted(files, key=lambda x: x[1]):
        b = share(open(p, "rb").read()) if t.endswith(".lua") else open(p, "rb").read(); m = PRIVATE.search(b)
        if m: sys.exit("private text in %s: %r" % (t, m.group()))
        want[t] = hashlib.sha256(b).digest(); z.writestr(zipfile.ZipInfo(t, (2026, 1, 1, 0, 0, 0)), b, zipfile.ZIP_DEFLATED, 9)
with zipfile.ZipFile(out + ".part") as z:
    assert sorted(z.namelist()) == sorted(want)
    names = set(want); used = {("mods/emf_embervale_armory/" + n.decode()) for t in want if t.endswith(".lua") for n in re.findall(rb"bin/[\w.-]+\.bin", z.read(t))}
    assert used == {t for t in names if "/bin/" in t}, "a picture file is missing or not used"
    for t in want: assert hashlib.sha256(z.read(t)).digest() == want[t], t
os.replace(out + ".part", out); print(os.path.basename(out), len(want), "files, %.0f MB, unpacked %.0f MB" % (os.path.getsize(out) / 1e6, sum(os.path.getsize(p) for p, t in files) / 1e6))
