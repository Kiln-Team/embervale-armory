"""Reads export_chain2/chains.tsv (the chain_probe export) and prints one row per chain of every game model that has
one; checks the packed rest values against the joints' offsets. Usage: python -I survey.py <chains.tsv> [--md]"""
import json, math, re, sys

def load(path):
    rows = []
    for line in open(path, encoding="utf-8").read().split("\n"):
        f = line.split("\t")
        if f[0] == "ERR" or len(f) < 10:
            print("skipped:", line[:200], file=sys.stderr); continue
        js = lambda t: json.loads(re.sub(r"\bnil\b", "null", t))
        rows.append(dict(guid=f[0], name=f[1], hierarchy=f[2], joint_count=int(f[3]), model_hierarchy_joints=int(f[4]),
                         hierarchy_joints=f[5], skinning_map=js(f[6]), box=js(f[7]), cloth=f[8], chain=js(f[9])))
    return rows

def unpack(v):
    """One restPosition entry: three signed 10 bit numbers (x at bit 0, y at bit 10, z at bit 20), each a 511th of
    the extent."""
    out = []
    for shift in (0, 10, 20):
        c = (v >> shift) & 1023
        out.append(c - 1024 if c >= 512 else c)
    return out

def expected(lengths):
    """(extentRestPosition, extentMaxAllowedDist, restPosition) for a straight chain of these link lengths (metres)."""
    total = sum(lengths)
    extent = int(total * 1000)
    rest, run = [], 0.0
    for l in lengths:
        run += l
        q = max(-511, -int(round(run / (extent / 1000.0) * 511)))
        rest.append((q & 1023) << 10)
    return extent, int(total * 2000), rest

if __name__ == "__main__":
    rows = load(sys.argv[1])
    md = "--md" in sys.argv
    bad = 0
    for r in sorted(rows, key=lambda r: r["name"]):
        c = r["chain"]
        for i, ch in enumerate(c["chains2"]):
            cfg = ch["config"]
            b, e = ch["jointBeginIndex"], ch["jointEndIndex"]
            mats = c["modelMatrices"][b:e]
            lens = [math.sqrt(sum(m["pos"][k] ** 2 for k in "xyz")) for m in mats[1:]]
            offs = [[round(m["pos"][k], 4) for k in "xyz"] for m in mats[1:]]
            ext, mx, rest = expected(lens)
            rp = [unpack(v) for v in cfg["restPosition"]]
            ok = (ext == cfg["extentRestPosition"], mx == cfg["extentMaxAllowedDist"], rest == cfg["restPosition"])
            bad += not all(ok)
            if md:
                print("| %s | %s | %d/%d | %d | %d | %s | %.3f | %d | %d | %s | %s |" % (
                    r["name"], r["hierarchy"][:8], i + 1, len(c["chains2"]), r["joint_count"], cfg["count"],
                    " ".join("%.1f" % (l * 100) for l in lens), sum(lens), cfg["extentRestPosition"],
                    cfg["extentMaxAllowedDist"], c["anchorHierarchyJoints"][i] if i < len(c["anchorHierarchyJoints"]) else "?",
                    "yes" if all(ok) else "no " + str(ok)))
            else:
                print(r["name"], r["guid"], "hier", r["hierarchy"][:8], r["hierarchy_joints"], "palette", r["joint_count"],
                      "chain", i, "count", cfg["count"], "joints", c["joints"][b:e], "lens", [round(l, 4) for l in lens],
                      "extent", cfg["extentRestPosition"], cfg["extentMaxAllowedDist"], "rest", rp, "ok", ok,
                      "stretch", cfg["stretchLimit"], "compr", cfg["compressionLimit"], "motionR", cfg["motionRadius"],
                      "prad", cfg["particleRadius"], "angle", cfg["angleLimitCos"], "offs", offs if not all(ok) else "")
        if c["chains"] or c["configs"] or c["anchorRestPosition"] or c["restPosition"] or c["constraints"] or c["constraintJoints"]:
            print("  OLD-STYLE DATA:", r["name"], len(c["chains"]), len(c["configs"]), len(c["anchorRestPosition"]),
                  len(c["restPosition"]), len(c["constraints"]), len(c["constraintJoints"]))
    print("rows", len(rows), "chains not matching the formula:", bad, file=sys.stderr)
