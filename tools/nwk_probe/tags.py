"""Which entity tags gate which hit boxes, and which items carry each tag."""
import re, sys, collections
sys.path.insert(0, __import__("os").path.dirname(__file__))
from seq import load_seqs, items
seqs = load_seqs(); its = items()
tag_items = collections.defaultdict(set); seq_users = collections.defaultdict(set)
for name, p in its.items():
    if len(p) < 26: continue
    for q in p[25].split(" ;; "):
        f = q.split("|")
        if len(f) < 7: continue
        fam = re.sub(r"_T\d+(-TX)?_", "_", name); fam = re.sub(r"(Epic)?_?\d+.*$", "", fam)
        tag_items[f[5]].add(p[6] + ":" + fam); seq_users[f[2]].add((name, f[0], f[5]))
    tag_items["EQ:" + p[17]].add(p[6] + ":" + name[:30])
def shape(extra):
    out = []
    for m in re.finditer(r"keen::ecs::(\w+)ColliderData=\{.*?\"offset\":\{\"x\":([-\d.e]+),\"y\":([-\d.e]+),\"z\":([-\d.e]+)\}.*?\"shape\":(\{.*?\}\}|\{[^}]*\})", extra):
        nums = [round(float(x), 2) for x in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", m.group(5))]
        out.append("%s off(%.2f,%.2f,%.2f) %s" % (m.group(1), float(m.group(2)), float(m.group(3)), float(m.group(4)), nums))
    return "; ".join(out)
if __name__ == "__main__":
    pat = sys.argv[1] if len(sys.argv) > 1 else "Attack_Player"
    for g, q in seqs.items():
        for sub in q["subs"]:
            if not re.search(pat, sub["name"]): continue
            users = sorted({re.sub(r"_T\d+(-TX)?_", "_", n)[:28] for n, _, _ in seq_users.get(g, [])})
            print("##", sub["name"], g, "users:", len(seq_users.get(g, [])), ",".join(users[:6]))
            for ev in sub["ev"]:
                if "SpawnImpact" in ev[0] or "SpawnEntity" in ev[0]:
                    b = ev[1]
                    tag = re.search(r'"requiredEntityTag":"([^"]+)"', b).group(1)[:8]
                    t = int(re.search(r'"time":\{"value":(-?\d+)', b).group(1)) / 1e9; d = int(re.search(r'"duration":\{"value":(-?\d+)', b).group(1)) / 1e9
                    imp = re.search(r'"impact":"([^"]+)"', b); tpl = re.search(r'"templateReference":"([^"]+)"', b).group(1)[:8]
                    slot = re.search(r'"attachmentSlot":"([^"]+)"', b).group(1)
                    print("   %s t=%.2f d=%.2f tag=%s slot=%s impact=%s tpl=%s %s" % (ev[0].split("::")[-1], t, d, tag, slot, imp.group(1)[:8] if imp else "-", tpl, shape(" ".join(ev[2:]))))
