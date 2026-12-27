"""Loads a model dump (JSON that may hold nan/inf) without a strict parser."""
import json, re, glob, os, sys

def load(path):
    t = open(path, encoding="utf-8").read()
    return json.loads(t, parse_constant=lambda s: float("nan") if "N" in s else float(s.replace("Infinity", "inf")))

def load_loose(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r'(?<![\w"])-?nan(\(ind\))?(?![\w"])', 'NaN', t)
    t = re.sub(r'(?<=[:\[,])nil(?=[,\]}])', 'null', t)
    t = re.sub(r'(?<![\w"])(-?)inf(?![\w"])', r'\1Infinity', t)
    return json.loads(t)

def shape(v, depth=0, maxd=6):
    if isinstance(v, dict):
        if depth >= maxd: return "{...}"
        return {k: shape(x, depth + 1, maxd) for k, x in v.items()}
    if isinstance(v, list):
        if not v: return "[]"
        return "[%d x %s]" % (len(v), json.dumps(shape(v[0], depth + 1, maxd)) if isinstance(v[0], (dict, list)) else type(v[0]).__name__)
    return v

if __name__ == "__main__":
    for p in sys.argv[1:]:
        for f in sorted(glob.glob(p)):
            try: m = load_loose(f)
            except Exception as e:
                print(f, "ERR", e); continue
            c = m.get("cloth") if isinstance(m, dict) else None
            print(os.path.basename(f), "keys" if c else "", list(m.keys())[:40] if not c else "")
            if c:
                print(json.dumps(shape(c), indent=1)[:6000])
                print("collider", json.dumps(shape(m.get("collider")))[:1500])
                print("sleeves", json.dumps(shape(m.get("sleeves")))[:1500])
