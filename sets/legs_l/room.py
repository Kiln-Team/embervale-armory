"""legs_l/bl.sh --python legs_l/room.py: how much room each set's boots and skirt leave round the game's leg, in mm by height -> legs_l/room.json"""
import os, sys, json
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
from kit3 import *  # noqa
O = {}
def tree(Ps):
    P, F_ = [], []
    for p, f in Ps: k = len(P); P += p; F_ += [tuple(i + k for i in q) for q in f]
    return BVHTree.FromPolygons(P, F_)
def geo(f): return [([o.matrix_world @ v.co for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons]) for o in new(f) if o.type == "MESH" and o.vertex_groups]
SETS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["noon_lion", "greenwood", "wolfskin", "sporecap", "harvest", "copperwarden"]
for s in SETS:
    begin(os.path.join(ME, "work_room"), "legs") if s == SETS[0] else None
    if s == SETS[0]: print("JOINTS hip", tuple(round(x, 3) for x in S.HIP), "knee", tuple(round(x, 3) for x in S.KNEE), "foot", tuple(round(x, 3) for x in S.FOOT), "verts", len(S.body.data.vertices), "polys", len(S.body.data.polygons), "attr", [a.name for a in S.body.data.attributes]); LEG = tree([([S.body.matrix_world @ v.co for v in S.body.data.vertices], [tuple(q.vertices) for q in S.body.data.polygons])])
    D = os.path.join(ME, "..", s + "_f"); BO = tree(geo(os.path.join(D, "glb", "feet_rigged.glb"))); z_ = np.load(os.path.join(D, "work", "chest_soft.npz")); Q = []
    for i in range(int(z_["count"])): P = z_["P%d" % i]; a, b = P.shape[:2]; Q.append(([Vector(q) for q in P.reshape(-1, 3).tolist()], [(r * b + c, r * b + c + 1, (r + 1) * b + c + 1, (r + 1) * b + c) for r in range(a - 1) for c in range(b - 1)]))
    SK = tree(Q); legx = lambda z: (S.KNEE + (S.HIP - S.KNEE) * ((z - S.KNEE.z) / (S.HIP.z - S.KNEE.z))) if z > S.KNEE.z else (S.FOOT + (S.KNEE - S.FOOT) * ((z - S.FOOT.z) / (S.KNEE.z - S.FOOT.z)))
    print("SET", s, "(front, outer front, outer, outer back, back, inner; boots inner side first hit / skirt), leg radius")
    for z in np.arange(.14, 1.0, .04):
        c = Vector(legx(z)); r = []
        for a in (0, -.8, -1.57, -2.4, 3.14, 1.57):
            d = Vector((math.sin(a), -math.cos(a), 0)); l = LEG.ray_cast(c + d * .16, -d, .16); R = .16 - l[3] if l[0] else .07; h = [t.ray_cast(c + d * (R - .03), d, .2) for t in (BO, SK)]; r.append("%3d:%4s/%4s" % (R * 1000, "" if not h[0][0] else round((h[0][3] - .03) * 1000), "" if not h[1][0] else round((h[1][3] - .03) * 1000)))
        print("  %.2f " % z, "  ".join(r))
