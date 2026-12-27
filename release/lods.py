"""python lods.py <from pack> <to pack> <prop ...|all>: gives each model of an unpacked compact pack real levels of detail. Level 0 (what one sees up close), the
points, textures and the cloth panels' own lists stay byte for byte; the farther levels are new triangle lists over the same points (lods.mjs, meshoptimizer).
<to pack> may be the same folder; level 0 is always the source, so running it twice changes nothing. Equal lists are stored once. Never use it on release/mod.
LOCKS=1 in the environment : locks of hair, feathers and barbs that the simplifier has eaten come back as one or two triangles over their own points, see locks()."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import json, os, re, shutil, subprocess, sys, tempfile, zlib
import numpy as np
HERE = os.environ.get("LODS_MJS", os.path.dirname(os.path.abspath(__file__))); PIXELS = [.001, .002, .004, .008, .016, .032, .064]     # metres one pixel covers when the level takes over
MESH = re.compile(r"\{boundingSphere = .*?positionQuantization = \"x21y21z21_unorm\"\}", re.S); LODS = re.compile(r"\{meshOffset = (\d+), meshCount = (\d+), pixelSize = [\d.e-]+\}")
num = lambda s, k: int(re.search(r"\b%s = (\d+)" % k, s)[1])


def read(src, name):
    t = open(os.path.join(src, "src", name + "_data.lua"), encoding="utf-8").read(); b = open(os.path.join(src, "src", name + "_blob.lua"), encoding="utf-8").read()
    binary = re.search(r'"bin/([^"]+)"', b)[1]; blob = open(os.path.join(src, "bin", binary), "rb").read(); assert b.count("%d" % len(blob)) >= 3, name
    vec = lambda k: np.array([float(x) for x in re.search(r"%s = \{x = ([^,]+), y = ([^,]+), z = ([^}]+)\}" % k, t).groups()])
    sec = {k: tuple(map(int, re.search(r"%s = \{start = (\d+), count = (\d+)\}" % k, t).groups())) for k in ("vertexData", "skinningData", "indexData", "meshletData", "blendShapeData")}
    return t, b, binary, blob, MESH.findall(t), [tuple(map(int, x)) for x in LODS.findall(t)], vec("positionScale"), vec("positionOffset"), sec


def points(blob, sec, m, sc, of):
    n = num(m, "vertexCount"); o = sec["vertexData"][0] + num(m, "vertexDataByteOffset"); w = np.frombuffer(blob, "<u4", n * 2, o).reshape(-1, 2).astype(np.int64); M = (1 << 21) - 1
    q = np.stack([w[:, 0] >> 11, ((w[:, 0] & 0x7FF) << 10) | ((w[:, 1] >> 21) & 0x3FF), w[:, 1] & M], 1); s = np.frombuffer(blob, "<u4", n, o + n * 8)
    nr = np.stack([(s >> (10 * k)) & 1023 for k in range(3)], 1).astype(np.int64); nr = np.where(nr >= 512, nr - 1024, nr) / 511; uv = np.frombuffer(blob, "<f2", n * 2, o + n * 20).reshape(-1, 2)
    return (of + q / M * sc).astype("<f4"), np.hstack([nr, uv]).astype("<f4")


def locks(p, T0, T, level):
    """p points, T0 the triangles of level 0, T those of this level. Every loose part that was thin (a lock, a feather, a barb: at most 200 triangles) and has less than KEEP of its surface left gets, in place of what is left,
    a four-cornered leaf over its own points: root, tip and the widest place on each side (from level 6 on the biggest triangle of the four). A closed part (a flat tube) gets one for each side. The points stay as they are"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    KEEP = .75; T0, T = T0.reshape(-1, 3).astype(int), T.reshape(-1, 3).astype(int); w = np.unique(np.round(p / 4e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); e = w[T0]; n = w.max() + 1
    lab = connected_components(coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n)), directed=False)[1][w]; cross = lambda t: np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) / 2
    c0 = cross(T0); a0 = np.linalg.norm(c0, axis=1); L0, L1 = lab[T0[:, 0]], lab[T[:, 0]]; m = lab.max() + 1; count, A0 = np.bincount(L0, minlength=m), np.bincount(L0, a0, m); A1 = np.bincount(L1, np.linalg.norm(cross(T), axis=1), m); todo = np.flatnonzero((count > 0) & (count <= 200) & (A1 < KEEP * A0)); order = np.argsort(L0, kind="stable"); at = np.searchsorted(L0[order], np.arange(m + 1)); out, gone = [], np.zeros(m, bool)
    for l in todo:
        f = order[at[l]:at[l + 1]]; c, a = c0[f], a0[f]
        if a.sum() < 1e-7: continue
        q = p[np.unique(T0[f])]; ax = np.linalg.svd(q - q.mean(0), full_matrices=False)[2]; closed = np.linalg.norm(c.sum(0)) < .35 * a.sum(); side = c @ ax[2]; new, area = [], 0
        for g in ((side > 0, side < 0) if closed else (a > 0,)):
            if not g.any(): continue
            v = np.unique(T0[f[g]]); nn = c[g].sum(0); nn = nn / (np.linalg.norm(nn) + 1e-12); s = np.cross(nn, ax[0]); s /= np.linalg.norm(s) + 1e-12; x, y = p[v] @ ax[0], p[v] @ s; r, t = v[x.argmin()], v[x.argmax()]; mid = y - np.interp(x, [x.min(), x.max()], [y[x.argmin()], y[x.argmax()]]); k = [r, v[mid.argmin()], t, v[mid.argmax()]]
            tri = np.array([(k[0], k[1], k[2]), (k[0], k[2], k[3])]); d = cross(tri); tri = np.where(((d @ nn) < 0)[:, None], tri[:, ::-1], tri); b = np.linalg.norm(d, axis=1)
            if level >= 6: alt = np.array([(k[0], k[1], k[3]), (k[1], k[2], k[3])]); d = cross(alt); alt = np.where(((d @ nn) < 0)[:, None], alt[:, ::-1], alt); tri, b = np.concatenate([tri, alt]), np.r_[b, np.linalg.norm(d, axis=1)]; j = b.argmax(); tri, b = tri[j:j + 1], b[j:j + 1]
            ok = b > 1e-8; new.append(tri[ok]); area += b[ok].sum()
        if area > A1[l] and new: out += new; gone[l] = True
    return np.concatenate([T[~gone[L1]]] + out).ravel(), int(gone.sum())


def main(src, to, names):
    assert os.path.basename(os.path.abspath(to)) != "mod"
    if names == ["all"]: names = sorted(f[:-9] for f in os.listdir(os.path.join(src, "src")) if f.endswith("_data.lua") and os.path.exists(os.path.join(src, "src", f[:-9] + "_blob.lua")))
    W = tempfile.mkdtemp(prefix="lods_", dir=os.environ.get("LOD_WORK", gear_paths.WORK)); jobs = [[], [], [], []]; got = {}; R = {n: read(src, n) for n in names}
    index = lambda r, m: np.frombuffer(r[3], "<u2", num(m, "indexCount"), r[8]["indexData"][0] + num(m, "indexOffset") * 2)
    for n, r in R.items():
        o, c = r[5][0]
        for g, m in enumerate(r[4][o:o + c]):
            if num(m, "clothMeshIndex"): continue
            p, a = points(r[3], r[8], m, r[6], r[7]); i = index(r, m).astype("<u4"); k = "%s-%d" % (n, g); p.tofile(W + "/%s.pos" % k); a.tofile(W + "/%s.att" % k); i.tofile(W + "/%s.idx" % k)
            min(jobs, key=lambda q: sum(x["n"] for x in q)).append({"id": k, "pixels": PIXELS, "n": len(i)})
    run = []
    for k, q in enumerate(jobs):
        d = W + "/%d" % k; os.mkdir(d); json.dump(q, open(d + "/jobs.json", "w"))
        for j in q: [os.rename(W + "/%s.%s" % (j["id"], e), d + "/%s.%s" % (j["id"], e)) for e in ("pos", "att", "idx")]
        run.append((d, subprocess.Popen(["node", os.path.join(HERE, "lods.mjs"), d])))
    for d, p in run:
        assert p.wait() == 0, "node failed in " + d
        for x in json.load(open(d + "/done.json")): got[x["id"]] = (d, x["got"])
    before = after = 0
    for n, (t, b, binary, blob, meshes, lods, sc, of, sec) in R.items():
        o, c = lods[0]; first = meshes[o:o + c]; new, table, lists, where, total = [], [], [], {}, 0; tri = []; r = R[n]
        for L in range(len(PIXELS) + 1):
            tri.append(0); start = len(new)
            for g, m in enumerate(first):
                if num(m, "clothMeshIndex"): i = index(r, meshes[lods[min(L, len(lods) - 1)][0] + g])
                elif L == 0: i = index(r, m)
                else:
                    d, _ = got["%s-%d" % (n, g)]; i = np.fromfile(d + "/%s-%d_%d.idx" % (n, g, L - 1), "<u4").astype("<u2")
                    if len(i) < 12: i = last[g]
                    if os.environ.get("LOCKS"): i, _ = locks(points(r[3], r[8], m, r[6], r[7])[0].astype(float), index(r, m), i, L); i = i.astype("<u2")
                if L and not num(m, "clothMeshIndex") and len(i) > len(last[g]): i = last[g]
                if g == 0: now = []
                now.append(i); raw = i.astype("<u2").tobytes(); tri[-1] += len(i) // 3; assert len(i) % 3 == 0 and i.max() < num(m, "vertexCount")
                if raw not in where: where[raw] = total; lists.append(raw); total += len(i)
                new.append(re.sub(r"indexCount = \d+", "indexCount = %d" % len(i), re.sub(r"indexOffset = \d+", "indexOffset = %d" % where[raw], m)))
            last = now; table.append("{meshOffset = %d, meshCount = %d, pixelSize = %s}" % (start, len(first), PIXELS[L - 1] if L else "0.0"))
        s0, n0 = sec["indexData"]; body = b"".join(lists); data = blob[:s0] + body; data += b"\0" * (-len(data) % 4); assert s0 == sum(sec["skinningData"]) or sec["skinningData"][1] == 0, n
        head, tail = t[:t.index("meshes = {")], t[t.index("skinningMap ="):]; assert sec["meshletData"][1] == 0 and sec["blendShapeData"][1] == 0
        tail = re.sub(r"indexData = \{[^}]*\}", "indexData = {start = %d, count = %d}" % (s0, len(body)), re.sub(r"meshletData = \{[^}]*\}", "meshletData = {start = %d, count = 0}" % len(data), tail))
        name = "%s_blob-%08x.bin" % (n, zlib.crc32(data)); text = head + "meshes = {\n  " + ",\n  ".join(new) + "\n}, lods = {\n  " + ",\n  ".join(table) + "\n}, " + tail
        if os.path.exists(os.path.join(to, "bin", binary)): os.remove(os.path.join(to, "bin", binary))
        open(os.path.join(to, "bin", name), "wb").write(data); open(os.path.join(to, "src", n + "_data.lua"), "w", encoding="utf-8", newline="").write(text)
        open(os.path.join(to, "src", n + "_blob.lua"), "w", encoding="utf-8", newline="").write(b.replace(binary, name).replace(str(len(blob)), str(len(data))))
        for f in ("_data.lua", "_blob.lua"): subprocess.run(["luajit", "-bl", os.path.join(to, "src", n + f)], check=True, stdout=subprocess.DEVNULL)
        before += len(blob); after += len(data); print("%-22s %s  %.1f -> %.1f MB" % (n, " ".join(map(str, tri)), len(blob) / 1e6, len(data) / 1e6))
    shutil.rmtree(W); print("LODS %d models, %.0f -> %.0f MB" % (len(R), before / 1e6, after / 1e6))


if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3:])
