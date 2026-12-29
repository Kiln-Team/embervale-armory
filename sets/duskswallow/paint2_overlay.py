"""python paint2_overlay.py <unpacked pack>: the second paint of the Dusk Swallow and the Lady over any built pack (v027h or later): 30 + 9 files of textures and bag pictures, their .bin, the replaced .bin away. Models, GUIDs, content script stay. Then release/textures_check.py."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, re, shutil, sys
P = sys.argv[1]; F = [(gear_paths.WORK + "/%s/paint2/files") % s for s in ("duskswallow", "unlithour")]; n = 0; rd = lambda f: open(f, encoding="utf-8", errors="replace").read(); bins = lambda t: set(re.findall(r"bin/([\w.-]+\.bin)", t)); G = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"); shape = lambda t: re.findall(r"(?:width|height|format)\s*=\s*[\"\w]+|BC\d\w*", t)
def put(a, b):
    if os.path.lexists(b): os.remove(b)                              # never through a hard link
    shutil.copyfile(a, b)
for d in F:
    for f in sorted(os.listdir(d + "/src")):
        new, at = rd(d + "/src/" + f), P + "/src/" + f; assert os.path.exists(at), "the pack has no " + f; old = rd(at); assert G.findall(new) == G.findall(old), ("GUIDs", f)
        if shape(new) != shape(old): print("other size or format:", f, shape(old)[:4], shape(new)[:4])
        for b in bins(new): put(d + "/bin/" + b, P + "/bin/" + b)
        for b in bins(old) - bins(new): os.path.exists(P + "/bin/" + b) and os.remove(P + "/bin/" + b)
        put(d + "/src/" + f, at); n += 1
print(n, "files laid over", P)
