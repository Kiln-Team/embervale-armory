"""Hypothesis checks on the fabric: batches inside a set, dropped edges, what the shear and bend pairs are."""
import os, sys, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fabric_classes import meshes, topo, MODELS

def groups(d, P, edges, across):
    """the sets joined into the four phase groups: a new group starts where the kind of pair changes"""
    fb = d["fabric"]; out = []; start = 0; prev = None
    for e in fb["sets"]:
        pairs = [(fb["indices"][2 * k], fb["indices"][2 * k + 1]) for k in range(start, e)]
        start = e
        out.append(pairs)
    return out

for name in MODELS:
    m, ds = meshes(name)
    for mi, d in enumerate(ds):
        P, T, edges, nb = topo(d); fb = d["fabric"]; im = d["simulationInvMasses"]
        print("==", name, mi)
        sets = groups(d, P, edges, None)
        # batches
        for w in (4, 8, 16):
            bad = 0; tot = 0
            for s in sets:
                for i in range(0, len(s), w):
                    b = s[i:i + w]; c = collections.Counter(x for p in b for x in p); tot += 1
                    if max(c.values()) > 1: bad += 1
            print("  batches of %d sharing a particle: %d of %d" % (w, bad, tot))
        # where in a set does a repeated particle show up: distance between two uses
        gaps = []
        for s in sets:
            last = {}
            for i, p in enumerate(s):
                for x in p:
                    if x in last: gaps.append(i - last[x])
                    last[x] = i
        print("  gaps between two uses of a particle inside a set: n %d min %s" % (len(gaps), min(gaps) if gaps else None), sorted(collections.Counter(gaps).items())[:8])
        allp = set((min(a, b), max(a, b)) for s in sets for a, b in s)
        miss = [e for e in edges if e not in allp]
        print("  mesh edges not in the fabric: %d, of them both ends invMass 0: %d, one end: %d" % (len(miss), sum(1 for a, b in miss if im[a] == 0 and im[b] == 0), sum(1 for a, b in miss if (im[a] == 0) != (im[b] == 0))))
        print("  fabric pairs with both ends invMass 0: %d; with one: %d" % (sum(1 for a, b in allp if im[a] == 0 and im[b] == 0), sum(1 for a, b in allp if (im[a] == 0) != (im[b] == 0))))
        # per set kind
        kind = []
        for s in sets:
            k = collections.Counter()
            for a, b in s:
                pr = (min(a, b), max(a, b))
                k["edge" if pr in edges else "other"] += 1
            vert = sum(abs(P[a][1] - P[b][1]) / max(math.dist(P[a], P[b]), 1e-9) for a, b in s) / len(s)
            kind.append((k["edge"], k["other"], vert))
        # groups by size rule: a set larger than the one before starts a group
        gstart = [0] + [i for i in range(1, len(sets)) if len(sets[i]) > len(sets[i - 1]) * 1.5 + 2]
        print("  groups start at sets", gstart)
        for gi, g0 in enumerate(gstart):
            g1 = gstart[gi + 1] if gi + 1 < len(gstart) else len(sets)
            pr = [(min(a, b), max(a, b)) for s in sets[g0:g1] for a, b in s]
            ne = sum(1 for p in pr if p in edges)
            vert = sum(abs(P[a][1] - P[b][1]) / max(math.dist(P[a], P[b]), 1e-9) for a, b in pr) / len(pr)
            vs = sorted(abs(P[a][1] - P[b][1]) / max(math.dist(P[a], P[b]), 1e-9) for a, b in pr)
            print("   group %d sets %d-%d: %d pairs, %d mesh edges, %d others, |dy|/len mean %.2f min %.2f max %.2f" % (gi, g0, g1 - 1, len(pr), ne, len(pr) - ne, vert, vs[0], vs[-1]))
