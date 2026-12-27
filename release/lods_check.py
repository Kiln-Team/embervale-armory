"""python lods_check.py <pack before> <pack after>: every model's points and closest level are the same triangles in the same order, levels only get simpler, nothing else in the pack differs."""
import filecmp, os, re, sys
import numpy as np, lods
a, b = sys.argv[1:]; names = sorted(f[:-9] for f in os.listdir(a + "/src") if f.endswith("_data.lua") and os.path.exists(a + "/src/" + f[:-9] + "_blob.lua")); bad = 0; own = set()
for n in names:
    x, y = lods.read(a, n), lods.read(b, n); own |= {n + "_data.lua", n + "_blob.lua", x[2], y[2]}; s = x[8]["indexData"][0]; ok = x[3][:s] == y[3][:s] and s == y[8]["indexData"][0]; prev = None
    head = lambda r: r[0][:r[0].index("meshes = {")]; ok &= head(x) == head(y); ok &= re.sub(r"(index|meshlet)Data = \{[^}]*\}", "", x[0][x[0].index("skinningMap ="):]) == re.sub(r"(index|meshlet)Data = \{[^}]*\}", "", y[0][y[0].index("skinningMap ="):])
    lst = lambda r, m: np.frombuffer(r[3], "<u2", lods.num(m, "indexCount"), r[8]["indexData"][0] + 2 * lods.num(m, "indexOffset"))
    for g in range(x[5][0][1]): ok &= np.array_equal(lst(x, x[4][g]), lst(y, y[4][g]))
    for L, (o, c) in enumerate(y[5]):
        t = [len(lst(y, m)) for m in y[4][o:o + c]]; ok &= c == x[5][0][1] and all(t) and (prev is None or all(p >= q for p, q in zip(prev, t))); prev = t
        ok &= all(int(lst(y, m).max()) < lods.num(m, "vertexCount") for m in y[4][o:o + c])
        if len(x[5]) > 1: ok &= all(np.array_equal(lst(x, x[4][x[5][L][0] + g]), lst(y, y[4][o + g])) for g in range(c) if lods.num(y[4][o + g], "clothMeshIndex"))
    if not ok: bad += 1; print("DIFFERENT", n)
files = lambda r: {os.path.relpath(os.path.join(d, f), r) for d, _, fs in os.walk(r) for f in fs if f not in own}; A, B = files(a), files(b); other = sorted(A ^ B) + [f for f in A & B if not filecmp.cmp(os.path.join(a, f), os.path.join(b, f), False)]
print(len(names), "models,", bad, "bad;", len(A), "other files,", len(other), "differ", other[:5]); sys.exit(bool(bad or other))
