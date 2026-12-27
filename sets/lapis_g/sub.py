"""small helper: sub(file, (old, new), ...): each old text must be there exactly once"""
def sub(f, *prs):
    t = open(f, encoding="utf8").read()
    for a, b in prs: assert t.count(a) == 1, (f, a[:70], t.count(a)); t = t.replace(a, b)
    open(f, "w", encoding="utf8", newline="\n").write(t)
