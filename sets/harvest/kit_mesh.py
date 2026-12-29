"""Blender: the pieces the Harvest Warden's clothes are put together from: grids, tubes, ropes, straws, ears, petals, and the
common end (one mesh, weights given by a function, the shade baked into the colours, export, pictures).
A caller sets R (its atlas places by name) with use()."""
import math, os, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
ME_ = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ME_, os.path.join(ME_, "..", "noon_lion")]
from nl_common import *  # noqa
from kit_paint import smooth as sm  # noqa
N = 2048
rng = np.random.default_rng(7)
V, F, U, PART = [], [], [], []
ROPE = WHEAT = IRON = STRAND = PETAL = BLUE = None


def use(**places): globals().update(places)


def put(r, u, v): return r[0] + (r[2] - r[0]) * u, r[1] + (r[3] - r[1]) * v


def turned(prof, part, r, m, seg=12):
    """a turned piece: (radius, height) rows round the z axis, placed by the matrix m"""
    aa = np.linspace(0, 2 * np.pi, seg + 1); P = np.stack([np.stack([[q * np.sin(x), -q * np.cos(x), z] for x in aa]) for q, z in prof])
    P = (np.c_[P.reshape(-1, 3), np.ones(P.size // 3)] @ np.array(m).T)[:, :3].reshape(P.shape)
    grid(P, np.stack([np.stack([np.array(put(r, .02 + .96 * j / seg, .02 + .96 * i / (len(prof) - 1))) for j in range(seg + 1)]) for i in range(len(prof))]), part)


def slab(P, thick, r, part, uv=None, nrm=None, back=None):
    """a sheet with thickness from a grid of points (rows, columns, 3): front, back and the edge between"""
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    if nrm is not None and (n * nrm).sum() < 0: n = -n
    a, b = P.shape[:2]
    if uv is None: uv = np.stack(np.meshgrid(np.linspace(.02, .98, b), np.linspace(.98, .02, a)), -1)
    uv = np.stack(put(r, uv[..., 0], uv[..., 1]), -1); Q = P - n * thick
    face(P, uv, n, part); bu = np.stack(np.meshgrid(np.linspace(.12, .88, b), np.linspace(.02, .98, a)), -1); face(Q, uv if back is None else np.stack(put(back, bu[..., 0], bu[..., 1]), -1), -n, part)
    for line, q, w in ((P[0], Q[0], uv[0]), (P[-1], Q[-1], uv[-1]), (P[:, 0], Q[:, 0], uv[:, 0]), (P[:, -1], Q[:, -1], uv[:, -1])):
        out = line.mean(0) - P.reshape(-1, 3).mean(0); face(np.stack([line, q]), np.stack([w, w]), np.broadcast_to(out, (2,) + line.shape), part)


def face(P, UV, n, part):
    """a grid turned to look along n"""
    d0, d1 = P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]
    grid(P, UV, part, bool((np.cross(d1, d0) * n[:-1, :-1]).sum() < 0))


def grid(P, UV, part, flip=None):
    """P, UV: (rows, columns, 3 / 2) -> faces between them, turned so that they look away from the middle of their rings"""
    d0, d1 = P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]
    if flip is None: flip = float((np.cross(d1, d0) * (P[:-1, :-1] - P.mean(1, keepdims=True)[:-1])).sum()) < 0
    n0 = sum(len(x) for x in V); a, b = P.shape[:2]
    V.append(P.reshape(-1, 3))
    for i in range(a - 1):
        for j in range(b - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if flip: q = q[::-1]
            F.append([n0 + x * b + y for x, y in q]); U.append([tuple(UV[x, y]) for x, y in q]); PART.append(part)


def tube(path, radius, r, part, sides=6, vscale=8.0, twist=0.0):
    """a tube along points; radius a number or one per point"""
    path = np.asarray(path, float); n = len(path); rad = np.broadcast_to(radius, n)
    tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None] + 1e-9
    up = np.array([0, 0, 1.0]) if abs(tan[0][2]) < .9 else np.array([1.0, 0, 0])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    P, UV = np.zeros((n, sides + 1, 3)), np.zeros((n, sides + 1, 2))
    for i in range(n):
        x = np.cross(up, tan[i]); x /= np.linalg.norm(x) + 1e-9; y = np.cross(tan[i], x); up = np.cross(x, tan[i]) * -1 if False else up
        for j in range(sides + 1):
            a = 2 * np.pi * j / sides + twist * L[i]
            P[i, j] = path[i] + rad[i] * (x * np.cos(a) + y * np.sin(a))
            m = (L[i] * vscale) % 2
            UV[i, j] = put(r, min(max(m if m < 1 else 2 - m, .01), .99), .05 + .9 * j / sides)
    grid(P, UV, part)


def strand(p, d, length, width, bend, part="straw"):
    d = d / np.linalg.norm(d); side = np.cross(d, rng.normal(size=3)); side /= np.linalg.norm(side)
    s = np.linspace(0, 1, 4 if part == "straw" else 3); pts = p + d * (s * length)[:, None] + np.array(bend) * (s ** 2)[:, None]
    wd = width * (1 - .65 * s)[:, None] * side; n = np.cross(side, d) * width * .55 * (1 - .65 * s)[:, None]
    v0 = rng.random() * .85; P3 = np.stack([pts - wd, pts + n, pts + wd, pts - wd], 1)        # three-sided: seen from everywhere
    UV3 = np.stack([np.stack([np.array(put(STRAND, .02 + .96 * x, v0 + .15 * y / 3)) for y in range(4)]) for x in s])
    grid(P3, UV3, part)



def rope(path, rad, part="rope", turns=26):
    """three strands laid round each other"""
    path = np.asarray(path); n = len(path); tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    ref = np.array([0, 0, 1.0]) if abs(tan[n // 2][2]) < .8 else np.array([1.0, 0, 0])
    x = np.cross(ref, tan); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(tan, x)
    for k in range(3):
        ph = 2 * np.pi * k / 3 + L * turns * 2 * np.pi
        tube(path + (x * np.cos(ph)[:, None] + y * np.sin(ph)[:, None]) * rad * .52, rad * .62, ROPE, part, 4, 9.0)



def grain(p, d, side, size):
    d, side = d / np.linalg.norm(d), side / np.linalg.norm(side); n = np.cross(d, side)
    s = np.linspace(0, 1, 5); wd = np.sin(np.pi * np.clip(s * .92 + .06, 0, 1)) ** .75
    aa = np.linspace(0, 2 * np.pi, 6)
    P = np.stack([p + d * size * x + (side[None] * np.cos(aa)[:, None] * .30 + n[None] * np.sin(aa)[:, None] * .22) * size * q for x, q in zip(s, wd)])
    u0 = rng.random() * .8
    grid(P, np.stack([np.stack([np.array(put(WHEAT, u0 + .2 * j / 5, .02 + .96 * x)) for j in range(6)]) for x in s]), "wheat")


def ear(path, size=1.0):
    path = np.asarray(path); tube(path[: len(path) * 2 // 3 + 1], .0016, WHEAT, "wheat", 5, 5)
    top = path[len(path) * 2 // 3:]; m = 11
    for i in range(m):
        f = i / (m - 1) * (len(top) - 1); j = min(int(f), len(top) - 2); p = top[j] + (top[j + 1] - top[j]) * (f - j); ax = top[j + 1] - top[j]; ax /= np.linalg.norm(ax)
        s0 = np.cross(ax, [.3, .2, 1.0]); s0 /= np.linalg.norm(s0); s1 = np.cross(ax, s0)
        for k in range(4):
            a_ = np.pi / 2 * k + (np.pi / 4) * (i % 2); o = s0 * np.cos(a_) + s1 * np.sin(a_)
            g = (.0155 - .004 * i / m) * size
            grain(p + o * .0018, ax * .92 + o * .42, np.cross(ax, o), g)
            strand(p + (ax * .9 + o * .4) * g * .9, ax + o * rng.uniform(.16, .34) + rng.normal(size=3) * .05, rng.uniform(.034, .056) * size, .00055, (0, 0, -.004), "wheat")



def blade(p, d, side, length, width, r, lift=0.0, part="flower"):
    """a flat petal or leaf with two faces"""
    d, side = np.asarray(d) / np.linalg.norm(d), np.asarray(side) / np.linalg.norm(side); n = np.cross(side, d)
    s = np.linspace(0, 1, 5); wd = np.sin(np.pi * np.clip(.12 + .80 * s, 0, 1)) ** .6 * width * .5
    c_ = p + d * (s * length)[:, None] + n * (lift * length * s ** 2)[:, None]
    P = np.stack([c_ - side * wd[:, None], c_ + n * width * .10, c_ + side * wd[:, None], c_ - n * width * .06, c_ - side * wd[:, None]], 1)
    u0 = rng.random() * .3
    grid(P, np.stack([np.stack([np.array(put(r, u0 + .35 * (1 - abs(1 - k / 2)) + .2, .03 + .94 * x)) for k in range(5)]) for x in s]), part)


def flower(p, face, size, kind):
    f = np.asarray(face, float); f /= np.linalg.norm(f); x = np.cross(f, [.1, .2, 1.0]); x /= np.linalg.norm(x); y = np.cross(f, x)
    for ring, (m, ln, cup) in enumerate(((13, 1.0, .10),) if kind == "daisy" else ((9, 1.0, .35), (7, .66, .9))):
        for i in range(m):
            q = 2 * np.pi * (i + .5 * ring) / m + rng.normal(0, .07); o = x * np.cos(q) + y * np.sin(q)
            blade(p + o * size * .16, o + f * (cup + rng.normal(0, .10)), np.cross(f, o), size * ln * rng.uniform(.88, 1.05), size * (.34 if kind == "daisy" else .42), PETAL if kind == "daisy" else BLUE, -.10)
    aa = np.linspace(0, 2 * np.pi, 8); R = size * (.27 if kind == "daisy" else .16)
    P = np.stack([np.stack([p + f * z * R + (x * np.cos(k) + y * np.sin(k)) * R * q for k in aa]) for q, z in ((1, -.1), (.95, .35), (.6, .62), (0, .72))])
    grid(P, np.stack([np.stack([np.array(put(WHEAT if kind == "daisy" else BLUE, .1 + .1 * k, (.5 + .12 * i) if kind == "daisy" else .05 + .05 * i)) for k in range(8)]) for i in range(4)]), "flower")




def build(name):
    """everything put so far as one mesh object with its uv layer"""
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], F); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.array([c for f in U for c in f], dtype=np.float32).ravel())
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-7); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth = True
    return o


def weigh(o, arm, f):
    joint = {x.name.split("_")[0]: x.name for x in arm.data.bones}; g = {}
    o.vertex_groups.clear()
    for v in o.data.vertices:
        w = f(v.co); t = sum(w.values())
        for j, x in w.items():
            if x / t > .004:
                if j not in g: g[j] = o.vertex_groups.new(name=joint[j])
                g[j].add([v.index], float(x / t), "REPLACE")
    o.parent = arm
    if not o.modifiers: o.modifiers.new("arm", "ARMATURE")
    o.modifiers[0].object = arm


def shade(o, mat, out, own, others=(), strength=.68, dist=.10, tb=None):
    """ambient shade baked into base_color.png where own (a N x N mask) says that a texel belongs to one place only"""
    sc = bpy.context.scene; sc.render.engine = "CYCLES"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
        for d in pr.devices: d.use = True
        sc.cycles.device = "GPU"
    except Exception as e: print("KIT no gpu", e)
    im = bpy.data.images.new("ao", 1024, 1024, float_buffer=True); nd = mat.node_tree.nodes.new("ShaderNodeTexImage"); nd.image = im; mat.node_tree.nodes.active = nd
    w = bpy.data.worlds.new("ao"); sc.world = w; w.light_settings.distance = dist; sc.cycles.samples = 64
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type="AO", margin=6)
    ao = np.empty(1024 * 1024 * 4, dtype=np.float32); im.pixels.foreach_get(ao); ao = ao.reshape(1024, 1024, 4)[..., 0].repeat(2, 0).repeat(2, 1)
    pal = load(os.path.join(out, "base_painted.png")); k = np.where(own, 1 - strength + strength * np.clip(ao, 0, 1) ** .9, .88)
    save(np.concatenate([pal[..., :3] * k[..., None], np.ones((N, N, 1))], -1).astype(np.float32), os.path.join(out, "base_color.png"))
    tb.image.reload(); mat.node_tree.nodes.remove(nd)


def export(path, objs, arm):
    bpy.ops.object.select_all(action="DESELECT")
    for o in list(objs) + [arm]: o.select_set(True)
    bpy.context.view_layer.objects.active = arm; bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)


def light():
    sc = bpy.context.scene; w = sc.world; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.36, .44, .55, 1); bg.inputs[1].default_value = .75
    for d, e, col, ang in (((.9, -1.3, 1.5), 3.6, (1, .93, .82), 3), ((-1, 1.2, .8), 2.2, (.85, .92, 1), 8)):
        l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy, l.data.color, l.data.angle = e, col, math.radians(ang); l.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 75
    sc.view_settings.view_transform = "AgX"; sc.cycles.samples = 40; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True


def shoot(views, target, dist, size=900):
    sc = bpy.context.scene; cam = sc.camera; sc.render.resolution_x = sc.render.resolution_y = size
    for path, d in views:
        d = Vector(d).normalized(); cam.location = Vector(target) + d * dist; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def plain(o, col, rough=.7):
    m = bpy.data.materials.new("plain"); m.use_nodes = True; q = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (*col, 1); q.inputs["Roughness"].default_value = rough
    o.data.materials.clear(); o.data.materials.append(m)
