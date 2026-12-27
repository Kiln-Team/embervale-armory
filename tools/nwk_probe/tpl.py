"""tpl.py <name regex or guid prefix> [depth]: a short view of templates: components, impact program nodes, configs, linked templates."""
import sys, re, os, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
IDX = {}
for line in open(os.path.join(D, "export_nwk", "templates_index.tsv"), encoding="utf-8", errors="replace"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 3: IDX[p[0]] = (p[1], p[2])
PROG = {}
for line in open(os.path.join(D, "export_impact", "res_keen__ImpactProgram.txt"), encoding="utf-8", errors="replace"):
    g, _, body = line.partition("\t")
    names = []
    for m in re.finditer(r'"dbgName":"([^"]*)"', body):
        n = m.group(1).split("::")[0]
        if n not in names: names.append(n)
    PROG[g] = names
ITEMS = {}
for line in open(os.path.join(D, "export_nwk", "items_seq.tsv"), encoding="utf-8", errors="replace"):
    p = line.split("\t", 3)
    if len(p) > 2: ITEMS[p[0]] = p[1]
GUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
SKIP = {"CurrentTransform", "LastTransform", "RenderTransform", "Debug", "SpawnTime", "Velocity", "ClientCollider", "CastColliderShape", "SelectedTargets", "ImpactHierarchy", "AudioComponent", "VfxComponent", "DoNotSave", "LerpRenderTransform", "AudioResourceComponent", "VfxComponentResource", "DismantleOverride"}
def name_of(g):
    if g in IDX: return "T:" + IDX[g][0]
    if g in ITEMS: return "I:" + ITEMS[g]
    if g in PROG: return "P:" + ",".join(PROG[g][:14])
    return None
def read(g):
    from tplall import all_templates
    return all_templates().get(g)
def show(g, depth, seen, ind=""):
    if g in seen: return
    seen.add(g)
    nm = IDX.get(g, ("?", ""))
    print(ind + "### %s %s" % (nm[0], g))
    body = read(g)
    if body is None:
        print(ind + "  (not dumped) components: " + nm[1]); return
    linked = []
    comp = None
    for line in body.split("\n")[1:]:
        if line.startswith("## "):
            comp = line[3:].replace("keen::ecs::", ""); continue
        if comp in SKIP: continue
        if line.startswith("COLLIDER"):
            sh = re.findall(r"keen::ecs::(\w+)ColliderData=.*?\"shape\":(\{.*?\}\}|\{[^}]*\})", line)
            fl = re.search(r'flags=(\{.*?\}) shapes', line)
            print(ind + "    collider " + (fl.group(1) if fl else "") + " " + "; ".join(a + b for a, b in sh)[:300]); continue
        if line.startswith("SHAPES"):
            print(ind + "    " + line[:400]); continue
        if line.startswith("CONFIG"):
            for m in re.finditer(r"keen::impact::(\w+)=\{.*?\"configGuid\":\"([^\"]+)\".*?\"value\":(\"[^\"]*\"|\{[^}]*\}|\[[^\]]*\]|[^,}]*)\}", line):
                v = m.group(3).strip('"'); n = name_of(v)
                print(ind + "    cfg %s %s = %s %s" % (m.group(1), m.group(2)[:8], v, n or ""))
                if v in IDX: linked.append(v)
            continue
        txt = line
        if comp in ("ColliderResourceComponent", "ImpactConfiguration"):
            txt = re.sub(r'"dataArray".*', '', line)[:0]
            m = re.search(r'"physicsSetup":\{[^}]*\}', line)
            if m: txt = m.group(0)
        if len(txt) > 420: txt = txt[:420] + "..."
        print(ind + "  " + comp + " " + txt)
        for m in GUID.finditer(line):
            n = name_of(m.group(0))
            if n and m.group(0) != g:
                print(ind + "      -> %s %s" % (m.group(0)[:8], n[:200]))
                if m.group(0) in IDX: linked.append(m.group(0))
    if depth > 0:
        for l in linked: show(l, depth - 1, seen, ind + "    ")
if __name__ == "__main__":
    pat = sys.argv[1]; depth = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    seen = set()
    for g, (n, c) in IDX.items():
        if g.startswith(pat) or re.search(pat, n): show(g, depth, seen)
