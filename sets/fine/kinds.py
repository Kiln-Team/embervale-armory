"""What each part of a piece's old picture is made of, noted while its own tex.py runs with every brush lifted: python fine/kinds.py <set folder> <piece> -> {region: brush} on one line"""
import json, os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); d, piece = os.path.abspath(sys.argv[1]), sys.argv[2]; sys.path.insert(0, os.path.join(HERE, "..", "kit3"))
OLD = dict(amberback=dict(SHELL="metal", LAME="metal", RIM="rim", HORN="metal", AMBER="glow", WOOD="wood", GRIP="hide", DARK="set"), tuskreaver=dict(WOOD="wood", TUSK="bone", COPPER="metal", GRIP="hide", RIM="rim", BRISTLE="pelt", BLADE="metal"),
           fenstalker=dict(LIMB="wood", SCALE="bone", GRIP="hide", BRASS="rim", GLOW="glow", CORD="cloth", BLADE="metal"), mothoracle=dict(WOOD="wood", WING="wing", BRASS="rim", GLOW="glow", CORD="cloth", FLUFF="pelt", DARK="cloth"))
if not os.path.exists(os.path.join(d, "tex.py")) and os.path.exists(os.path.join(d, "weapon_tex.py")):      # the oldest weapons: a layout of their own, W_<name> = x0, y0, x1, y1
    import glob, importlib
    sys.path.insert(0, d); m = importlib.import_module(os.path.basename(glob.glob(os.path.join(d, "*_shape.py"))[0])[:-3]); k = OLD[os.path.basename(d)]
    print(json.dumps({**k, "_places": {n: list(getattr(m, "W_" + n)) for n in k if hasattr(m, "W_" + n)}})); sys.exit()
import paint3, places, types
R = {tuple(v): k for k, v in places.of(piece).items()}; seen = {}
def brush(name, old):
    def f(*a, **k):
        for x in a:
            if isinstance(x, tuple) and x in R and not (name in ("hem", "emit", "glow") and R[x] in seen): seen[R[x]] = name
        return None
    return f
import numpy as np
class Any:                                                           # stands in for whatever a brush would have given back
    def __getattr__(s, k): return lambda *a, **q: s
class Atlas:
    def set(s, r, *a, **k):
        if tuple(r) in R: seen.setdefault(R[tuple(r)], "set")
    def __getattr__(s, k): return np.zeros((2048, 2048, 3), np.float32) if len(k) < 7 else (lambda *a, **q: None)
KEEP = {"start", "finish", "size", "noise", "ramp", "box", "lerp", "smooth"}
for n, v in list(vars(paint3).items()):
    if isinstance(v, types.FunctionType) and v.__module__ == "paint3" and n not in KEEP: setattr(paint3, n, brush(n, v))
o = paint3.start; paint3.start = lambda f, p: (Atlas(),) + o(f, p)[1:]
def stop(*a, **k): raise SystemExit
paint3.finish = stop; sys.argv = ["tex.py", piece]
try: runpy.run_path(os.path.join(d, "tex.py"), run_name="__main__")
except SystemExit: pass
except Exception: pass                                                # a set's own drawing on top of the brushes: the brush was noted before it
print(json.dumps(seen))
