"""Riding breeches out of the game's own trouser legs: folds at crotch, knee and boot, seams, a waistband (close to the leg)."""
from shapes import *  # noqa


def trousers():
    p = S.p
    from mathutils.bvhtree import BVHTree
    from kit3 import right
    me, mw = S.body.data, S.body.matrix_world; inv = mw.inverted(); no = [(mw.to_3x3() @ v.normal).normalized() for v in me.vertices]; ks = (.375, .535); zs_ = []
    b = bmesh.new(); b.from_mesh(me); left = set(b.verts); parts = []          # the game's own string and bow, loose parts at the belly, go
    while left:
        todo = [left.pop()]; one = []
        while todo:
            q = todo.pop(); one.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w in left: left.remove(w); todo.append(w)
        parts.append(one)
    parts.sort(key=len); print("KIT parts", [len(x) for x in parts]); bmesh.ops.delete(b, geom=[q for x in parts[:-1] for q in x], context="VERTS"); b.to_mesh(me); b.free(); no = [(mw.to_3x3() @ v.normal).normalized() for v in me.vertices]
    for v in me.vertices:
        c = mw @ v.co; q = right(c); n = no[v.index]; n = Vector((n.x if c.x < 0 else -n.x, n.y, n.z)); z = q.z; ax = S.KNEE + (S.HIP - S.KNEE) * ((z - S.KNEE.z) / (S.HIP.z - S.KNEE.z)); a = math.atan2(-(q.x - ax.x), -(q.y - ax.y))      # 0 front, + outside, pi behind
        outer = .5 + .5 * math.sin(a); behind = max(-math.cos(a), 0); loose = ip(z, [.445, .475, .520, .565, .66, .78, .88, .96, 1.0], [0, .006, .007, .002, .001, .002, .005, .003, .001]) * (.35 + .65 * max(outer, behind * .8)) * (1 - .45 * max(math.cos(a), 0) ** 2); least = ip(z, [.445, .470, .900, .970], [0, .0065, .0065, .002])      # never nearer to the skin than this: the game shows the body's own legs under it
        f = .0085 * math.sin(z * 175 + 1.6 * math.sin(a * 2)) * math.exp(-((z - .497) / .030) ** 2)                                                # gathered above the boots
        f += .0085 * math.sin(z * 190 + 1.1 * math.cos(a * 3)) * behind ** 1.5 * math.exp(-((z - .565) / .045) ** 2)                                 # behind the knee
        g = Vector((q.x + .012, 0, z - .875)); f += .0085 * math.sin(math.atan2(g.z, -g.x) * 7.5 + .8) * math.exp(-((g.length - .070) / .045) ** 2) * (1 - .5 * behind)      # rays from the crotch
        f += .0085 * math.sin(a * 6 + z * 26 + math.sin(z * 31)) * float(sm(z, .60, .68)) * float(sm(z, .93, .84)); f += sum(-.0045 * math.exp(-((z - z0) / .011) ** 2) + .0030 * math.exp(-((abs(z - z0) - .026) / .012) ** 2) for z0 in zs_)                       # long folds; the straps press in
        o_ = loose + f - .0015; q = q + n * ((least + .5 * (o_ + math.sqrt(o_ * o_ + .003 ** 2))) * float(sm(z, .445, .47)) * float(sm(z, 1.02, .97))); q.x = min(q.x, -.0015) if abs(c.x) > .003 and z < .90 else q.x; v.co = inv @ Vector((q.x if c.x < 0 else -q.x, q.y, q.z))
    me.update(); P0 = [mw @ v.co for v in me.vertices]; S.half = BVHTree.FromPolygons(P0, [tuple(q.vertices) for q in me.polygons if P0[q.vertices[0]].x < .002])
    ax = thigh_ax(0, 1); zk = lambda z: (z - S.KNEE.z) / (S.HIP.z - S.KNEE.z); F, D_ = np.array(S.F), np.array(S.D); dirn = lambda a: S.F * math.cos(a) + S.S * math.sin(a)
    # ---- side seam and inner seam, waistband
    for a, z0, z1 in ((1.62, .985, .475), (4.40, .555, .475)): Z = L01(z0, z1, 60 if a < 2 else 12); C = np.array([np.array(ax(zk(z)) + dirn(a) * ((reach(ax(zk(z)), dirn(a)) or .075) + .0006)) for z in Z]); C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4; n = np.array(dirn(a)); s = np.cross(D_, n); tube(C, .0019, p.S4, "seam", 5, 12); [stitches(C + s * .006 * e_, n, .0011, .011, p.S3) for e_ in (1, -1)]
    A_ = L01(0, np.pi, 45); c = lambda z: Vector((0, .012, z)); o_ = lambda a: Vector((-math.sin(a), -math.cos(a), 0)); ring = lambda z, a, off: np.array(c(z) + o_(a) * ((reach(c(z), o_(min(max(a, .07), np.pi - .07)), .25) or .13) + off))
    B_ = np.array([[ring(z, a, .0045 + .0030 * math.exp(-(a / .30) ** 2)) for a in A_] for z in L01(1.016, .974, 5)]); B_[:, [0, -1], 0] = 0; nb = np.array([[tuple(o_(a)) for a in A_]] * 5); slab(B_, .0035, p.S3, "waistband", None, nb); [stitches(B_[i], nb[0], .0010, .012, p.S3) for i in (0, -1)]
    return ax, zk, dirn
