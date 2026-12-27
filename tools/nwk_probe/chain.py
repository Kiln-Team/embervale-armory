"""chain.py <guid prefix or name regex> [depth]: one line per template and the templates it names."""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tpl
from tplall import all_templates
A = all_templates()
NOTE = ["SimpleTrapActor", "TriggerShape", "HomeToTarget", "Boomerang", "Health", "Faction", "Actor", "ModelResource", "AttachToSurface", "DangerousArea", "BuffContainer", "Projectile", "ParriableProjectile", "EnemyProjectileBehavior", "Gravity", "Friction", "SpawnEntityOnDestroy", "Destructible", "AnimationGraphComponent2", "SimpleToggleActor", "ToggleInShape", "MoveColliderWithRay", "RayCastSpawner", "SlotAttachment", "DespawnLink", "SpawnLimit", "IAmAMinion", "PathWalker", "Level", "CopyParentLevel", "DoNotSave", "StaticTransform", "VfxComponentResource", "SubEntities", "ClientInteractionOffer"]
def line(g):
    body = A.get(g, ""); comps = tpl.IDX.get(g, ("?", ""))[1].split(",")
    out = [tpl.IDX.get(g, ("?",))[0], g[:8]]
    m = re.search(r'## keen::ecs::LifeTime\n\{"lifeTime":\{"value":(\d+)', body)
    if m: out.append("life=%.2fs" % (int(m.group(1)) / 1e9))
    for m in list(re.finditer(r"^COLLIDER.*$", body, re.M))[:2]:
        sh = re.findall(r"keen::ecs::(\w+)ColliderData=.*?\"shape\":(\{.*?\}\}|\{[^}]*\})", m.group(0))
        fl = re.search(r'"checkAgainst":(\[[^\]]*\])', m.group(0)); ph = re.search(r'"physicsMode":"(\w+)"', body)
        out.append("col=" + ";".join(a + re.sub(r'(\d\.\d\d)\d+', r'\1', b) for a, b in sh)[:120] + (" vs" + fl.group(1) if fl else "") + (" " + ph.group(1) if ph else ""))
    m = re.search(r'## keen::ecs::Impact\n\{"program":"([^"]+)"', body)
    if m: out.append("prog=" + m.group(1)[:8] + "(" + ",".join(x.replace("impact_nodes.", "") for x in tpl.PROG.get(m.group(1), [])[:40]) + ")")
    out.append("has=" + ",".join(c for c in comps if c in NOTE))
    cf = []
    for m in re.finditer(r"keen::impact::(\w+)=\{.*?\"configGuid\":\"([^\"]+)\".*?\"value\":(\"[^\"]*\"|\{[^}]*\}|\[[^\]]*\]|[^,}]*)\}", "\n".join(re.findall(r'^CONFIG.*$', body, re.M))):
        v = m.group(3).strip('"')
        if v not in tpl.IDX: cf.append(m.group(2)[:4] + "=" + re.sub(r'(\d\.\d\d)\d+', r'\1', v)[:60])
    if cf: out.append("cfg{" + " ".join(cf) + "}")
    for k in ("HomeToTarget", "SimpleTrapActor", "Gravity", "EnemyProjectileBehavior", "Friction", "SpawnEntityOnDestroy", "AttachToSurface", "MoveColliderWithRay", "RayCastSpawner", "SpawnLimit", "DangerousArea", "ToggleInShape"):
        m = re.search(r'## keen::ecs::' + k + r'\n(.*)', body)
        if m and k in comps: out.append(k + "=" + re.sub(r'(\d\.\d\d)\d+', r'\1', m.group(1))[:330])
    for m in re.finditer(r'^SHAPES.*$', body, re.M): out.append(re.sub(r'(\d\.\d\d)\d+', r'\1', m.group(0))[:260])
    return " | ".join(out)
def kids(g):
    body = A.get(g, ""); out = []
    for m in tpl.GUID.finditer(body):
        x = m.group(0)
        if x != g and x in tpl.IDX and x not in out: out.append(x)
    return out
def show(g, depth, seen, ind=""):
    if g in seen:
        print(ind + "(again) " + tpl.IDX[g][0]); return
    seen.add(g); print(ind + line(g))
    if depth > 0:
        for k in kids(g): show(k, depth - 1, seen, ind + "    ")
if __name__ == "__main__":
    pat = sys.argv[1]; depth = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    seen = set()
    for g, (n, c) in tpl.IDX.items():
        if g.startswith(pat) or re.search(pat, n): show(g, depth, seen)
