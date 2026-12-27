"""Helpers over the nwk_probe export: seq.py item <debugName>  |  seq.py show <sequence guid> [full]"""
import sys, glob, os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "export_nwk")
def load_seqs():
    seqs, cur = {}, None
    for f in sorted(glob.glob(os.path.join(D, "sequences_*.txt"))):
        for line in open(f, encoding="utf-8", errors="replace"):
            p = line.rstrip("\n").split("\t")
            if p[0] == "SEQ": cur = {"guid": p[1], "subs": []}; seqs[p[1]] = cur
            elif p[0] == "SUB": cur["subs"].append({"name": p[2], "length": p[3], "loop": p[4], "dir": p[5], "ev": []})
            elif p[0] == "EV": cur["subs"][-1]["ev"].append(p[1:])
    return seqs
def items():
    out = {}
    for line in open(os.path.join(D, "items_seq.tsv"), encoding="utf-8", errors="replace"):
        p = line.rstrip("\n").split("\t")
        if p[0] != "ERR": out[p[1]] = p
    return out
def short(ev, full=False):
    ty = ev[0].replace("keen::actor::", "").replace("keen::", "")
    body = ev[1]
    t = re.search(r'"time":\{"value":(-?\d+)\}', body); d = re.search(r'"duration":\{"value":(-?\d+)\}', body)
    head = "%-28s t=%.3f d=%.3f" % (ty, int(t.group(1)) / 1e9 if t else -1, int(d.group(1)) / 1e9 if d else -1)
    if full: return head + " " + body + " " + " ".join(ev[2:])
    keep = []
    for k in ("templateReference", "impact", "spawnTransform", "attachmentSlot", "spawnSlot", "isProjectile", "consume", "followUp", "triggeredBy", "force", "addGravity", "transferUsedItem", "addWeaponReference", "despawnAfterSequence"):
        m = re.search(r'"%s":("[^"]*"|\{[^}]*\}|[^,}]*)' % k, body)
        if m: keep.append(k + "=" + m.group(1))
    return head + " " + " ".join(keep) + " " + " ".join(ev[2:])
if __name__ == "__main__":
    if sys.argv[1] == "item":
        p = items()[sys.argv[2]]
        names = ["guid", "name", "category", "ammo", "weaponCat", "slot", "primaryAnim", "secondaryAnim", "impactEntity", "program", "visualEntity", "visualModel", "placedEntity", "buildZoneRequired", "restrict/maxDist", "placementConsume", "crosshair", "seqTag", "targeting", "damageSetup", "maxStack", "flags", "pidEntity", "materialInteraction", "config"]
        for n, v in zip(names, p): print(n, "=", v)
        for q in p[25].split(" ;; "): print("  SEQ", q)
    else:
        seqs = load_seqs(); q = seqs[sys.argv[2]]
        want = sys.argv[3] if len(sys.argv) > 3 else ""
        for sub in q["subs"]:
            print("SUB", sub["name"], "len", int(sub["length"].split(":")[-1].strip("} ")) / 1e9 if ":" in sub["length"] else sub["length"], sub["loop"], sub["dir"])
            for ev in sub["ev"]:
                if want == "full" or want == "" or want in ev[0]:
                    if want == "" and ("Notifier" in ev[0] or "Camera" in ev[0] or "Noise" in ev[0] or "Adaptive" in ev[0]): continue
                    print("  ", short(ev, want != ""))
