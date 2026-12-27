"""Blender: rounds the corners a curved surface shows in its outline: edges whose two ends' normals say "curved" are split and the new point is set on the curve
(the middle of a PN triangle's edge). Flat faces and sharp edges stay. Copies of a point (seams of the picture) move together, so nothing opens."""
import bpy, bmesh, numpy as np
from mathutils.kdtree import KDTree


def once(o, eps, most):
    me = o.data; mw = np.array(o.matrix_world.to_3x3()); size = np.cbrt(abs(np.linalg.det(mw)))
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me) if False else None
    n = len(b.verts); b.verts.ensure_lookup_table(); b.verts.index_update(); b.edges.index_update(); b.faces.ensure_lookup_table(); la = b.loops.layers.float_vector["n0"]; co = np.array([v.co[:] for v in b.verts]); _, w = np.unique(np.round(co * size, 5), axis=0, return_inverse=True); w = w.ravel()
    Lv, Ln, Le = [], [], []
    for f in b.faces:
        for l in f.loops: Lv.append((l.vert.index, l.link_loop_next.vert.index)); Ln.append((l[la][:], l.link_loop_next[la][:])); Le.append(l.edge.index)
    Lv, Ln = np.array(Lv), np.array(Ln, float); Ln /= np.maximum(np.linalg.norm(Ln, axis=-1, keepdims=True), 1e-9); d = co[Lv[:, 1]] - co[Lv[:, 0]]; off = -((d * Ln[:, 0]).sum(1)[:, None] * Ln[:, 0] - (d * Ln[:, 1]).sum(1)[:, None] * Ln[:, 1]) / 8
    k = np.sort(w[Lv], 1); _, e = np.unique(k, axis=0, return_inverse=True); e = e.ravel(); cnt = np.bincount(e); mean = np.stack([np.bincount(e, off[:, i]) for i in range(3)], -1) / cnt[:, None]; ln = np.zeros(len(cnt)); ln[e] = np.linalg.norm(d, axis=1)
    sag = np.linalg.norm(mean, axis=1); lim = .16 * ln; mean *= np.minimum(1, lim / np.maximum(sag, 1e-12))[:, None]; sag = np.minimum(sag, lim) * size; room = max((most - len(b.faces)) // 2, 0); go = sag > eps
    if (cnt * go).sum() > room: q = np.argsort(-sag); go &= np.isin(np.arange(len(sag)), q[np.cumsum(cnt[q]) <= room])
    hit = np.flatnonzero(go[e])
    if not len(hit): b.free(); return 0
    b.edges.ensure_lookup_table(); E = {Le[i]: e[i] for i in hit}; mid = np.array([(co[Lv[i, 0]] + co[Lv[i, 1]]) / 2 for i in hit]); kd = KDTree(len(hit)); [kd.insert(m, j) for j, m in enumerate(mid)]; kd.balance()
    r = bmesh.ops.subdivide_edges(b, edges=[b.edges[i] for i in E], cuts=1); b.verts.index_update(); b.verts.ensure_lookup_table(); miss = 0
    for v in list(b.verts)[n:]:
        q, j, far = kd.find(v.co)
        if far * size > 2e-5: miss += 1; continue
        v.co = v.co + type(v.co)(mean[e[hit[j]]])
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3]); b.to_mesh(me); b.free(); me.update()
    if miss: print("ROUND", miss, "new points without a place")
    return len(E)


def rounded(o, eps=.00035, most=45000, passes=2):
    me = o.data; t0 = len(me.polygons); cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", cn); a = me.attributes.new("n0", "FLOAT_VECTOR", "CORNER"); a.data.foreach_set("vector", cn)
    for _ in range(passes):
        if not once(o, eps, most): break
    me = o.data; a = me.attributes["n0"]; q = np.empty(len(me.loops) * 3, np.float32); a.data.foreach_get("vector", q); q = q.reshape(-1, 3); q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    me.attributes.remove(a); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.normals_split_custom_set(q.tolist()); me.update(); print("ROUND %d -> %d triangles" % (t0, len(me.polygons)))
