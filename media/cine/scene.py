"""scene.py: the place, the fighters, the light and the sparks. blender -b --factory-startup --python scene.py -- <out> key=value ...
 t=.6[,.7] times; cam=name; w= h= s= (samples) eng=C|E; every= frames (film: frames=0-100 fps=24); fog=0 leaves the fog out; blur=0"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import bpy, sys, os, math, random, glob, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); sys.dont_write_bytecode = True
import numpy as np, play, rig as R, json
from mathutils import Matrix, Vector, noise, Euler
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; K = dict(a.split("=", 1) for a in A[1:]); g = lambda k, d: type(d)(K.get(k, d))
DL = (gear_paths.WORK + "/beta/cine/dl/"); T0 = time.time(); rnd = random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W3 = lambda p: Vector((p[0], -p[2], p[1])); FPS = g("fps", 24)
PR = R.PRINC


def new(name, data): o = bpy.data.objects.new(name, data); sc.collection.objects.link(o); return o


def mat(name, colour, rough=.8, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = PR(m); b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = strength
    return m


def surface(name, scale, tint=(1, 1, 1), dark=1.0, bump=.8, box=True, wet=0.0):
    """a Poly Haven surface laid on by world place (box) or by uv"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = PR(m); N, L = nt.nodes.new, nt.links.new; c = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; L(c.outputs["Object" if box else "UV"], mp.inputs[0])
    def tex(f, colour):
        t = N("ShaderNodeTexImage"); t.image = R.img(DL + name + "/" + f + ".jpg", colour); L(mp.outputs[0], t.inputs[0])
        if box: t.projection = "BOX"; t.projection_blend = .3
        return t
    d = tex("Diffuse", True); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*[x * dark for x in tint], 1); L(d.outputs[0], mx.inputs[6]); L(mx.outputs[2], b.inputs["Base Color"])
    r = tex("Rough", False); rm = N("ShaderNodeMath"); rm.operation = "SUBTRACT"; rm.inputs[1].default_value = wet; rm.use_clamp = True; L(r.outputs[0], rm.inputs[0]); L(rm.outputs[0], b.inputs["Roughness"]); n = N("ShaderNodeNormalMap"); n.inputs[0].default_value = bump
    if box: t = tex("Diffuse", False); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .03; L(t.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    else: L(tex("nor_gl", False).outputs[0], n.inputs["Color"]); L(n.outputs[0], b.inputs["Normal"])
    return m


# ---------------------------------------------------------------- the ground: flat where they fight, banks around it
def height(x, y):
    r = math.hypot(x, y + 2); n = noise.fractal(Vector((x * .35, y * .35, 1.7)), 1, 2, 4); return .035 * n + .02 * noise.noise(Vector((x * 2.1, y * 2.1, 0))) + max(0, r - 6.5) ** 1.35 * .13 * (.75 + .55 * noise.noise(Vector((x * .12, y * .12, 5)))) * (.35 if y < -9 and abs(x) < 4 else 1)


def ground():
    n, S = 300, 70.0; xs = np.linspace(-1, 1, n); xs = np.sign(xs) * np.abs(xs) ** 1.8 * S / 2; V = [(x, y - 3, height(x, y - 3)) for y in xs for x in xs]; F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    me = bpy.data.meshes.new("ground"); me.from_pydata(V, [], F); u = me.uv_layers.new(name="UVMap"); co = np.array(V)[:, :2]; ix = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", ix); u.data.foreach_set("uv", (co[ix] / 2.2).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(F)); o = new("ground", me)
    o.data.materials.append(surface("brown_mud_leaves_01", 1, (.62, .74, .84), .75, 1.6, box=False, wet=.18)); return o


def asset(name):
    """every mesh of a Poly Haven model, each on its own spot at the origin, out of sight, to be copied"""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(DL + name + "/*.gltf")[0]); out = []
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type != "MESH": continue
        M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world = Matrix(); P = np.array([v.co for v in o.data.vertices]); c = (P.max(0) + P.min(0)) / 2; o.data.transform(Matrix.Translation((-c[0], -c[1], -P[:, 2].min()))); o["size"] = float((P.max(0) - P.min(0)).max()); o.hide_render = True; o.location = (0, 0, -50); out.append(o)
        for m in o.data.materials: cool(m)
    return out


def cool(m, tint=(.62, .76, .86, 1)):
    """the Shroud takes the warmth out of everything that grows"""
    if not m or m.get("cool"): return
    m["cool"] = 1; nt = m.node_tree; b = PR(m); l = next(iter(b.inputs["Base Color"].links), None)
    if l: s = l.from_socket; h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = .55; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = tint; nt.links.new(s, h.inputs["Color"]); nt.links.new(h.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])


def put(src, x, y, size, turn=None, tilt=0.0, sink=.08, z=None):
    o = new("p_" + src.name, src.data); k = size / src["size"]; o.scale = (k,) * 3; o.rotation_euler = (rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt), rnd.uniform(0, 6.28) if turn is None else turn); o.location = (x, y, (height(x, y) if z is None else z) - sink * size); return o


def free(x, y):
    """not where they fight, nor right before the camera"""
    return not (-2.6 < x < 2.4 and -8.5 < y < 2.2)


def mesh(name, V, F, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [smooth] * len(F)); me.materials.append(m); return new(name, me)


def tube(path, radii, sides, V, F):
    """a round branch through the points, added to V, F"""
    base = len(V); up = Vector((0, 0, 1))
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); a = d.cross(up if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); b = d.cross(a)
        for k in range(sides): w = 6.2832 * k / sides; V.append(p + (a * math.cos(w) + b * math.sin(w)) * radii[i])
    for i in range(len(path) - 1):
        for k in range(sides): F.append((base + i * sides + k, base + i * sides + (k + 1) % sides, base + (i + 1) * sides + (k + 1) % sides, base + (i + 1) * sides + k))


def dead_tree(h, seed):
    r = random.Random(seed); V, F = [], []; p = Vector((0, 0, -.4)); d = Vector((r.uniform(-.08, .08), r.uniform(-.08, .08), 1)); path = []; n = 18
    for i in range(n): path.append(p.copy()); p = p + d.normalized() * (h / n); d += Vector((r.uniform(-.09, .09), r.uniform(-.09, .09), 0))
    rad = [h * .028 * (1 - .85 * i / n) * (1.7 if i == 0 else 1.2 if i == 1 else 1) for i in range(n)]; tube(path, rad, 14, V, F)
    def branch(o, d, l, r0, depth):
        P, q = [o.copy()], o.copy(); m = 7
        for i in range(m): q = q + d.normalized() * l / m; P.append(q.copy()); d += Vector((r.uniform(-.3, .3), r.uniform(-.3, .3), r.uniform(-.28, .16)))
        tube(P, [r0 * (1 - .9 * i / m) for i in range(m + 1)], 6, V, F)
        if depth:
            for i in range(2, m, 2): branch(P[i], (P[i] - P[i - 1]).normalized() + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.5, .5))), l * .45, r0 * .45, depth - 1)
    for i in range(5, n - 1):
        for _ in range(2): w = r.uniform(0, 6.28); branch(path[i], Vector((math.cos(w), math.sin(w), r.uniform(-.25, .35))), h * r.uniform(.1, .24) * (1.2 - i / n), rad[i] * .42, 1)
    return V, F


def filament(seed):
    """the Shroud's pale branching threads with lit tips"""
    r = random.Random(seed); V, F, tips = [], [], []
    def grow(o, d, l, r0, depth):
        P, q = [o.copy()], o.copy()
        for i in range(4): q = q + d.normalized() * l / 4; P.append(q.copy()); d += Vector((r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(-.05, .2)))
        tube(P, [r0 * (1 - .12 * i) for i in range(5)], 5, V, F)
        if depth: [grow(q, d.normalized() + Vector((r.uniform(-.9, .9), r.uniform(-.9, .9), r.uniform(-.3, .5))), l * .72, r0 * .62, depth - 1) for _ in range(r.choice((2, 2, 3)))]
        else: tips.append(q)
    for _ in range(5): w = r.uniform(0, 6.28); grow(Vector((0, 0, -.03)), Vector((math.cos(w) * .8, math.sin(w) * .8, 1)), .26, .011, 4)
    return V, F, tips


def ball(r=1.0, u=14, v=9):
    V = [(math.sin(math.pi * j / v) * math.cos(6.2832 * i / u) * r, math.sin(math.pi * j / v) * math.sin(6.2832 * i / u) * r, math.cos(math.pi * j / v) * r) for j in range(v + 1) for i in range(u)]; return V, [(j * u + i, (j + 1) * u + i, (j + 1) * u + (i + 1) % u, j * u + (i + 1) % u) for j in range(v) for i in range(u)]


def puff(seed):
    """a dimpled puffball"""
    V, F = ball(1, 96, 60); out = []
    for v in V:
        p = Vector(v); n = noise.voronoi(p * 5.5 + Vector((seed, 0, 0)))[0]; k = 1 + .05 * noise.noise(p * 1.3 + Vector((seed, 3, 0))) + .045 * min(1, (n[1] - n[0]) * 1.6); out.append((p.x * k, p.y * k, p.z * k * (.86 if p.z > 0 else .7)))
    return out, F


def stone(w, d, h, seed, wear=.05):
    """one hewn block with worn edges"""
    r = 10; V = []; F = []
    import itertools
    idx = {}
    def vert(p):
        k = tuple(round(c, 5) for c in p)
        if k not in idx:
            v = Vector(p); s = Vector((v.x * w / 2, v.y * d / 2, v.z * h / 2)); e = sorted((1 - abs(v.x), 1 - abs(v.y), 1 - abs(v.z))); edge = max(0, 1 - (e[0] + e[1]) * 2.6); q = s * (1 - wear * 1.6 * edge) + v.normalized() * wear * .55 * noise.fractal(s * 3.1 + Vector((seed * 3.3, 0, 0)), 1, 2, 3); idx[k] = len(V); V.append(q)
        return idx[k]
    for ax in range(3):
        for sg in (-1, 1):
            for i in range(r):
                for j in range(r):
                    def P(a, b): q = [0, 0, 0]; q[ax] = sg; q[(ax + 1) % 3] = -1 + 2 * a / r; q[(ax + 2) % 3] = -1 + 2 * b / r; return tuple(q)
                    f = [vert(P(i, j)), vert(P(i + 1, j)), vert(P(i + 1, j + 1)), vert(P(i, j + 1))]; F.append(f if sg > 0 else f[::-1])
    return V, F


def ruin(m):
    """a broken arch of the Ancients: two piers, part of the ring, stones that fell"""
    n = 0; r = random.Random(3); half, pier, R0 = 2.6, 4.2, 3.05
    def block(w, d, h, M):
        nonlocal n
        V, F = stone(w, d, h, n, .06); n += 1; o = mesh("stone", V, F, m); o.matrix_world = M; return o
    X = Matrix.Translation((*ARCH, height(*ARCH) - .5)) @ Matrix.Rotation(.62, 4, "Z")
    for s, top in ((-1, 1.0), (1, 1.0)):
        z = 0; k = 0
        while z < pier * top + .5:
            h = r.uniform(.46, .62); wide = 1.55 if k % 6 == 0 else 1.25
            for part in ((-1, 1) if k % 2 else (0,)): w = wide / (2 if part else 1); block(w - .02, 1.5 if k % 6 == 0 else 1.3, h - .015, X @ Matrix.Translation((s * (half + .5) + part * w / 2, 0, z + h / 2)) @ Matrix.Rotation(r.uniform(-.015, .015), 4, "Z"))
            z += h; k += 1
        spring = z
        for i in range(13):
            a = math.pi * (i + .5) / 15; a = a if s > 0 else math.pi - a
            if (s > 0 and i > 6) or (s < 0 and i > 3): continue
            block(.62, 1.25, 1.0, X @ Matrix.Translation((math.cos(a) * R0, 0, spring + math.sin(a) * R0 * 1.1)) @ Matrix.Rotation(math.pi / 2 - a, 4, "Y"))
        for i in range(9):
            w = r.uniform(.8, 1.3); zz = spring + .3 + (i // 3) * .55
            if i < (7 if s > 0 else 4): block(w, 1.2, .53, X @ Matrix.Translation((s * (half + 1.35 + (i % 3) * 1.05 - (i // 3) * .1), 0, zz)))
    for i in range(16): x, y = ARCH[0] + r.gauss(-1, 2.4), ARCH[1] + r.gauss(1.8, 1.3); block(r.uniform(.5, 1.0), r.uniform(.5, .9), r.uniform(.4, .6), Matrix.Translation((x, y, height(x, y) + .1)) @ Euler((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6))).to_matrix().to_4x4())


def place():
    ground(); st = surface("mossy_rock", .55, (.72, .84, .92), .8, 1.0); ruin(st); bark = surface("tree_bark_03", .9, (.55, .66, .76), .55)
    rocks = asset("rock_moss_set_01") + asset("rock_moss_set_02") + asset("boulder_01"); roots = asset("root_cluster_01") + asset("root_cluster_02"); logs = asset("dead_tree_trunk") + asset("dead_tree_trunk_02") + asset("tree_stump_01"); ferns = asset("fern_02"); weeds = asset("nettle_plant") + asset("shrub_02"); twigs = asset("dry_branches_medium_01"); boulder = [o for o in rocks if "boulder" in o.name] or rocks
    for i in range(60):
        x, y = rnd.uniform(-14, 14), rnd.uniform(-18, 7)
        if free(x, y): put(rnd.choice(rocks), x, y, rnd.uniform(.4, 1.7), tilt=.2, sink=.15)
    for x, y, s in ((-5.6, -7.5, 4.6), (6.4, -8.4, 5.2), (-8.5, -1, 5), (8.2, -2, 4.6), (-7.5, -12, 6), (9, -13, 7)): put(boulder[0], x, y, s, sink=.2)
    for x, y, s in ((-3.9, -5.6, 3.2), (4.0, -6.6, 3.4), (3.8, .6, 2.6), (-4.3, .8, 2.8)): put(rnd.choice(roots), x, y, s, sink=.12)
    put(logs[0], 3.6, -4.2, 3.6, turn=.8, sink=.05); put(logs[1], -4.6, -2.8, 3.4, turn=2.4, sink=.05); put(logs[-1], -3.2, -8.2, 1.5, sink=.05)
    for i in range(420):
        x, y = rnd.uniform(-11, 11), rnd.uniform(-15, 6)
        a = free(x, y)
        if a or rnd.random() < .5: put(rnd.choice(ferns if rnd.random() < .6 else weeds), x, y, rnd.uniform(.35, .95) if a else rnd.uniform(.12, .3), tilt=.2, sink=.04)
    for i in range(170): x, y = rnd.uniform(-4, 4), rnd.uniform(-9, 4); put(rnd.choice(rocks), x, y, rnd.uniform(.05, .2), tilt=.4, sink=.25)
    for i in range(150): x, y = rnd.uniform(-7, 7), rnd.uniform(-12, 5); put(rnd.choice(twigs), x, y, rnd.uniform(.3, .9), tilt=.1, sink=.02)
    for i in range(24):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(9.5, 26); x, y = math.cos(a) * r, math.sin(a) * r - 4
        if y > 7: continue
        if i < 12: V, F = dead_tree(rnd.uniform(9, 15), i); o = mesh("tree", V, F, bark); TREES.append(o)
        else: o = new("tree", rnd.choice(TREES).data)
        o.location = (x, y, height(x, y)); o.rotation_euler = (0, 0, a)
    straw = [mat("grass%d" % i, c, .7) for i, c in enumerate(((.12, .15, .11), (.21, .19, .12), (.11, .16, .17)))]; tufts = []
    for i in range(9):
        r = random.Random(i); V, F = [], []
        for _ in range(26):
            x, y, w, h = r.gauss(0, .07), r.gauss(0, .07), r.uniform(0, 6.28), r.uniform(.12, .42); dx, dy = math.cos(w), math.sin(w); b0 = len(V); lean = r.uniform(.05, .6)
            for k in range(5): u = k / 4; wd = .0055 * (1 - u) + .0004; q = lean * h * u * u; V += [(x + dx * q - dy * wd, y + dy * q + dx * wd, h * u * (1 - .25 * lean * u)), (x + dx * q + dy * wd, y + dy * q - dx * wd, h * u * (1 - .25 * lean * u))]
            F += [(b0 + 2 * k, b0 + 2 * k + 1, b0 + 2 * k + 3, b0 + 2 * k + 2) for k in range(4)]
        o = mesh("tuft", V, F, straw[i % 3]); tufts.append(o.data); bpy.data.objects.remove(o)
    for i in range(8000):
        x, y = rnd.gauss(0, 6.5), rnd.gauss(-4, 6.5); n = noise.noise(Vector((x * .45, y * .45, 9))); f = free(x, y)
        if n < (-.12 if f else .02) or y > 5: continue
        o = new("tuft", rnd.choice(tufts)); s = rnd.uniform(.5, 1.25) * (1 if f else .55); o.location = (x, y, height(x, y) - .015); o.rotation_euler = (rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), rnd.uniform(0, 6.28)); o.scale = (s, s, s)
    skin = bpy.data.materials.new("puff"); skin.use_nodes = True; b = PR(skin); nt = skin.node_tree; v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 6; c = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(c.outputs["Object"], v.inputs["Vector"]); ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (.10, .12, .11, 1); ramp.color_ramp.elements[1].color = (.32, .34, .29, 1); nt.links.new(v.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55; b.inputs["Subsurface Weight"].default_value = .15; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 26; nz.inputs["Detail"].default_value = 6; nt.links.new(c.outputs["Object"], nz.inputs["Vector"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .7; bp.inputs["Distance"].default_value = .02; nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); pf = [mesh("puffsrc", *puff(i), skin) for i in range(3)]
    for o in pf: o.hide_render = True; o["size"] = 2.0; o.location = (0, 0, -50)
    for cx, cy, n in ((-3.6, -1.2, 4), (3.5, -2.2, 5), (-3.4, -10, 5), (4.6, -9.6, 4), (-6, -5, 5), (5.8, -4.6, 5), (2.9, 1.7, 3)):
        for _ in range(n): put(pf[rnd.randrange(3)], cx + rnd.gauss(0, .55), cy + rnd.gauss(0, .55), rnd.uniform(.5, 1.6), sink=.12)
    thread = mat("thread", (.20, .27, .30), .5); lit = mat("tip", (.6, .9, 1), .4, (.45, .85, 1), 7); src = []
    for i in range(5):
        V, F, tips = filament(i); o = mesh("thread", V, F, thread); bV, bF = ball(.0034, 6, 4); v2, f2 = [], []
        for t in tips: b0 = len(v2); v2 += [Vector(q) + t for q in bV]; f2 += [tuple(b0 + k for k in f) for f in bF]
        q = mesh("tips", v2, f2, lit); src.append((o.data, q.data)); bpy.data.objects.remove(o); bpy.data.objects.remove(q)
    for i in range(75):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-13, 0)
        if not free(x, y) or (x < -1 and y > -3.5): continue
        a = rnd.uniform(0, 6.28); s = rnd.uniform(.6, 1.6)
        for me in src[i % 5]: o = new("thread", me); o.location = (x, y, height(x, y)); o.rotation_euler = (0, 0, a); o.scale = (s,) * 3


TREES = []; ARCH = (5.4, -10.6)


def fog(dens):
    """the Shroud: blue, thicker low down and far off, torn by noise"""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = "fog"; o.scale = (60, 50, 18); o.location = (0, -14, 7.5); m = bpy.data.materials.new("fog"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; out = N("ShaderNodeOutputMaterial"); v = N("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (.50, .74, .92, 1); v.inputs["Anisotropy"].default_value = .45; L(v.outputs[0], out.inputs["Volume"])
    p = N("ShaderNodeNewGeometry"); s = N("ShaderNodeSeparateXYZ"); L(p.outputs["Position"], s.inputs[0]); hz = N("ShaderNodeMapRange"); hz.interpolation_type = "SMOOTHERSTEP"; [setattr(hz.inputs[i], "default_value", x) for i, x in ((1, 0), (2, 5), (3, 1.0), (4, .22))]; L(s.outputs[2], hz.inputs[0]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .32; n.inputs["Detail"].default_value = 3; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 2.2); L(p.outputs["Position"], mp.inputs[0]); L(mp.outputs[0], n.inputs["Vector"]); r = N("ShaderNodeMapRange"); [setattr(r.inputs[i], "default_value", x) for i, x in ((1, .36), (2, .66), (3, .25), (4, 1.7))]; L(n.outputs[0], r.inputs[0])
    a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; L(hz.outputs[0], a.inputs[0]); L(r.outputs[0], a.inputs[1]); d = N("ShaderNodeMapRange"); [setattr(d.inputs[i], "default_value", x) for i, x in ((1, 2), (2, -11), (3, .30), (4, 1.5))]; L(s.outputs[1], d.inputs[0]); b = N("ShaderNodeMath"); b.operation = "MULTIPLY"; L(a.outputs[0], b.inputs[0]); L(d.outputs[0], b.inputs[1]); c = N("ShaderNodeMath"); c.operation = "MULTIPLY"; c.inputs[1].default_value = dens; L(b.outputs[0], c.inputs[0]); L(c.outputs[0], v.inputs["Density"]); o.data.materials.append(m); mp.name = "drift"; return o


def light(kind, name, loc, to, power, colour, size=1.0, **kw):
    l = bpy.data.lights.new(name, kind); l.energy = power; l.color = colour; o = new(name, l); o.location = loc
    if to is not None: o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if kind == "AREA": l.size = size
    elif kind == "SUN": l.angle = size
    else: l.shadow_soft_size = size
    for k, v in kw.items(): setattr(l, k, v)
    if "rim" in name or name == "front": l.volume_factor = 0; o.visible_volume_scatter = False       # lights the figures, not the fog
    return o


def lights():
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(x for x in nt.nodes if x.type == "BACKGROUND"); e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(DL + "misty_pines/misty_pines_2k.hdr"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (.36, .62, .95, 1); nt.links.new(e.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = g("amb", .20)
    far = nt.nodes.new("ShaderNodeBackground"); far.inputs[0].default_value = (.10, .19, .27, 1); far.inputs[1].default_value = .6; lp = nt.nodes.new("ShaderNodeLightPath"); ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); nt.links.new(bg.outputs[0], ms.inputs[1]); nt.links.new(far.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], next(x for x in nt.nodes if x.type == "OUTPUT_WORLD").inputs[0])          # the eye meets fog, not the photograph
    light("SPOT", "low sun", (ARCH[0] + 4.2, ARCH[1] - 5.2, 5.4), (0, -1.6, .9), g("sun", 19000.0), (1.0, .37, .09), .45, spot_size=.8, spot_blend=.7)          # the warm gap in the fog behind the arch
    light("AREA", "warm rim", (4.6, -6.2, 3.4), (0, -1.9, 1.4), g("warm", 520.0), (1.0, .42, .13), 1.6)
    light("AREA", "cold rim", (-6.5, -8.5, 4.2), (0, -1.6, 1.3), g("rim", 900.0), (.45, .75, 1.0), 2.0)
    light("AREA", "sky", (-5, 1, 9), (0, -2, 1), g("sky", 520.0), (.42, .70, 1.0), 6)
    light("AREA", "front", (-6.5, 3.5, 3.2), (0, -1.0, 1.2), g("front", 230.0), (.80, .90, 1.0), 2.2)


# ---------------------------------------------------------------- the fighters
def beast_at(t):
    """the beast's pose; bt= holds it at its pose of that second for a still, bz= m nearer or further"""
    if "bt" not in K: return play.V.world(t)
    W = play.V.world(g("bt", 0.0) + (t - max(times or [0]))).copy(); W[:, 2, 3] += g("bz", 0.0); W[:, 0, 3] += g("bx", 0.0); return W


def actors(times):
    """times: [(scene frame, second of the fight)]"""
    rh, parts, held = R.hero(); rv, ms = R.vukah(); HW = [(f, play.H.world(t)) for f, t in times]; VW = [(f, beast_at(t)) for f, t in times]; rh.key(HW); rv.key(VW)
    for k, (o, j) in held.items():
        o.rotation_mode = "QUATERNION"; last = None
        for f, W in HW:
            l, q, s = R.hold(o, W[j]).decompose(); q = -q if last and q.dot(last) < 0 else q; last = q; o.location, o.rotation_quaternion = l, q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    c = light("POINT", "mace glow", (0, .0, 0), None, g("glow", 4.0), (.35, .75, 1.0), .08); c.parent = held["mace"][0]; c.location = (0, -.28 * 0, .62); c.location = Vector((0, 0, .62))
    return rh, parts, held, rv, ms


def body(rh, rh_B):
    """what the cloak falls on: rounded limbs, each on its bone"""
    B = rh_B; V, F, own = [], [], []; J = lambda j: Vector(R.G[:3, :3] @ B[j][:3, 3])
    for a, b, r in ((1, 13, .19), (13, 15, .20), (2, 3, .125), (3, 4, .10), (6, 7, .125), (7, 8, .10), (40, 41, .10), (41, 42, .09), (70, 71, .10), (71, 72, .09), (15, 17, .15)):
        p, q = J(a), J(b); n = 7; P = [p.lerp(q, i / (n - 1)) for i in range(n)]; P = [p - (q - p).normalized() * r * .8] + P + [q + (q - p).normalized() * r * .8]; s = len(V); tube(P, [r * .3] + [r] * n + [r * .3], 12, V, F); own += [a] * (len(V) - s)
    o = mesh("body", V, F, mat("body", (.1, .1, .1))); names = {int(b.name[1:4]): b.name for b in rh.arm.data.bones if b.name[1:4].isdigit()}
    for j in set(own): o.vertex_groups.new(name=names[j]).add([i for i, k in enumerate(own) if k == j], 1, "REPLACE")
    m = o.modifiers.new("a", "ARMATURE"); m.object = rh.arm; c = o.modifiers.new("c", "COLLISION"); o.collision.thickness_outer = .02; o.collision.cloth_friction = 8; o.hide_render = True; return o


def cloak(rh, start, end, who="glacierheart", part="cloak"):
    """a set's cloth as the game has it (part: cloak, or skirt = the hanging panels of the chest), pinned where the game pins it, run from a second before the first picture"""
    f = R.SETS[who]; k = json.load(open(R.S + (f[2] + "/cloth.json" if part == "cloak" else f[0]["chest"] + "/soft/cloth.json")))["meshes"][0]; P = [Vector((p["x"], -p["z"], p["y"])) for p in k["simulationPositions" if part != "cloak" else "renderPositions"]]; F = [(r * 13 + c, (r + 1) * 13 + c, (r + 1) * 13 + c + 1, r * 13 + c + 1) for r in range(26) for c in range(12)] if part == "cloak" else [(t["x"], t["y"], t["z"]) for t in k["simulationTriangles"]]
    m = R.armour(R.S + f[3] + "/tex_src/" + ("cloak" if part == "cloak" else "chest"), 0 if part == "cloak" else .7, part != "cloak"); o = mesh(who + "_" + part, P, F, m); u = o.data.uv_layers.new(name="UVMap"); U = [(p["x"], 1 - p["y"]) for p in k["renderUvs"]]
    for l in o.data.loops: u.data[l.index].uv = U[l.vertex_index]
    names = {int(b.name[1:4]): b.name for b in rh.arm.data.bones if b.name[1:4].isdigit()}; gr = {}; pin = o.vertex_groups.new(name="pin")
    for i, q in enumerate(k["simulationSkinningData"]):
        for j, w in zip(q["jointIndices"], q["jointWeights"]):
            if w: gr[j] = gr.get(j) or o.vertex_groups.new(name=names[j]); gr[j].add([i], w / 255, "ADD")
        if k["simulationInvMasses"][i] == 0: pin.add([i], 1, "REPLACE")
    a = o.modifiers.new("a", "ARMATURE"); a.object = rh.arm; c = o.modifiers.new("cloth", "CLOTH"); s = c.settings; s.quality = 14; s.mass = .35; s.air_damping = 1.2; s.tension_stiffness = 25; s.compression_stiffness = 25; s.shear_stiffness = 12; s.bending_stiffness = .8; s.vertex_group_mass = "pin"; s.pin_stiffness = 1; c.collision_settings.use_self_collision = False; c.collision_settings.collision_quality = 4; c.collision_settings.distance_min = .015; c.point_cache.frame_start = start; c.point_cache.frame_end = end
    d = o.modifiers.new("s", "SUBSURF"); d.levels = 0; d.render_levels = 2 if part == "cloak" else 1; th = o.modifiers.new("t", "SOLIDIFY"); th.thickness = .012 if part == "cloak" else .008; return o


# ---------------------------------------------------------------- sparks: ice that breaks off where the blows land
def burst(at, when, push, n, seed, frame, speed=6.0):
    """n splinters and a flash of cold light; when: seconds of the fight, frame: seconds -> scene frames"""
    r = random.Random(seed); ice = bpy.data.materials.get("ice") or mat("ice", (.45, .78, 1), .15, (.30, .72, 1), 1.0); hot = bpy.data.materials.get("hot") or mat("hot", (1, 1, 1), .5, (.65, .9, 1), 14.0); f0 = frame(when); at = Vector(at)
    for i in range(n):
        s = r.uniform(.004, .016) if i % 3 else r.uniform(.002, .004); l = s * r.uniform(2, 5); V = [(s, 0, 0), (-s * .5, s * .87, 0), (-s * .5, -s * .87, 0), (0, 0, l), (0, 0, -l * .5)]; o = mesh("shard", V, [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)], ice if i % 3 else hot, False); v = (Vector(push) + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.35, .9))) * .75) * speed * r.uniform(.25, 1); sp = Vector((r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(-20, 20))); o.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), 0); r0 = Vector(o.rotation_euler); o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=f0 - .3); o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f0); T = r.uniform(.5, 1.1); off = Vector((r.gauss(0, .07), r.gauss(0, .07), r.gauss(0, .10)))
        for k in range(12):
            t = T * k / 11; f = frame(when + t); drag = (1 - math.exp(-2.2 * t)) / 2.2; p = at + v * drag + Vector((0, 0, -4.9 * t * t)); p.z = max(p.z, .02); o.location = p + off; o.rotation_euler = Euler(r0 + sp * t); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=frame(when + T))
    l = light("POINT", "flash", at, None, 0, (.45, .8, 1), .12)
    for t, e in ((-.02, 0), (0, 90), (.05, 55), (.22, 0)): l.data.energy = e; l.data.keyframe_insert("energy", frame=frame(when + t))


def spores(n=330):
    """embers of the Shroud: orange and pale blue motes in the air"""
    ms = [mat("mote", (1, .6, .2), .5, (1, .48, .12), 28), mat("mote2", (.6, .9, 1), .5, (.45, .8, 1), 18)]; V, F = ball(1, 6, 4); src = [mesh("m", V, F, m) for m in ms]
    for i in range(n): o = new("mote", src[0 if rnd.random() < .6 else 1].data); o.location = (rnd.uniform(-6, 6), rnd.uniform(-11, .2), rnd.uniform(.1, 4.2)); o.scale = (rnd.choice((.004, .006, .006, .009)),) * 3; MOTES.append((o, o.location.copy(), rnd.uniform(0, 6.28), rnd.uniform(.1, .35)))
    [bpy.data.objects.remove(o) for o in src]


CAM_N = K.get("cam", "side").split(",")[0]; MOTES = []; CAMS = {        # Blender axes: the hero looks along -Y; at, from, lens
    "side": ((.0, -1.55, 1.35), (-5.6, -.2, .75), 40), "wide": ((0, -2.2, 1.5), (-7.5, 3.0, 1.6), 35), "over": ((.1, -.4, 1.15), (1.9, -4.9, 2.6), 40), "hero": ((.1, -1.45, 1.42), (-4.4, 1.75, .5), 38), "left": ((0, -1.2, 1.25), (-4.3, -2.3, .8), 38), "low": ((.0, -1.3, 1.35), (-3.6, 1.9, .45), 32), "front": ((0, -.9, 1.2), (-3.9, -4.4, 1.0), 45), "right": ((0, -1.6, 1.3), (5.2, .6, .8), 40)}


# the film's clock: (fight second, speed from there on): slow where the claw meets the shield and where the last blow lands
RAMP = [(-9, 1), (.60, .38), (.76, 1.0), (play.HIT3 - .10, .28), (play.HIT3 + .10, .85)]; START = -.02


def film_of(t):
    s = 0.0; x = START
    for i, (a, v) in enumerate(RAMP):
        b = RAMP[i + 1][0] if i + 1 < len(RAMP) else 99; lo, hi = max(a, min(t, START)), min(b, max(t, START))
        if hi > lo: s += (hi - lo) / v
    return s if t >= START else -s


def fight_of(s):
    lo, hi = -5.0, 60.0
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if film_of(m) < s else (lo, m)
    return lo


def fly(c, s, length):
    """the camera at second s of the film: a slow push past the hero's shoulder, a jolt at every blow"""
    u = max(0, min(1, s / length)); u = u * u * (3 - 2 * u); a = Vector((.05, -1.45, 1.36)).lerp(Vector((.15, -2.35, 1.28)), u); f = Vector((-4.75, 1.95, .55)).lerp(Vector((-4.5, .75, .85)), u); j = Vector()
    for h, k in ((play.SLAM + .01, .055), (play.HIT1, .025), (play.HIT2, .025), (play.HIT3, .07)):
        d = s - film_of(h)
        if d > 0: j += Vector((math.sin(d * 71), math.sin(d * 53 + 1), math.sin(d * 83 + 2))) * k * math.exp(-d * 7)
    j += Vector((math.sin(s * 1.7), math.sin(s * 2.3 + 1), math.sin(s * 1.9 + 2))) * .010; c.location = f + j * .6; c.rotation_euler = (a + j - f).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 36; c.data.dof.focus_distance = (Vector((-.1, -.6, 1.2)) - f).length


def camera():
    global CAM_N
    c = new("cam", bpy.data.cameras.new("cam")); sc.camera = c; a, f, l = CAMS[CAM_N]; a = Vector(eval(K["at"])) if "at" in K else Vector(a); f = Vector(eval(K["from"])) if "from" in K else Vector(f); c.location = f; c.rotation_euler = (a - f).to_track_quat("-Z", "Y").to_euler(); c.data.lens = g("lens", float(l)); c.data.dof.use_dof = True; c.data.dof.focus_distance = g("focus", (a - f).length); c.data.dof.aperture_fstop = g("stop", 2.8); return c


def finish(eng):
    r = sc.render; r.resolution_x, r.resolution_y = g("w", 960), g("h", 540); r.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = next((x for x in ("AgX - Medium High Contrast", "Medium High Contrast") if x in [i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items] or x.startswith("AgX")), "None"); sc.view_settings.exposure = g("exp", 0.0); r.use_motion_blur = bool(g("blur", 1)); r.motion_blur_shutter = g("shutter", .45); r.threads_mode = "FIXED"; r.threads = 3
    if eng == "C":
        r.engine = "CYCLES"; c = sc.cycles; c.samples = g("s", 48); c.use_adaptive_sampling = True; c.volume_step_rate = 4; c.volume_max_steps = 128; c.max_bounces = 6; c.volume_bounces = 1; c.use_denoising = c.denoising_use_gpu = True; c.denoiser = "OPTIX"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; c.device = "GPU"; c.sample_clamp_indirect = 6
    else:
        r.engine = "BLENDER_EEVEE"; e = sc.eevee; e.taa_render_samples = g("s", 32); e.use_volumetric_shadows = True; e.volumetric_tile_size = "4"; e.volumetric_samples = 96; e.volumetric_start = .5; e.volumetric_end = 45; e.use_raytracing = True


if __name__ == "__main__":
    times = [float(x) for x in K["t"].split(",")] if "t" in K else None; lead = 30; sc.render.fps = FPS; film = "film" in K; frame = (lambda t: 100 + film_of(t) * FPS) if film else (lambda t: 100 + t * FPS); rh_B = R.clip("h_idle")["B"]
    lo, hi = -1.2, (max(times) if times else 3.4) + .1; n = int((hi - lo) * 120) + 1; tt = [(frame(lo + i / 120), lo + i / 120) for i in range(n)]
    place(); lights(); spores(); rh, parts, held, rv, ms = actors(tt); print("built", round(time.time() - T0, 1), flush=True); start = math.floor(frame(lo)); sc.frame_start = start; sc.frame_end = math.ceil(frame(hi))
    if g("cloak", 1): body(rh, rh_B); cl = cloak(rh, start, sc.frame_end)
    tip = np.array([0, .62, 0, 1]); sh = play.H.world(play.SLAM)[64]; bl = lambda t: W3((play.H.world(t)[94] @ tip)[:3])
    burst(W3((sh @ np.array([0, .45, 0, 1]))[:3] + np.array([0, .25, .25])), play.SLAM + .012, (.0, -.5, .5), 150, 1, frame)
    if g("clash", 0): burst(bl(max(times)) * .5 + W3((beast_at(max(times))[65])[:3, 3]) * .5, max(times) - .03, (.1, .3, .4), g("clash", 0), 9, frame, 5)
    for t, s, n in ((play.HIT1, 2, 70), (play.HIT2, 3, 60), (play.HIT3, 4, 170)): burst(bl(t), t, (.3, -.8, .3), n, s, frame, 5)
    if g("fog", 1): fog(g("dens", .055))
    camera(); finish(g("eng", "C"))
    if g("cloak", 1):
        for f in range(start, int(frame(max(times)) if times else start) + 1): sc.frame_set(f)
    print("ready", round(time.time() - T0, 1), flush=True)
    if film:            # film=first-last, frames of the film; a frame that exists is left alone
        a, b = map(int, K["film"].split("-")); length = film_of(3.35); drift = next((x for x in bpy.data.materials["fog"].node_tree.nodes if x.type == "MAPPING"), None) if g("fog", 1) else None; c = sc.camera; os.makedirs(OUT, exist_ok=True)
        for k in range(-1, int(length * FPS) + 2): fly(c, k / FPS, length); [c.keyframe_insert(p, frame=100 + k) for p in ("location", "rotation_euler")]
        for i in range(start, 100 + a): sc.frame_set(i)
        for k in range(a, min(b, int(length * FPS)) + 1):
            sc.frame_set(100 + k); s = k / FPS; fc = Vector((-.1, -.6, 1.2)) - c.location; c.data.dof.focus_distance = fc.length
            for o, p, q, v in MOTES: o.location = p + Vector((math.sin(q + s * 1.3) * v, math.cos(q + s) * v, v * s * .7))
            if drift: drift.inputs["Location"].default_value = (s * .10, s * .06, -s * .05)
            sc.render.filepath = os.path.join(OUT, "%04d.png" % k)
            if not os.path.exists(sc.render.filepath): q = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", k, round(fight_of(s), 2), round(time.time() - q, 1), "s", flush=True)
    for t in times or []:
        f = frame(t); sc.frame_set(int(f), subframe=f - int(f))
        for o, p, a, s in MOTES: o.location = p + Vector((math.sin(a + t * 1.3) * s, math.cos(a + t) * s, s * t * .7))
        for CAM_N in K.get("cam", "side").split(","):
            bpy.data.objects.remove(sc.camera); camera(); sc.render.filepath = OUT if len(times) == 1 and "," not in K.get("cam", "") else OUT.replace(".png", "_%s_%03d.png" % (CAM_N, round(t * 100))); q = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", t, CAM_N, round(time.time() - q, 1), "s", flush=True)
