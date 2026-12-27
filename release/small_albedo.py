"""python small_albedo.py <unpacked pack> <MB to save> [write]: colour maps 2048 wide lose their largest level where it shows least (measured: the largest level against the next one made larger), until about so many zipped MB are saved. For the compact download, after rdo.py. Work on a copy."""
import concurrent.futures as cf, hashlib, io, os, re, struct, sys, zlib
import numpy as np
from PIL import Image
P, WANT = sys.argv[1], float(sys.argv[2]) * 1e6; S, B = os.path.join(P, "src"), os.path.join(P, "bin"); assert os.path.basename(os.path.realpath(P)) not in ("mod", "soft_mod", "lod_mod"), "work on a copy"
FULL, CUT = 5592432, 2048 * 2048
def bc7(d, w):
    h = b"DDS " + struct.pack("<7I", 124, 0x81007, w, w, len(d), 0, 1) + b"\0" * 44 + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + struct.pack("<5I", 98, 3, 0, 1, 0)
    return Image.open(io.BytesIO(h + d)).convert("RGB")
def look(f):
    t = open(os.path.join(S, f), encoding="utf-8", newline="").read(); b = re.search(r"bin/([\w.-]+\.bin)", t)
    if not b or "width = 2048" not in t: return None
    d = open(os.path.join(B, b[1]), "rb").read()
    if len(d) != FULL: return None
    a = np.asarray(bc7(d[:CUT], 2048), np.float32); s = np.asarray(bc7(d[CUT:CUT + CUT // 4], 1024).resize((2048, 2048), Image.BICUBIC), np.float32)
    e = np.abs(a - s).mean(2); return float(np.sqrt((e ** 2).mean())), len(zlib.compress(d, 6)) - len(zlib.compress(d[CUT:], 6)), f, b[1]
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(4) as ex: L = sorted(x for x in ex.map(look, [f for f in sorted(os.listdir(S)) if f.endswith("_albedo.lua")]) if x)
    got, n = 0, 0
    for e, save, f, old in L:
        go = got < WANT; print("%s %5.2f %5.2f MB %s" % ("cut " if go else "keep", e, save / 1e6, f))
        if not go: continue
        got += save; n += 1
        if "write" not in sys.argv: continue
        q = os.path.join(S, f); t = open(q, encoding="utf-8", newline="").read(); assert t.count("s:sub(") == 12, f
        d = open(os.path.join(B, old), "rb").read()[CUT:]; new = re.sub(r"-[0-9a-f]{8}\.bin$", "-%s.bin" % hashlib.sha256(d).hexdigest()[:8], old)
        t = t.replace("s:sub(1, %d), " % CUT, "", 1).replace(old, new).replace("#s == %d" % FULL, "#s == %d" % len(d)).replace("2048", "1024").replace("12 levels", "11 levels")
        t = re.sub(r"s:sub\((\d+), (\d+)\)", lambda m: "s:sub(%d, %d)" % (int(m[1]) - CUT, int(m[2]) - CUT), t); assert t.count("s:sub(") == 11 and "s:sub(1, 1048576)" in t, f
        open(os.path.join(B, new), "wb").write(d); open(q, "w", encoding="utf-8", newline="").write(t); os.remove(os.path.join(B, old))
    print("SMALL %d of %d colour maps cut, about %.1f MB" % (n, len(L), got / 1e6))
