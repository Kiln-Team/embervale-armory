"""Splits the whole-template dump (tpl_*.txt) into a dict guid -> text; used by tpl.py."""
import glob, os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "export_nwk")
_cache = None
def all_templates():
    global _cache
    if _cache is None:
        _cache = {}
        for f in sorted(glob.glob(os.path.join(D, "tpl_*.txt"))):
            cur, g = [], None
            for line in open(f, encoding="utf-8", errors="replace"):
                if line.startswith("# "):
                    if g: _cache[g] = "".join(cur)
                    g = line.rstrip("\n").rsplit(" ", 1)[1]; cur = [line]
                else: cur.append(line)
            if g: _cache[g] = "".join(cur)
    return _cache
