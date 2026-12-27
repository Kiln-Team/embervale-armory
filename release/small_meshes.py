"""python small_meshes.py <unpacked pack> <levels, 0,2,4,6> [mm=0.05] [write]: smaller models for the compact download, after lods.py. Keeps only these levels of detail (the first one from nearby on),
points rounded to a grid of at most <mm>, normals and tangents to 8 bits. Cloth panels stay byte for byte. Without `write` it only prints the zipped size. Work on a copy."""
import concurrent.futures as cf, os, re, subprocess, sys, zlib
import numpy as np
import lods
num, M21 = lods.num, (1 << 21) - 1


def eight(v):                                                         # x10y10z10w2 signed -> the same with steps of four; the last two bits stay
    out = v & 0xC0000000
    for k in range(3):
        a = ((v >> (10 * k)) & 1023).astype(np.int64); a = np.where(a >= 512, a - 1024, a); a = np.clip(np.round(a / 4).astype(np.int64) * 4, -508, 508)
        out = out | ((a & 1023).astype(np.uint32) << np.uint32(10 * k))
    return out.astype("<u4")


def small(src, n, keep, mm):
    t, b, binary, blob, meshes, L, sc, of, sec = lods.read(src, n); b2 = bytearray(blob); done, worst, turn = {}, 0, 1
    for m in meshes:
        c, o = num(m, "vertexCount"), sec["vertexData"][0] + num(m, "vertexDataByteOffset"); cloth = bool(num(m, "clothMeshIndex"))
        if o in done: assert done[o] == cloth, n; continue
        done[o] = cloth
        if cloth: continue
        assert num(m, "vertexStride") == 24 and '"x21y21z21_unorm"' in m
        w = np.frombuffer(blob, "<u4", c * 2, o).reshape(-1, 2).astype(np.uint64); q = [w[:, 0] >> 11, ((w[:, 0] & 0x7FF) << 10) | ((w[:, 1] >> 21) & 0x3FF), w[:, 1] & M21]; r = []
        for a, s in zip(q, sc):
            k = max(0, int(np.floor(np.log2(mm / 1000 / s * M21)))); x = np.minimum(((a + np.uint64((1 << k) >> 1)) >> np.uint64(k)) << np.uint64(k), M21).astype(np.uint64); r.append(x); worst = max(worst, float(np.abs(x.astype(float) - a.astype(float)).max() / M21 * s * 1000))
        b2[o:o + c * 8] = np.stack([(r[0] << 11) | (r[1] >> 10), ((r[1] & 0x3FF) << 21) | (w[:, 1] & (1 << 31)) | r[2]], 1).astype("<u4").tobytes()
        for at in (8, 12):
            v = np.frombuffer(blob, "<u4", c, o + at * c); e = eight(v); b2[o + at * c:o + at * c + 4 * c] = e.tobytes()
            f = lambda v: (lambda a: a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9))(np.stack([np.where((x := ((v >> (10 * k)) & 1023).astype(np.int64)) >= 512, x - 1024, x) for k in range(3)], 1).astype(float))
            ln = np.linalg.norm(np.stack([np.where((x := ((v >> (10 * k)) & 1023).astype(np.int64)) >= 512, x - 1024, x) for k in range(3)], 1) / 511, axis=1); g = ln > .5; assert g.mean() > .9 and abs(np.median(ln) - 1) < .02, (n, at, float(np.median(ln)))
            turn = min(turn, float((f(v) * f(e)).sum(1)[g].min()))
    s0 = sec["indexData"][0]; new, table, lists, where, total, tri = [], [], [], {}, 0, []
    sizes = [float(x) for x in re.findall(r"pixelSize = ([\d.e-]+)", t)]; assert len(sizes) == len(L) == 8, n
    for j, l in enumerate(keep):
        start = len(new); tri.append(0)
        for m in meshes[L[l][0]:L[l][0] + L[l][1]]:
            raw = blob[s0 + num(m, "indexOffset") * 2:s0 + (num(m, "indexOffset") + num(m, "indexCount")) * 2]; assert len(raw) == num(m, "indexCount") * 2; tri[-1] += len(raw) // 6
            if raw not in where: where[raw] = total; lists.append(raw); total += len(raw) // 2
            new.append(re.sub(r"indexOffset = \d+", "indexOffset = %d" % where[raw], m))
        table.append("{meshOffset = %d, meshCount = %d, pixelSize = %s}" % (start, L[l][1], sizes[l] if j else "0.0"))
    body = b"".join(lists); data = bytes(b2[:s0]) + body; data += b"\0" * (-len(data) % 4)
    head, tail = t[:t.index("meshes = {")], t[t.index("skinningMap ="):]
    tail = re.sub(r"indexData = \{[^}]*\}", "indexData = {start = %d, count = %d}" % (s0, len(body)), re.sub(r"meshletData = \{[^}]*\}", "meshletData = {start = %d, count = 0}" % len(data), tail))
    text = head + "meshes = {\n  " + ",\n  ".join(new) + "\n}, lods = {\n  " + ",\n  ".join(table) + "\n}, " + tail
    return n, text, b, binary, blob, data, len(zlib.compress(blob, 9)), len(zlib.compress(data, 9)), worst, float(np.degrees(np.arccos(min(1, turn)))), tri


def job(a): return small(*a)


if __name__ == "__main__":
    P, keep = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]; mm = float(next((x[3:] for x in sys.argv[3:] if x.startswith("mm=")), .05)); write = "write" in sys.argv[3:]
    assert os.path.basename(os.path.realpath(P)) not in ("mod", "soft_mod", "lod_mod"), "work on a copy"
    N = sorted(f[:-9] for f in os.listdir(os.path.join(P, "src")) if f.endswith("_data.lua") and os.path.exists(os.path.join(P, "src", f[:-9] + "_blob.lua"))); a = b = 0; W = T = 0
    with cf.ProcessPoolExecutor(8) as ex:
        for n, text, lua, binary, blob, data, x, y, w, turn, tri in ex.map(job, [(P, n, keep, mm) for n in N], chunksize=4):
            a += x; b += y; W = max(W, w); T = max(T, turn)
            if not write: continue
            name = "%s_blob-%08x.bin" % (n, zlib.crc32(data)); os.remove(os.path.join(P, "bin", binary)); open(os.path.join(P, "bin", name), "wb").write(data)
            open(os.path.join(P, "src", n + "_data.lua"), "w", encoding="utf-8", newline="").write(text); open(os.path.join(P, "src", n + "_blob.lua"), "w", encoding="utf-8", newline="").write(lua.replace(binary, name).replace(str(len(blob)), str(len(data))))
            for f in ("_data.lua", "_blob.lua"): subprocess.run(["luajit", "-bl", os.path.join(P, "src", n + f)], check=True, stdout=subprocess.DEVNULL)
    print("%d models, zipped %.1f -> %.1f MB, a point moves at most %.4f mm, a normal turns at most %.2f degrees%s" % (len(N), a / 1e6, b / 1e6, W, T, "" if write else " (nothing written)"))
