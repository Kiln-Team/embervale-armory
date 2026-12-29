"""python rdo.py <unpacked pack> [bc7=0.5] [bc5=0.7] [bc1=0.7] [jobs=8] [only=<regular expression of file names>]: every picture file of the pack made to repeat itself more (rdo.cpp), so that the zip gets smaller; format and size stay. Results are kept in
$GEAR_WORK/rdo_cache by content and strength, so a second pass only does what is new. Files get the name of their new content. A pack that was here already must only get only=<the new files>: its pictures would be changed a second time."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import concurrent.futures as cf, hashlib, os, re, subprocess, sys, zlib
P = sys.argv[1]; L = dict(bc7=.5, bc5=.7, bc1=.7, jobs=8); L.update({a: float(b) for a, b in (x.split("=") for x in sys.argv[2:] if not x.startswith("only="))}); ONLY = next((x[5:] for x in sys.argv[2:] if x.startswith("only=")), ""); CACHE = (gear_paths.WORK + "/rdo_cache"); EXE = (gear_paths.WORK + "/lod/rdo.exe"); os.makedirs(CACHE, exist_ok=True); B = os.path.join(P, "bin")
assert os.path.basename(os.path.realpath(P)) not in ("mod", "soft_mod"), "work on a copy"
def chain(w, bs):                                                     # bytes of a full set of levels
    n = 0
    while True:
        n += max(1, (w + 3) // 4) ** 2 * bs
        if w == 1: return n
        w //= 2
FORMAT = {}                                                           # what each picture file really is, from the pack's own Lua files
for f in os.listdir(os.path.join(P, "src")):
    if f.endswith(".lua"):
        s = open(os.path.join(P, "src", f), encoding="utf-8", errors="replace").read(); m = re.search(r'format = "(\w+)"', s); w = re.search(r"\bwidth = (\d+)", s)
        for n in re.findall(r"bin/([\w.-]+\.bin)", s) if m and w else (): FORMAT.setdefault(n, set()).add((m[1], int(w[1])))
def kind(name, size):                                                 # BC6H (the glow) and everything unknown stays as it is
    if len(FORMAT.get(name, ())) != 1: return None
    (form, w), = FORMAT[name]; f = {"BC7": "bc7", "BC5": "bc5", "BC1": "bc1"}.get(form.split("_")[0])
    return (f, w) if f and size == chain(w, 8 if f == "bc1" else 16) else None
def one(n):
    f = os.path.join(B, n); d = open(f, "rb").read(); k = kind(n, len(d))
    if not k: return n, None, len(d), 0, 0, 0
    c = os.path.join(CACHE, "%s-%s-%g.bin" % (hashlib.sha256(d).hexdigest()[:24], k[0], L[k[0]])); e = c + ".txt"
    if not os.path.exists(e): r = subprocess.run([EXE, k[0], str(k[1]), str(k[1]), str(L[k[0]]), "4096" if k[0] != "bc7" else "1024", f, c], capture_output=True, text=True); assert r.returncode == 0, (n, r.stdout, r.stderr); open(e, "w").write(r.stdout.strip())
    q = open(c, "rb").read(); assert len(q) == len(d); a, b = (len(zlib.compress(x, 9)) for x in (d, q))
    return (n, c, a, b, float(open(e).read()), k[0]) if b < a * .985 else (n, None, a, a, 0, k[0])
if __name__ == "__main__":
    N = sorted((n for n in os.listdir(B) if re.search(ONLY, n) and kind(n, os.path.getsize(os.path.join(B, n)))), key=lambda n: -os.path.getsize(os.path.join(B, n))); print(len(N), "pictures of", len(os.listdir(B)), "files", flush=True); ren, tot, err = {}, {}, {}
    with cf.ThreadPoolExecutor(int(L["jobs"])) as ex:
        for i, (n, c, a, b, e, k) in enumerate(ex.map(one, N)):
            t = tot.setdefault(k, [0, 0]); t[0] += a; t[1] += b; err.setdefault(k, []).append((e, n))
            if c: ren[n] = c
            if i % 100 == 99: print(i + 1, {k: "%.0f -> %.0f MB" % (v[0] / 1e6, v[1] / 1e6) for k, v in tot.items()}, flush=True)
    new = {}
    for n, c in ren.items(): d = open(c, "rb").read(); m = re.sub(r"-[0-9a-f]{8}\.bin$", "-%s.bin" % hashlib.sha256(d).hexdigest()[:8], n); open(os.path.join(B, m), "wb").write(d); new[n] = m
    for f in os.listdir(os.path.join(P, "src")):
        if f.endswith(".lua"):
            q = os.path.join(P, "src", f); s = open(q, "rb").read(); t = re.sub(rb"bin/([\w.-]+\.bin)", lambda m: b"bin/" + new.get(m[1].decode(), m[1].decode()).encode(), s)
            if s != t: open(q, "wb").write(t)
    [os.remove(os.path.join(B, n)) for n, m in new.items() if m != n]
    for k, v in tot.items(): print(k, "%.0f -> %.0f MB zipped" % (v[0] / 1e6, v[1] / 1e6), "worst errors", sorted(err[k])[-3:])
