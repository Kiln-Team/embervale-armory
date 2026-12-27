"""blender -b --factory-startup --python fine/fingers.py -- <set> [r g b] : finished gauntlets get plated fingers: the set's own hand plate (with its rim), bent small round each joint of the fingers and the thumb,
and a leather of the set's colour (r g b, 0-1) with darker creases. <set>_f/glb/hands_rigged.glb + tex_src/hands/base_color.png; the plain ones stay in <set>_f/work/hands_plain and are always the start."""
import bpy, bmesh, math, os, shutil, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
arg = sys.argv[sys.argv.index("--") + 1:]; name, col = arg[0], [float(x) for x in arg[1:4]]; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "harvest")]; from kit_mesh import export  # noqa
D = os.path.join(H, "..", name + "_f"); out = os.path.join(D, "glb", "hands_rigged.glb"); keep = os.path.join(D, "work", "hands_plain"); pic = os.path.join(D, "tex_src", "hands", "base_color.png")
if not os.path.isdir(keep): os.makedirs(keep); shutil.copy(out, keep); shutil.copy(pic, keep)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(keep, "hands_rigged.glb"))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); o = next(o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups); me = o.data; mw = o.matrix_world
P = np.array([mw @ v.co for v in me.vertices]); up = list(range(len(P))); seen = {}
def root(i):
    while up[i] != i: up[i] = up[up[i]]; i = up[i]
    return i
for i, p in enumerate(P): up[root(i)] = root(seen.setdefault(tuple(p.round(5)), i))
for e in me.edges: up[root(e.vertices[0])] = root(e.vertices[1])
R = np.array([root(i) for i in range(len(P))]); GN = [g.name for g in o.vertex_groups]; G0 = [GN[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in me.vertices]; G0 = np.array(G0)
short = {b.name.split("_")[0]: b.name for b in arm.data.bones}; head = lambda n: np.array(arm.matrix_world @ arm.data.bones[short[n]].head_local); unit = lambda v: v / max(np.linalg.norm(v), 1e-9)
kids = {}
[kids.setdefault(b.parent.name.split("_")[0], []).append(b.name.split("_")[0]) for b in arm.data.bones if b.parent]
hands = {}
for b in short:                                                      # the hand bone: five children that each go on
    if len([k for k in kids.get(b, []) if kids.get(k)]) >= 5: hands[1 if head(b)[0] > 0 else -1] = b
assert len(hands) == 2, hands
parts = {r: np.flatnonzero(R == r) for r in np.unique(R)}; body = {}; new = []; polys = {}
for f in me.polygons: polys.setdefault(R[f.vertices[0]], []).append(f)
FB = [bpy.data.objects.new("x", None)]
for sg, hb in hands.items():
    chains = []
    for k in kids[hb]:
        c = [k]
        while kids.get(c[-1]): c.append(kids[c[-1]][0])
        if len(c) >= 3: chains.append(c)
    chains.sort(key=lambda c: head(c[0])[1]); thumb = min(chains, key=lambda c: head(c[-1])[1]); fingers = [c for c in chains if c is not thumb]
    tips = {short[c[-1]] for c in chains}; body[sg] = {r for r, ix in parts.items() if len(set(G0[ix]) & tips) >= 1 and np.ptp(P[ix], axis=0).max() > .06}
    T = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(f.vertices) for r in body[sg] for f in polys[r]])
    ax = unit(np.mean([head(c[2]) - head(c[1]) for c in fingers], 0)); side = unit(head(fingers[-1][1]) - head(fingers[0][1])); back = unit(np.cross(side, ax)); back = back if back[0] * sg > 0 else -back; W = head(hb)
    # the set's own hand plate: the broadest piece on the back of the hand, and the rim that lies round it
    cand = []
    for r, ix in parts.items():
        if r in body[sg] or P[ix][:, 0].mean() * sg < 0: continue
        c = P[ix].mean(0); s = (P[ix] - W) @ np.c_[side, ax, back]; w = np.ptp(s, axis=0); t = (c - W) @ ax
        if -.02 < t < .12 and .045 < w[0] < .12 and .02 < w[1] < .07 and w[2] < .05 and len(ix) > 20: cand.append((r, s, w, t))
    print("FING", name, sg, "hand", hb, "body", len(body[sg]), "candidates", [(len(c[1]), c[2].round(3).tolist(), round(float(c[3]), 3)) for c in cand][:12])
    if not cand: continue
    area = lambda r: sum(f.area for f in polys[r]); a = max(cand, key=lambda c: area(c[0]) * (1 + c[3] * 4)); mid = a[1].mean(0); group = [c[0] for c in cand if np.abs(c[1].mean(0) - mid)[:2].max() < .009 and np.abs(c[1].mean(0) - mid)[2] < .012]
    gx = np.concatenate([parts[r] for r in group]); L = (P[gx] - W) @ np.c_[side, ax, back]; lo, hi = L.min(0), L.max(0); u = (L[:, 0] - lo[0]) / (hi[0] - lo[0]) * 2 - 1; k = (L[:, 1] - lo[1]) / (hi[1] - lo[1])
    core = (P[parts[a[0]]] - W) @ np.c_[side, ax, back]; cu = (core[:, 0] - lo[0]) / (hi[0] - lo[0]) * 2 - 1; ck = (core[:, 1] - lo[1]) / (hi[1] - lo[1]); M = np.c_[cu ** 2, cu ** 4, cu, ck, ck ** 2, np.ones(len(cu))]; fit = np.linalg.lstsq(M, core[:, 2], rcond=None)[0]
    q = L[:, 2] - np.c_[u ** 2, u ** 4, u, k, k ** 2, np.ones(len(u))] @ fit; where = {int(i): n for n, i in enumerate(gx)}; F = [(tuple(where[v] for v in f.vertices), list(f.loop_indices)) for r in group for f in polys[r]]; UVL = me.uv_layers[0].data
    jobs = []
    for c in fingers:
        J = [head(b) for b in c]; tip = P[(G0 == short[c[-1]]) & (P[:, 0] * sg > 0)]; end = J[-1] + unit(J[-1] - J[-2]) * (((tip - J[-1]) @ unit(J[-1] - J[-2])).max()); J.append(end)
        for i in range(1, len(c)): jobs.append((c[i], J[i], J[i + 1], back, i == len(c) - 1))
    J = [head(b) for b in thumb]; tip = P[(G0 == short[thumb[-1]]) & (P[:, 0] * sg > 0)]; d_ = unit(J[-1] - J[-2]); J.append(J[-1] + d_ * ((tip - J[-1]) @ d_).max()); nail = unit(back * .75 - side * .65)
    for i in range(0 if len(thumb) == 3 else 1, len(thumb)): jobs.append((thumb[i], J[i], J[i + 1], nail, i == len(thumb) - 1))
    for bone, A, B, bk, last in jobs:
        d = unit(B - A); n_ = unit(bk - d * (bk @ d)); s_ = np.cross(n_, d); s_ = s_ if s_ @ side > 0 else -s_; ln = np.linalg.norm(B - A); t0, t1 = -.10 * ln, ln * (.80 if last else 1.06); half = 1.75                 # 100 degrees to each side
        rad = np.full((7, 25), np.nan); AS, KS = np.linspace(-half, half, 25), np.linspace(0, 1, 7)
        for i, kk in enumerate(KS):
            for j, a_ in enumerate(AS):
                dd = n_ * math.cos(a_) + s_ * math.sin(a_); c0 = A + d * (t0 + (t1 - t0) * kk); h = T.ray_cast(Vector(c0), Vector(dd), .024)
                if h[0]: rad[i, j] = h[3]
        md = np.nanmedian(rad) if np.isfinite(rad).any() else .010; rad = np.clip(np.where(np.isnan(rad), md, rad), md * .75, md * 1.15)
        for _ in range(3): rad[:, 1:-1] = .5 * rad[:, 1:-1] + .25 * (rad[:, 2:] + rad[:, :-2]); rad[1:-1] = .5 * rad[1:-1] + .25 * (rad[2:] + rad[:-2])
        ru = np.clip((u * half + half) / (2 * half) * 24, 0, 23.999); rk = np.clip(k * 6, 0, 5.999); iu, ik = ru.astype(int), rk.astype(int); fu, fk = ru - iu, rk - ik
        r = (rad[ik, iu] * (1 - fu) + rad[ik, iu + 1] * fu) * (1 - fk) + (rad[ik + 1, iu] * (1 - fu) + rad[ik + 1, iu + 1] * fu) * fk
        sc = .36; r = r + .0020 + .0012 * k + np.clip(q, -.004, .006) * sc; an = u * half * (1 - .10 * k * last); al = t0 + (t1 - t0) * (k + .05 * (1 - u * u) * k)
        Q = A + d * al[:, None] + (n_ * np.cos(an)[:, None] + s_ * np.sin(an)[:, None]) * r[:, None]; new.append((Q, F, short[bone], sg))
V = [tuple(p) for Q, *_ in new for p in Q]
if V:
    nm = bpy.data.meshes.new("fingers"); FF, UU, k0 = [], [], 0
    for Q, F, b, sg in new:
        det = [0, 0]; FF += [tuple(k0 + i for i in f) for f, _ in F]; UU += [tuple(UVL[l].uv) for _, ll in F for l in ll]; k0 += len(Q)
    nm.from_pydata(V, [], FF); ul = nm.uv_layers.new(name="UVMap"); [setattr(d, "uv", x) for d, x in zip(ul.data, UU)]; nm.polygons.foreach_set("use_smooth", [True] * len(FF)); so = bpy.data.objects.new("fingers", nm); bpy.context.collection.objects.link(so); k0 = 0
    # which way is out: the copy turns inside out where the frame is mirrored
    k0 = kf = 0; flip = []
    for Q, F, b, sg in new:
        g = so.vertex_groups.get(b) or so.vertex_groups.new(name=b); g.add(list(range(k0, k0 + len(Q))), 1, "REPLACE"); A0 = np.array([P[gx_] for gx_ in ()]) if 0 else None; k0 += len(Q)
    bm = bmesh.new(); bm.from_mesh(nm); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0) if 0 else None; bm.faces.ensure_lookup_table(); kf = 0
    for Q, F, b, sg in new:                                         # compared with the plate it was made from
        J0, J1 = Q.mean(0), 0; s = 0; c = Q.mean(0); fs = bm.faces[kf:kf + len(F)]; kf += len(F); s = sum(f.calc_area() * f.normal.dot(f.calc_center_median() - Vector(c)) for f in fs)
        flip.append(s)
        if s < 0: bmesh.ops.reverse_faces(bm, faces=fs)
    bm.to_mesh(nm); bm.free(); print("FING plates", len(new), "turned", sum(s < 0 for s in flip), "triangles", sum(len(f.vertices) - 2 for f in nm.polygons))
# the leather: the hand's own islands in the picture take the set's colour
if col:
    img = bpy.data.images.load(os.path.join(keep, "base_color.png")); w, h = img.size; px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4); mask = np.zeros((h, w), np.float32); bodyf = [f for B in body.values() for r in B for f in polys[r]]
    for f in bodyf:
        uv = np.array([me.uv_layers[0].data[l].uv for l in f.loop_indices]) * [w, h]
        for i in range(1, len(uv) - 1):
            t = uv[[0, i, i + 1]]; x0, y0 = np.floor(t.min(0)).astype(int) - 2; x1, y1 = np.ceil(t.max(0)).astype(int) + 3; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, w), min(y1, h)
            if x1 <= x0 or y1 <= y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); den = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
            if abs(den) < 1e-9: continue
            a = ((t[1, 1] - t[2, 1]) * (X - t[2, 0]) + (t[2, 0] - t[1, 0]) * (Y - t[2, 1])) / den; b = ((t[2, 1] - t[0, 1]) * (X - t[2, 0]) + (t[0, 0] - t[2, 0]) * (Y - t[2, 1])) / den; e = -2 / max(math.sqrt(abs(den)), 1); mask[y0:y1, x0:x1][(a > e) & (b > e) & (1 - a - b > e)] = 1
    m = mask > 0; c = px[..., :3]; lum = c @ np.array([.3, .59, .11], np.float32); k = lum / max(float(np.median(lum[m])), 1e-3); tgt = np.array(col, np.float32); c[m] = np.clip(.88 * tgt[None] * (np.clip(k[m], .25, 2.2) ** 1.25)[:, None] + .12 * c[m], 0, 1); px[..., :3] = c
    im2 = bpy.data.images.new("c", w, h); im2.pixels.foreach_set(px.ravel()); im2.filepath_raw = pic; im2.file_format = "PNG"; im2.save(); print("FING leather", round(float(m.mean()), 3), "of the picture")
A = [o] + ([so] if V else []); mat = me.materials[0]; me.uv_layers[0].name = "UVMap"
for x in A:
    w_ = x.matrix_world.copy(); x.parent = None; x.matrix_world = w_; x.data.materials.clear(); x.data.materials.append(mat); [x.modifiers.remove(m_) for m_ in list(x.modifiers)]
bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in A]; bpy.context.view_layer.objects.active = o
if len(A) > 1: bpy.ops.object.join()
o.name = "hands"; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.parent = arm; o.modifiers.new("Armature", "ARMATURE").object = arm; mat.name = "game_material_0"; export(out, [o], arm)
print("FING %s: %d points, %d triangles" % (name, len(o.data.vertices), sum(len(f.vertices) - 2 for f in o.data.polygons)))
