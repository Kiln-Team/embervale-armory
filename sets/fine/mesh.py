"""Blender, first half of the finishing pass: every surface of a piece gets its own place in the picture (until now all parts of a kind shared one patch, so wear could not
follow the shape), and what the shape itself says is baked: occlusion far and near, sharp edges, rounded edges.
  blender -b --factory-startup --python fine/mesh.py -- <source set folder> <piece> <new folder> [size]
-> <new>/glb/<piece>_rigged.glb, work/<piece>_soft.npz (cloth sheets) + _chains.json, work/<piece>_fine.npz (triangles: place, normal, old and new uv, island), work/<piece>_bake.npz"""
import bpy, json, math, os, shutil, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src, piece, dst = sys.argv[sys.argv.index("--") + 1:][:3]; SIZE = int((sys.argv[sys.argv.index("--") + 4:] or [2048])[0]); PAD = 3; HIDE = .03; T0 = time.time()
src, dst = os.path.abspath(src), os.path.abspath(dst); [os.makedirs(os.path.join(dst, d), exist_ok=True) for d in ("glb", "work", "tex_src/" + piece)]
bpy.ops.wm.read_factory_settings(use_empty=True); FILE = piece + ("_rigged.glb" if os.path.exists(os.path.join(src, "glb", piece + "_rigged.glb")) else ".glb"); bpy.ops.import_scene.gltf(filepath=os.path.join(src, "glb", FILE)); arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)      # a still weapon has no bones
if arm: arm.data.pose_position = "REST"
rig = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Ico")]; 
if len(rig) > 1:                                                     # a sculpted chest with its undershirt as a mesh of its own: one mesh again, the armour's own first
    rig.sort(key=lambda o: any(m and m.name.startswith("game_material_1") for m in o.data.materials)); [setattr(o.data.uv_layers[0], "name", "UVMap") for o in rig]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in rig]; bpy.context.view_layer.objects.active = rig[0]; print("FINE joined", [(o.name, [m.name for m in o.data.materials]) for o in rig]); bpy.ops.object.join(); rig = rig[:1]
rig = rig[0]
z = None; sheets = []; f = os.path.join(src, "work", piece + "_soft.npz")
if os.path.exists(f):                                                # the cloth, single sheets
    z = dict(np.load(f))
    for i in range(int(z["count"])):
        P, U = z["P%d" % i], z["U%d" % i].reshape(-1, 2); a, b = P.shape[:2]; F = [[r * b + c, r * b + c + 1, (r + 1) * b + c + 1, (r + 1) * b + c] for r in range(a - 1) for c in range(b - 1)]; q = P.reshape(-1, 3); n = z["N%d" % i].reshape(-1, 3)[0]
        if np.dot(np.cross(q[F[0][1]] - q[F[0][0]], q[F[0][2]] - q[F[0][0]]), n) < 0: F = [k[::-1] for k in F]
        me = bpy.data.meshes.new("sheet%d" % i); me.from_pydata(q.tolist(), [], F); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([U[x] for k in F for x in k], np.float32).ravel()); [setattr(p, "use_smooth", True) for p in me.polygons]
        o = bpy.data.objects.new("sheet%d" % i, me); bpy.context.collection.objects.link(o); sheets.append(o)
objs = [rig] + sheets
if piece not in ("chest", "hands", "feet", "legs") or os.environ.get("ROUND"): sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rounder; rounder.rounded(rig, most=45000 if piece not in ("chest", "hands", "feet", "legs") else int(float(os.environ["ROUND"])))


def arrays(o):
    me = o.data; me.calc_loop_triangles(); m = o.matrix_world; n = len(me.loop_triangles); L = np.empty(n * 3, int); me.loop_triangles.foreach_get("loops", L); V = np.empty(n * 3, int); me.loop_triangles.foreach_get("vertices", V); pi = np.empty(n, int); me.loop_triangles.foreach_get("polygon_index", pi)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ np.array(m.to_3x3()).T + np.array(m.translation); cn = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3) @ np.array(m.to_3x3()).T
    uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv); mi = np.empty(len(me.polygons), int); me.polygons.foreach_get("material_index", mi); return dict(L=L.reshape(-1, 3), P=co[V].reshape(-1, 3, 3), N=cn[L].reshape(-1, 3, 3), U=uv.reshape(-1, 2)[L].reshape(-1, 3, 2), slot=mi[pi], poly=pi)


A = [arrays(o) for o in objs]; own = [np.ones(len(a["P"]), bool) for a in A]
second = [i for i, m in enumerate(rig.data.materials) if m and m.name.startswith("game_material_1")]; own[0] = ~np.isin(A[0]["slot"], second)       # a second material keeps its own picture
P, N, U = (np.concatenate([a[k] for a in A]) for k in "PNU"); obj = np.concatenate([np.full(len(a["P"]), i) for i, a in enumerate(A)]); own = np.concatenate(own); nT = len(P)
cr = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]; area3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2; a2 = cr(U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]) / 2
flat = np.abs(a2) < 1e-4 * np.maximum(area3, 1e-9) + 1e-10; W = U.copy()      # the thin sides of plates have no room at all in the old picture
# ---- islands: triangles that share an edge in space and in the old picture, and look the same way in it
key = np.concatenate([np.round(P.reshape(-1, 3), 5), np.round(U.reshape(-1, 2), 5), obj.repeat(3)[:, None]], 1); _, vid = np.unique(key, axis=0, return_inverse=True); vid = vid.reshape(-1, 3); kind = np.where(flat, 0, np.sign(a2)).astype(int)
par = np.arange(nT)
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
E = {}
for t in range(nT):
    if not own[t]: continue
    for i in range(3):
        a, b = vid[t, i], vid[t, (i + 1) % 3]; k = (min(a, b), max(a, b), kind[t]); o = E.get(k)
        if o is None: E[k] = t
        else: x, y = find(t), find(o); par[x] = y
isl = np.array([find(t) for t in range(nT)]); isl[~own] = -1; ids, isl = np.unique(isl, return_inverse=True); off = 1 if not own.all() else 0; isl = isl - off; nI = len(ids) - off; order = np.argsort(isl, kind="stable"); start = np.searchsorted(isl[order], np.arange(nI + 1))
print("FINE", nT, "triangles", nI, "islands", int(flat.sum()), "without room  %.0f s" % (time.time() - T0))
# the sides of plates: a strip laid out by walking along it
for i in range(nI):
    T = order[start[i]:start[i + 1]]
    if kind[T[0]] != 0: continue
    pts, inv = np.unique(np.round(P[T].reshape(-1, 3), 5), axis=0, return_inverse=True); c = pts - pts.mean(0); inv = inv.reshape(-1, 3); nb = {}
    for t in inv:
        for a in range(3): nb.setdefault(t[a], {})[t[(a + 1) % 3]] = 1; nb.setdefault(t[(a + 1) % 3], {})[t[a]] = 1
    ang = np.linalg.svd(c, full_matrices=False)[2]; s0 = int(np.argmin(c @ ang[0])); d = np.full(len(pts), np.inf); d[s0] = 0; todo = [s0]
    while todo:                                                      # how far along the strip each point lies
        nx = []
        for a in todo:
            for b in nb.get(a, ()):
                q = d[a] + np.linalg.norm(pts[a] - pts[b])
                if q < d[b] - 1e-7: d[b] = q; nx.append(b)
        todo = nx
    d[np.isinf(d)] = 0; w = np.zeros(len(pts)); th = np.sqrt(max(area3[T].sum(), 1e-9)) * .02
    n = N[T].reshape(-1, 3).mean(0); lines = {tuple(x): j for j, x in enumerate(np.unique(np.round(U[T].reshape(-1, 2), 5), axis=0))}
    # the two lines of the strip: a point's partner is its nearest one; front or back by the side of the island's first point's walk
    side = np.full(len(pts), -1); side[s0] = 0; todo = [s0]
    near = [min(nb[a], key=lambda b: np.linalg.norm(pts[a] - pts[b])) for a in range(len(pts))]
    while todo:
        a = todo.pop()
        for b in nb[a]:
            if side[b] < 0: side[b] = side[a] ^ int(near[a] == b or near[b] == a); todo.append(b)
    wd = np.median([np.linalg.norm(pts[a] - pts[near[a]]) for a in range(len(pts))]); W[T] = np.stack([d, side * wd], -1)[inv]
    s = cr(W[T][:, 1] - W[T][:, 0], W[T][:, 2] - W[T][:, 0]).sum()
    if s < 0: W[T, :, 1] *= -1
# ---- each island in metres
box = np.zeros((nI, 4)); scale = np.ones(nI); seen = np.ones(nI); tree = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(nT * 3).reshape(-1, 3).tolist()); rng = np.random.default_rng(1); D = rng.normal(size=(24, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
for i in range(nI):
    T = order[start[i]:start[i + 1]]; w = area3[T] + 1e-12
    if kind[T[0]] != 0:                                              # metres for one step along each side of the old picture: least squares over the edges
        X = np.concatenate([((W[T, a] - W[T, b]) ** 2) for a, b in ((0, 1), (1, 2), (2, 0))]); Y = np.concatenate([((P[T, a] - P[T, b]) ** 2).sum(1) for a, b in ((0, 1), (1, 2), (2, 0))]); k = np.sqrt(np.tile(w, 3))
        m = np.linalg.lstsq(X * k[:, None], Y * k, rcond=None)[0]; one = Y.sum() / max(X.sum(), 1e-12); m = np.where(m > one * 1e-3, m, one); W[T] *= np.sqrt(m)
    q = W[T].reshape(-1, 2); span = q.max(0) - q.min(0); far = 5 * np.linalg.norm(np.ptp(P[T].reshape(-1, 3), axis=0)); W[T] *= np.minimum(1, far / np.maximum(span, 1e-9))
    if area3[T].sum() < 2e-6: W[T] *= min(1, .004 / max(span.max(), 1e-9))
    m_ = min(12 + len(T) // 15, 100); pick = T if len(T) <= m_ else rng.choice(T, m_, replace=False, p=area3[T] / area3[T].sum()); hits = []
    for t in pick:
        n = N[t].mean(0); n /= np.linalg.norm(n) + 1e-9; c = P[t].mean(0) + n * .0008
        hits.append(np.mean([tree.ray_cast(Vector(c), Vector(x if x @ n > 0 else -x), .6)[0] is None for x in D]))
    seen[i] = max(np.mean(hits), .6 * np.percentile(hits, 95) * (area3[T].sum() > .0015))            # a large surface may show through a small window only
    if obj[T[0]] > 0: seen[i] = 1
    scale[i] = 1 if seen[i] > .16 else .6 if seen[i] > .05 else .28 if seen[i] > HIDE else 1e-6
SPARE = np.zeros(nT, bool); UP = SPARE.copy()
if piece == "chest" and arm and os.environ.get("ARMSUP") != "0":       # all of the above looks at arms that hang down. What one sees with the bow drawn, in a blow, on a wall or a glider stays, too (armsup.py, outside Blender; ARMSUP=0: as before 2026-12-29)
    import subprocess
    gj = {g.index: int(g.name.split("_")[0][1:]) for g in rig.vertex_groups if g.name[1:4].isdigit()}; vj = np.zeros((len(rig.data.vertices), 4), int); vw = np.zeros((len(rig.data.vertices), 4))
    for v in rig.data.vertices:
        for k, g in enumerate(sorted((g for g in v.groups if g.group in gj), key=lambda g: -g.weight)[:4]): vj[v.index, k], vw[v.index, k] = gj[g.group], g.weight
    n0 = len(A[0]["P"]); vi = np.empty(len(rig.data.loops), int); rig.data.loops.foreach_get("vertex_index", vi); vt = vi[A[0]["L"]]; f_ = os.path.join(dst, "work", "armsup"); np.savez(f_ + "_in.npz", P=P[:n0], J=vj[vt], W=vw[vt]); py = shutil.which("python"); r_ = subprocess.run([py, os.path.join(os.path.dirname(os.path.abspath(__file__)), "armsup.py"), f_ + "_in.npz", f_ + ".npy"], env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}, capture_output=True, text=True); assert r_.returncode == 0, "FINE Error armsup.py " + r_.stderr[-600:]
    UP = np.zeros(nT, bool); UP[:n0] = np.load(f_ + ".npy"); UP &= own; os.remove(f_ + "_in.npz"); os.remove(f_ + ".npy"); again = [i for i in np.unique(isl[UP]) if seen[i] <= HIDE]; SPARE = np.isin(isl, again) & ~UP; seen[again] = .06; scale[again] = .6; print("FINE", r_.stdout.strip(), "- %d hidden islands come back with %d of their triangles  %.0f s" % (len(again), (UP & np.isin(isl, again)).sum(), time.time() - T0))
# the packing: rows, tallest first; the long side lies down; the finest scale that fits
lo = np.array([W[order[start[i]:start[i + 1]]].reshape(-1, 2).min(0) for i in range(nI)]); hi = np.array([W[order[start[i]:start[i + 1]]].reshape(-1, 2).max(0) for i in range(nI)]); wh = (hi - lo) * scale[:, None]; turn = wh[:, 1] > wh[:, 0]; wh[turn] = wh[turn][:, ::-1]
def pack(dens):
    s = np.maximum(np.ceil(wh * dens), 1) + 2 * PAD; s[scale < 1e-5] = 0; s[:, 0] = np.minimum(s[:, 0], SIZE); at = np.zeros((nI, 2)); sky = np.zeros(SIZE // 4 + 1)
    for i in np.lexsort((-s[:, 0], -s[:, 1])):                        # skyline of 4 pixel steps
        if not s[i, 0]: continue
        w = int(np.ceil(s[i, 0] / 4)); q = np.lib.stride_tricks.sliding_window_view(sky[:SIZE // 4], w).max(1); x = int(q.argmin()); y = q[x]
        if y + s[i, 1] > SIZE: return None
        at[i] = x * 4, y; sky[x:x + w] = y + s[i, 1]
    return at, s
a, b, best = 100., 8000., None
for _ in range(13):
    m = math.sqrt(a * b); r = pack(m)
    if r: a, best = m, r
    else: b = m
at, s = best; New = np.zeros((nT, 3, 2)); dead = SPARE.copy(); dead[own] |= seen[isl[own]] <= HIDE
if piece == "chest" and (own & ~dead & (obj == 0)).sum() > 72000:      # a heavy piece: single triangles nobody can see go too, but never one that touches a triangle somebody can
    cand = np.flatnonzero(own & ~dead & (obj == 0)); vis = np.ones(nT, bool); Dv = [Vector(x) for x in np.concatenate([D, rng.normal(size=(16, 3))])]
    for t in cand:
        n = N[t].mean(0); n = Vector(n / (np.linalg.norm(n) + 1e-9)); m = P[t].mean(0); see = False
        for j, q in enumerate((m, *(P[t] * .8 + m * .2))):
            c = Vector(q) + n * .0008
            for x in Dv[::1 if j == 0 else 2]:
                if tree.ray_cast(c, x if x.dot(n) > 0 else -x, .6)[0] is None: see = True; break
            if see: break
        vis[t] = see
    _, pv = np.unique(np.round(P.reshape(-1, 3), 4), axis=0, return_inverse=True); pv = pv.reshape(-1, 3); hot = np.zeros(pv.max() + 1, bool); hot[pv[vis].ravel()] = True; gone_ = ~hot[pv].any(1) & (obj == 0) & own; print("FINE %d single triangles out of sight too  %.0f s" % ((gone_ & ~dead).sum(), time.time() - T0)); gone_ &= ~UP; dead |= gone_
for i in range(nI):
    if not s[i, 0]: continue
    T = order[start[i]:start[i + 1]]; q = (W[T] - lo[i]) / np.maximum(hi[i] - lo[i], 1e-9)
    if turn[i]: q = np.stack([1 - q[..., 1], q[..., 0]], -1)
    New[T] = (at[i] + PAD + q * (s[i] - 2 * PAD)) / SIZE
New[~own] = U[~own]; print("FINE %.2f mm for one pixel, %.0f%% of the picture used, %d islands out of sight  %.0f s" % (1000 / a, 100 * (area3[own] * (scale[isl[own]] * a) ** 2).sum() / SIZE ** 2, (seen <= .05).sum(), time.time() - T0))
# ---- written back
at0 = 0; bake = []
for k, o in enumerate(objs):
    n = len(A[k]["P"]); me = o.data; u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u); u = u.reshape(-1, 2); u[A[k]["L"].reshape(-1)] = New[at0:at0 + n].reshape(-1, 2); me.uv_layers[0].data.foreach_set("uv", u.ravel()); me.uv_layers[0].name = "UVMap"
    if k:
        g = z["U%d" % (k - 1)].reshape(-1, 2).copy(); vi = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); g[vi] = u; z["U%d" % (k - 1)] = g.reshape(z["U%d" % (k - 1)].shape)
    at0 += n
own &= ~dead; np.savez(os.path.join(dst, "work", piece + "_fine.npz"), P=P[own].astype(np.float32), N=N[own].astype(np.float32), old=U[own].astype(np.float32), new=New[own].astype(np.float32), isl=isl[own], seen=seen, scale=scale, cloth=obj[own] > 0, density=a, flat=flat[own], size=SIZE)
import bmesh
full = rig.data; rig.data = full.copy(); b = bmesh.new(); b.from_mesh(rig.data); b.faces.ensure_lookup_table(); gone = np.unique(A[0]["poly"][dead[:len(A[0]["P"])]]); bmesh.ops.delete(b, geom=[b.faces[int(i)] for i in gone], context="FACES"); b.to_mesh(rig.data); b.free(); print("FINE %d triangles nobody can see left out" % len(gone))
bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True); arm and arm.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(dst, "glb", FILE), export_format="GLB", use_selection=True); rig.data = full
if z is not None: np.savez(os.path.join(dst, "work", piece + "_soft.npz"), **z)
f = os.path.join(src, "work", piece + "_chains.json")
if os.path.exists(f): shutil.copy(f, os.path.join(dst, "work"))
# ---- baked from the shape
S = bpy.context.scene; S.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
try: pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; S.cycles.device = "GPU"
except Exception as e: print("FINE on the processor:", e)
S.cycles.samples = 48; S.cycles.use_denoising = False; S.render.bake.margin = 4; S.render.bake.use_selected_to_active = False; mat = bpy.data.materials.new("bake"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); im = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = im
keep = [[m for m in o.data.materials] for o in objs]; bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    slots = max(1, len(o.data.materials)); o.data.materials.clear(); o.data.materials.append(mat); o.select_set(True)
    if o is rig and second:                                           # faces of the second material are in the way of the light but have no place here
        blank = bpy.data.materials.new("blank"); blank.use_nodes = True; o.data.materials.append(blank); bi = blank.node_tree.nodes.new("ShaderNodeTexImage"); bi.image = bpy.data.images.new("none", 8, 8); blank.node_tree.nodes.active = bi; o.data.polygons.foreach_set("material_index", np.isin(np.arange(len(o.data.polygons)), A[0]["poly"][np.isin(A[0]["slot"], second)]).astype(int))
    else: o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), int))
bpy.context.view_layer.objects.active = rig; bpy.ops.object.join(); b = bmesh.new(); b.from_mesh(rig.data); l = b.loops.layers.uv.active        # what is left out still stands in the light but has no place in the picture
for f in b.faces:
    if all(x[l].uv.length < 1e-9 for x in f.loops): f.material_index = len(rig.data.materials)
b.to_mesh(rig.data); b.free(); blank2 = bpy.data.materials.new("blank2"); blank2.use_nodes = True; rig.data.materials.append(blank2); bi2 = blank2.node_tree.nodes.new("ShaderNodeTexImage"); bi2.image = bpy.data.images.new("none2", 8, 8); blank2.node_tree.nodes.active = bi2
def go(kind): g = bpy.data.images.new(kind, SIZE, SIZE, alpha=False, float_buffer=True); g.colorspace_settings.name = "Non-Color"; im.image = g; bpy.ops.object.bake(type=kind, use_clear=True, margin=4); p = np.empty(SIZE * SIZE * 4, np.float32); g.pixels.foreach_get(p); return p.reshape(SIZE, SIZE, 4)[..., :3].copy()
em = nt.nodes.new("ShaderNodeEmission"); cm = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(cm.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
for i, (dist, inside) in enumerate(((.16, False), (.014, False), (.0045, True))): x = nt.nodes.new("ShaderNodeAmbientOcclusion"); x.samples = 16; x.inside = inside; x.inputs["Distance"].default_value = dist; nt.links.new(x.outputs["AO"], cm.inputs[i])
occ = go("EMIT"); print("FINE occlusion  %.0f s" % (time.time() - T0)); bs = nt.nodes.new("ShaderNodeBsdfDiffuse"); bv = nt.nodes.new("ShaderNodeBevel"); bv.samples = 8; bv.inputs["Radius"].default_value = .0022; nt.links.new(bv.outputs[0], bs.inputs["Normal"]); nt.links.new(bs.outputs[0], out.inputs[0])
nrm = go("NORMAL"); np.savez(os.path.join(dst, "work", piece + "_bake.npz"), occ=occ.astype(np.float16), nrm=nrm.astype(np.float16)); print("FINE baked  %.0f s" % (time.time() - T0))
